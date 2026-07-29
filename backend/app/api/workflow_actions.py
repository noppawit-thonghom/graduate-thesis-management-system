from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import func

from app.auth.decorators import role_required
from app.extensions import db
from app.models import (
    Advisor,
    Approval,
    Committee,
    EligibilityRule,
    Exam,
    Lecturer,
    Meeting,
    Proposal,
    Student,
    Thesis,
    Workflow,
)
from app.services.notifier import notify

workflow_bp = Blueprint("workflow_actions", __name__, url_prefix="/api")


def _get_or_create_workflow(name):
    """Approval rows require a real workflow_id FK. SQLite (used in pytest)
    doesn't enforce FK constraints by default, so a hardcoded workflow_id=1
    silently worked in tests but broke against real MySQL, which does
    enforce it — found via Docker/MySQL end-to-end testing, not pytest."""
    workflow = Workflow.query.filter_by(workflow_name=name).first()
    if not workflow:
        workflow = Workflow(workflow_name=name, description=f"Auto-created for {name}")
        db.session.add(workflow)
        db.session.flush()
    return workflow


@workflow_bp.post("/proposal/<int:proposal_id>/approve")
@role_required("chairperson", "admin")
def approve_proposal(proposal_id):
    proposal = Proposal.query.get(proposal_id)
    if not proposal:
        return jsonify(error="Not found"), 404

    data = request.get_json(silent=True) or {}

    proposal.status = "approved"
    thesis = Thesis.query.get(proposal.thesis_id)
    if thesis:
        thesis.status = "approved"
        thesis.updated_at = datetime.utcnow()

    workflow = _get_or_create_workflow("proposal_approval")
    approval = Approval(
        workflow_id=data.get("workflow_id") or workflow.workflow_id,
        thesis_id=proposal.thesis_id,
        approver_id=int(get_jwt_identity()),
        status="approved",
        decided_at=datetime.utcnow(),
    )
    db.session.add(approval)

    if thesis:
        student = Student.query.get(thesis.student_id)
        if student:
            notify(
                student.user_id,
                f"หัวข้อวิทยานิพนธ์ '{thesis.title_th or thesis.title_en}' ได้รับการอนุมัติแล้ว",
            )

    db.session.commit()
    return jsonify(proposal.to_dict())


@workflow_bp.post("/proposal/<int:proposal_id>/reject")
@role_required("chairperson", "admin")
def reject_proposal(proposal_id):
    proposal = Proposal.query.get(proposal_id)
    if not proposal:
        return jsonify(error="Not found"), 404

    data = request.get_json(silent=True) or {}
    proposal.status = "rejected"
    proposal.remark = data.get("remark")

    thesis = Thesis.query.get(proposal.thesis_id)
    if thesis:
        student = Student.query.get(thesis.student_id)
        if student:
            reason = f" เหตุผล: {proposal.remark}" if proposal.remark else ""
            notify(
                student.user_id,
                f"หัวข้อวิทยานิพนธ์ '{thesis.title_th or thesis.title_en}' ถูกปฏิเสธ{reason}",
            )

    db.session.commit()
    return jsonify(proposal.to_dict())


@workflow_bp.post("/defense/schedule")
@role_required("graduate_office", "admin")
def schedule_defense():
    data = request.get_json(silent=True) or {}
    required = {"thesis_id", "meeting_type", "scheduled_at"}
    if not required.issubset(data):
        return jsonify(error=f"Missing fields: {required - data.keys()}"), 400

    try:
        scheduled_at = datetime.fromisoformat(data["scheduled_at"])
    except ValueError:
        return jsonify(error="scheduled_at must be an ISO-8601 datetime"), 400

    meeting = Meeting(
        thesis_id=data["thesis_id"],
        meeting_type=data["meeting_type"],
        scheduled_at=scheduled_at,
        location=data.get("location"),
        status="scheduled",
    )
    db.session.add(meeting)
    db.session.flush()

    exam = Exam(
        thesis_id=data["thesis_id"],
        meeting_id=meeting.meeting_id,
        exam_type=data["meeting_type"],
        exam_date=scheduled_at.date(),
    )
    db.session.add(exam)

    thesis = Thesis.query.get(data["thesis_id"])
    when_str = scheduled_at.strftime("%Y-%m-%d %H:%M")
    if thesis:
        student = Student.query.get(thesis.student_id)
        if student:
            notify(student.user_id, f"กำหนดสอบ {data['meeting_type']} ของคุณคือวันที่ {when_str}")
    for advisor in Advisor.query.filter_by(thesis_id=data["thesis_id"]).all():
        lecturer = Lecturer.query.get(advisor.lecturer_id)
        if lecturer:
            notify(lecturer.user_id, f"มีนัดสอบ {data['meeting_type']} ของนักศึกษาที่ปรึกษาวันที่ {when_str}")

    db.session.commit()
    return jsonify(meeting=meeting.to_dict(), exam=exam.to_dict()), 201


@workflow_bp.post("/thesis/<int:thesis_id>/assign-advisor")
@role_required("chairperson", "admin")
def assign_advisor(thesis_id):
    thesis = Thesis.query.get(thesis_id)
    if not thesis:
        return jsonify(error="Not found"), 404

    data = request.get_json(silent=True) or {}
    if "lecturer_id" not in data:
        return jsonify(error="lecturer_id is required"), 400

    lecturer = Lecturer.query.get(data["lecturer_id"])
    if not lecturer:
        return jsonify(error="Lecturer not found"), 404
    if not lecturer.advisor_eligible:
        return (
            jsonify(
                error=(
                    f"อาจารย์ {lecturer.first_name} {lecturer.last_name} "
                    "ไม่มีคุณสมบัติเป็นอาจารย์ที่ปรึกษา (advisor_eligible=false)"
                )
            ),
            400,
        )

    max_workload_rule = EligibilityRule.query.filter_by(
        rule_type="advisor_appointment", rule_key="max_workload"
    ).first()
    if max_workload_rule:
        current_load = Advisor.query.filter_by(lecturer_id=lecturer.lecturer_id).count()
        if current_load >= int(max_workload_rule.rule_value):
            return (
                jsonify(
                    error=(
                        f"อาจารย์ {lecturer.first_name} {lecturer.last_name} "
                        f"มีภาระงานที่ปรึกษาเต็มแล้ว ({current_load}/{max_workload_rule.rule_value})"
                    )
                ),
                400,
            )

    advisor = Advisor(
        thesis_id=thesis_id,
        lecturer_id=data["lecturer_id"],
        advisor_role=data.get("advisor_role", "main"),
        appointed_at=datetime.utcnow(),
    )
    db.session.add(advisor)

    notify(lecturer.user_id, f"คุณได้รับการแต่งตั้งเป็นอาจารย์ที่ปรึกษาวิทยานิพนธ์ (thesis_id={thesis_id})")
    student = Student.query.get(thesis.student_id)
    if student:
        notify(
            student.user_id,
            f"อาจารย์ {lecturer.first_name} {lecturer.last_name} ได้รับการแต่งตั้งเป็นอาจารย์ที่ปรึกษาของคุณ",
        )

    db.session.commit()
    return jsonify(advisor.to_dict()), 201


@workflow_bp.post("/committee/appoint")
@role_required("graduate_office", "chairperson", "admin")
def appoint_committee():
    data = request.get_json(silent=True) or {}
    required = {"thesis_id", "lecturer_id", "committee_role"}
    if not required.issubset(data):
        return jsonify(error=f"Missing fields: {required - data.keys()}"), 400

    committee = Committee(
        thesis_id=data["thesis_id"],
        lecturer_id=data["lecturer_id"],
        committee_role=data["committee_role"],
        appointed_at=datetime.utcnow(),
    )
    db.session.add(committee)

    lecturer = Lecturer.query.get(data["lecturer_id"])
    if lecturer:
        notify(
            lecturer.user_id,
            f"คุณได้รับการแต่งตั้งเป็นกรรมการสอบ ({data['committee_role']}) thesis_id={data['thesis_id']}",
        )

    db.session.commit()
    return jsonify(committee.to_dict()), 201


@workflow_bp.get("/dashboard/summary")
@jwt_required()
def dashboard_summary():
    thesis_by_status = dict(
        db.session.query(Thesis.status, func.count(Thesis.thesis_id))
        .group_by(Thesis.status)
        .all()
    )
    upcoming_meetings = Meeting.query.filter(
        Meeting.scheduled_at >= datetime.utcnow()
    ).count()
    pending_approvals = Approval.query.filter_by(status="pending").count()

    return jsonify(
        thesis_by_status=thesis_by_status,
        upcoming_meetings=upcoming_meetings,
        pending_approvals=pending_approvals,
    )
