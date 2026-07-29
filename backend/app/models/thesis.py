from app.extensions import db
from app.models.base import BaseModel


class Thesis(BaseModel):
    __tablename__ = "thesis"
    thesis_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    title_th = db.Column(db.String(500))
    title_en = db.Column(db.String(500))
    keywords = db.Column(db.String(500))
    background = db.Column(db.Text)
    objectives = db.Column(db.Text)
    research_questions = db.Column(db.Text)
    scope = db.Column(db.Text)
    conceptual_framework = db.Column(db.Text)
    methodology = db.Column(db.Text)
    expected_benefits = db.Column(db.Text)
    status = db.Column(db.String(30), nullable=False)
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime)


class ThesisTitleHistory(BaseModel):
    __tablename__ = "thesis_title_history"
    history_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    old_title_th = db.Column(db.String(500))
    old_title_en = db.Column(db.String(500))
    new_title_th = db.Column(db.String(500))
    new_title_en = db.Column(db.String(500))
    changed_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    changed_at = db.Column(db.DateTime)


class ThesisVersion(BaseModel):
    __tablename__ = "thesis_version"
    version_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    version_no = db.Column(db.Integer)
    file_path = db.Column(db.String(500))
    uploaded_at = db.Column(db.DateTime)


class Proposal(BaseModel):
    __tablename__ = "proposal"
    proposal_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    submitted_at = db.Column(db.DateTime)
    status = db.Column(db.String(30), nullable=False)
    remark = db.Column(db.String(500))


class ProposalRevision(BaseModel):
    __tablename__ = "proposal_revision"
    revision_id = db.Column(db.Integer, primary_key=True)
    proposal_id = db.Column(
        db.Integer, db.ForeignKey("proposal.proposal_id"), nullable=False
    )
    revision_no = db.Column(db.Integer)
    comment = db.Column(db.String(1000))
    submitted_at = db.Column(db.DateTime)


class TopicChangeRequest(BaseModel):
    __tablename__ = "topic_change_request"
    request_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    old_title = db.Column(db.String(500))
    new_title = db.Column(db.String(500))
    reason = db.Column(db.String(500))
    status = db.Column(db.String(30))
    requested_at = db.Column(db.DateTime)


class ThesisRevision(BaseModel):
    __tablename__ = "thesis_revision"
    thesis_revision_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    revision_no = db.Column(db.Integer)
    requested_by = db.Column(db.Integer, db.ForeignKey("lecturers.lecturer_id"))
    due_date = db.Column(db.Date)
    status = db.Column(db.String(30))
    comment = db.Column(db.String(1000))


class RevisionItem(BaseModel):
    __tablename__ = "revision_item"
    revision_item_id = db.Column(db.Integer, primary_key=True)
    thesis_revision_id = db.Column(
        db.Integer,
        db.ForeignKey("thesis_revision.thesis_revision_id"),
        nullable=False,
    )
    comment = db.Column(db.String(1000))
    student_response = db.Column(db.String(1000))
    page_ref = db.Column(db.String(100))
    verified_by = db.Column(db.Integer, db.ForeignKey("lecturers.lecturer_id"))
    status = db.Column(db.String(30))


class ThesisGrade(BaseModel):
    __tablename__ = "thesis_grade"
    grade_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    grade = db.Column(db.String(10))
    graded_by = db.Column(db.Integer, db.ForeignKey("lecturers.lecturer_id"))
    graded_at = db.Column(db.DateTime)


class ThesisEvaluationCriteria(BaseModel):
    __tablename__ = "thesis_evaluation_criteria"
    criteria_id = db.Column(db.Integer, primary_key=True)
    criteria_name = db.Column(db.String(150), nullable=False)
    max_score = db.Column(db.Numeric(5, 2))
    category = db.Column(db.String(50))


class SimilarityCheck(BaseModel):
    __tablename__ = "similarity_check"
    check_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    version_id = db.Column(db.Integer, db.ForeignKey("thesis_version.version_id"))
    similarity_percent = db.Column(db.Numeric(5, 2))
    checked_at = db.Column(db.DateTime)
    report_path = db.Column(db.String(500))


class ProgressReport(BaseModel):
    __tablename__ = "progress_report"
    progress_report_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    report_period = db.Column(db.String(30))
    progress_percent = db.Column(db.Numeric(5, 2))
    plan_summary = db.Column(db.Text)
    advisor_meeting_date = db.Column(db.Date)
    advisor_comment = db.Column(db.Text)
    ethics_status = db.Column(db.String(30))
    data_collection_status = db.Column(db.String(30))
    data_analysis_status = db.Column(db.String(30))
    writing_status = db.Column(db.String(30))
    risk_note = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime)


class EligibilityRule(BaseModel):
    __tablename__ = "eligibility_rule"
    rule_id = db.Column(db.Integer, primary_key=True)
    program_id = db.Column(
        db.Integer, db.ForeignKey("programs.program_id"), nullable=False
    )
    rule_type = db.Column(db.String(50), nullable=False)
    rule_key = db.Column(db.String(100), nullable=False)
    rule_value = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(500))


class EligibilityCheckLog(BaseModel):
    __tablename__ = "eligibility_check_log"
    check_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    thesis_id = db.Column(db.Integer, db.ForeignKey("thesis.thesis_id"))
    check_type = db.Column(db.String(50), nullable=False)
    is_eligible = db.Column(db.Boolean, nullable=False)
    failed_reasons = db.Column(db.Text)
    checked_at = db.Column(db.DateTime)
