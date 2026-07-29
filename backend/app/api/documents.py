from datetime import datetime

from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.auth.decorators import role_required
from app.extensions import db
from app.models import Advisor, Committee, Document, DocumentType, Lecturer, Student, Thesis
from app.services.document_generator import build_document_no, render_order_pdf, save_pdf
from app.services.notifier import notify

documents_bp = Blueprint("documents", __name__, url_prefix="/api/documents")


def _get_or_create_document_type(type_name):
    doc_type = DocumentType.query.filter_by(type_name=type_name).first()
    if not doc_type:
        doc_type = DocumentType(type_name=type_name)
        db.session.add(doc_type)
        db.session.flush()
    return doc_type


def _issue_document(
    *, thesis_id, doc_type_name, prefix, title, body_lines, uploaded_by, notify_lecturer_ids=()
):
    doc_type = _get_or_create_document_type(doc_type_name)
    existing_count = Document.query.filter_by(document_type_id=doc_type.document_type_id).count()
    sequence = existing_count + 1
    issued_at = datetime.utcnow()
    document_no = build_document_no(prefix, issued_at.year, sequence)

    pdf_bytes, qr_payload = render_order_pdf(
        title=title, body_lines=body_lines, document_no=document_no, issued_at=issued_at
    )
    file_path = save_pdf(document_no, pdf_bytes)

    document = Document(
        thesis_id=thesis_id,
        document_type_id=doc_type.document_type_id,
        document_no=document_no,
        file_path=file_path,
        qr_code_data=qr_payload,
        is_signed=False,
        uploaded_by=uploaded_by,
        uploaded_at=issued_at,
        issued_at=issued_at,
    )
    db.session.add(document)

    for lecturer_id in notify_lecturer_ids:
        lecturer = Lecturer.query.get(lecturer_id)
        if lecturer:
            notify(lecturer.user_id, f"ออกเอกสาร {document_no} ({title}) แล้ว ดาวน์โหลดได้ในระบบ")

    db.session.commit()
    return document


@documents_bp.post("/generate/advisor-order")
@role_required("chairperson", "admin")
def generate_advisor_order():
    data = request.get_json(silent=True) or {}
    thesis_id = data.get("thesis_id")
    thesis = Thesis.query.get(thesis_id) if thesis_id else None
    if not thesis:
        return jsonify(error="thesis_id is required and must exist"), 400

    student = Student.query.get(thesis.student_id)
    advisors = Advisor.query.filter_by(thesis_id=thesis_id).all()
    if not advisors:
        return jsonify(error="ยังไม่มีการแต่งตั้งอาจารย์ที่ปรึกษาสำหรับวิทยานิพนธ์นี้"), 400

    body_lines = [
        f"เรื่อง: คำสั่งแต่งตั้งอาจารย์ที่ปรึกษาวิทยานิพนธ์",
        "",
        f"นักศึกษา: {student.first_name} {student.last_name} ({student.student_id})",
        f"หัวข้อวิทยานิพนธ์: {thesis.title_th or thesis.title_en or '-'}",
        "",
        "อาจารย์ที่ปรึกษา:",
    ]
    for a in advisors:
        body_lines.append(f"  - lecturer_id {a.lecturer_id} ({a.advisor_role or 'main'})")

    document = _issue_document(
        thesis_id=thesis_id,
        doc_type_name="advisor_appointment_order",
        prefix="ADV",
        title="คำสั่งแต่งตั้งอาจารย์ที่ปรึกษาวิทยานิพนธ์",
        body_lines=body_lines,
        uploaded_by=int(get_jwt_identity()),
        notify_lecturer_ids=[a.lecturer_id for a in advisors],
    )
    return jsonify(document.to_dict()), 201


@documents_bp.post("/generate/committee-order")
@role_required("graduate_office", "chairperson", "admin")
def generate_committee_order():
    data = request.get_json(silent=True) or {}
    thesis_id = data.get("thesis_id")
    thesis = Thesis.query.get(thesis_id) if thesis_id else None
    if not thesis:
        return jsonify(error="thesis_id is required and must exist"), 400

    student = Student.query.get(thesis.student_id)
    committee = Committee.query.filter_by(thesis_id=thesis_id).all()
    if not committee:
        return jsonify(error="ยังไม่มีการแต่งตั้งกรรมการสอบสำหรับวิทยานิพนธ์นี้"), 400

    body_lines = [
        "เรื่อง: คำสั่งแต่งตั้งคณะกรรมการสอบวิทยานิพนธ์",
        "",
        f"นักศึกษา: {student.first_name} {student.last_name} ({student.student_id})",
        f"หัวข้อวิทยานิพนธ์: {thesis.title_th or thesis.title_en or '-'}",
        "",
        "คณะกรรมการสอบ:",
    ]
    for c in committee:
        body_lines.append(f"  - lecturer_id {c.lecturer_id} ({c.committee_role})")

    document = _issue_document(
        thesis_id=thesis_id,
        doc_type_name="committee_appointment_order",
        prefix="CMT",
        title="คำสั่งแต่งตั้งคณะกรรมการสอบวิทยานิพนธ์",
        body_lines=body_lines,
        uploaded_by=int(get_jwt_identity()),
        notify_lecturer_ids=[c.lecturer_id for c in committee],
    )
    return jsonify(document.to_dict()), 201


@documents_bp.get("/<int:document_id>/download")
@jwt_required()
def download_document(document_id):
    document = Document.query.get(document_id)
    if not document or not document.file_path:
        return jsonify(error="Not found"), 404
    return send_file(document.file_path, mimetype="application/pdf", as_attachment=True)


@documents_bp.get("/verify/<document_no>")
def verify_document(document_no):
    document = Document.query.filter_by(document_no=document_no).first()
    if not document:
        return jsonify(valid=False), 404
    return jsonify(
        valid=True,
        document_no=document.document_no,
        issued_at=document.issued_at.isoformat() if document.issued_at else None,
        is_signed=document.is_signed,
        thesis_id=document.thesis_id,
    )
