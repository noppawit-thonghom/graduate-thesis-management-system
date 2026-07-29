from flask import Blueprint, jsonify, request

from app.auth.decorators import role_required
from app.extensions import db
from app.models import RolePermission

role_permissions_bp = Blueprint(
    "role_permissions", __name__, url_prefix="/api/role_permissions"
)


@role_permissions_bp.get("")
@role_required("admin")
def list_role_permissions():
    return jsonify([rp.to_dict() for rp in RolePermission.query.all()])


@role_permissions_bp.post("")
@role_required("admin")
def grant_permission():
    data = request.get_json(silent=True) or {}
    role_id, permission_id = data.get("role_id"), data.get("permission_id")
    if not role_id or not permission_id:
        return jsonify(error="role_id and permission_id are required"), 400
    if RolePermission.query.get((role_id, permission_id)):
        return jsonify(error="Already granted"), 409
    rp = RolePermission(role_id=role_id, permission_id=permission_id)
    db.session.add(rp)
    db.session.commit()
    return jsonify(rp.to_dict()), 201


@role_permissions_bp.delete("/<int:role_id>/<int:permission_id>")
@role_required("admin")
def revoke_permission(role_id, permission_id):
    rp = RolePermission.query.get((role_id, permission_id))
    if not rp:
        return jsonify(error="Not found"), 404
    db.session.delete(rp)
    db.session.commit()
    return "", 204
