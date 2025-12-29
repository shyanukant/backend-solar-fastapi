from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from decimal import Decimal
from datetime import datetime
from app.models.cleaning import CleaningPlanType, PaymentStatus, VisitStatus

# --- Coupon ---
class CouponBase(BaseModel):
    code: str
    discount_type: str = "fixed"
    amount: Decimal
    expiry_date: datetime

class CouponCreate(CouponBase):
    pass

class Coupon(CouponBase):
    id: int
    is_active: bool
    model_config = ConfigDict(from_attributes=True)

# --- Order ---
class OrderBase(BaseModel):
    customer_name: str
    customer_phone: str
    customer_address: str
    plan_type: CleaningPlanType
    system_size_kw: float
    coupon_code: Optional[str] = None

class OrderCreate(OrderBase):
    pass

class OrderInDBBase(OrderBase):
    id: int
    total_amount: Decimal
    payment_status: PaymentStatus
    total_visits: int
    visits_used: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class CleaningOrder(OrderInDBBase):
    pass

# --- Visit ---
class VisitBase(BaseModel):
    scheduled_date: Optional[datetime] = None
    cleaner_id: Optional[int] = None
    notes: Optional[str] = None

class VisitCreate(VisitBase):
    order_id: int

class VisitUpdate(BaseModel):
    status: Optional[VisitStatus] = None
    completion_photo: Optional[str] = None
    notes: Optional[str] = None

class CleaningVisit(VisitBase):
    id: int
    status: VisitStatus
    model_config = ConfigDict(from_attributes=True)
