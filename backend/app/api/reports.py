from datetime import datetime

from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import func
import io

from app.extensions import db
from app.models import (
    Advisor,
    Committee,
    DegreeCertificate,
    Lecturer,
    ReportLog,
    ReportTemplate,
    Student,
    Thesis,
)
from app.services.report_generator import export

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")

VALID_FORMATS = {"csv", "xlsx", "pdf"}


def _get_or_create_template(name):
    template = ReportTemplate.query.filter_by(report_name=name).first()
    if not template:
        template = ReportTemplate(report_name=name, report_type="export")
        db.session.add(template)
        db.session.flush()
    return template


def _respond_with_export(*, report_name, title, fieldnames, rows, fmt):
    if fmt not in VALID_FORMATS:
        return jsonify(error=f"format must be one of {sorted(VALID_FORMATS)}"), 400

    content, mimetype = export(fmt, title, fieldnames, rows)

    template = _get_or_create_template(report_name)
    db.session.add(
        ReportLog(
            report_template_id=template.template_id,
            generated_by=int(get_jwt_identity()),
            generated_at=datetime.utcnow(),
            parameters=str(request.args.to_dict()),
        )
    )
    db.session.commit()

    return send_file(
        io.BytesIO(content),
        mimetype=mimetype,
        as_attachment=True,
        download_name=f"{report_name}.{fmt}",
    )


@reports_bp.get("/students-by-status")
@jwt_required()
def students_by_status_report():
    fmt = request.args.get("format", "csv")
    rows_query = (
        db.session.query(
            Student.student_id,
            Student.first_name,
            Student.last_name,
            Student.status,
            Thesis.status.label("thesis_status"),
        )
        .outerjoin(Thesis, Thesis.student_id == Student.student_id)
        .all()
    )
    rows = [
        {
            "student_id": r.student_id,
            "first_name": r.first_name,
            "last_name": r.last_name,
            "student_status": r.status,
            "thesis_status": r.thesis_status or "-",
        }
        for r in rows_query
    ]
    return _respond_with_export(
        report_name="students_by_status",
        title="รายชื่อนักศึกษาตามสถานะวิทยานิพนธ์",
        fieldnames=["student_id", "first_name", "last_name", "student_status", "thesis_status"],
        rows=rows,
        fmt=fmt,
    )


@reports_bp.get("/lecturer-workload")
@jwt_required()
def lecturer_workload_report():
    fmt = request.args.get("format", "csv")

    advisor_counts = dict(
        db.session.query(Advisor.lecturer_id, func.count(Advisor.advisor_id))
        .group_by(Advisor.lecturer_id)
        .all()
    )
    committee_counts = dict(
        db.session.query(Committee.lecturer_id, func.count(Committee.committee_id))
        .group_by(Committee.lecturer_id)
        .all()
    )

    rows = []
    for lecturer in Lecturer.query.all():
        rows.append(
            {
                "lecturer_id": lecturer.lecturer_id,
                "first_name": lecturer.first_name,
                "last_name": lecturer.last_name,
                "advisor_count": advisor_counts.get(lecturer.lecturer_id, 0),
                "committee_count": committee_counts.get(lecturer.lecturer_id, 0),
            }
        )

    return _respond_with_export(
        report_name="lecturer_workload",
        title="รายงานภาระงานอาจารย์ที่ปรึกษาและกรรมการสอบ",
        fieldnames=["lecturer_id", "first_name", "last_name", "advisor_count", "committee_count"],
        rows=rows,
        fmt=fmt,
    )


@reports_bp.get("/graduates")
@jwt_required()
def graduates_report():
    fmt = request.args.get("format", "csv")

    rows_query = (
        db.session.query(Student, DegreeCertificate)
        .outerjoin(DegreeCertificate, DegreeCertificate.student_id == Student.student_id)
        .filter(Student.status == "graduated")
        .all()
    )
    rows = [
        {
            "student_id": s.student_id,
            "first_name": s.first_name,
            "last_name": s.last_name,
            "certificate_no": cert.certificate_no if cert else "-",
            "issued_date": cert.issued_date.isoformat() if cert and cert.issued_date else "-",
        }
        for s, cert in rows_query
    ]
    return _respond_with_export(
        report_name="graduates",
        title="รายงานผู้สำเร็จการศึกษา",
        fieldnames=["student_id", "first_name", "last_name", "certificate_no", "issued_date"],
        rows=rows,
        fmt=fmt,
    )
