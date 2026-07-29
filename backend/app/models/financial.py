from app.extensions import db
from app.models.base import BaseModel


class Fee(BaseModel):
    __tablename__ = "fee"
    fee_id = db.Column(db.Integer, primary_key=True)
    fee_name = db.Column(db.String(150), nullable=False)
    amount = db.Column(db.Numeric(12, 2))
    applicable_program_id = db.Column(db.Integer, db.ForeignKey("programs.program_id"))


class FeePayment(BaseModel):
    __tablename__ = "fee_payment"
    payment_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    fee_id = db.Column(db.Integer, db.ForeignKey("fee.fee_id"), nullable=False)
    amount_paid = db.Column(db.Numeric(12, 2))
    paid_at = db.Column(db.DateTime)
    payment_method = db.Column(db.String(30))


class Invoice(BaseModel):
    __tablename__ = "invoice"
    invoice_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    fee_id = db.Column(db.Integer, db.ForeignKey("fee.fee_id"), nullable=False)
    invoice_no = db.Column(db.String(50))
    issued_at = db.Column(db.DateTime)
    due_date = db.Column(db.Date)
    status = db.Column(db.String(30))
