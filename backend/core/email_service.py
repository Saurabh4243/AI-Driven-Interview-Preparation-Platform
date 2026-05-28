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
        return _send_via_smtp(email, "Your Interview Platform Verification Code", f"Your OTP is: {otp}\n\nValid for 10 minutes.")
    # Development: log to console
    logger.info(f"[DEV] OTP for {email}: {otp}")
    print(f"\n--- OTP for {email}: {otp} ---\n")
    return True


def send_interview_report_email(email: str, company: str, score: int) -> bool:
    """Send interview report summary to email."""
    subject = f"NextRound.AI - Your Mock Interview Report for {company}"
    body = f"Hello,\n\nYou have successfully completed your mock interview for {company}.\nYour overall score is: {score}/10.\n\nLog in to your Dashboard to view the full detailed report, strengths, and weaknesses.\n\nBest,\nNextRound.AI Team"
    
    if os.getenv("SEND_EMAIL", "false").lower() == "true":
        return _send_via_smtp(email, subject, body)
    
    logger.info(f"[DEV] Report Email for {email} | {company} Score: {score}/10")
    print(f"\n--- Email sent to {email}: {subject} ---\n")
    return True


def send_schedule_email(email: str, company: str, mode: str, scheduled_at: str) -> bool:
    """Send interview schedule confirmation with calendar attachment."""
    from datetime import datetime, timedelta
    
    # Parse the scheduled time
    dt = datetime.fromisoformat(scheduled_at.replace('Z', '+00:00'))
    date_str = dt.strftime("%B %d, %Y")
    time_str = dt.strftime("%I:%M %p UTC")
    
    subject = f"NextRound.AI - Your Mock Interview for {company} is Scheduled!"
    body = f"Hello,\n\nYour {mode} mock interview for {company} has been scheduled successfully.\n\nDate: {date_str}\nTime: {time_str}\n\nPlease find the calendar invite attached.\n\nBest,\nNextRound.AI Team"
    
    # Generate ICS file content
    end_dt = dt + timedelta(hours=1)
    fmt = lambda d: d.strftime("%Y%m%dT%H%M%SZ")
    ics_content = f"BEGIN:VCALENDAR\nVERSION:2.0\nBEGIN:VEVENT\nDTSTART:{fmt(dt)}\nDTEND:{fmt(end_dt)}\nSUMMARY:NextRound.AI Mock Interview - {company}\nDESCRIPTION:Mock Interview for {company} ({mode})\nEND:VEVENT\nEND:VCALENDAR"
    
    attachment = (f"interview_{company}.ics", "text/calendar", ics_content.encode("utf-8"))
    
    if os.getenv("SEND_EMAIL", "false").lower() == "true":
        return _send_via_smtp(email, subject, body, attachment)
    
    logger.info(f"[DEV] Schedule Email for {email} | {company} at {date_str} {time_str}")
    print(f"\n--- Email sent to {email}: {subject} (ICS Attached) ---\n")
    return True


def _send_via_smtp(email: str, subject: str, body: str, attachment: tuple = None) -> bool:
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
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        if attachment:
            from email.mime.application import MIMEApplication
            filename, mimetype, content = attachment
            part = MIMEApplication(content, Name=filename)
            part['Content-Disposition'] = f'attachment; filename="{filename}"'
            # Optional: Add Content-Type if needed
            # part.add_header('Content-Type', mimetype)
            msg.attach(part)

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
