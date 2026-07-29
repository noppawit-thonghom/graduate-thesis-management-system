from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash

from app.extensions import db
from app.models import User, Role

auth_bp = Blueprint("auth", __name__, url_prefix="/api")


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify(error="username and password are required"), 400

    user = User.query.filter_by(username=username).first()
    if not user or not user.is_active or not check_password_hash(
        user.password_hash, password
    ):
        return jsonify(error="Invalid credentials"), 401

    role = Role.query.get(user.role_id)
    access_token = create_access_token(
        identity=str(user.user_id),
        additional_claims={"role": role.role_name if role else None},
    )
    return jsonify(access_token=access_token, role=role.role_name if role else None)


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify(error="Not found"), 404
    return jsonify(user.to_dict())
