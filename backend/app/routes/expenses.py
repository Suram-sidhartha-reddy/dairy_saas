from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models import Expense, Wastage, User
from app.schemas import (
    ExpenseCreate,
    ExpenseUpdate,
    Expense as ExpenseSchema,
    WastageCreate,
    Wastage as WastageSchema,
    ExpenseCategory
)
from app.auth import get_current_active_user

router = APIRouter(prefix="/api/expenses", tags=["Expenses & Wastage"])

# Expense endpoints
@router.post("", response_model=ExpenseSchema, status_code=status.HTTP_201_CREATED)
def create_expense(
    expense: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Record a new expense"""
    db_expense = Expense(**expense.model_dump())
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense

@router.get("", response_model=List[ExpenseSchema])
def get_expenses(
    skip: int = 0,
    limit: int = 100,
    category: Optional[ExpenseCategory] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get expenses with optional filters"""
    query = db.query(Expense)
    
    if category:
        query = query.filter(Expense.category == category)
    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
    
    expenses = query.order_by(Expense.date.desc()).offset(skip).limit(limit).all()
    return expenses

@router.get("/{expense_id}", response_model=ExpenseSchema)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific expense by ID"""
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense

@router.put("/{expense_id}", response_model=ExpenseSchema)
def update_expense(
    expense_id: int,
    expense_update: ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update an expense"""
    db_expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    update_data = expense_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_expense, field, value)
    
    db.commit()
    db.refresh(db_expense)
    return db_expense

@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete an expense"""
    db_expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    db.delete(db_expense)
    db.commit()
    return None

@router.get("/summary/today")
def get_today_expenses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get today's expense summary"""
    today = date.today()
    
    total_expenses = db.query(
        func.sum(Expense.amount)
    ).filter(
        Expense.date == today
    ).scalar() or 0
    
    by_category = db.query(
        Expense.category,
        func.sum(Expense.amount).label("total")
    ).filter(
        Expense.date == today
    ).group_by(
        Expense.category
    ).all()
    
    return {
        "date": today,
        "total_expenses": round(total_expenses, 2),
        "by_category": [
            {
                "category": c.category,
                "total": round(c.total, 2)
            }
            for c in by_category
        ]
    }

@router.get("/summary/monthly")
def get_monthly_expenses(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get monthly expense summary"""
    today = date.today()
    target_year = year or today.year
    target_month = month or today.month
    
    # Get first and last day of the month
    start_date = date(target_year, target_month, 1)
    if target_month == 12:
        end_date = date(target_year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(target_year, target_month + 1, 1) - timedelta(days=1)
    
    total_expenses = db.query(
        func.sum(Expense.amount)
    ).filter(
        and_(
            Expense.date >= start_date,
            Expense.date <= end_date
        )
    ).scalar() or 0
    
    by_category = db.query(
        Expense.category,
        func.sum(Expense.amount).label("total"),
        func.count(Expense.id).label("count")
    ).filter(
        and_(
            Expense.date >= start_date,
            Expense.date <= end_date
        )
    ).group_by(
        Expense.category
    ).all()
    
    return {
        "year": target_year,
        "month": target_month,
        "start_date": start_date,
        "end_date": end_date,
        "total_expenses": round(total_expenses, 2),
        "by_category": [
            {
                "category": c.category,
                "total": round(c.total, 2),
                "count": c.count
            }
            for c in by_category
        ]
    }

# Wastage endpoints
@router.post("/wastage", response_model=WastageSchema, status_code=status.HTTP_201_CREATED)
def create_wastage(
    wastage: WastageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Record milk wastage"""
    db_wastage = Wastage(**wastage.model_dump())
    db.add(db_wastage)
    db.commit()
    db.refresh(db_wastage)
    return db_wastage

@router.get("/wastage", response_model=List[WastageSchema])
def get_wastage(
    skip: int = 0,
    limit: int = 100,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get wastage records with optional filters"""
    query = db.query(Wastage)
    
    if start_date:
        query = query.filter(Wastage.date >= start_date)
    if end_date:
        query = query.filter(Wastage.date <= end_date)
    
    wastage = query.order_by(Wastage.date.desc()).offset(skip).limit(limit).all()
    return wastage

@router.get("/wastage/summary")
def get_wastage_summary(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get wastage summary"""
    if not start_date:
        start_date = date.today().replace(day=1)
    if not end_date:
        end_date = date.today()
    
    total_quantity = db.query(
        func.sum(Wastage.quantity_liters)
    ).filter(
        and_(
            Wastage.date >= start_date,
            Wastage.date <= end_date
        )
    ).scalar() or 0
    
    total_value = db.query(
        func.sum(Wastage.value)
    ).filter(
        and_(
            Wastage.date >= start_date,
            Wastage.date <= end_date
        )
    ).scalar() or 0
    
    by_type = db.query(
        Wastage.wastage_type,
        func.sum(Wastage.quantity_liters).label("quantity"),
        func.sum(Wastage.value).label("value")
    ).filter(
        and_(
            Wastage.date >= start_date,
            Wastage.date <= end_date
        )
    ).group_by(
        Wastage.wastage_type
    ).all()
    
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_quantity": round(total_quantity, 2),
        "total_value": round(total_value, 2),
        "by_type": [
            {
                "type": w.wastage_type,
                "quantity": round(w.quantity, 2),
                "value": round(w.value, 2)
            }
            for w in by_type
        ]
    }

@router.delete("/wastage/{wastage_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_wastage(
    wastage_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a wastage record"""
    db_wastage = db.query(Wastage).filter(Wastage.id == wastage_id).first()
    if not db_wastage:
        raise HTTPException(status_code=404, detail="Wastage record not found")
    
    db.delete(db_wastage)
    db.commit()
    return None
