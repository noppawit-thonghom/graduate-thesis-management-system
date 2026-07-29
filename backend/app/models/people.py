from app.extensions import db
from app.models.base import BaseModel


class Student(BaseModel):
    __tablename__ = "students"
    student_id = db.Column(db.String(15), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    program_id = db.Column(
        db.Integer, db.ForeignKey("programs.program_id"), nullable=False
    )
    phone = db.Column(db.String(20))
    curriculum_id = db.Column(db.Integer, db.ForeignKey("curriculum.curriculum_id"))
    admission_year = db.Column(db.Integer)
    status = db.Column(db.String(30))
    english_test_type = db.Column(db.String(50))
    english_test_score = db.Column(db.String(20))
    english_test_date = db.Column(db.Date)
    qualifying_exam_status = db.Column(db.String(30))
    qualifying_exam_date = db.Column(db.Date)
    study_expire_date = db.Column(db.Date)


class Lecturer(BaseModel):
    __tablename__ = "lecturers"
    lecturer_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"))
    department_id = db.Column(db.Integer, db.ForeignKey("departments.department_id"))
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    academic_rank = db.Column(db.String(50))
    highest_degree = db.Column(db.String(100))
    is_external = db.Column(db.Boolean, default=False)
    advisor_eligible = db.Column(db.Boolean, default=True)
    chairperson_eligible = db.Column(db.Boolean, default=True)


class LecturerExpertise(BaseModel):
    __tablename__ = "lecturer_expertise"
    expertise_id = db.Column(db.Integer, primary_key=True)
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    expertise_area = db.Column(db.String(150))


class LecturerWorkload(BaseModel):
    __tablename__ = "lecturer_workload"
    workload_id = db.Column(db.Integer, primary_key=True)
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    semester_id = db.Column(
        db.Integer, db.ForeignKey("semester.semester_id"), nullable=False
    )
    advisee_count = db.Column(db.Integer)
    committee_count = db.Column(db.Integer)


class LecturerAvailability(BaseModel):
    __tablename__ = "lecturer_availability"
    availability_id = db.Column(db.Integer, primary_key=True)
    lecturer_id = db.Column(
        db.Integer, db.ForeignKey("lecturers.lecturer_id"), nullable=False
    )
    day_of_week = db.Column(db.String(10))
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)


class ExternalExaminer(BaseModel):
    __tablename__ = "external_examiners"
    external_examiner_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    affiliation = db.Column(db.String(255))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    expertise_area = db.Column(db.String(150))
    tax_id = db.Column(db.String(20))
    bank_account = db.Column(db.String(50))


class Scholarship(BaseModel):
    __tablename__ = "scholarships"
    scholarship_id = db.Column(db.Integer, primary_key=True)
    scholarship_name = db.Column(db.String(150), nullable=False)
    sponsor = db.Column(db.String(150))
    amount = db.Column(db.Numeric(12, 2))
    semester_id = db.Column(db.Integer, db.ForeignKey("semester.semester_id"))


class ScholarshipApplication(BaseModel):
    __tablename__ = "scholarship_applications"
    application_id = db.Column(db.Integer, primary_key=True)
    scholarship_id = db.Column(
        db.Integer, db.ForeignKey("scholarships.scholarship_id"), nullable=False
    )
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    status = db.Column(db.String(30))
    submitted_at = db.Column(db.DateTime)


class CourseRegistration(BaseModel):
    __tablename__ = "course_registration"
    registration_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.course_id"), nullable=False
    )
    semester_id = db.Column(
        db.Integer, db.ForeignKey("semester.semester_id"), nullable=False
    )
    grade = db.Column(db.String(5))


class StudentStatusHistory(BaseModel):
    __tablename__ = "student_status_history"
    history_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    status = db.Column(db.String(30), nullable=False)
    effective_date = db.Column(db.Date)
    remark = db.Column(db.String(500))


class GpaRecord(BaseModel):
    __tablename__ = "gpa_record"
    gpa_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    semester_id = db.Column(
        db.Integer, db.ForeignKey("semester.semester_id"), nullable=False
    )
    gpa = db.Column(db.Numeric(3, 2))
    cumulative_gpa = db.Column(db.Numeric(3, 2))


class LeaveOfAbsence(BaseModel):
    __tablename__ = "leave_of_absence"
    leave_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    semester_id = db.Column(
        db.Integer, db.ForeignKey("semester.semester_id"), nullable=False
    )
    reason = db.Column(db.String(500))
    status = db.Column(db.String(30))
    approved_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))


class ExtensionRequest(BaseModel):
    __tablename__ = "extension_request"
    extension_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.String(15), db.ForeignKey("students.student_id"), nullable=False
    )
    reason = db.Column(db.String(500))
    requested_semesters = db.Column(db.Integer)
    status = db.Column(db.String(30))
    approved_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))
