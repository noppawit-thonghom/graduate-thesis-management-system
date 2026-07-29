from datetime import datetime

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.auth.decorators import role_required
from app.extensions import db
from app.models import ProgressReport, RevisionItem, Student, Thesis, ThesisRevision
from app.services.notifier import notify

progress_bp = Blueprint("progress", __name__, url_prefix="/api")

STALE_AFTER_DAYS = 90


@progress_bp.get("/thesis/<int:thesis_id>/progress-timeline")
@jwt_required()
def progress_timeline(thesis_id):
    thesis = Thesis.query.get(thesis_id)
    if not thesis:
        return jsonify(error="Not found"), 404

    reports = (
        ProgressReport.query.filter_by(thesis_id=thesis_id)
        .order_by(ProgressReport.report_period.asc())
        .all()
    )

    latest = reports[-1] if reports else None
    reference_date = latest.submitted_at if latest and latest.submitted_at else thesis.created_at
    is_stale = False
    days_since_update = None
    if reference_date:
        days_since_update = (datetime.utcnow() - reference_date).days
        is_stale = days_since_update > STALE_AFTER_DAYS

    return jsonify(
        thesis_id=thesis_id,
        report_count=len(reports),
        timeline=[r.to_dict() for r in reports],
        latest_progress_percent=float(latest.progress_percent)
        if latest and latest.progress_percent is not None
        else None,
        days_since_last_update=days_since_update,
        is_at_risk=is_stale,
        risk_reason=(
            f"ไม่มีการรายงานความก้าวหน้าเกิน {STALE_AFTER_DAYS} วัน "
            f"({days_since_update} วันที่ผ่านมา)"
            if is_stale
            else None
        ),
    )


@progress_bp.get("/thesis_revision/<int:thesis_revision_id>/comparison-table")
@jwt_required()
def revision_comparison_table(thesis_revision_id):
    revision = ThesisRevision.query.get(thesis_revision_id)
    if not revision:
        return jsonify(error="Not found"), 404

    items = RevisionItem.query.filter_by(thesis_revision_id=thesis_revision_id).all()
    pending = sum(1 for i in items if i.status != "approved")

    return jsonify(
        thesis_revision_id=thesis_revision_id,
        revision_no=revision.revision_no,
        due_date=revision.due_date.isoformat() if revision.due_date else None,
        total_items=len(items),
        pending_items=pending,
        all_approved=pending == 0 and len(items) > 0,
        items=[
            {
                "revision_item_id": i.revision_item_id,
                "comment": i.comment,
                "student_response": i.student_response,
                "page_ref": i.page_ref,
                "verified_by": i.verified_by,
                "status": i.status,
            }
            for i in items
        ],
    )


@progress_bp.post("/revision_item/<int:revision_item_id>/verify")
@role_required("advisor", "chairperson", "committee", "admin")
def verify_revision_item(revision_item_id):
    item = RevisionItem.query.get(revision_item_id)
    if not item:
        return jsonify(error="Not found"), 404
    if not item.student_response:
        return jsonify(error="นักศึกษายังไม่ได้บันทึกการแก้ไขสำหรับข้อเสนอแนะนี้"), 400

    item.verified_by = int(get_jwt_identity())
    item.status = "approved"

    revision = ThesisRevision.query.get(item.thesis_revision_id)
    if revision:
        thesis = Thesis.query.get(revision.thesis_id)
        if thesis:
            student = Student.query.get(thesis.student_id)
            if student:
                notify(student.user_id, f"การแก้ไขของคุณ ({item.page_ref or 'ไม่ระบุหน้า'}) ได้รับการรับรองแล้ว")

    db.session.commit()
    return jsonify(
        revision_item_id=item.revision_item_id,
        status=item.status,
        verified_by=item.verified_by,
    )
