from app.extensions import db
from app.models.base import BaseModel


class Role(BaseModel):
    __tablename__ = "roles"
    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(50), nullable=False, unique=True)
    description = db.Column(db.String(255))


class Permission(BaseModel):
    __tablename__ = "permissions"
    permission_id = db.Column(db.Integer, primary_key=True)
    permission_name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255))


class RolePermission(BaseModel):
    __tablename__ = "role_permissions"
    role_id = db.Column(db.Integer, db.ForeignKey("roles.role_id"), primary_key=True)
    permission_id = db.Column(
        db.Integer, db.ForeignKey("permissions.permission_id"), primary_key=True
    )


class User(BaseModel):
    __tablename__ = "users"
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("roles.role_id"), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime)

    def to_dict(self):
        data = super().to_dict()
        data.pop("password_hash", None)
        return data


class UserSession(BaseModel):
    __tablename__ = "user_session"
    session_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    token = db.Column(db.String(500), nullable=False)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    created_at = db.Column(db.DateTime)
    expires_at = db.Column(db.DateTime)


class SystemSetting(BaseModel):
    __tablename__ = "system_setting"
    setting_key = db.Column(db.String(100), primary_key=True)
    setting_value = db.Column(db.String(500))
    description = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime)


class Announcement(BaseModel):
    __tablename__ = "announcement"
    announcement_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text)
    target_role_id = db.Column(db.Integer, db.ForeignKey("roles.role_id"))
    published_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    published_at = db.Column(db.DateTime)
    expires_at = db.Column(db.DateTime)


class Faq(BaseModel):
    __tablename__ = "faq"
    faq_id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(500), nullable=False)
    answer = db.Column(db.Text)
    category = db.Column(db.String(100))
    sort_order = db.Column(db.Integer)


class NotificationTemplate(BaseModel):
    __tablename__ = "notification_template"
    template_id = db.Column(db.Integer, primary_key=True)
    template_code = db.Column(db.String(50), nullable=False, unique=True)
    subject = db.Column(db.String(255))
    body = db.Column(db.Text)
    channel = db.Column(db.String(30))


class AuditLog(BaseModel):
    __tablename__ = "audit_log"
    audit_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    action = db.Column(db.String(100), nullable=False)
    table_name = db.Column(db.String(100))
    record_id = db.Column(db.String(50))
    old_value = db.Column(db.Text)
    new_value = db.Column(db.Text)
    created_at = db.Column(db.DateTime)


class RoleDelegation(BaseModel):
    __tablename__ = "role_delegation"
    delegation_id = db.Column(db.Integer, primary_key=True)
    delegator_user_id = db.Column(
        db.Integer, db.ForeignKey("users.user_id"), nullable=False
    )
    delegate_user_id = db.Column(
        db.Integer, db.ForeignKey("users.user_id"), nullable=False
    )
    role_id = db.Column(db.Integer, db.ForeignKey("roles.role_id"), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True)
