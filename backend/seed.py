"""Seed initial roles and an admin user for local development."""
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Role, User

ROLE_NAMES = [
    "student",
    "advisor",
    "chairperson",
    "committee",
    "graduate_office",
    "executive",
    "admin",
]

app = create_app()

with app.app_context():
    db.create_all()

    for name in ROLE_NAMES:
        if not Role.query.filter_by(role_name=name).first():
            db.session.add(Role(role_name=name, description=name))
    db.session.commit()

    admin_role = Role.query.filter_by(role_name="admin").first()
    if not User.query.filter_by(username="admin").first():
        db.session.add(
            User(
                username="admin",
                email="admin@gawms.local",
                password_hash=generate_password_hash("admin1234"),
                role_id=admin_role.role_id,
                is_active=True,
            )
        )
        db.session.commit()

    print("Seed complete. Login with admin / admin1234")
