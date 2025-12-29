from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api import deps
from app.db.session import get_db
from app.models.bid import Bid
from app.models.project import Project, ProjectStatus
from app.models.user import User
from app.schemas import bid as bid_schema

router = APIRouter()

@router.post("/", response_model=bid_schema.Bid)
async def create_bid(
    *,
    db: AsyncSession = Depends(get_db),
    bid_in: bid_schema.BidCreate,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Submit a bid for a project.
    Only approved vendors can bid.
    Validates:
    - Vendor approval
    - Project exists and is pending
    - No duplicate bids
    """
    # 1. Check Permissions
    if current_user.role != "solar_vendor":
        raise HTTPException(status_code=400, detail="Only vendors can bid")
    if not current_user.is_approved_vendor:
        raise HTTPException(status_code=400, detail="Vendor account not approved")
        
    # 2. Check Project
    result = await db.execute(select(Project).where(Project.id == bid_in.project_id))
    project = result.scalars().first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.status != ProjectStatus.PENDING:
        raise HTTPException(status_code=400, detail="Project is not accepting bids")
        
    # 3. Check Duplicate
    existing_bid = await db.execute(
        select(Bid).where(Bid.project_id == bid_in.project_id, Bid.vendor_id == current_user.id)
    )
    if existing_bid.scalars().first():
        raise HTTPException(status_code=400, detail="You have already placed a bid on this project")
        
    # 4. Create Bid
    bid = Bid(
        **bid_in.model_dump(),
        vendor_id=current_user.id
    )
    db.add(bid)
    await db.commit()
    await db.refresh(bid)
    return bid

@router.get("/project/{project_id}", response_model=List[bid_schema.Bid])
async def read_project_bids(
    *,
    db: AsyncSession = Depends(get_db),
    project_id: int,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get all bids for a specific project.
    Admins: See all.
    Client (Owner): See all.
    """
    # Verify Project ownership for client
    stmt = select(Bid).where(Bid.project_id == project_id)
    
    if current_user.role == "solar_client":
        # Check if client owns project
        project_res = await db.execute(select(Project).where(Project.id == project_id))
        project = project_res.scalars().first()
        if not project or project.client_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to view bids for this project")
    
    elif current_user.role not in ["administrator", "manager", "area_manager", "sales_manager"]:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/{bid_id}/accept", response_model=bid_schema.Bid)
async def accept_bid(
    *,
    db: AsyncSession = Depends(get_db),
    bid_id: int,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Accept a bid.
    Updates Project status and assigned_vendor_id.
    Only Client (Owner) or Admin can accept.
    """
    # 1. Get Bid
    result = await db.execute(select(Bid).where(Bid.id == bid_id))
    bid = result.scalars().first()
    if not bid:
        raise HTTPException(status_code=404, detail="Bid not found")
        
    # 2. Get Project
    p_res = await db.execute(select(Project).where(Project.id == bid.project_id))
    project = p_res.scalars().first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    # 3. Verify Permissions
    is_admin = current_user.role in ["administrator", "manager", "area_manager"]
    is_owner = current_user.role == "solar_client" and project.client_id == current_user.id
    
    # Allow AM to accept on behalf of client? Maybe. For now allow Admin/Manager/Owner
    if not (is_admin or is_owner):
        raise HTTPException(status_code=403, detail="Not authorized to accept bids for this project")
        
    if project.status != ProjectStatus.PENDING:
         # Maybe allowed to re-assign? For now strict PENDING
         raise HTTPException(status_code=400, detail=f"Project is {project.status}, cannot accept bid")

    # 4. Success Logic
    project.assigned_vendor_id = bid.vendor_id
    project.total_project_cost = bid.amount # Lock in the cost
    project.status = ProjectStatus.ASSIGNED
    
    # Ideally notify vendor here
    from app.services.notification_service import NotificationService
    from app.models.notification import NotificationType
    
    await NotificationService.send_notification(
        db=db,
        user_id=bid.vendor_id,
        message=f"Your bid for {project.post_title or project.id} has been ACCEPTED!",
        type=NotificationType.BID_ACCEPTED,
        project_id=project.id,
        channels=["db", "email", "whatsapp"]
    )
    
    db.add(project)
    await db.commit()
    await db.refresh(bid) # Return the accepted bid
    return bid
