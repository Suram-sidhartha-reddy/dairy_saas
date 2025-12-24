from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models import Payment, Customer, Delivery, User
from app.schemas import (
    PaymentCreate,
    Payment as PaymentSchema
)
from app.auth import get_current_active_user

router = APIRouter(prefix="/api/payments", tags=["Payments & Billing"])

@router.post("", response_model=PaymentSchema, status_code=status.HTTP_201_CREATED)
def create_payment(
    payment: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Record a new payment"""
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == payment.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db_payment = Payment(**payment.model_dump())
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment

@router.get("", response_model=List[PaymentSchema])
def get_payments(
    skip: int = 0,
    limit: int = 100,
    customer_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get payments with optional filters"""
    query = db.query(Payment)
    
    if customer_id:
        query = query.filter(Payment.customer_id == customer_id)
    if start_date:
        query = query.filter(Payment.date >= start_date)
    if end_date:
        query = query.filter(Payment.date <= end_date)
    
    payments = query.order_by(Payment.date.desc()).offset(skip).limit(limit).all()
    return payments

@router.get("/{payment_id}", response_model=PaymentSchema)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific payment by ID"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment

@router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a payment"""
    db_payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    db.delete(db_payment)
    db.commit()
    return None

@router.get("/summary/today")
def get_today_payments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get today's payment summary"""
    today = date.today()
    
    total_collected = db.query(
        func.sum(Payment.amount)
    ).filter(
        Payment.date == today
    ).scalar() or 0
    
    payment_count = db.query(
        func.count(Payment.id)
    ).filter(
        Payment.date == today
    ).scalar() or 0
    
    # Break down by payment mode
    by_mode = db.query(
        Payment.mode,
        func.sum(Payment.amount).label("total"),
        func.count(Payment.id).label("count")
    ).filter(
        Payment.date == today
    ).group_by(
        Payment.mode
    ).all()
    
    return {
        "date": today,
        "total_collected": round(total_collected, 2),
        "payment_count": payment_count,
        "by_mode": [
            {
                "mode": m.mode,
                "total": round(m.total, 2),
                "count": m.count
            }
            for m in by_mode
        ]
    }

@router.get("/outstanding/all")
def get_all_outstanding(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get outstanding dues for all customers"""
    customers = db.query(Customer).filter(Customer.is_active == True).all()
    
    outstanding_list = []
    total_outstanding = 0
    
    for customer in customers:
        # Calculate total deliveries value
        total_delivered = db.query(
            func.sum(Delivery.quantity_delivered)
        ).filter(
            and_(
                Delivery.customer_id == customer.id,
                Delivery.delivered == True
            )
        ).scalar() or 0
        
        total_amount = total_delivered * customer.price_per_liter
        
        # Calculate total paid
        total_paid = db.query(
            func.sum(Payment.amount)
        ).filter(
            Payment.customer_id == customer.id
        ).scalar() or 0
        
        outstanding = total_amount - total_paid
        
        if outstanding > 0:
            outstanding_list.append({
                "customer_id": customer.id,
                "customer_name": customer.name,
                "phone": customer.phone,
                "total_amount": round(total_amount, 2),
                "total_paid": round(total_paid, 2),
                "outstanding": round(outstanding, 2)
            })
            total_outstanding += outstanding
    
    # Sort by outstanding amount descending
    outstanding_list.sort(key=lambda x: x["outstanding"], reverse=True)
    
    return {
        "total_outstanding": round(total_outstanding, 2),
        "customer_count": len(outstanding_list),
        "customers": outstanding_list
    }

@router.get("/monthly/summary")
def get_monthly_payment_summary(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get monthly payment summary"""
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    
    # Get first and last day of the month
    start_date = date(target_year, target_month, 1)
    if target_month == 12:
        end_date = date(target_year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(target_year, target_month + 1, 1) - timedelta(days=1)
    
    # Total collected
    total_collected = db.query(
        func.sum(Payment.amount)
    ).filter(
        and_(
            Payment.date >= start_date,
            Payment.date <= end_date
        )
    ).scalar() or 0
    
    # Payment count
    payment_count = db.query(
        func.count(Payment.id)
    ).filter(
        and_(
            Payment.date >= start_date,
            Payment.date <= end_date
        )
    ).scalar() or 0
    
    # By mode
    by_mode = db.query(
        Payment.mode,
        func.sum(Payment.amount).label("total")
    ).filter(
        and_(
            Payment.date >= start_date,
            Payment.date <= end_date
        )
    ).group_by(
        Payment.mode
    ).all()
    
    # Calculate expected revenue for the month
    active_customers = db.query(Customer).filter(Customer.is_active == True).all()
    expected_revenue = 0
    
    for customer in active_customers:
        days_in_month = (end_date - start_date).days + 1
        expected_revenue += customer.daily_quantity * customer.price_per_liter * days_in_month
    
    return {
        "year": target_year,
        "month": target_month,
        "start_date": start_date,
        "end_date": end_date,
        "total_collected": round(total_collected, 2),
        "payment_count": payment_count,
        "expected_revenue": round(expected_revenue, 2),
        "collection_rate": round((total_collected / expected_revenue * 100) if expected_revenue > 0 else 0, 2),
        "by_mode": [
            {
                "mode": m.mode,
                "total": round(m.total, 2)
            }
            for m in by_mode
        ]
    }
