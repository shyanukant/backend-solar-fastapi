from typing import Any, List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api import deps
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas import user as user_schema
from app.core import security

router = APIRouter()

@router.get("/", response_model=List[user_schema.User])
async def read_users(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_active_admin), # Default admin
    role: Optional[UserRole] = None
) -> Any:
    """
    Retrieve users.
    Admins: Access all.
    Area Managers: Access 'cleaner' role in their state/city (Logic simplified to list all cleaners for now or assume filter).
    """
    stmt = select(User)
    
    # Area Manager Logic: View Cleaners
    if current_user.role == UserRole.AREA_MANAGER:
        stmt = stmt.where(User.role == UserRole.CLEANER)
        # TODO: Filter by AM's assigned City/State if User model has it (it does: city/state)
        if current_user.city:
             stmt = stmt.where(User.city == current_user.city)
    
    elif current_user.role == UserRole.ADMINISTRATOR:
        if role:
            stmt = stmt.where(User.role == role)
            
    else:
        raise HTTPException(status_code=400, detail="Not enough permissions")

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/", response_model=user_schema.User)
async def create_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_in: user_schema.UserCreate,
    current_user: User = Depends(deps.get_current_active_admin), # AMs can also create?
) -> Any:
    """
    Create new user.
    """
    # Permission Check
    if current_user.role == UserRole.AREA_MANAGER:
        if user_in.role not in [UserRole.CLEANER, UserRole.CLIENT]:
             raise HTTPException(status_code=403, detail="Area Managers can only create Cleaners or Clients.")
    
    # Check duplicate
    result = await db.execute(select(User).where(User.email == user_in.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="The user with this email already exists in the system.")
        
    user = User(
        **user_in.model_dump(exclude={"password"}),
        hashed_password=security.get_password_hash(user_in.password),
        assigned_area_manager_id=current_user.id if current_user.role == UserRole.AREA_MANAGER else None
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

@router.patch("/{user_id}", response_model=user_schema.User)
async def update_user(
    *,
    db: AsyncSession = Depends(get_db),
    user_id: int,
    user_in: user_schema.UserUpdate,
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    """
    Update a user.
    Used for: Vendor Approval (is_approved_vendor=True)
    """
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user_data = user_in.model_dump(exclude_unset=True)
    for field, value in user_data.items():
        if field == "password" and value:
             value = security.get_password_hash(value)
             setattr(user, "hashed_password", value)
        else:
             setattr(user, field, value)
             
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
