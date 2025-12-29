from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Text, DateTime
from app.db.base import Base
import enum
from datetime import datetime

class StepStatus(str, enum.Enum):
    PENDING = "pending"
    REVIEW = "client_approval" # Vendor submitted, waiting for client
    APPROVED = "approved"
    REJECTED = "rejected"

class ProcessStep(Base):
    __tablename__ = "process_steps"

    id = Column(Integer, primary_key=True, index=True)
    
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    
    step_number = Column(Integer, nullable=False)
    step_name = Column(String, nullable=False)
    
    status = Column(Enum(StepStatus), default=StepStatus.PENDING)
    
    # Metadata / Evidence
    image_url = Column(String, nullable=True)
    vendor_comment = Column(Text, nullable=True)
    client_comment = Column(Text, nullable=True)
    admin_comment = Column(Text, nullable=True)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    approved_date = Column(DateTime, nullable=True)
