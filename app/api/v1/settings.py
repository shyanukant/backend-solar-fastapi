from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api import deps
from app.db.session import get_db
from app.models.setting import Setting
from app.models.user import User
from app.schemas import setting as setting_schema

router = APIRouter()

@router.get("/", response_model=List[setting_schema.Setting])
async def read_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    """
    Get all system settings (Admin only).
    """
    result = await db.execute(select(Setting))
    return result.scalars().all()

@router.post("/", response_model=setting_schema.Setting)
async def create_setting(
    *,
    db: AsyncSession = Depends(get_db),
    setting_in: setting_schema.SettingCreate,
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    """
    Create new setting.
    """
    setting = Setting(**setting_in.model_dump())
    db.add(setting)
    await db.commit()
    await db.refresh(setting)
    return setting

@router.put("/{key}", response_model=setting_schema.Setting)
async def update_setting(
    *,
    db: AsyncSession = Depends(get_db),
    key: str,
    setting_in: setting_schema.SettingUpdate,
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    """
    Update a setting value by key.
    """
    result = await db.execute(select(Setting).where(Setting.key == key))
    setting = result.scalars().first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
        
    setting.value = setting_in.value
    db.add(setting)
    await db.commit()
    await db.refresh(setting)
    return setting

@router.get("/{key}")
async def get_setting_value(
    *,
    db: AsyncSession = Depends(get_db),
    key: str,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get generic setting value (publicly accessible logic needs restriction).
    """
    # TODO: Add logic to filter which settings are public (e.g. contact email) vs private (API Keys)
    if current_user.role != "administrator":
        # Whitelist public keys here
        allowed_public = ["site_name", "contact_email", "support_phone"]
        if key not in allowed_public:
             raise HTTPException(status_code=403, detail="Not authorized")
             
    result = await db.execute(select(Setting).where(Setting.key == key))
    setting = result.scalars().first()
    if not setting:
        return {"value": None}
    return {"value": setting.value}
