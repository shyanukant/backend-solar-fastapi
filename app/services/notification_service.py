from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.notification import Notification, NotificationType
from app.models.user import User
from app.models.setting import Setting
from app.services.email import EmailService
from app.services.whatsapp import WhatsAppService

class NotificationService:
    @staticmethod
    async def send_notification(
        db: AsyncSession,
        user_id: int,
        message: str,
        type: NotificationType,
        project_id: int = None,
        channels: list = ["db", "email", "whatsapp"]  # Default all, but logic checks preferences
    ):
        """
        Central method to send notifications across enabled channels.
        Checks user preferences/system settings before sending.
        """
        
        # 1. Fetch User
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalars().first()
        if not user:
            return
            
        # 2. Fetch System Settings (to check global toggles)
        # In real app, cache these settings
        email_enabled_res = await db.execute(select(Setting).where(Setting.key == "enable_email_notifications"))
        email_enabled_setting = email_enabled_res.scalars().first()
        is_email_enabled = email_enabled_setting.value == "true" if email_enabled_setting else True # Default True
        
        whatsapp_enabled_res = await db.execute(select(Setting).where(Setting.key == "enable_whatsapp_notifications"))
        wa_enabled_setting = whatsapp_enabled_res.scalars().first()
        is_whatsapp_enabled = wa_enabled_setting.value == "true" if wa_enabled_setting else True

        sent_email = False
        sent_whatsapp = False

        # 3. Channel: DB (Always for Bell Icon)
        if "db" in channels:
            notification = Notification(
                user_id=user_id,
                message=message,
                type=type,
                project_id=project_id,
                sent_email=False, # Update after attempting
                sent_whatsapp=False
            )
            db.add(notification)
            # Commit handled by caller or late commit? 
            # Ideally separate transaction or caller commits. 
            # For service, let's assume caller calls commit() or we do flush() if inside existing tx
            # But services usually shouldn't commit if part of larger flow. 
            # We'll just add to session.
        
        # 4. Channel: Email
        if "email" in channels and is_email_enabled and user.email:
            sent_email = await EmailService.send_email(
                to_email=user.email,
                subject=f"Notification: {type.title()}",
                body_html=f"<p>{message}</p>"
            )
            if "db" in channels: notification.sent_email = sent_email

        # 5. Channel: WhatsApp
        if "whatsapp" in channels and is_whatsapp_enabled and user.phone_number: # Assuming phone_number exists on user
            sent_whatsapp = await WhatsAppService.send_message(
                phone_number=user.phone_number, # Ensure User model has this field or similar
                message=message
            )
            if "db" in channels: notification.sent_whatsapp = sent_whatsapp
            
        return True
