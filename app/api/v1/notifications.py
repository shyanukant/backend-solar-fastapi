from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.api import deps
from app.db.session import get_db
from app.models.notification import Notification, NotificationType
from app.models.user import User
from app.schemas import notification as notif_schema

router = APIRouter()

# --- Internal Helper (Service Layer) ---
# In a real app this would go in app/services/notifier.py
async def create_internal_notification(
    db: AsyncSession,
    user_id: int,
    message: str,
    type: NotificationType,
    project_id: int = None
):
    notif = Notification(
        user_id=user_id,
        message=message,
        type=type,
        project_id=project_id,
        # Defaulting email/whatsapp to False for now until those services are connected
        sent_email=False,
        sent_whatsapp=False
    )
    db.add(notif)
    await db.commit()
    # Trigger Email/WhatsApp background tasks here

# --- API Endpoints ---

@router.get("/", response_model=List[notif_schema.Notification])
async def read_notifications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
    skip: int = 0,
    limit: int = 50,
    unread_only: bool = False,
) -> Any:
    """
    Get current user's notifications.
    """
    stmt = select(Notification).where(Notification.user_id == current_user.id).order_by(Notification.created_at.desc())
    
    if unread_only:
        stmt = stmt.where(Notification.is_read == False)
        
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.post("/{notif_id}/read")
async def mark_as_read(
    *,
    db: AsyncSession = Depends(get_db),
    notif_id: int,
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Mark notification as read.
    """
    stmt = select(Notification).where(Notification.id == notif_id, Notification.user_id == current_user.id)
    result = await db.execute(stmt)
    notif = result.scalars().first()
    
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
        
    notif.is_read = True
    db.add(notif)
    await db.commit()
    return {"status": "success"}

@router.post("/read-all")
async def mark_all_read(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Mark all notifications as read.
    """
    stmt = update(Notification).where(
        Notification.user_id == current_user.id, 
        Notification.is_read == False
    ).values(is_read=True)
    
    await db.execute(stmt)
    await db.commit()
    return {"status": "success"}
