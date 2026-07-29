from app.extensions import db
from app.models.base import BaseModel


class Advisor(BaseModel):
    __tablename__ = "advisor"
    advisor_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    advisor_role = db.Column(db.String(30))
    appointed_at = db.Column(db.DateTime)


class AdvisorHistory(BaseModel):
    __tablename__ = "advisor_history"
    history_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    action = db.Column(db.String(30))
    effective_date = db.Column(db.Date)
    remark = db.Column(db.String(500))


class Committee(BaseModel):
    __tablename__ = "committee"
    committee_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    committee_role = db.Column(db.String(30))
    appointed_at = db.Column(db.DateTime)


class CommitteeHistory(BaseModel):
    __tablename__ = "committee_history"
    history_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    action = db.Column(db.String(30))
    effective_date = db.Column(db.Date)
    remark = db.Column(db.String(500))


class ExamCommittee(BaseModel):
    __tablename__ = "exam_committee"
    exam_committee_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("exam.exam_id"), nullable=False)
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    role = db.Column(db.String(30))


class ExternalExaminerAssignment(BaseModel):
    __tablename__ = "external_examiner_assignment"
    assignment_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    external_examiner_id = db.Column(
        db.Integer,
        db.ForeignKey("external_examiners.external_examiner_id"),
        nullable=False,
    )
    meeting_id = db.Column(db.Integer, db.ForeignKey("meeting.meeting_id"))
    role = db.Column(db.String(30))
