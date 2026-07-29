from datetime import date, datetime, time

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy import Date, DateTime, Time

from app.extensions import db


def _coercer_for(column_type):
    if isinstance(column_type, DateTime):
        return datetime.fromisoformat
    if isinstance(column_type, Date):
        return date.fromisoformat
    if isinstance(column_type, Time):
        return time.fromisoformat
    return None


def make_crud_blueprint(name, model, pk_name):
    """Generic REST CRUD blueprint for a SQLAlchemy model.

    Every table in app/models has a matching blueprint here so the whole
    86-table schema is reachable over the API; hand-written blueprints in
    this package override specific resources with extra business logic.
    """
    bp = Blueprint(name, __name__, url_prefix=f"/api/{name}")
    columns = {c.name: c for c in model.__table__.columns}

    def _coerce_payload(data):
        coerced = {}
        for key, value in data.items():
            if key not in columns:
                continue
            coercer = _coercer_for(columns[key].type) if value is not None else None
            if coercer and isinstance(value, str):
                try:
                    value = coercer(value)
                except ValueError:
                    raise ValueError(f"Invalid value for '{key}': expected ISO-8601 format")
            coerced[key] = value
        return coerced

    @bp.get("")
    @jwt_required()
    def list_items():
        page = request.args.get("page", 1, type=int)
        per_page = min(request.args.get("per_page", 20, type=int), 200)
        query = model.query.paginate(page=page, per_page=per_page, error_out=False)
        return jsonify(
            items=[item.to_dict() for item in query.items],
            page=query.page,
            per_page=query.per_page,
            total=query.total,
        )

    @bp.get(f"/<{pk_name}>")
    @jwt_required()
    def get_item(**kwargs):
        item = model.query.get(kwargs[pk_name])
        if not item:
            return jsonify(error="Not found"), 404
        return jsonify(item.to_dict())

    @bp.post("")
    @jwt_required()
    def create_item():
        data = request.get_json(silent=True) or {}
        try:
            item = model(**_coerce_payload(data))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        db.session.add(item)
        db.session.commit()
        return jsonify(item.to_dict()), 201

    @bp.put(f"/<{pk_name}>")
    @jwt_required()
    def update_item(**kwargs):
        item = model.query.get(kwargs[pk_name])
        if not item:
            return jsonify(error="Not found"), 404
        data = request.get_json(silent=True) or {}
        try:
            for key, value in _coerce_payload(data).items():
                if key != pk_name:
                    setattr(item, key, value)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        db.session.commit()
        return jsonify(item.to_dict())

    @bp.delete(f"/<{pk_name}>")
    @jwt_required()
    def delete_item(**kwargs):
        item = model.query.get(kwargs[pk_name])
        if not item:
            return jsonify(error="Not found"), 404
        db.session.delete(item)
        db.session.commit()
        return "", 204

    return bp
