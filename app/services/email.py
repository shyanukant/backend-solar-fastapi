from typing import List, Optional
from app.core.config import settings
# import aiosmtplib # In real world use aiosmtplib or boto3
from email.message import EmailMessage

class EmailService:
    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        body_html: str
    ) -> bool:
        """
        Send an email (Mock implementation for now).
        Integrate aiosmtplib or AWS SES here.
        """
        print(f"📧 [MOCK EMAIL] To: {to_email} | Subject: {subject}")
        # Logic to send email
        return True

    @staticmethod
    async def send_welcome_email(to_email: str, name: str):
        subject = "Welcome to Krtrim Solar Core"
        body = f"<h1>Welcome {name}!</h1><p>Your account has been created.</p>"
        await EmailService.send_email(to_email, subject, body)
