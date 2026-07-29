import os
import tempfile

import pytest
from werkzeug.security import generate_password_hash


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")

    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"
    from app import create_app
    from app.extensions import db
    from app.models import Role, User

    application = create_app()

    with application.app_context():
        db.create_all()
        student_role = Role(role_id=1, role_name="student")
        admin_role = Role(role_id=7, role_name="admin")
        db.session.add_all([student_role, admin_role])
        db.session.commit()

        db.session.add(
            User(
                username="admin",
                email="admin@test.local",
                password_hash=generate_password_hash("admin1234"),
                role_id=admin_role.role_id,
            )
        )
        db.session.add(
            User(
                username="stu001",
                email="stu001@test.local",
                password_hash=generate_password_hash("pass1234"),
                role_id=student_role.role_id,
            )
        )
        db.session.commit()

    yield application

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, username, password):
    res = client.post("/api/login", json={"username": username, "password": password})
    return res.get_json()["access_token"]


@pytest.fixture
def admin_token(client):
    return login(client, "admin", "admin1234")


@pytest.fixture
def student_token(client):
    return login(client, "stu001", "pass1234")
