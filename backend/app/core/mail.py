"""Deliver one-time reset codes over authenticated TLS."""
import smtplib
import ssl
from email.message import EmailMessage
from fastapi import HTTPException
from app.core.config import get_settings


def require_delivery():
    settings = get_settings()
    if not settings.demo_enabled and not (settings.smtp_host and settings.smtp_from):
        raise HTTPException(503, "Password recovery is not configured.")


def deliver_reset(email: str, token: str):
    settings = get_settings()
    if settings.demo_enabled:
        return
    require_delivery()
    message = EmailMessage()
    message["Subject"] = "School portal password reset"
    message["From"] = settings.smtp_from
    message["To"] = email
    message.set_content(f"Enter this code on the school portal to reset your password within 30 minutes.\n{token}\nIf you did not request this, ignore this email.")
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
            smtp.starttls(context=ssl.create_default_context())
            if settings.smtp_user:
                smtp.login(settings.smtp_user, settings.smtp_password)
            smtp.send_message(message)
    except (OSError, smtplib.SMTPException):
        raise HTTPException(503, "Password recovery is temporarily unavailable.") from None
