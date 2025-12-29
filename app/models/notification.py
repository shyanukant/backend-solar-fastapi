from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Text, Boolean, DateTime
from app.db.base import Base
import enum
from datetime import datetime

class NotificationType(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    SUCCESS = "success"
    PROJECT_UPDATE = "project_update"
    BID_RECEIVED = "bid_received"
    BID_ACCEPTED = "bid_accepted"
    STEP_SUBMITTED = "step_submitted"
    STEP_APPROVED = "step_approved"
    STEP_REJECTED = "step_rejected"
    
    # New Types
    CLEANING_BOOKED = "cleaning_booked"
    VISIT_COMPLETED = "visit_completed"
    LEAD_CONVERTED = "lead_converted"
    LEAD_ASSIGNED = "lead_assigned"

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True) # Optional link
    
    type = Column(Enum(NotificationType), default=NotificationType.INFO)
    message = Column(Text, nullable=False)
    
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Tracking external deliveries (simulating WP plugin logic)
    sent_email = Column(Boolean, default=False)
    sent_whatsapp = Column(Boolean, default=False)
