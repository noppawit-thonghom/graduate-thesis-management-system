"""Creates in-app notification rows when workflow events happen, and
attempts a real (locally-simulated) email send alongside each one.

Email goes through app/services/mailer.py to a local Mailpit catcher — a
genuine SMTP send that can be inspected, not a real external provider (see
docs/16_Workflow.md § 16.4 and docs/21_Future_Work.md for the boundary).
SMS/LINE delivery still has no real or simulated integration.
"""
from datetime import datetime

from app.extensions import db
from app.models import EmailLog, Notification, User
from app.services.mailer import send_email

DEFAULT_SUBJECT = "แจ้งเตือนจากระบบ GAWMS"


def notify(user_id, message, subject=DEFAULT_SUBJECT):
    """Creates a Notification row for user_id, and best-effort emails the
    linked user's address through the local SMTP catcher. No-op if user_id
    is falsy (e.g. a Student/Lecturer record with no linked `users` account
    yet) — never raises on email failure, just logs it to `email_log`."""
    if not user_id:
        return None

    notification = Notification(
        user_id=user_id,
        message=message,
        is_read=False,
        created_at=datetime.utcnow(),
    )
    db.session.add(notification)
    db.session.flush()  # need notification_id for the email_log FK below

    user = User.query.get(user_id)
    if user and user.email:
        sent, error = send_email(user.email, subject, message)
        db.session.add(
            EmailLog(
                notification_id=notification.notification_id,
                recipient_email=user.email,
                status="sent" if sent else "failed",
                sent_at=datetime.utcnow(),
            )
        )

    return notification
