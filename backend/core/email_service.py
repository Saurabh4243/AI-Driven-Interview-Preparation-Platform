"""
Email service for OTP delivery.
In development, OTP is printed to console. In production, use SMTP.
"""

import os
import logging

logger = logging.getLogger(__name__)


def send_otp_email(email: str, otp: str) -> bool:
    """
    Send OTP to email.
    Uses console logging in dev (no SMTP). Set SEND_EMAIL=true and SMTP vars for real emails.
    """
    if os.getenv("SEND_EMAIL", "false").lower() == "true":
        return _send_via_smtp(email, otp)
    # Development: log to console
    logger.info(f"[DEV] OTP for {email}: {otp}")
    print(f"\n--- OTP for {email}: {otp} ---\n")
    return True


def _send_via_smtp(email: str, otp: str) -> bool:
    """Send email via SMTP (when configured)."""
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart

        smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER", "")
        smtp_pass = os.getenv("SMTP_PASS", "")
        smtp_sender = os.getenv("SMTP_FROM", smtp_user)
        smtp_use_ssl = os.getenv("SMTP_USE_SSL", "false").lower() == "true"

        if not smtp_user or not smtp_pass:
            logger.error("SMTP_USER/SMTP_PASS not configured")
            return False

        msg = MIMEMultipart()
        msg["From"] = smtp_sender
        msg["To"] = email
        msg["Subject"] = "Your Interview Platform Verification Code"
        body = f"Your OTP is: {otp}\n\nValid for 10 minutes."
        msg.attach(MIMEText(body, "plain"))

        if smtp_use_ssl:
            with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                # Most providers (like Gmail) require STARTTLS on 587
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        return True
    except Exception as e:
        logger.exception(f"Failed to send email: {e}")
        return False
