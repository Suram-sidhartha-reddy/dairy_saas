from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Boolean, ForeignKey, Enum, Text, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    WORKER = "worker"

class BuffaloStatus(str, enum.Enum):
    ACTIVE = "active"
    DRY = "dry"
    SICK = "sick"

class MilkType(str, enum.Enum):
    COW = "cow"
    BUFFALO = "buffalo"
    MIXED = "mixed"

class PaymentMode(str, enum.Enum):
    CASH = "cash"
    UPI = "upi"
    BANK = "bank"

class ExpenseCategory(str, enum.Enum):
    FEED = "feed"
    VET = "vet"
    MEDICINE = "medicine"
    LABOUR = "labour"
    ELECTRICITY = "electricity"
    TRANSPORT = "transport"
    OTHER = "other"

class WastageType(str, enum.Enum):
    SPOILED = "spoiled"
    RETURNED = "returned"
    FREE = "free"
    DISCOUNTED = "discounted"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(Enum(UserRole), default=UserRole.WORKER, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Buffalo(Base):
    __tablename__ = "buffalos"
    
    id = Column(Integer, primary_key=True, index=True)
    tag_number = Column(String(50), unique=True, index=True, nullable=False)
    breed = Column(String(100))
    age = Column(Integer)  # in months
    lactation_start_date = Column(Date)
    feed_cost_per_day = Column(Float, default=0.0)
    status = Column(Enum(BuffaloStatus), default=BuffaloStatus.ACTIVE, nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    milk_collections = relationship("MilkCollection", back_populates="buffalo", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_buffalo_status', 'status'),
        Index('idx_buffalo_tag', 'tag_number'),
    )


class MilkCollection(Base):
    __tablename__ = "milk_collections"
    
    id = Column(Integer, primary_key=True, index=True)
    buffalo_id = Column(Integer, ForeignKey("buffalos.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    time = Column(String(20), nullable=False)  # morning/evening
    quantity_liters = Column(Float, nullable=False)
    fat_percentage = Column(Float)
    collected_by = Column(String(100))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    buffalo = relationship("Buffalo", back_populates="milk_collections")
    
    __table_args__ = (
        Index('idx_milk_date', 'date'),
        Index('idx_milk_buffalo_date', 'buffalo_id', 'date'),
    )


class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), index=True)
    address = Column(Text)
    milk_type = Column(Enum(MilkType), default=MilkType.BUFFALO)
    daily_quantity = Column(Float, nullable=False)  # liters
    price_per_liter = Column(Float, nullable=False)
    delivery_route = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    deliveries = relationship("Delivery", back_populates="customer", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="customer", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_customer_active', 'is_active'),
        Index('idx_customer_phone', 'phone'),
    )


class Delivery(Base):
    __tablename__ = "deliveries"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    quantity_delivered = Column(Float, nullable=False)  # liters
    delivered = Column(Boolean, default=True)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    customer = relationship("Customer", back_populates="deliveries")
    
    __table_args__ = (
        Index('idx_delivery_date', 'date'),
        Index('idx_delivery_customer_date', 'customer_id', 'date'),
    )


class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    mode = Column(Enum(PaymentMode), default=PaymentMode.CASH, nullable=False)
    reference_number = Column(String(100))  # for UPI/bank transfers
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    customer = relationship("Customer", back_populates="payments")
    
    __table_args__ = (
        Index('idx_payment_date', 'date'),
        Index('idx_payment_customer', 'customer_id'),
    )


class Expense(Base):
    __tablename__ = "expenses"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(Enum(ExpenseCategory), nullable=False)
    amount = Column(Float, nullable=False)
    date = Column(Date, nullable=False, index=True)
    description = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_expense_date', 'date'),
        Index('idx_expense_category', 'category'),
    )


class Wastage(Base):
    __tablename__ = "wastage"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    wastage_type = Column(Enum(WastageType), nullable=False)
    quantity_liters = Column(Float, nullable=False)
    value = Column(Float, nullable=False)  # monetary value of wastage
    reason = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_wastage_date', 'date'),
        Index('idx_wastage_type', 'wastage_type'),
    )
