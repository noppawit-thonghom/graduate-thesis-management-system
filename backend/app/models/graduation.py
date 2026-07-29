from app.extensions import db
from app.models.base import BaseModel


class GraduationRequest(BaseModel):
    __tablename__ = "graduation_request"
    request_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    requested_at = db.Column(db.DateTime)
    status = db.Column(db.String(30))


class GraduationApproval(BaseModel):
    __tablename__ = "graduation_approval"
    approval_id = db.Column(db.Integer, primary_key=True)
    graduation_request_id = db.Column(
        db.Integer, db.ForeignKey("graduation_request.request_id"), nullable=False
    )
    approver_id = db.Column(
        db.Integer, db.ForeignKey("users.user_id"), nullable=False
    )
    decision = db.Column(db.String(30))
    decided_at = db.Column(db.DateTime)


class DegreeCertificate(BaseModel):
    __tablename__ = "degree_certificate"
    certificate_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    certificate_no = db.Column(db.String(50))
    issued_date = db.Column(db.Date)
    degree_conferred = db.Column(db.String(150))


class Convocation(BaseModel):
    __tablename__ = "convocation"
    convocation_id = db.Column(db.Integer, primary_key=True)
    ceremony_date = db.Column(db.Date)
    location = db.Column(db.String(255))
    academic_year = db.Column(db.Integer)


class LibrarySubmission(BaseModel):
    __tablename__ = "library_submission"
    submission_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    submitted_at = db.Column(db.DateTime)
    call_number = db.Column(db.String(50))
    status = db.Column(db.String(30))
