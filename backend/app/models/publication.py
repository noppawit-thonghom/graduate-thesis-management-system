from app.extensions import db
from app.models.base import BaseModel


class PublicationType(BaseModel):
    __tablename__ = "publication_type"
    publication_type_id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String(50), nullable=False)


class Publication(BaseModel):
    __tablename__ = "publication"
    publication_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    publication_type_id = db.Column(
        db.Integer, db.ForeignKey("publication_type.publication_type_id")
    )
    title = db.Column(db.String(500))
    venue_name = db.Column(db.String(255))
    indexed_database = db.Column(db.String(100))
    doi = db.Column(db.String(100))
    submitted_at = db.Column(db.Date)
    accepted_at = db.Column(db.Date)
    published_at = db.Column(db.Date)
    status = db.Column(db.String(30))
    evidence_file_path = db.Column(db.String(500))
    reference_url = db.Column(db.String(500))


class PublicationAuthor(BaseModel):
    __tablename__ = "publication_author"
    author_id = db.Column(db.Integer, primary_key=True)
    publication_id = db.Column(
        db.Integer, db.ForeignKey("publication.publication_id"), nullable=False
    )
    author_name = db.Column(db.String(150))
    author_order = db.Column(db.Integer)


class EthicsCommittee(BaseModel):
    __tablename__ = "ethics_committee"
    committee_member_id = db.Column(db.Integer, primary_key=True)
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    role = db.Column(db.String(50))


class Ethics(BaseModel):
    __tablename__ = "ethics"
    ethics_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    certificate_no = db.Column(db.String(100))
    approved_at = db.Column(db.Date)
    expiry_date = db.Column(db.Date)


class EthicsReview(BaseModel):
    __tablename__ = "ethics_review"
    review_id = db.Column(db.Integer, primary_key=True)
    ethics_id = db.Column(
        db.Integer, db.ForeignKey("ethics.ethics_id"), nullable=False
    )
    reviewer_id = db.Column(
        db.Integer,
        db.ForeignKey("ethics_committee.committee_member_id"),
        nullable=False,
    )
    review_result = db.Column(db.String(30))
    reviewed_at = db.Column(db.DateTime)
    comment = db.Column(db.String(1000))
