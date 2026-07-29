from app.extensions import db
from app.models.base import BaseModel


class Faculty(BaseModel):
    __tablename__ = "faculties"
    faculty_id = db.Column(db.Integer, primary_key=True)
    faculty_name = db.Column(db.String(150), nullable=False)


class Department(BaseModel):
    __tablename__ = "departments"
    department_id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(
        db.Integer, db.ForeignKey("faculties.faculty_id"), nullable=False
    )
    department_name = db.Column(db.String(150), nullable=False)


class Program(BaseModel):
    __tablename__ = "programs"
    program_id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.department_id"))
    program_name = db.Column(db.String(150), nullable=False)
    degree_level = db.Column(db.String(50))


class Curriculum(BaseModel):
    __tablename__ = "curriculum"
    curriculum_id = db.Column(db.Integer, primary_key=True)
    program_id = db.Column(
        db.Integer, db.ForeignKey("programs.program_id"), nullable=False
    )
    curriculum_name = db.Column(db.String(150), nullable=False)
    effective_year = db.Column(db.Integer)


class Course(BaseModel):
    __tablename__ = "courses"
    course_id = db.Column(db.Integer, primary_key=True)
    curriculum_id = db.Column(
        db.Integer, db.ForeignKey("curriculum.curriculum_id"), nullable=False
    )
    course_code = db.Column(db.String(20), nullable=False)
    course_name = db.Column(db.String(150), nullable=False)
    credits = db.Column(db.Integer)


class Semester(BaseModel):
    __tablename__ = "semester"
    semester_id = db.Column(db.Integer, primary_key=True)
    academic_year = db.Column(db.Integer, nullable=False)
    term = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)


class AcademicCalendar(BaseModel):
    __tablename__ = "academic_calendar"
    calendar_id = db.Column(db.Integer, primary_key=True)
    semester_id = db.Column(
        db.Integer, db.ForeignKey("semester.semester_id"), nullable=False
    )
    event_name = db.Column(db.String(150))
    event_date = db.Column(db.Date)
    event_type = db.Column(db.String(50))
