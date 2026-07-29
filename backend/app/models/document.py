from app.extensions import db
from app.models.base import BaseModel


class DocumentType(BaseModel):
    __tablename__ = "document_type"
    document_type_id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))


class Document(BaseModel):
    __tablename__ = "document"
    document_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(db.Integer, db.ForeignKey("thesis.thesis_id"))
    document_type_id = db.Column(
        db.Integer, db.ForeignKey("document_type.document_type_id")
    )
    document_no = db.Column(db.String(50))
    file_path = db.Column(db.String(500))
    qr_code_data = db.Column(db.String(500))
    is_signed = db.Column(db.Boolean, default=False)
    signed_file_path = db.Column(db.String(500))
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    uploaded_at = db.Column(db.DateTime)
    issued_at = db.Column(db.DateTime)


class DocumentVersion(BaseModel):
    __tablename__ = "document_version"
    document_version_id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(
        db.Integer, db.ForeignKey("document.document_id"), nullable=False
    )
    version_no = db.Column(db.Integer)
    file_path = db.Column(db.String(500))
    uploaded_at = db.Column(db.DateTime)


class FileAttachment(BaseModel):
    __tablename__ = "file_attachment"
    file_attachment_id = db.Column(db.Integer, primary_key=True)
    related_table = db.Column(db.String(50))
    related_id = db.Column(db.String(50))
    file_path = db.Column(db.String(500))
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    uploaded_at = db.Column(db.DateTime)


class Notification(BaseModel):
    __tablename__ = "notification"
    notification_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    template_id = db.Column(
        db.Integer, db.ForeignKey("notification_template.template_id")
    )
    message = db.Column(db.String(500))
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime)


class NotificationChannel(BaseModel):
    __tablename__ = "notification_channel"
    channel_id = db.Column(db.Integer, primary_key=True)
    channel_name = db.Column(db.String(30), nullable=False)
    description = db.Column(db.String(255))


class EmailLog(BaseModel):
    __tablename__ = "email_log"
    log_id = db.Column(db.Integer, primary_key=True)
    notification_id = db.Column(
        db.Integer, db.ForeignKey("notification.notification_id")
    )
    recipient_email = db.Column(db.String(100))
    status = db.Column(db.String(30))
    sent_at = db.Column(db.DateTime)


class SmsLog(BaseModel):
    __tablename__ = "sms_log"
    log_id = db.Column(db.Integer, primary_key=True)
    notification_id = db.Column(
        db.Integer, db.ForeignKey("notification.notification_id")
    )
    recipient_phone = db.Column(db.String(20))
    status = db.Column(db.String(30))
    sent_at = db.Column(db.DateTime)
