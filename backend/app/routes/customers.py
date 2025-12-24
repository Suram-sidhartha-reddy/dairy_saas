from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models import Customer, Delivery, Payment, User
from app.schemas import (
    CustomerCreate,
    CustomerUpdate,
    Customer as CustomerSchema,
    DeliveryCreate,
    DeliveryUpdate,
    Delivery as DeliverySchema,
    CustomerBilling
)
from app.auth import get_current_active_user

router = APIRouter(prefix="/api/customers", tags=["Customers & Deliveries"])

# Customer endpoints
@router.post("", response_model=CustomerSchema, status_code=status.HTTP_201_CREATED)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new customer"""
    db_customer = Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer

@router.get("", response_model=List[CustomerSchema])
def get_customers(
    skip: int = 0,
    limit: int = 100,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all customers with optional active filter"""
    query = db.query(Customer)
    if is_active is not None:
        query = query.filter(Customer.is_active == is_active)
    customers = query.offset(skip).limit(limit).all()
    return customers

@router.get("/{customer_id}", response_model=CustomerSchema)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific customer by ID"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.put("/{customer_id}", response_model=CustomerSchema)
def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a customer"""
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    update_data = customer_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)
    
    db.commit()
    db.refresh(db_customer)
    return db_customer

@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a customer"""
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db.delete(db_customer)
    db.commit()
    return None

# Delivery endpoints
@router.post("/{customer_id}/deliveries", response_model=DeliverySchema, status_code=status.HTTP_201_CREATED)
def create_delivery(
    customer_id: int,
    delivery: DeliveryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Log a new delivery for a customer"""
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Ensure delivery customer_id matches path parameter
    if delivery.customer_id != customer_id:
        raise HTTPException(status_code=400, detail="Customer ID mismatch")
    
    db_delivery = Delivery(**delivery.model_dump())
    db.add(db_delivery)
    db.commit()
    db.refresh(db_delivery)
    return db_delivery

@router.get("/deliveries", response_model=List[DeliverySchema])
def get_deliveries(
    skip: int = 0,
    limit: int = 100,
    customer_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    delivered: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get deliveries with optional filters"""
    query = db.query(Delivery)
    
    if customer_id:
        query = query.filter(Delivery.customer_id == customer_id)
    if start_date:
        query = query.filter(Delivery.date >= start_date)
    if end_date:
        query = query.filter(Delivery.date <= end_date)
    if delivered is not None:
        query = query.filter(Delivery.delivered == delivered)
    
    deliveries = query.order_by(Delivery.date.desc()).offset(skip).limit(limit).all()
    return deliveries

@router.get("/deliveries/today")
def get_today_deliveries(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get today's delivery summary"""
    today = date.today()
    
    total_deliveries = db.query(func.count(Delivery.id)).filter(
        Delivery.date == today
    ).scalar() or 0
    
    completed_deliveries = db.query(func.count(Delivery.id)).filter(
        and_(
            Delivery.date == today,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    total_quantity = db.query(func.sum(Delivery.quantity_delivered)).filter(
        and_(
            Delivery.date == today,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    return {
        "date": today,
        "total_deliveries": total_deliveries,
        "completed_deliveries": completed_deliveries,
        "pending_deliveries": total_deliveries - completed_deliveries,
        "total_quantity_delivered": round(total_quantity, 2)
    }

@router.get("/{customer_id}/deliveries", response_model=List[DeliverySchema])
def get_customer_deliveries(
    customer_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get deliveries for a specific customer"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    deliveries = db.query(Delivery).filter(
        Delivery.customer_id == customer_id
    ).order_by(Delivery.date.desc()).offset(skip).limit(limit).all()
    
    return deliveries

@router.put("/deliveries/{delivery_id}", response_model=DeliverySchema)
def update_delivery(
    delivery_id: int,
    delivery_update: DeliveryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a delivery"""
    db_delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not db_delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    update_data = delivery_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_delivery, field, value)
    
    db.commit()
    db.refresh(db_delivery)
    return db_delivery

@router.delete("/deliveries/{delivery_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_delivery(
    delivery_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a delivery"""
    db_delivery = db.query(Delivery).filter(Delivery.id == delivery_id).first()
    if not db_delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    db.delete(db_delivery)
    db.commit()
    return None

@router.get("/{customer_id}/billing", response_model=CustomerBilling)
def get_customer_billing(
    customer_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get billing information for a customer"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Default to current month if dates not provided
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = date.today()
    
    # Calculate total delivered
    total_delivered = db.query(
        func.sum(Delivery.quantity_delivered)
    ).filter(
        and_(
            Delivery.customer_id == customer_id,
            Delivery.date >= start_date,
            Delivery.date <= end_date,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    # Calculate total amount
    total_amount = total_delivered * customer.price_per_liter
    
    # Calculate total paid
    total_paid = db.query(
        func.sum(Payment.amount)
    ).filter(
        and_(
            Payment.customer_id == customer_id,
            Payment.date >= start_date,
            Payment.date <= end_date
        )
    ).scalar() or 0
    
    # Calculate outstanding dues
    outstanding_dues = total_amount - total_paid
    
    return CustomerBilling(
        customer_id=customer.id,
        customer_name=customer.name,
        total_delivered=round(total_delivered, 2),
        total_amount=round(total_amount, 2),
        total_paid=round(total_paid, 2),
        outstanding_dues=round(outstanding_dues, 2)
    )

@router.get("/analytics/top-customers")
def get_top_customers(
    limit: int = 10,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get top customers by delivery quantity"""
    start_date = date.today() - timedelta(days=days)
    
    top_customers = db.query(
        Customer.id,
        Customer.name,
        func.sum(Delivery.quantity_delivered).label("total_delivered"),
        func.sum(Delivery.quantity_delivered * Customer.price_per_liter).label("total_value")
    ).join(
        Delivery, Customer.id == Delivery.customer_id
    ).filter(
        and_(
            Delivery.date >= start_date,
            Delivery.delivered == True
        )
    ).group_by(
        Customer.id, Customer.name
    ).order_by(
        func.sum(Delivery.quantity_delivered).desc()
    ).limit(limit).all()
    
    return {
        "period_days": days,
        "customers": [
            {
                "customer_id": c.id,
                "name": c.name,
                "total_delivered": round(c.total_delivered, 2),
                "total_value": round(c.total_value, 2)
            }
            for c in top_customers
        ]
    }
