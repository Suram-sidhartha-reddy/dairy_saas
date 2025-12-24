from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import date, timedelta, datetime
from app.database import get_db
from app.models import Buffalo, MilkCollection, User
from app.schemas import (
    BuffaloCreate, 
    BuffaloUpdate, 
    Buffalo as BuffaloSchema,
    BuffaloAnalytics
)
from app.auth import get_current_active_user

router = APIRouter(prefix="/api/buffalos", tags=["Buffalo Management"])

@router.post("", response_model=BuffaloSchema, status_code=status.HTTP_201_CREATED)
def create_buffalo(
    buffalo: BuffaloCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new buffalo"""
    db_buffalo = db.query(Buffalo).filter(Buffalo.tag_number == buffalo.tag_number).first()
    if db_buffalo:
        raise HTTPException(status_code=400, detail="Tag number already exists")
    
    db_buffalo = Buffalo(**buffalo.model_dump())
    db.add(db_buffalo)
    db.commit()
    db.refresh(db_buffalo)
    return db_buffalo

@router.get("", response_model=List[BuffaloSchema])
def get_buffalos(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all buffalos with optional status filter"""
    query = db.query(Buffalo)
    if status:
        query = query.filter(Buffalo.status == status)
    buffalos = query.offset(skip).limit(limit).all()
    return buffalos

@router.get("/{buffalo_id}", response_model=BuffaloSchema)
def get_buffalo(
    buffalo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific buffalo by ID"""
    buffalo = db.query(Buffalo).filter(Buffalo.id == buffalo_id).first()
    if not buffalo:
        raise HTTPException(status_code=404, detail="Buffalo not found")
    return buffalo

@router.put("/{buffalo_id}", response_model=BuffaloSchema)
def update_buffalo(
    buffalo_id: int,
    buffalo_update: BuffaloUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a buffalo"""
    db_buffalo = db.query(Buffalo).filter(Buffalo.id == buffalo_id).first()
    if not db_buffalo:
        raise HTTPException(status_code=404, detail="Buffalo not found")
    
    update_data = buffalo_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_buffalo, field, value)
    
    db.commit()
    db.refresh(db_buffalo)
    return db_buffalo

@router.delete("/{buffalo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_buffalo(
    buffalo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a buffalo"""
    db_buffalo = db.query(Buffalo).filter(Buffalo.id == buffalo_id).first()
    if not db_buffalo:
        raise HTTPException(status_code=404, detail="Buffalo not found")
    
    db.delete(db_buffalo)
    db.commit()
    return None

@router.get("/{buffalo_id}/analytics", response_model=BuffaloAnalytics)
def get_buffalo_analytics(
    buffalo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get analytics for a specific buffalo"""
    buffalo = db.query(Buffalo).filter(Buffalo.id == buffalo_id).first()
    if not buffalo:
        raise HTTPException(status_code=404, detail="Buffalo not found")
    
    # Calculate daily average (last 30 days)
    today = date.today()
    thirty_days_ago = today - timedelta(days=30)
    seven_days_ago = today - timedelta(days=7)
    
    # Daily average (last 30 days)
    daily_data = db.query(
        func.avg(MilkCollection.quantity_liters)
    ).filter(
        MilkCollection.buffalo_id == buffalo_id,
        MilkCollection.date >= thirty_days_ago
    ).scalar()
    
    # 7-day average
    week_data = db.query(
        func.avg(MilkCollection.quantity_liters)
    ).filter(
        MilkCollection.buffalo_id == buffalo_id,
        MilkCollection.date >= seven_days_ago
    ).scalar()
    
    # 30-day average
    month_data = db.query(
        func.avg(MilkCollection.quantity_liters)
    ).filter(
        MilkCollection.buffalo_id == buffalo_id,
        MilkCollection.date >= thirty_days_ago
    ).scalar()
    
    # Lifetime total
    lifetime_total = db.query(
        func.sum(MilkCollection.quantity_liters)
    ).filter(
        MilkCollection.buffalo_id == buffalo_id
    ).scalar()
    
    # Days in lactation
    days_in_lactation = None
    if buffalo.lactation_start_date:
        days_in_lactation = (today - buffalo.lactation_start_date).days
    
    return BuffaloAnalytics(
        buffalo_id=buffalo.id,
        tag_number=buffalo.tag_number,
        daily_average=round(daily_data or 0, 2),
        week_average=round(week_data or 0, 2),
        month_average=round(month_data or 0, 2),
        lifetime_total=round(lifetime_total or 0, 2),
        days_in_lactation=days_in_lactation
    )

@router.get("/analytics/top-performers", response_model=List[BuffaloAnalytics])
def get_top_performers(
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get top performing buffalos based on 30-day average"""
    today = date.today()
    thirty_days_ago = today - timedelta(days=30)
    
    # Get all active buffalos with their 30-day average
    buffalos = db.query(Buffalo).filter(Buffalo.status == "active").all()
    analytics_list = []
    
    for buffalo in buffalos:
        month_avg = db.query(
            func.avg(MilkCollection.quantity_liters)
        ).filter(
            MilkCollection.buffalo_id == buffalo.id,
            MilkCollection.date >= thirty_days_ago
        ).scalar() or 0
        
        if month_avg > 0:
            analytics_list.append({
                "buffalo": buffalo,
                "month_avg": month_avg
            })
    
    # Sort by month average and get top performers
    analytics_list.sort(key=lambda x: x["month_avg"], reverse=True)
    top_performers = analytics_list[:limit]
    
    result = []
    for item in top_performers:
        buffalo = item["buffalo"]
        analytics = get_buffalo_analytics(buffalo.id, db, current_user)
        result.append(analytics)
    
    return result

@router.get("/analytics/worst-performers", response_model=List[BuffaloAnalytics])
def get_worst_performers(
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get worst performing buffalos based on 30-day average"""
    today = date.today()
    thirty_days_ago = today - timedelta(days=30)
    
    # Get all active buffalos with their 30-day average
    buffalos = db.query(Buffalo).filter(Buffalo.status == "active").all()
    analytics_list = []
    
    for buffalo in buffalos:
        month_avg = db.query(
            func.avg(MilkCollection.quantity_liters)
        ).filter(
            MilkCollection.buffalo_id == buffalo.id,
            MilkCollection.date >= thirty_days_ago
        ).scalar() or 0
        
        if month_avg >= 0:
            analytics_list.append({
                "buffalo": buffalo,
                "month_avg": month_avg
            })
    
    # Sort by month average ascending to get worst performers
    analytics_list.sort(key=lambda x: x["month_avg"])
    worst_performers = analytics_list[:limit]
    
    result = []
    for item in worst_performers:
        buffalo = item["buffalo"]
        analytics = get_buffalo_analytics(buffalo.id, db, current_user)
        result.append(analytics)
    
    return result
