from app.extensions import db
from app.models.base import BaseModel


class Room(BaseModel):
    __tablename__ = "room"
    room_id = db.Column(db.Integer, primary_key=True)
    room_name = db.Column(db.String(100), nullable=False)
    building = db.Column(db.String(100))
    capacity = db.Column(db.Integer)


class Equipment(BaseModel):
    __tablename__ = "equipment"
    equipment_id = db.Column(db.Integer, primary_key=True)
    equipment_name = db.Column(db.String(100), nullable=False)
    is_available = db.Column(db.Boolean, default=True)


class Meeting(BaseModel):
    __tablename__ = "meeting"
    meeting_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    meeting_type = db.Column(db.String(30))
    scheduled_at = db.Column(db.DateTime)
    location = db.Column(db.String(255))
    exam_format = db.Column(db.String(20))
    online_link = db.Column(db.String(500))
    proctor_id = db.Column(db.Integer, db.ForeignKey("lecturers.lecturer_id"))
    document_due_date = db.Column(db.Date)
    status = db.Column(db.String(30))


class MeetingAttendee(BaseModel):
    __tablename__ = "meeting_attendee"
    attendee_id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(
        db.Integer, db.ForeignKey("meeting.meeting_id"), nullable=False
    )
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    attendance_status = db.Column(db.String(30))


class MeetingMinutes(BaseModel):
    __tablename__ = "meeting_minutes"
    minutes_id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(
        db.Integer, db.ForeignKey("meeting.meeting_id"), nullable=False
    )
    content = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    recorded_at = db.Column(db.DateTime)


class Agenda(BaseModel):
    __tablename__ = "agenda"
    agenda_id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(
        db.Integer, db.ForeignKey("meeting.meeting_id"), nullable=False
    )
    sequence_no = db.Column(db.Integer)
    topic = db.Column(db.String(255))


class RoomBooking(BaseModel):
    __tablename__ = "room_booking"
    booking_id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("room.room_id"), nullable=False)
    meeting_id = db.Column(
        db.Integer, db.ForeignKey("meeting.meeting_id"), nullable=False
    )
    booked_at = db.Column(db.DateTime)


class EquipmentBooking(BaseModel):
    __tablename__ = "equipment_booking"
    booking_id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(
        db.Integer, db.ForeignKey("equipment.equipment_id"), nullable=False
    )
    meeting_id = db.Column(
        db.Integer, db.ForeignKey("meeting.meeting_id"), nullable=False
    )
    booked_at = db.Column(db.DateTime)


class Exam(BaseModel):
    __tablename__ = "exam"
    exam_id = db.Column(db.Integer, primary_key=True)
    thesis_id = db.Column(
        db.Integer, db.ForeignKey("thesis.thesis_id"), nullable=False
    )
    meeting_id = db.Column(db.Integer, db.ForeignKey("meeting.meeting_id"))
    exam_type = db.Column(db.String(30))
    exam_date = db.Column(db.Date)


class ExamResult(BaseModel):
    __tablename__ = "exam_result"
    exam_result_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("exam.exam_id"), nullable=False)
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    result = db.Column(db.String(30))
    score = db.Column(db.Numeric(5, 2))
    comment = db.Column(db.String(1000))


class ThesisEvaluationScore(BaseModel):
    __tablename__ = "thesis_evaluation_score"
    score_id = db.Column(db.Integer, primary_key=True)
    exam_result_id = db.Column(
        db.Integer, db.ForeignKey("exam_result.exam_result_id"), nullable=False
    )
    criteria_id = db.Column(
        db.Integer,
        db.ForeignKey("thesis_evaluation_criteria.criteria_id"),
        nullable=False,
    )
    score = db.Column(db.Numeric(5, 2))
    scorer_id = db.Column(db.Integer, db.ForeignKey("lecturers.lecturer_id"))
