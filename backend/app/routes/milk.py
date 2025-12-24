from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models import MilkCollection, Buffalo, User
from app.schemas import (
    MilkCollectionCreate,
    MilkCollectionUpdate,
    MilkCollection as MilkCollectionSchema
)
from app.auth import get_current_active_user

router = APIRouter(prefix="/api/milk", tags=["Milk Collection"])

@router.post("", response_model=MilkCollectionSchema, status_code=status.HTTP_201_CREATED)
def create_milk_collection(
    milk: MilkCollectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Log a new milk collection"""
    # Verify buffalo exists
    buffalo = db.query(Buffalo).filter(Buffalo.id == milk.buffalo_id).first()
    if not buffalo:
        raise HTTPException(status_code=404, detail="Buffalo not found")
    
    db_milk = MilkCollection(**milk.model_dump())
    db.add(db_milk)
    db.commit()
    db.refresh(db_milk)
    return db_milk

@router.get("", response_model=List[MilkCollectionSchema])
def get_milk_collections(
    skip: int = 0,
    limit: int = 100,
    buffalo_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get milk collections with optional filters"""
    query = db.query(MilkCollection)
    
    if buffalo_id:
        query = query.filter(MilkCollection.buffalo_id == buffalo_id)
    if start_date:
        query = query.filter(MilkCollection.date >= start_date)
    if end_date:
        query = query.filter(MilkCollection.date <= end_date)
    
    collections = query.order_by(MilkCollection.date.desc(), MilkCollection.id.desc()).offset(skip).limit(limit).all()
    return collections

@router.get("/today")
def get_today_milk(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get today's total milk collection"""
    today = date.today()
    total = db.query(
        func.sum(MilkCollection.quantity_liters)
    ).filter(
        MilkCollection.date == today
    ).scalar() or 0
    
    return {
        "date": today,
        "total_liters": round(total, 2)
    }

@router.get("/daily-summary")
def get_daily_summary(
    target_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get daily milk collection summary by buffalo"""
    target = target_date or date.today()
    
    # Get all collections for the date grouped by buffalo
    collections = db.query(
        Buffalo.id,
        Buffalo.tag_number,
        func.sum(MilkCollection.quantity_liters).label("total_milk"),
        func.count(MilkCollection.id).label("collection_count")
    ).join(
        MilkCollection, Buffalo.id == MilkCollection.buffalo_id
    ).filter(
        MilkCollection.date == target
    ).group_by(
        Buffalo.id, Buffalo.tag_number
    ).all()
    
    total_milk = sum([c.total_milk for c in collections])
    
    return {
        "date": target,
        "total_milk": round(total_milk, 2),
        "buffalos": [
            {
                "buffalo_id": c.id,
                "tag_number": c.tag_number,
                "total_milk": round(c.total_milk, 2),
                "collection_count": c.collection_count
            }
            for c in collections
        ]
    }

@router.get("/{collection_id}", response_model=MilkCollectionSchema)
def get_milk_collection(
    collection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific milk collection by ID"""
    collection = db.query(MilkCollection).filter(MilkCollection.id == collection_id).first()
    if not collection:
        raise HTTPException(status_code=404, detail="Milk collection not found")
    return collection

@router.put("/{collection_id}", response_model=MilkCollectionSchema)
def update_milk_collection(
    collection_id: int,
    collection_update: MilkCollectionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a milk collection"""
    db_collection = db.query(MilkCollection).filter(MilkCollection.id == collection_id).first()
    if not db_collection:
        raise HTTPException(status_code=404, detail="Milk collection not found")
    
    update_data = collection_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_collection, field, value)
    
    db.commit()
    db.refresh(db_collection)
    return db_collection

@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_milk_collection(
    collection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a milk collection"""
    db_collection = db.query(MilkCollection).filter(MilkCollection.id == collection_id).first()
    if not db_collection:
        raise HTTPException(status_code=404, detail="Milk collection not found")
    
    db.delete(db_collection)
    db.commit()
    return None

@router.get("/buffalo/{buffalo_id}/history")
def get_buffalo_milk_history(
    buffalo_id: int,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get milk collection history for a specific buffalo"""
    # Verify buffalo exists
    buffalo = db.query(Buffalo).filter(Buffalo.id == buffalo_id).first()
    if not buffalo:
        raise HTTPException(status_code=404, detail="Buffalo not found")
    
    start_date = date.today() - timedelta(days=days)
    
    collections = db.query(
        MilkCollection.date,
        func.sum(MilkCollection.quantity_liters).label("daily_total")
    ).filter(
        and_(
            MilkCollection.buffalo_id == buffalo_id,
            MilkCollection.date >= start_date
        )
    ).group_by(
        MilkCollection.date
    ).order_by(
        MilkCollection.date
    ).all()
    
    return {
        "buffalo_id": buffalo_id,
        "tag_number": buffalo.tag_number,
        "days": days,
        "history": [
            {
                "date": str(c.date),
                "total_milk": round(c.daily_total, 2)
            }
            for c in collections
        ]
    }
