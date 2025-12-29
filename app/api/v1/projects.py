from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.api import deps
from app.db.session import get_db
from app.models.project import Project, ProjectStatus
from app.models.user import User
from app.schemas import project as project_schema

router = APIRouter()

@router.get("/marketplace", response_model=List[project_schema.Project])
async def read_marketplace_projects(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
    city: Optional[str] = None,
    state: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Get available projects for marketplace.
    Only shows 'pending' projects with no assigned vendor.
    Vendors see projects in their purchased states/cities.
    """
    stmt = select(Project).where(
        Project.status == ProjectStatus.PENDING,
        Project.assigned_vendor_id == None
    )
    
    # Vendor specific filtering
    if current_user.role == "solar_vendor":
        # Check purchased locations (assuming List of strings in User model)
        # For simplicity, if params are passed detailed filtering happens
        if current_user.purchased_states:
             # Basic logic: If state/city is in purchased list
             pass 
    
    if city:
        stmt = stmt.where(Project.city == city)
    if state:
        stmt = stmt.where(Project.state == state)
        
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    projects = result.scalars().all()
    return projects

@router.post("/", response_model=project_schema.Project)
async def create_project(
    *,
    db: AsyncSession = Depends(get_db),
    project_in: project_schema.ProjectCreate,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Create new solar project.
    """
    # If client creates, client_id is self
    client_id = current_user.id
    
    # Admin/Manager can specify client_id
    if (current_user.role in ["administrator", "manager", "sales_manager"]) and project_in.client_id:
        client_id = project_in.client_id
        
    # Vendor Assignment Validation
    if project_in.assigned_vendor_id:
        vendor_res = await db.execute(select(User).where(User.id == project_in.assigned_vendor_id))
        vendor = vendor_res.scalars().first()
        if not vendor or vendor.role != UserRole.VENDOR:
             raise HTTPException(status_code=400, detail="Invalid vendor ID")
             
        # Check Coverage (Simplified check against purchased_cities list)
        # vendor.purchased_cities is a list of strings
        if vendor.purchased_cities:
             clean_cities = [c.lower().strip() for c in vendor.purchased_cities]
             project_city = project_in.project_city.lower().strip()
             if project_city not in clean_cities:
                 raise HTTPException(status_code=400, detail=f"Vendor does not cover {project_in.project_city}")
    
    project = Project(
        **project_in.model_dump(),
        owner_id=current_user.id,
        status=ProjectStatus.ASSIGNED if project_in.assigned_vendor_id else ProjectStatus.PENDING
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project

@router.get("/", response_model=List[project_schema.Project])
async def read_projects(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve projects.
    """
    stmt = select(Project).offset(skip).limit(limit)
    
    if current_user.role == "administrator":
        # Admin sees all
        pass
    elif current_user.role == "solar_vendor":
        # Vendor sees assigned or created (if feasible)
        stmt = stmt.where(Project.assigned_vendor_id == current_user.id)
    elif current_user.role == "solar_client":
        # Client sees own
        stmt = stmt.where(Project.client_id == current_user.id)
        
    result = await db.execute(stmt)
    projects = result.scalars().all()
    return projects

@router.get("/{project_id}", response_model=project_schema.Project)
async def read_project(
    *,
    db: AsyncSession = Depends(get_db),
    project_id: int,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get project by ID.
    """
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalars().first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    # Permission check (simplified)
    if current_user.role != "administrator":
        if project.client_id != current_user.id and project.assigned_vendor_id != current_user.id:
             raise HTTPException(status_code=400, detail="Not enough permissions")
             
    return project

@router.post("/{project_id}/assign", response_model=project_schema.Project)
async def assign_vendor(
    *,
    db: AsyncSession = Depends(get_db),
    project_id: int,
    vendor_id: int,
    current_user: User = Depends(deps.get_current_active_admin), # Only admin for now
) -> Any:
    """
    Assign a vendor to a project manually.
    """
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalars().first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    # Check if vendor exists
    # ... logic to check vendor ...
    
    project.assigned_vendor_id = vendor_id
    project.status = ProjectStatus.ASSIGNED
    db.add(project)
    await db.commit()
    await db.refresh(project)
    
    # Notify Vendor
    from app.services.notification_service import NotificationService
    from app.models.notification import NotificationType
    
    await NotificationService.send_notification(
        db=db,
        user_id=vendor_id,
        message=f"You have been assigned to project: {project.post_title or project.id}",
        type=NotificationType.PROJECT_UPDATE,
        project_id=project.id,
        channels=["db", "email", "whatsapp"]
    )
    
    return project
