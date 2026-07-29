from app.extensions import db
from app.models.base import BaseModel


class Workflow(BaseModel):
    __tablename__ = "workflow"
    workflow_id = db.Column(db.Integer, primary_key=True)
    workflow_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))


class WorkflowStep(BaseModel):
    __tablename__ = "workflow_step"
    step_id = db.Column(db.Integer, primary_key=True)
    workflow_id = db.Column(
        db.Integer, db.ForeignKey("workflow.workflow_id"), nullable=False
    )
    step_no = db.Column(db.Integer, nullable=False)
    step_name = db.Column(db.String(150))
    approver_role_id = db.Column(db.Integer, db.ForeignKey("roles.role_id"))


class WorkflowInstance(BaseModel):
    __tablename__ = "workflow_instance"
    instance_id = db.Column(db.Integer, primary_key=True)
    workflow_id = db.Column(
        db.Integer, db.ForeignKey("workflow.workflow_id"), nullable=False
    )
    thesis_id = db.Column(db.Integer, db.ForeignKey("thesis.thesis_id"))
    current_step_id = db.Column(db.Integer, db.ForeignKey("workflow_step.step_id"))
    status = db.Column(db.String(30))
    started_at = db.Column(db.DateTime)


class Approval(BaseModel):
    __tablename__ = "approval"
    approval_id = db.Column(db.Integer, primary_key=True)
    workflow_id = db.Column(
        db.Integer, db.ForeignKey("workflow.workflow_id"), nullable=False
    )
    thesis_id = db.Column(db.Integer, db.ForeignKey("thesis.thesis_id"))
    approver_id = db.Column(
        db.Integer, db.ForeignKey("users.user_id"), nullable=False
    )
    step_no = db.Column(db.Integer)
    status = db.Column(db.String(30))
    decided_at = db.Column(db.DateTime)
    remark = db.Column(db.String(500))


class ApprovalHistory(BaseModel):
    __tablename__ = "approval_history"
    history_id = db.Column(db.Integer, primary_key=True)
    approval_id = db.Column(
        db.Integer, db.ForeignKey("approval.approval_id"), nullable=False
    )
    previous_status = db.Column(db.String(30))
    new_status = db.Column(db.String(30))
    changed_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    changed_at = db.Column(db.DateTime)


class Signature(BaseModel):
    __tablename__ = "signature"
    signature_id = db.Column(db.Integer, primary_key=True)
    approval_id = db.Column(
        db.Integer, db.ForeignKey("approval.approval_id"), nullable=False
    )
    signer_id = db.Column(
        db.Integer, db.ForeignKey("users.user_id"), nullable=False
    )
    signed_at = db.Column(db.DateTime)
    signature_data = db.Column(db.String(500))
