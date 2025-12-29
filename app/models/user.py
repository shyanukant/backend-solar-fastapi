from sqlalchemy import Boolean, Column, Integer, String, Enum, JSON
from app.db.base import Base
import enum

class UserRole(str, enum.Enum):
    ADMIN = "administrator"
    MANAGER = "manager"
    AREA_MANAGER = "area_manager"
    SALES_MANAGER = "sales_manager"
    VENDOR = "solar_vendor"
    CLIENT = "solar_client"
    CLEANER = "solar_cleaner"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    phone_number = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean(), default=True)
    role = Column(Enum(UserRole), default=UserRole.CLIENT)
    
    # Address
    city = Column(String, index=True)
    state = Column(String, index=True)
    
    # Vendor Specific
    is_approved_vendor = Column(Boolean(), default=False)
    razorpay_customer_id = Column(String, nullable=True)
    purchased_states = Column(JSON, nullable=True) # List of states/cities
    subscription_status = Column(String, default="inactive")
    
    # Tax & Legal
    gst_number = Column(String, nullable=True)
    aadhaar_number = Column(String, nullable=True)
    pan_number = Column(String, nullable=True)
    business_license = Column(String, nullable=True)
    
    # Team Hierarchies
    assigned_area_manager_id = Column(Integer, nullable=True) # For Sales Managers
    
    # Relationships will be added later
    # projects = relationship("Project", back_populates="owner")
