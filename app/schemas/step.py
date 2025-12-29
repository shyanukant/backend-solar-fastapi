from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.step import StepStatus

# Shared
class StepBase(BaseModel):
    step_number: int
    step_name: str
    status: Optional[StepStatus] = StepStatus.PENDING
    vendor_comment: Optional[str] = None
    client_comment: Optional[str] = None
    image_url: Optional[str] = None

class StepCreate(StepBase):
    project_id: int

class StepUpdate(BaseModel):
    # Vendor updates
    status: Optional[StepStatus] = None
    vendor_comment: Optional[str] = None
    image_url: Optional[str] = None
    
    # Client/Admin updates
    client_comment: Optional[str] = None
    admin_comment: Optional[str] = None

class StepInDBBase(StepBase):
    id: int
    project_id: int
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

class Step(StepInDBBase):
    pass
