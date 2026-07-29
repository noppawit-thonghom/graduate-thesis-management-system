from app.extensions import db
from app.models.base import BaseModel


class ReportTemplate(BaseModel):
    __tablename__ = "report_template"
    template_id = db.Column(db.Integer, primary_key=True)
    report_name = db.Column(db.String(150), nullable=False)
    report_type = db.Column(db.String(50))
    query_definition = db.Column(db.Text)


class ReportLog(BaseModel):
    __tablename__ = "report_log"
    log_id = db.Column(db.Integer, primary_key=True)
    report_template_id = db.Column(
        db.Integer, db.ForeignKey("report_template.template_id"), nullable=False
    )
    generated_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    generated_at = db.Column(db.DateTime)
    file_path = db.Column(db.String(500))
    parameters = db.Column(db.Text)
