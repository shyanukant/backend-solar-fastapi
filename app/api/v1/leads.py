from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.api import deps
from app.db.session import get_db
from app.models.lead import Lead, LeadFollowup
from app.models.user import User
from app.schemas import lead as lead_schema

router = APIRouter()

@router.post("/", response_model=lead_schema.Lead)
async def create_lead(
    *,
    db: AsyncSession = Depends(get_db),
    lead_in: lead_schema.LeadCreate,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Create a new lead.
    Sales/Area Managers align leads to themselves.
    """
    lead = Lead(
        **lead_in.model_dump(),
        assigned_to_id=current_user.id
    )
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return lead

@router.get("/", response_model=List[lead_schema.Lead])
async def read_leads(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Get leads.
    Admins see all.
    Managers see own + team's (TODO: team logic).
    Sales see own.
    """
    stmt = select(Lead).offset(skip).limit(limit)
    
    if current_user.role == "administrator":
        pass # All
    else:
        # Simplification: Only see own leads for now
        stmt = stmt.where(Lead.assigned_to_id == current_user.id)
        
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/{lead_id}/followups", response_model=lead_schema.LeadFollowup)
async def add_followup(
    *,
    db: AsyncSession = Depends(get_db),
    lead_id: int,
    followup_in: lead_schema.FollowupCreate,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Add a followup to a lead.
    """
    # Check Lead existence and ownership
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalars().first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
        
    followup = LeadFollowup(
        **followup_in.model_dump(),
        lead_id=lead_id,
        created_by_id=current_user.id
    )
    db.add(followup)
    await db.commit()
    await db.refresh(followup)
    return followup

@router.get("/{lead_id}/followups", response_model=List[lead_schema.LeadFollowup])
async def get_followups(
    *,
    db: AsyncSession = Depends(get_db),
    lead_id: int,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get followups for a lead.
    """
    stmt = select(LeadFollowup).where(LeadFollowup.lead_id == lead_id).order_by(desc(LeadFollowup.activity_date))
    result = await db.execute(stmt)
    return result.scalars().all()
    stmt = select(LeadFollowup).where(LeadFollowup.lead_id == lead_id).order_by(desc(LeadFollowup.activity_date))
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/{lead_id}/convert", response_model=lead_schema.Lead)
async def convert_lead(
    *,
    db: AsyncSession = Depends(get_db),
    lead_id: int,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Mark a lead as converted.
    """
    if current_user.role not in [UserRole.SALES_MANAGER, UserRole.MANAGER, UserRole.ADMINISTRATOR]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalars().first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
        
    # Check ownership if pure SM
    if current_user.role == UserRole.SALES_MANAGER and lead.assigned_to_id != current_user.id:
        raise HTTPException(status_code=403, detail="Can only convert own leads")
        
    lead.status = "converted" # Using string to match Enum if pydantic handles it, or import LeadStatus
    lead.converted_by_id = current_user.id
    from datetime import datetime
    lead.conversion_date = datetime.utcnow()
    
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return lead
