from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Numeric, Text, Float
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum

class ProjectStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=True)
    
    # Technical Details
    system_size_kw = Column(Float, nullable=False)
    total_cost = Column(Numeric(10, 2), nullable=True)
    paid_amount = Column(Numeric(10, 2), default=0.00)
    
    # Location
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    city = Column(String, index=True, nullable=False)
    state = Column(String, index=True, nullable=False)
    
    # Status
    status = Column(Enum(ProjectStatus), default=ProjectStatus.PENDING, index=True)
    
    # Relationships
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_vendor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_area_manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Sales/Area Manager
    
    # Back-populates (to be added to User model if needed, otherwise query-based)
    # client = relationship("User", foreign_keys=[client_id])
    # vendor = relationship("User", foreign_keys=[assigned_vendor_id])
