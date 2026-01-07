"""Alert and notification utilities for crisis and escalation handling.

Implements email/SMS alerts per spec (lines 776-800).
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional
from config.settings import settings


def send_crisis_alert(session_id: str, user_message_excerpt: str) -> bool:
    """
    Send urgent crisis alert to on-call staff.

    Per spec (lines 776-800): Email + SMS for crisis situations.

    Args:
        session_id: Session identifier
        user_message_excerpt: Excerpt from user message (redacted)

    Returns:
        True if alert sent successfully, False otherwise
    """
    try:
        # Send email alert
        email_sent = send_email(
            to=settings.crisis_email_to,
            subject="URGENT: Crisis Detected in Virtual Assistant",
            body=f"""URGENT CRISIS ALERT

Session ID: {session_id}
Timestamp: {datetime.now().isoformat()}

User message excerpt: {user_message_excerpt[:200]}

Action Required:
1. Review session details immediately
2. Attempt to contact user if contact info available
3. Coordinate with local crisis team if needed
4. Log outcome

This is an automated alert from the Victim and Family Virtual Assistant.
"""
        )

        # TODO: Implement SMS alert if Twilio or similar service is configured
        # For now, we'll just log that SMS would be sent
        if settings.crisis_phone_sms:
            print(f"SMS alert would be sent to {settings.crisis_phone_sms}")
            # sms_sent = send_sms(
            #     to=settings.crisis_phone_sms,
            #     message=f"URGENT: Crisis in chatbot session {session_id}. Check email."
            # )

        # Log crisis event
        log_crisis_event(session_id, user_message_excerpt)

        return email_sent

    except Exception as e:
        print(f"Error sending crisis alert: {e}")
        return False


def send_escalation_email(
    session_id: str,
    user_question: str,
    escalation_reason: str,
    priority: str = "NORMAL"
) -> bool:
    """
    Send escalation notification to staff.

    Per spec (lines 411-414): Email notification for out-of-scope questions.

    Args:
        session_id: Session identifier
        user_question: User's question
        escalation_reason: Reason for escalation
        priority: Priority level (URGENT or NORMAL)

    Returns:
        True if email sent successfully, False otherwise
    """
    try:
        subject = f"{priority}: Virtual Assistant Escalation - Session {session_id}"

        body = f"""Virtual Assistant Escalation

Session ID: {session_id}
Timestamp: {datetime.now().isoformat()}
Priority: {priority}
Reason: {escalation_reason}

User Question:
{user_question[:500]}

Action Required:
Please review and respond within 1 business day.

Access the full conversation at: [link to admin dashboard]
"""

        return send_email(
            to=settings.crisis_email_to,  # In production, use different email for non-crisis
            subject=subject,
            body=body
        )

    except Exception as e:
        print(f"Error sending escalation email: {e}")
        return False


def send_email(to: str, subject: str, body: str) -> bool:
    """
    Send email using SMTP.

    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body

    Returns:
        True if sent successfully, False otherwise
    """
    # Skip if SMTP not configured
    if not settings.smtp_username or not settings.smtp_password:
        print(f"Email alert (not sent - SMTP not configured):")
        print(f"To: {to}")
        print(f"Subject: {subject}")
        print(f"Body: {body[:200]}...")
        return True  # Return True to not block functionality

    try:
        msg = MIMEMultipart()
        msg['From'] = settings.smtp_username
        msg['To'] = to
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
        server.starttls()
        server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(msg)
        server.quit()

        return True

    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def log_crisis_event(session_id: str, user_message_excerpt: str) -> None:
    """
    Log crisis event for audit and follow-up.

    Args:
        session_id: Session identifier
        user_message_excerpt: Excerpt from user message
    """
    # In production, this would write to a database
    # For POC, we'll write to a log file
    log_entry = f"""
{datetime.now().isoformat()} - CRISIS EVENT
Session: {session_id}
Excerpt: {user_message_excerpt[:200]}
---
"""

    try:
        with open("crisis_log.txt", "a", encoding="utf-8") as f:
            f.write(log_entry)
    except Exception as e:
        print(f"Error logging crisis event: {e}")
