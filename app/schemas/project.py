from typing import Optional
from pydantic import BaseModel, ConfigDict
from decimal import Decimal
from app.models.project import ProjectStatus

# Shared properties
class ProjectBase(BaseModel):
    title: str
    description: Optional[str] = None
    system_size_kw: float
    city: str
    state: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

# Properties to receive on item creation
class ProjectCreate(ProjectBase):
    client_id: Optional[int] = None # If Admin creates for a user

# Properties to receive on item update
class ProjectUpdate(ProjectBase):
    title: Optional[str] = None
    system_size_kw: Optional[float] = None
    city: Optional[str] = None
    state: Optional[str] = None
    status: Optional[ProjectStatus] = None
    assigned_vendor_id: Optional[int] = None

# Properties shared by models stored in DB
class ProjectInDBBase(ProjectBase):
    id: int
    status: ProjectStatus
    client_id: int
    assigned_vendor_id: Optional[int] = None
    total_cost: Optional[Decimal] = None
    paid_amount: Decimal = Decimal('0.00')

    model_config = ConfigDict(from_attributes=True)

# Properties to return to client
class Project(ProjectInDBBase):
    pass
