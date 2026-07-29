"""Sends real SMTP email — but to a *local* catcher (Mailpit, via docker-compose),
not a real mail provider. This is a genuine, testable simulation: an actual
SMTP conversation happens and can be inspected (http://127.0.0.1:8025), but no
external account/credentials are involved. Real delivery to a real provider
(SendGrid/SES/etc.) is future work — see docs/21_Future_Work.md.
"""
import os
import smtplib
from email.mime.text import MIMEText

MAIL_SERVER = os.environ.get("MAIL_SERVER", "localhost")
MAIL_PORT = int(os.environ.get("MAIL_PORT", "1025"))
MAIL_FROM = os.environ.get("MAIL_FROM", "noreply@gawms.local")


def send_email(to_address, subject, body):
    """Returns (sent: bool, error: str | None). Never raises — a missing/
    unreachable SMTP server (e.g. Mailpit not running in local dev without
    Docker) degrades to a logged failure, not a broken request."""
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = MAIL_FROM
    msg["To"] = to_address

    try:
        with smtplib.SMTP(MAIL_SERVER, MAIL_PORT, timeout=3) as server:
            server.send_message(msg)
        return True, None
    except (OSError, smtplib.SMTPException) as exc:
        return False, str(exc)
