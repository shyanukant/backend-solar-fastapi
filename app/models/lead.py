from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Text, Float, DateTime
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum
from datetime import datetime

class LeadStatus(str, enum.Enum):
    NEW = "new"
    INTERESTED = "interested"
    IN_PROCESS = "in_process"
    CONVERTED = "converted"
    LOST = "lost"

class LeadSource(str, enum.Enum):
    DOOR_TO_DOOR = "door_to_door"
    REFERRAL = "referral"
    EVENT = "event"
    PHONE = "phone_inquiry"
    SOCIAL_MEDIA = "social_media"
    WEBSITE = "website"
    OTHER = "other"

class LeadType(str, enum.Enum):
    SOLAR_PROJECT = "solar_project"
    CLEANING_SERVICE = "cleaning_service"

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    
    # Owner (Sales Manager / Area Manager)
    assigned_to_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Basic Info
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False, index=True)
    email = Column(String, nullable=True)
    address = Column(Text, nullable=True)
    
    # Classification
    type = Column(Enum(LeadType), default=LeadType.SOLAR_PROJECT)
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    source = Column(Enum(LeadSource), default=LeadSource.OTHER)
    
    # Specific Details
    project_type = Column(String, nullable=True) # residential, commercial etc
    system_size_kw = Column(Float, nullable=True)
    
    notes = Column(Text, nullable=True)
    
    # Conversion Tracking
    converted_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    conversion_date = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class FollowupActivityType(str, enum.Enum):
    CALL = "phone_call"
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    MEETING_OFFLINE = "meeting_offline"
    MEETING_ONLINE = "meeting_online"
    SITE_VISIT = "site_visit"
    OTHER = "other"

class LeadFollowup(Base):
    __tablename__ = "lead_followups"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    activity_type = Column(Enum(FollowupActivityType), default=FollowupActivityType.CALL)
    activity_date = Column(DateTime, nullable=False)
    notes = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
