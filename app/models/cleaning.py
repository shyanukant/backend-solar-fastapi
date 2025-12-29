from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Numeric, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum
from datetime import datetime

class CleaningPlanType(str, enum.Enum):
    ONE_TIME = "one_time"
    AMC_1YR = "amc_1yr"
    AMC_6MO = "amc_6mo"

class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"

class VisitStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    MISSED = "missed"

# --- Coupon Model ---
class Coupon(Base):
    __tablename__ = "coupons"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    discount_type = Column(String, default="fixed") # fixed or percent
    amount = Column(Numeric(10, 2), nullable=False)
    expiry_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)

# --- Cleaning Order Model ---
class CleaningOrder(Base):
    __tablename__ = "cleaning_orders"

    id = Column(Integer, primary_key=True, index=True)
    
    # Customer Info
    customer_name = Column(String, nullable=False)
    customer_phone = Column(String, nullable=False)
    customer_address = Column(String, nullable=False)
    
    client_user_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Optional link to registered user

    # Plan Details
    plan_type = Column(Enum(CleaningPlanType), default=CleaningPlanType.ONE_TIME)
    system_size_kw = Column(Numeric(10, 2), nullable=False)
    total_visits = Column(Integer, default=1)
    visits_used = Column(Integer, default=0)
    
    # Payment
    total_amount = Column(Numeric(10, 2), nullable=False)
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    razorpay_order_id = Column(String, nullable=True)
    
    # Coupon
    applied_coupon_code = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

# --- Cleaning Visit Model ---
class CleaningVisit(Base):
    __tablename__ = "cleaning_visits"

    id = Column(Integer, primary_key=True, index=True)
    
    order_id = Column(Integer, ForeignKey("cleaning_orders.id"), nullable=False)
    cleaner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    scheduled_date = Column(DateTime, nullable=True)
    completed_date = Column(DateTime, nullable=True)
    
    status = Column(Enum(VisitStatus), default=VisitStatus.SCHEDULED)
    
    # Evidence
    completion_photo = Column(String, nullable=True)
    notes = Column(String, nullable=True)
