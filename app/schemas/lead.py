from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.lead import LeadStatus, LeadSource, LeadType, FollowupActivityType

# --- Followup Schemas ---
class FollowupBase(BaseModel):
    activity_type: FollowupActivityType
    activity_date: datetime
    notes: str

class FollowupCreate(FollowupBase):
    pass

class FollowupInDB(FollowupBase):
    id: int
    lead_id: int
    created_by_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class LeadFollowup(FollowupInDB):
    pass

# --- Lead Schemas ---
class LeadBase(BaseModel):
    name: str
    phone: str
    email: Optional[str] = None
    address: Optional[str] = None
    type: Optional[LeadType] = LeadType.SOLAR_PROJECT
    status: Optional[LeadStatus] = LeadStatus.NEW
    source: Optional[LeadSource] = LeadSource.OTHER
    project_type: Optional[str] = None
    system_size_kw: Optional[float] = None
    notes: Optional[str] = None

class LeadCreate(LeadBase):
    pass

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[LeadStatus] = None
    notes: Optional[str] = None
    # Add other fields as needed

class LeadInDBBase(LeadBase):
    id: int
    assigned_to_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class Lead(LeadInDBBase):
    pass
