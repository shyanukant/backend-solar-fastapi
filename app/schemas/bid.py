from typing import Optional
from pydantic import BaseModel, ConfigDict
from decimal import Decimal
from datetime import datetime
from app.models.bid import BidType

# Shared properties
class BidBase(BaseModel):
    amount: Decimal
    details: Optional[str] = None
    bid_type: Optional[BidType] = BidType.OPEN

class BidCreate(BidBase):
    project_id: int

class BidInDBBase(BidBase):
    id: int
    project_id: int
    vendor_id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class Bid(BidInDBBase):
    pass
