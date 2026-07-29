from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func

from app.extensions import db
from app.models import (
    Advisor,
    Course,
    CourseRegistration,
    EligibilityCheckLog,
    EligibilityRule,
    Ethics,
    GpaRecord,
    Publication,
    Student,
    Thesis,
)

eligibility_bp = Blueprint("eligibility", __name__, url_prefix="/api/eligibility")

CHECK_TYPES = {"proposal_defense", "final_defense"}


def _latest_gpa(student_id):
    record = (
        GpaRecord.query.filter_by(student_id=student_id)
        .order_by(GpaRecord.semester_id.desc())
        .first()
    )
    if record is None or record.cumulative_gpa is None:
        return None
    return float(record.cumulative_gpa)


def _earned_credits(student_id):
    total = (
        db.session.query(func.coalesce(func.sum(Course.credits), 0))
        .join(CourseRegistration, CourseRegistration.course_id == Course.course_id)
        .filter(
            CourseRegistration.student_id == student_id,
            CourseRegistration.grade.isnot(None),
            CourseRegistration.grade != "F",
        )
        .scalar()
    )
    return total or 0


def _evaluate_rule(rule, student, thesis):
    key, value = rule.rule_key, rule.rule_value

    if key == "min_credits":
        earned = _earned_credits(student.student_id)
        if earned < float(value):
            return False, f"หน่วยกิตสะสมไม่ครบ (มี {earned} หน่วยกิต ต้องการอย่างน้อย {value} หน่วยกิต)"

    elif key == "min_gpa":
        gpa = _latest_gpa(student.student_id)
        if gpa is None:
            return False, "ยังไม่มีข้อมูลเกรดเฉลี่ยสะสมในระบบ"
        if gpa < float(value):
            return False, f"เกรดเฉลี่ยสะสมไม่ถึงเกณฑ์ ({gpa} ต่ำกว่าเกณฑ์ {value})"

    elif key == "requires_qualifying_exam" and value == "true":
        if student.qualifying_exam_status != "passed":
            return False, "ยังไม่ผ่านการสอบวัดคุณสมบัติ"

    elif key == "requires_english_test" and value == "true":
        if not student.english_test_score:
            return False, "ยังไม่มีผลสอบภาษาอังกฤษในระบบ"

    elif key == "requires_advisor" and value == "true":
        has_advisor = thesis is not None and Advisor.query.filter_by(
            thesis_id=thesis.thesis_id
        ).first()
        if not has_advisor:
            return False, "ยังไม่มีอาจารย์ที่ปรึกษาที่ได้รับการแต่งตั้ง"

    elif key == "requires_ethics_approval" and value == "true":
        has_ethics = thesis is not None and Ethics.query.filter(
            Ethics.thesis_id == thesis.thesis_id, Ethics.approved_at.isnot(None)
        ).first()
        if not has_ethics:
            return False, "ยังไม่ผ่านการรับรองจริยธรรมการวิจัย"

    elif key == "requires_publication" and value == "true":
        has_publication = thesis is not None and Publication.query.filter(
            Publication.thesis_id == thesis.thesis_id,
            Publication.status.in_(["accepted", "published"]),
        ).first()
        if not has_publication:
            return False, "ยังไม่มีหลักฐานผลงานตีพิมพ์ที่ได้รับการตอบรับ"

    return True, None


@eligibility_bp.post("/check")
@jwt_required()
def check_eligibility():
    data = request.get_json(silent=True) or {}
    student_id = data.get("student_id")
    check_type = data.get("check_type")
    thesis_id = data.get("thesis_id")

    if not student_id or check_type not in CHECK_TYPES:
        return (
            jsonify(
                error=f"student_id and check_type (one of {sorted(CHECK_TYPES)}) are required"
            ),
            400,
        )

    student = Student.query.get(student_id)
    if not student:
        return jsonify(error="Student not found"), 404

    if thesis_id:
        thesis = Thesis.query.get(thesis_id)
    else:
        thesis = (
            Thesis.query.filter_by(student_id=student_id)
            .order_by(Thesis.thesis_id.desc())
            .first()
        )

    rules = EligibilityRule.query.filter_by(
        program_id=student.program_id, rule_type=check_type
    ).all()

    reasons = []
    for rule in rules:
        is_ok, reason = _evaluate_rule(rule, student, thesis)
        if not is_ok:
            reasons.append(reason)

    is_eligible = len(reasons) == 0

    log = EligibilityCheckLog(
        student_id=student_id,
        thesis_id=thesis.thesis_id if thesis else None,
        check_type=check_type,
        is_eligible=is_eligible,
        failed_reasons="; ".join(reasons) if reasons else None,
        checked_at=datetime.utcnow(),
    )
    db.session.add(log)
    db.session.commit()

    return jsonify(is_eligible=is_eligible, reasons=reasons, checked_rules=len(rules))
