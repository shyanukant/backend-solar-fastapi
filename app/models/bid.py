from sqlalchemy import Column, Integer, String, Enum, ForeignKey, Numeric, Text, UniqueConstraint
from app.db.base import Base
import enum
from datetime import datetime
from sqlalchemy import DateTime

class BidType(str, enum.Enum):
    OPEN = "open"
    HIDDEN = "hidden" # Sealed bid

class Bid(Base):
    __tablename__ = "bids"

    id = Column(Integer, primary_key=True, index=True)
    
    # Links
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Details
    amount = Column(Numeric(10, 2), nullable=False)
    details = Column(Text, nullable=True) # Proposal details
    bid_type = Column(Enum(BidType), default=BidType.OPEN)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # One bid per vendor per project
    __table_args__ = (
        UniqueConstraint('project_id', 'vendor_id', name='uq_project_vendor_bid'),
    )
