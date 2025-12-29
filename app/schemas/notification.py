from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.models.notification import NotificationType

class NotificationBase(BaseModel):
    message: str
    type: NotificationType

class NotificationCreate(NotificationBase):
    user_id: int
    project_id: Optional[int] = None
    sent_email: Optional[bool] = False
    sent_whatsapp: Optional[bool] = False

class NotificationInDB(NotificationBase):
    id: int
    user_id: int
    is_read: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class Notification(NotificationInDB):
    pass
