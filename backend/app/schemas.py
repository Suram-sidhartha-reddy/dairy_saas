from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

# Enums
class UserRole(str, Enum):
    ADMIN = "admin"
    WORKER = "worker"

class BuffaloStatus(str, Enum):
    ACTIVE = "active"
    DRY = "dry"
    SICK = "sick"

class MilkType(str, Enum):
    COW = "cow"
    BUFFALO = "buffalo"
    MIXED = "mixed"

class PaymentMode(str, Enum):
    CASH = "cash"
    UPI = "upi"
    BANK = "bank"

class ExpenseCategory(str, Enum):
    FEED = "feed"
    VET = "vet"
    MEDICINE = "medicine"
    LABOUR = "labour"
    ELECTRICITY = "electricity"
    TRANSPORT = "transport"
    OTHER = "other"

class WastageType(str, Enum):
    SPOILED = "spoiled"
    RETURNED = "returned"
    FREE = "free"
    DISCOUNTED = "discounted"

# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    role: UserRole = UserRole.WORKER

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Buffalo Schemas
class BuffaloBase(BaseModel):
    tag_number: str
    breed: Optional[str] = None
    age: Optional[int] = None
    lactation_start_date: Optional[date] = None
    feed_cost_per_day: float = 0.0
    status: BuffaloStatus = BuffaloStatus.ACTIVE
    notes: Optional[str] = None

class BuffaloCreate(BuffaloBase):
    pass

class BuffaloUpdate(BaseModel):
    tag_number: Optional[str] = None
    breed: Optional[str] = None
    age: Optional[int] = None
    lactation_start_date: Optional[date] = None
    feed_cost_per_day: Optional[float] = None
    status: Optional[BuffaloStatus] = None
    notes: Optional[str] = None

class Buffalo(BuffaloBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class BuffaloAnalytics(BaseModel):
    buffalo_id: int
    tag_number: str
    daily_average: float
    week_average: float
    month_average: float
    lifetime_total: float
    days_in_lactation: Optional[int] = None

# Milk Collection Schemas
class MilkCollectionBase(BaseModel):
    buffalo_id: int
    date: date
    time: str
    quantity_liters: float = Field(gt=0)
    fat_percentage: Optional[float] = None
    collected_by: Optional[str] = None
    notes: Optional[str] = None

class MilkCollectionCreate(MilkCollectionBase):
    pass

class MilkCollectionUpdate(BaseModel):
    quantity_liters: Optional[float] = Field(gt=0, default=None)
    fat_percentage: Optional[float] = None
    notes: Optional[str] = None

class MilkCollection(MilkCollectionBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Customer Schemas
class CustomerBase(BaseModel):
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    milk_type: MilkType = MilkType.BUFFALO
    daily_quantity: float = Field(gt=0)
    price_per_liter: float = Field(gt=0)
    delivery_route: Optional[str] = None
    is_active: bool = True

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    milk_type: Optional[MilkType] = None
    daily_quantity: Optional[float] = Field(gt=0, default=None)
    price_per_liter: Optional[float] = Field(gt=0, default=None)
    delivery_route: Optional[str] = None
    is_active: Optional[bool] = None

class Customer(CustomerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class CustomerBilling(BaseModel):
    customer_id: int
    customer_name: str
    total_delivered: float
    total_amount: float
    total_paid: float
    outstanding_dues: float

# Delivery Schemas
class DeliveryBase(BaseModel):
    customer_id: int
    date: date
    quantity_delivered: float = Field(gt=0)
    delivered: bool = True
    notes: Optional[str] = None

class DeliveryCreate(DeliveryBase):
    pass

class DeliveryUpdate(BaseModel):
    quantity_delivered: Optional[float] = Field(gt=0, default=None)
    delivered: Optional[bool] = None
    notes: Optional[str] = None

class Delivery(DeliveryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Payment Schemas
class PaymentBase(BaseModel):
    customer_id: int
    date: date
    amount: float = Field(gt=0)
    mode: PaymentMode = PaymentMode.CASH
    reference_number: Optional[str] = None
    notes: Optional[str] = None

class PaymentCreate(PaymentBase):
    pass

class Payment(PaymentBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Expense Schemas
class ExpenseBase(BaseModel):
    category: ExpenseCategory
    amount: float = Field(gt=0)
    date: date
    description: Optional[str] = None
    notes: Optional[str] = None

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(BaseModel):
    category: Optional[ExpenseCategory] = None
    amount: Optional[float] = Field(gt=0, default=None)
    date: Optional[date] = None
    description: Optional[str] = None
    notes: Optional[str] = None

class Expense(ExpenseBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Wastage Schemas
class WastageBase(BaseModel):
    date: date
    wastage_type: WastageType
    quantity_liters: float = Field(gt=0)
    value: float = Field(gt=0)
    reason: Optional[str] = None
    notes: Optional[str] = None

class WastageCreate(WastageBase):
    pass

class Wastage(WastageBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Dashboard Schemas
class DashboardData(BaseModel):
    today_milk: float
    today_deliveries: int
    money_collected_today: float
    money_pending: float
    best_buffalo: Optional[dict] = None
    worst_buffalo: Optional[dict] = None
    profit_today: float
    profit_month: float
    active_buffalos: int
    active_customers: int
    total_expenses_today: float
    total_expenses_month: float
    wastage_today: float
    wastage_month: float

class ReportRequest(BaseModel):
    start_date: date
    end_date: date
    report_type: Optional[str] = None
