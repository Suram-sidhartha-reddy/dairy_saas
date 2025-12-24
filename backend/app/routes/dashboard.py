from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import date, timedelta
from typing import Optional
from app.database import get_db
from app.models import (
    Buffalo, MilkCollection, Customer, Delivery, 
    Payment, Expense, Wastage, User
)
from app.schemas import DashboardData, ReportRequest
from app.auth import get_current_active_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard & Reports"])

@router.get("", response_model=DashboardData)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive dashboard data"""
    today = date.today()
    month_start = today.replace(day=1)
    
    # Today's milk
    today_milk = db.query(
        func.sum(MilkCollection.quantity_liters)
    ).filter(
        MilkCollection.date == today
    ).scalar() or 0
    
    # Today's deliveries
    today_deliveries = db.query(
        func.count(Delivery.id)
    ).filter(
        and_(
            Delivery.date == today,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    # Money collected today
    money_collected_today = db.query(
        func.sum(Payment.amount)
    ).filter(
        Payment.date == today
    ).scalar() or 0
    
    # Calculate money pending (all outstanding dues)
    customers = db.query(Customer).filter(Customer.is_active == True).all()
    total_pending = 0
    
    for customer in customers:
        total_delivered = db.query(
            func.sum(Delivery.quantity_delivered)
        ).filter(
            and_(
                Delivery.customer_id == customer.id,
                Delivery.delivered == True
            )
        ).scalar() or 0
        
        total_amount = total_delivered * customer.price_per_liter
        
        total_paid = db.query(
            func.sum(Payment.amount)
        ).filter(
            Payment.customer_id == customer.id
        ).scalar() or 0
        
        pending = total_amount - total_paid
        if pending > 0:
            total_pending += pending
    
    # Best buffalo (highest 7-day average)
    seven_days_ago = today - timedelta(days=7)
    best_buffalo = None
    best_avg = 0
    
    active_buffalos = db.query(Buffalo).filter(Buffalo.status == "active").all()
    for buffalo in active_buffalos:
        avg = db.query(
            func.avg(MilkCollection.quantity_liters)
        ).filter(
            and_(
                MilkCollection.buffalo_id == buffalo.id,
                MilkCollection.date >= seven_days_ago
            )
        ).scalar() or 0
        
        if avg > best_avg:
            best_avg = avg
            best_buffalo = {
                "id": buffalo.id,
                "tag_number": buffalo.tag_number,
                "average": round(avg, 2)
            }
    
    # Worst buffalo (lowest 7-day average, excluding zero)
    worst_buffalo = None
    worst_avg = float('inf')
    
    for buffalo in active_buffalos:
        avg = db.query(
            func.avg(MilkCollection.quantity_liters)
        ).filter(
            and_(
                MilkCollection.buffalo_id == buffalo.id,
                MilkCollection.date >= seven_days_ago
            )
        ).scalar() or 0
        
        if 0 < avg < worst_avg:
            worst_avg = avg
            worst_buffalo = {
                "id": buffalo.id,
                "tag_number": buffalo.tag_number,
                "average": round(avg, 2)
            }
    
    # Today's expenses
    today_expenses = db.query(
        func.sum(Expense.amount)
    ).filter(
        Expense.date == today
    ).scalar() or 0
    
    # Month's expenses
    month_expenses = db.query(
        func.sum(Expense.amount)
    ).filter(
        and_(
            Expense.date >= month_start,
            Expense.date <= today
        )
    ).scalar() or 0
    
    # Today's revenue (deliveries * price)
    today_revenue = db.query(
        func.sum(Delivery.quantity_delivered * Customer.price_per_liter)
    ).join(
        Customer, Delivery.customer_id == Customer.id
    ).filter(
        and_(
            Delivery.date == today,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    # Month's revenue
    month_revenue = db.query(
        func.sum(Delivery.quantity_delivered * Customer.price_per_liter)
    ).join(
        Customer, Delivery.customer_id == Customer.id
    ).filter(
        and_(
            Delivery.date >= month_start,
            Delivery.date <= today,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    # Today's wastage
    today_wastage = db.query(
        func.sum(Wastage.value)
    ).filter(
        Wastage.date == today
    ).scalar() or 0
    
    # Month's wastage
    month_wastage = db.query(
        func.sum(Wastage.value)
    ).filter(
        and_(
            Wastage.date >= month_start,
            Wastage.date <= today
        )
    ).scalar() or 0
    
    # Calculate profit
    profit_today = today_revenue - today_expenses - today_wastage
    profit_month = month_revenue - month_expenses - month_wastage
    
    # Active counts
    active_buffalos_count = db.query(
        func.count(Buffalo.id)
    ).filter(
        Buffalo.status == "active"
    ).scalar() or 0
    
    active_customers_count = db.query(
        func.count(Customer.id)
    ).filter(
        Customer.is_active == True
    ).scalar() or 0
    
    return DashboardData(
        today_milk=round(today_milk, 2),
        today_deliveries=today_deliveries,
        money_collected_today=round(money_collected_today, 2),
        money_pending=round(total_pending, 2),
        best_buffalo=best_buffalo,
        worst_buffalo=worst_buffalo,
        profit_today=round(profit_today, 2),
        profit_month=round(profit_month, 2),
        active_buffalos=active_buffalos_count,
        active_customers=active_customers_count,
        total_expenses_today=round(today_expenses, 2),
        total_expenses_month=round(month_expenses, 2),
        wastage_today=round(today_wastage, 2),
        wastage_month=round(month_wastage, 2)
    )

@router.post("/reports/profit-loss")
def get_profit_loss_report(
    report_request: ReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get detailed profit/loss report for a date range"""
    start_date = report_request.start_date
    end_date = report_request.end_date
    
    # Total revenue from deliveries
    total_revenue = db.query(
        func.sum(Delivery.quantity_delivered * Customer.price_per_liter)
    ).join(
        Customer, Delivery.customer_id == Customer.id
    ).filter(
        and_(
            Delivery.date >= start_date,
            Delivery.date <= end_date,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    # Total milk produced
    total_milk = db.query(
        func.sum(MilkCollection.quantity_liters)
    ).filter(
        and_(
            MilkCollection.date >= start_date,
            MilkCollection.date <= end_date
        )
    ).scalar() or 0
    
    # Total milk delivered
    total_delivered = db.query(
        func.sum(Delivery.quantity_delivered)
    ).filter(
        and_(
            Delivery.date >= start_date,
            Delivery.date <= end_date,
            Delivery.delivered == True
        )
    ).scalar() or 0
    
    # Expenses by category
    expenses_by_category = db.query(
        Expense.category,
        func.sum(Expense.amount).label("total")
    ).filter(
        and_(
            Expense.date >= start_date,
            Expense.date <= end_date
        )
    ).group_by(
        Expense.category
    ).all()
    
    total_expenses = sum([e.total for e in expenses_by_category])
    
    # Wastage
    total_wastage_value = db.query(
        func.sum(Wastage.value)
    ).filter(
        and_(
            Wastage.date >= start_date,
            Wastage.date <= end_date
        )
    ).scalar() or 0
    
    total_wastage_quantity = db.query(
        func.sum(Wastage.quantity_liters)
    ).filter(
        and_(
            Wastage.date >= start_date,
            Wastage.date <= end_date
        )
    ).scalar() or 0
    
    # Payments received
    total_payments = db.query(
        func.sum(Payment.amount)
    ).filter(
        and_(
            Payment.date >= start_date,
            Payment.date <= end_date
        )
    ).scalar() or 0
    
    # Calculate profit
    net_profit = total_revenue - total_expenses - total_wastage_value
    
    # Cost per liter
    cost_per_liter = (total_expenses / total_milk) if total_milk > 0 else 0
    
    # Revenue per liter
    revenue_per_liter = (total_revenue / total_delivered) if total_delivered > 0 else 0
    
    return {
        "start_date": start_date,
        "end_date": end_date,
        "revenue": {
            "total_revenue": round(total_revenue, 2),
            "total_payments_received": round(total_payments, 2),
            "revenue_per_liter": round(revenue_per_liter, 2)
        },
        "production": {
            "total_milk_produced": round(total_milk, 2),
            "total_milk_delivered": round(total_delivered, 2),
            "wastage_quantity": round(total_wastage_quantity, 2),
            "utilization_rate": round((total_delivered / total_milk * 100) if total_milk > 0 else 0, 2)
        },
        "expenses": {
            "total_expenses": round(total_expenses, 2),
            "by_category": [
                {
                    "category": e.category,
                    "amount": round(e.total, 2),
                    "percentage": round((e.total / total_expenses * 100) if total_expenses > 0 else 0, 2)
                }
                for e in expenses_by_category
            ],
            "cost_per_liter": round(cost_per_liter, 2)
        },
        "wastage": {
            "total_value": round(total_wastage_value, 2),
            "total_quantity": round(total_wastage_quantity, 2)
        },
        "profit": {
            "net_profit": round(net_profit, 2),
            "profit_margin": round((net_profit / total_revenue * 100) if total_revenue > 0 else 0, 2)
        }
    }

@router.get("/reports/monthly-summary")
def get_monthly_summary(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive monthly summary"""
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    
    start_date = date(target_year, target_month, 1)
    if target_month == 12:
        end_date = date(target_year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(target_year, target_month + 1, 1) - timedelta(days=1)
    
    report_request = ReportRequest(start_date=start_date, end_date=end_date)
    return get_profit_loss_report(report_request, db, current_user)
