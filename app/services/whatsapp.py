from typing import Optional
from app.core.config import settings

class WhatsAppService:
    @staticmethod
    async def send_message(
        phone_number: str,
        message: str,
        template_name: Optional[str] = None,
        params: Optional[list] = None
    ) -> bool:
        """
        Send WhatsApp message (Mock implementation).
        Integrate Twilio or Meta Graph API here.
        """
        print(f"💬 [MOCK WHATSAPP] To: {phone_number} | Msg: {message}")
        return True

    @staticmethod
    async def send_otp(phone_number: str, otp: str):
        await WhatsAppService.send_message(
            phone_number=phone_number,
            message=f"Your OTP is {otp}"
        )
