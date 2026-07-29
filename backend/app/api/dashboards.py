from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func

from app.auth.decorators import role_required
from app.extensions import db
from app.models import (
    Advisor,
    Committee,
    Exam,
    ExamResult,
    Meeting,
    Proposal,
    ProposalRevision,
    Publication,
    Student,
    Thesis,
)

dashboards_bp = Blueprint("dashboards", __name__, url_prefix="/api/dashboard")

AT_RISK_STUDY_DAYS_LEFT = 90


@dashboards_bp.get("/student/<student_id>")
@jwt_required()
def student_dashboard(student_id):
    student = Student.query.get(student_id)
    if not student:
        return jsonify(error="Not found"), 404

    theses = Thesis.query.filter_by(student_id=student_id).all()
    thesis_ids = [t.thesis_id for t in theses]

    upcoming_meetings = []
    if thesis_ids:
        upcoming_meetings = (
            Meeting.query.filter(
                Meeting.thesis_id.in_(thesis_ids), Meeting.scheduled_at >= datetime.utcnow()
            )
            .order_by(Meeting.scheduled_at.asc())
            .all()
        )

    study_days_left = None
    if student.study_expire_date:
        study_days_left = (student.study_expire_date - datetime.utcnow().date()).days

    return jsonify(
        student_id=student_id,
        status=student.status,
        current_thesis_status=theses[-1].status if theses else None,
        thesis_count=len(theses),
        upcoming_exams=[
            {
                "meeting_id": m.meeting_id,
                "meeting_type": m.meeting_type,
                "scheduled_at": m.scheduled_at.isoformat() if m.scheduled_at else None,
                "status": m.status,
            }
            for m in upcoming_meetings
        ],
        study_days_left=study_days_left,
    )


@dashboards_bp.get("/officer")
@role_required("graduate_office", "admin")
def officer_dashboard():
    pending_proposals = Proposal.query.filter_by(status="submitted").count()
    pending_revisions = ProposalRevision.query.count()

    upcoming_window = datetime.utcnow() + timedelta(days=14)
    upcoming_meetings = Meeting.query.filter(
        Meeting.scheduled_at >= datetime.utcnow(), Meeting.scheduled_at <= upcoming_window
    ).count()

    theses_without_committee = (
        db.session.query(Thesis.thesis_id)
        .outerjoin(Committee, Committee.thesis_id == Thesis.thesis_id)
        .filter(Committee.committee_id.is_(None))
        .count()
    )

    exams_missing_results = (
        db.session.query(Exam.exam_id)
        .outerjoin(ExamResult, ExamResult.exam_id == Exam.exam_id)
        .filter(ExamResult.exam_result_id.is_(None))
        .count()
    )

    near_expiry_cutoff = datetime.utcnow().date() + timedelta(days=AT_RISK_STUDY_DAYS_LEFT)
    students_near_expiry = Student.query.filter(
        Student.study_expire_date.isnot(None), Student.study_expire_date <= near_expiry_cutoff
    ).count()

    return jsonify(
        pending_proposals=pending_proposals,
        pending_revisions=pending_revisions,
        upcoming_meetings_14d=upcoming_meetings,
        theses_without_committee=theses_without_committee,
        exams_missing_results=exams_missing_results,
        students_near_study_expiry=students_near_expiry,
    )


@dashboards_bp.get("/chairperson")
@role_required("chairperson", "admin")
def chairperson_dashboard():
    program_id = request.args.get("program_id", type=int)

    thesis_query = db.session.query(Thesis).join(Student, Student.student_id == Thesis.student_id)
    if program_id:
        thesis_query = thesis_query.filter(Student.program_id == program_id)

    by_status = dict(
        thesis_query.with_entities(Thesis.status, func.count(Thesis.thesis_id))
        .group_by(Thesis.status)
        .all()
    )

    advisor_load = dict(
        db.session.query(Advisor.lecturer_id, func.count(Advisor.advisor_id))
        .group_by(Advisor.lecturer_id)
        .all()
    )
    committee_load = dict(
        db.session.query(Committee.lecturer_id, func.count(Committee.committee_id))
        .group_by(Committee.lecturer_id)
        .all()
    )

    return jsonify(
        thesis_by_status=by_status,
        advisor_workload=advisor_load,
        committee_workload=committee_load,
    )


@dashboards_bp.get("/executive")
@role_required("executive", "admin")
def executive_dashboard():
    total_students = Student.query.count()
    approved_topics = Thesis.query.filter(
        Thesis.status.in_(["approved", "defense", "revision", "completed"])
    ).count()
    proposal_exams = Meeting.query.filter_by(meeting_type="proposal_defense").count()
    final_exams = Meeting.query.filter_by(meeting_type="final_defense").count()

    total_results = ExamResult.query.count()
    passed_results = ExamResult.query.filter(ExamResult.result == "pass").count()
    pass_rate = (passed_results / total_results * 100) if total_results else None

    graduated_students = Student.query.filter_by(status="graduated").count()
    graduation_rate = (graduated_students / total_students * 100) if total_students else None

    publication_count = Publication.query.count()

    return jsonify(
        total_students=total_students,
        approved_topics=approved_topics,
        proposal_exam_count=proposal_exams,
        final_exam_count=final_exams,
        pass_rate_percent=round(pass_rate, 1) if pass_rate is not None else None,
        graduation_rate_percent=round(graduation_rate, 1) if graduation_rate is not None else None,
        publication_count=publication_count,
    )
