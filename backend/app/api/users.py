from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from werkzeug.security import generate_password_hash

from app.auth.decorators import role_required
from app.extensions import db
from app.models import User

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.get("")
@role_required("admin")
def list_users():
    return jsonify([u.to_dict() for u in User.query.all()])


@users_bp.get("/<int:user_id>")
@jwt_required()
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify(error="Not found"), 404
    return jsonify(user.to_dict())


@users_bp.post("")
@role_required("admin")
def create_user():
    data = request.get_json(silent=True) or {}
    required = {"username", "email", "password", "role_id"}
    if not required.issubset(data):
        return jsonify(error=f"Missing fields: {required - data.keys()}"), 400

    user = User(
        username=data["username"],
        email=data["email"],
        password_hash=generate_password_hash(data["password"]),
        role_id=data["role_id"],
        is_active=data.get("is_active", True),
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@users_bp.put("/<int:user_id>")
@role_required("admin")
def update_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify(error="Not found"), 404
    data = request.get_json(silent=True) or {}
    for field in ("username", "email", "role_id", "is_active"):
        if field in data:
            setattr(user, field, data[field])
    if "password" in data:
        user.password_hash = generate_password_hash(data["password"])
    db.session.commit()
    return jsonify(user.to_dict())


@users_bp.delete("/<int:user_id>")
@role_required("admin")
def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify(error="Not found"), 404
    db.session.delete(user)
    db.session.commit()
    return "", 204
