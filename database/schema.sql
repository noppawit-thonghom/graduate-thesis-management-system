-- =====================================================================
-- Graduate Academic Workflow Management System (GAWMS)
-- Master Schema (dialect-neutral reference)
-- 92 tables covering: access control, academic structure, people,
-- thesis workflow, meetings/exams, advisor/committee, documents,
-- workflow/approval, publication/ethics, financial, graduation, reporting,
-- eligibility rule engine, and progress/revision tracking.
-- See docs/11_Database_Design.md and docs/12_Data_Dictionary.md.
--
-- Tables are ordered so that every REFERENCES target is already defined
-- above it (no forward references) — safe to run top-to-bottom on any
-- engine that enforces FKs at CREATE TABLE time.
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Access Control & System
-- ---------------------------------------------------------------------
CREATE TABLE roles (
    role_id         INTEGER PRIMARY KEY,
    role_name       VARCHAR(50) NOT NULL UNIQUE,
    description     VARCHAR(255)
);

CREATE TABLE permissions (
    permission_id   INTEGER PRIMARY KEY,
    permission_name VARCHAR(100) NOT NULL UNIQUE,
    description     VARCHAR(255)
);

CREATE TABLE role_permissions (
    role_id         INTEGER NOT NULL REFERENCES roles(role_id),
    permission_id   INTEGER NOT NULL REFERENCES permissions(permission_id),
    PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE users (
    user_id         INTEGER PRIMARY KEY,
    username        VARCHAR(50) NOT NULL UNIQUE,
    email           VARCHAR(100) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role_id         INTEGER NOT NULL REFERENCES roles(role_id),
    is_active       BOOLEAN NOT NULL DEFAULT 1,
    created_at      TIMESTAMP,
    updated_at      TIMESTAMP
);

CREATE TABLE user_session (
    session_id      INTEGER PRIMARY KEY,
    user_id         INTEGER NOT NULL REFERENCES users(user_id),
    token           VARCHAR(500) NOT NULL,
    ip_address      VARCHAR(45),
    user_agent      VARCHAR(255),
    created_at      TIMESTAMP,
    expires_at      TIMESTAMP
);

CREATE TABLE system_setting (
    setting_key     VARCHAR(100) PRIMARY KEY,
    setting_value   VARCHAR(500),
    description     VARCHAR(255),
    updated_at      TIMESTAMP
);

CREATE TABLE announcement (
    announcement_id INTEGER PRIMARY KEY,
    title           VARCHAR(255) NOT NULL,
    content         TEXT,
    target_role_id  INTEGER REFERENCES roles(role_id),
    published_by    INTEGER REFERENCES users(user_id),
    published_at    TIMESTAMP,
    expires_at      TIMESTAMP
);

CREATE TABLE faq (
    faq_id          INTEGER PRIMARY KEY,
    question        VARCHAR(500) NOT NULL,
    answer          TEXT,
    category        VARCHAR(100),
    sort_order      INTEGER
);

CREATE TABLE notification_template (
    template_id     INTEGER PRIMARY KEY,
    template_code   VARCHAR(50) NOT NULL UNIQUE,
    subject         VARCHAR(255),
    body            TEXT,
    channel         VARCHAR(30)   -- email / sms / inapp
);

CREATE TABLE audit_log (
    audit_id        INTEGER PRIMARY KEY,
    user_id         INTEGER REFERENCES users(user_id),
    action          VARCHAR(100) NOT NULL,
    table_name      VARCHAR(100),
    record_id       VARCHAR(50),
    old_value       TEXT,
    new_value       TEXT,
    created_at      TIMESTAMP
);

CREATE TABLE role_delegation (
    delegation_id     INTEGER PRIMARY KEY,
    delegator_user_id INTEGER NOT NULL REFERENCES users(user_id),
    delegate_user_id  INTEGER NOT NULL REFERENCES users(user_id),
    role_id           INTEGER NOT NULL REFERENCES roles(role_id),
    start_date        DATE NOT NULL,
    end_date          DATE NOT NULL,
    reason            VARCHAR(500),
    is_active         BOOLEAN DEFAULT 1
);

-- ---------------------------------------------------------------------
-- 2. Academic Structure
-- ---------------------------------------------------------------------
CREATE TABLE faculties (
    faculty_id      INTEGER PRIMARY KEY,
    faculty_name    VARCHAR(150) NOT NULL
);

CREATE TABLE departments (
    department_id   INTEGER PRIMARY KEY,
    faculty_id      INTEGER NOT NULL REFERENCES faculties(faculty_id),
    department_name VARCHAR(150) NOT NULL
);

CREATE TABLE programs (
    program_id      INTEGER PRIMARY KEY,
    department_id   INTEGER REFERENCES departments(department_id),
    program_name    VARCHAR(150) NOT NULL,
    degree_level    VARCHAR(50)   -- Master / Doctoral
);

CREATE TABLE curriculum (
    curriculum_id   INTEGER PRIMARY KEY,
    program_id      INTEGER NOT NULL REFERENCES programs(program_id),
    curriculum_name VARCHAR(150) NOT NULL,
    effective_year  INTEGER
);

CREATE TABLE courses (
    course_id       INTEGER PRIMARY KEY,
    curriculum_id   INTEGER NOT NULL REFERENCES curriculum(curriculum_id),
    course_code     VARCHAR(20) NOT NULL,
    course_name     VARCHAR(150) NOT NULL,
    credits         INTEGER
);

CREATE TABLE semester (
    semester_id     INTEGER PRIMARY KEY,
    academic_year   INTEGER NOT NULL,
    term            INTEGER NOT NULL,
    start_date      DATE,
    end_date        DATE
);

CREATE TABLE academic_calendar (
    calendar_id     INTEGER PRIMARY KEY,
    semester_id     INTEGER NOT NULL REFERENCES semester(semester_id),
    event_name      VARCHAR(150),
    event_date      DATE,
    event_type      VARCHAR(50)   -- registration / exam / proposal_deadline
);

-- ---------------------------------------------------------------------
-- 3. People
-- ---------------------------------------------------------------------
CREATE TABLE students (
    student_id           VARCHAR(15) PRIMARY KEY,
    user_id              INTEGER REFERENCES users(user_id),
    first_name           VARCHAR(100) NOT NULL,
    last_name            VARCHAR(100) NOT NULL,
    email                VARCHAR(100) NOT NULL,
    phone                VARCHAR(20),
    program_id           INTEGER NOT NULL REFERENCES programs(program_id),
    curriculum_id        INTEGER REFERENCES curriculum(curriculum_id),
    admission_year       INTEGER,
    status               VARCHAR(30),   -- active / graduated / withdrawn
    english_test_type    VARCHAR(50),   -- TOEFL / IELTS / TU-GET / ...
    english_test_score   VARCHAR(20),
    english_test_date    DATE,
    qualifying_exam_status VARCHAR(30), -- not_taken / passed / failed
    qualifying_exam_date DATE,
    study_expire_date    DATE           -- วันสิ้นสุดสภาพการศึกษา
);

CREATE TABLE lecturers (
    lecturer_id       INTEGER PRIMARY KEY,
    user_id           INTEGER REFERENCES users(user_id),
    department_id     INTEGER REFERENCES departments(department_id),
    first_name        VARCHAR(100) NOT NULL,
    last_name         VARCHAR(100) NOT NULL,
    email             VARCHAR(100) NOT NULL,
    phone             VARCHAR(20),
    academic_rank     VARCHAR(50),
    highest_degree    VARCHAR(100),
    is_external       BOOLEAN DEFAULT 0,
    advisor_eligible  BOOLEAN DEFAULT 1,
    chairperson_eligible BOOLEAN DEFAULT 1
);

CREATE TABLE lecturer_expertise (
    expertise_id    INTEGER PRIMARY KEY,
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    expertise_area  VARCHAR(150)
);

CREATE TABLE lecturer_workload (
    workload_id     INTEGER PRIMARY KEY,
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    semester_id     INTEGER NOT NULL REFERENCES semester(semester_id),
    advisee_count   INTEGER,
    committee_count INTEGER
);

CREATE TABLE lecturer_availability (
    availability_id INTEGER PRIMARY KEY,
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    day_of_week     VARCHAR(10),
    start_time      TIME,
    end_time        TIME
);

CREATE TABLE external_examiners (
    external_examiner_id INTEGER PRIMARY KEY,
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100) NOT NULL,
    affiliation     VARCHAR(255),
    email           VARCHAR(100),
    phone           VARCHAR(20),
    expertise_area  VARCHAR(150),
    tax_id          VARCHAR(20),   -- สำหรับเบิกค่าตอบแทน (sensitive — ดู 21_Future_Work)
    bank_account    VARCHAR(50)    -- sensitive — ดู 21_Future_Work
);

CREATE TABLE scholarships (
    scholarship_id  INTEGER PRIMARY KEY,
    scholarship_name VARCHAR(150) NOT NULL,
    sponsor         VARCHAR(150),
    amount          DECIMAL(12,2),
    semester_id     INTEGER REFERENCES semester(semester_id)
);

CREATE TABLE scholarship_applications (
    application_id  INTEGER PRIMARY KEY,
    scholarship_id  INTEGER NOT NULL REFERENCES scholarships(scholarship_id),
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    status          VARCHAR(30),
    submitted_at    TIMESTAMP
);

CREATE TABLE course_registration (
    registration_id INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    course_id       INTEGER NOT NULL REFERENCES courses(course_id),
    semester_id     INTEGER NOT NULL REFERENCES semester(semester_id),
    grade           VARCHAR(5)
);

CREATE TABLE student_status_history (
    history_id      INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    status          VARCHAR(30) NOT NULL,
    effective_date  DATE,
    remark          VARCHAR(500)
);

CREATE TABLE gpa_record (
    gpa_id          INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    semester_id     INTEGER NOT NULL REFERENCES semester(semester_id),
    gpa             DECIMAL(3,2),
    cumulative_gpa  DECIMAL(3,2)
);

CREATE TABLE leave_of_absence (
    leave_id        INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    semester_id     INTEGER NOT NULL REFERENCES semester(semester_id),
    reason          VARCHAR(500),
    status          VARCHAR(30),
    approved_by     INTEGER REFERENCES users(user_id)
);

CREATE TABLE extension_request (
    extension_id        INTEGER PRIMARY KEY,
    student_id          VARCHAR(15) NOT NULL REFERENCES students(student_id),
    reason              VARCHAR(500),
    requested_semesters INTEGER,
    status              VARCHAR(30),
    approved_by         INTEGER REFERENCES users(user_id)
);

-- ---------------------------------------------------------------------
-- 4. Thesis Core
-- ---------------------------------------------------------------------
CREATE TABLE thesis (
    thesis_id             INTEGER PRIMARY KEY,
    student_id            VARCHAR(15) NOT NULL REFERENCES students(student_id),
    title_th              VARCHAR(500),
    title_en              VARCHAR(500),
    keywords              VARCHAR(500),
    background            TEXT,   -- ความเป็นมาและความสำคัญ
    objectives             TEXT,   -- วัตถุประสงค์การวิจัย
    research_questions     TEXT,   -- คำถามหรือสมมติฐานการวิจัย
    scope                  TEXT,   -- ขอบเขตการวิจัย
    conceptual_framework   TEXT,
    methodology            TEXT,   -- ระเบียบวิธีวิจัยเบื้องต้น
    expected_benefits      TEXT,
    -- สถานะละเอียดตาม docs/05 (แบบร่าง..เสร็จสิ้น); เก็บเป็น VARCHAR ทั่วไป
    -- validate โดย state machine ชั้น backend ไม่ใช่ DB constraint (ดู 21_Future_Work)
    status          VARCHAR(30) NOT NULL,  -- draft/proposed/approved/defense/revision/completed
    created_at      TIMESTAMP,
    updated_at      TIMESTAMP
);

CREATE TABLE thesis_title_history (
    history_id      INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    old_title_th    VARCHAR(500),
    old_title_en    VARCHAR(500),
    new_title_th    VARCHAR(500),
    new_title_en    VARCHAR(500),
    changed_by      INTEGER REFERENCES users(user_id),
    changed_at      TIMESTAMP
);

CREATE TABLE thesis_version (
    version_id      INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    version_no      INTEGER,
    file_path       VARCHAR(500),
    uploaded_at     TIMESTAMP
);

CREATE TABLE proposal (
    proposal_id     INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    submitted_at    TIMESTAMP,
    status          VARCHAR(30) NOT NULL,
    remark          VARCHAR(500)
);

CREATE TABLE proposal_revision (
    revision_id     INTEGER PRIMARY KEY,
    proposal_id     INTEGER NOT NULL REFERENCES proposal(proposal_id),
    revision_no     INTEGER,
    comment         VARCHAR(1000),
    submitted_at    TIMESTAMP
);

CREATE TABLE topic_change_request (
    request_id      INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    old_title       VARCHAR(500),
    new_title       VARCHAR(500),
    reason          VARCHAR(500),
    status          VARCHAR(30),
    requested_at    TIMESTAMP
);

CREATE TABLE thesis_revision (
    thesis_revision_id INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    revision_no     INTEGER,
    requested_by    INTEGER REFERENCES lecturers(lecturer_id),
    due_date        DATE,
    status          VARCHAR(30),
    comment         VARCHAR(1000)
);

CREATE TABLE revision_item (
    revision_item_id    INTEGER PRIMARY KEY,
    thesis_revision_id  INTEGER NOT NULL REFERENCES thesis_revision(thesis_revision_id),
    comment              VARCHAR(1000),  -- ข้อเสนอแนะจากกรรมการ
    student_response     VARCHAR(1000),  -- การแก้ไขของนักศึกษา
    page_ref             VARCHAR(100),   -- หน้า/ส่วนที่แก้ไข
    verified_by          INTEGER REFERENCES lecturers(lecturer_id),
    status                VARCHAR(30)    -- pending / revised / approved
);

CREATE TABLE thesis_grade (
    grade_id        INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    grade           VARCHAR(10),
    graded_by       INTEGER REFERENCES lecturers(lecturer_id),
    graded_at       TIMESTAMP
);

CREATE TABLE thesis_evaluation_criteria (
    criteria_id     INTEGER PRIMARY KEY,
    criteria_name   VARCHAR(150) NOT NULL,
    max_score       DECIMAL(5,2),
    category        VARCHAR(50)   -- proposal / final_defense
);

CREATE TABLE similarity_check (
    check_id            INTEGER PRIMARY KEY,
    thesis_id           INTEGER NOT NULL REFERENCES thesis(thesis_id),
    version_id          INTEGER REFERENCES thesis_version(version_id),
    similarity_percent  DECIMAL(5,2),
    checked_at          TIMESTAMP,
    report_path         VARCHAR(500)
);

CREATE TABLE progress_report (
    progress_report_id     INTEGER PRIMARY KEY,
    thesis_id               INTEGER NOT NULL REFERENCES thesis(thesis_id),
    report_period            VARCHAR(30),   -- เช่น "2026-Q1"
    progress_percent         DECIMAL(5,2),
    plan_summary              TEXT,
    advisor_meeting_date      DATE,
    advisor_comment           TEXT,
    ethics_status             VARCHAR(30),
    data_collection_status    VARCHAR(30),
    data_analysis_status      VARCHAR(30),
    writing_status            VARCHAR(30),
    risk_note                 TEXT,          -- ความเสี่ยงที่จะเกินระยะเวลาการศึกษา
    submitted_at              TIMESTAMP
);

CREATE TABLE eligibility_rule (
    rule_id         INTEGER PRIMARY KEY,
    program_id      INTEGER NOT NULL REFERENCES programs(program_id),
    rule_type       VARCHAR(50) NOT NULL,   -- proposal_defense / final_defense / advisor_appointment / committee_appointment
    rule_key        VARCHAR(100) NOT NULL,  -- min_credits / min_gpa / requires_qualifying_exam / min_committee_external ...
    rule_value      VARCHAR(255) NOT NULL,
    description     VARCHAR(500)
);

CREATE TABLE eligibility_check_log (
    check_id        INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    thesis_id       INTEGER REFERENCES thesis(thesis_id),
    check_type      VARCHAR(50) NOT NULL,
    is_eligible     BOOLEAN NOT NULL,
    failed_reasons  TEXT,   -- เหตุผลที่อ่านออกได้ทันที ไม่ใช่แค่ "ไม่ผ่านเงื่อนไข"
    checked_at      TIMESTAMP
);

-- ---------------------------------------------------------------------
-- 5. Meeting, Room & Exam
-- ---------------------------------------------------------------------
CREATE TABLE room (
    room_id         INTEGER PRIMARY KEY,
    room_name       VARCHAR(100) NOT NULL,
    building        VARCHAR(100),
    capacity        INTEGER
);

CREATE TABLE equipment (
    equipment_id    INTEGER PRIMARY KEY,
    equipment_name  VARCHAR(100) NOT NULL,
    is_available    BOOLEAN DEFAULT 1
);

CREATE TABLE meeting (
    meeting_id          INTEGER PRIMARY KEY,
    thesis_id           INTEGER NOT NULL REFERENCES thesis(thesis_id),
    meeting_type        VARCHAR(30),  -- proposal_defense / final_defense
    scheduled_at        TIMESTAMP,
    location            VARCHAR(255),
    exam_format         VARCHAR(20),  -- onsite / online / hybrid
    online_link         VARCHAR(500),
    proctor_id          INTEGER REFERENCES lecturers(lecturer_id),  -- ผู้ควบคุมห้องสอบ
    document_due_date   DATE,          -- วันครบกำหนดส่งเอกสารให้กรรมการ
    status               VARCHAR(30)
);

CREATE TABLE meeting_attendee (
    attendee_id     INTEGER PRIMARY KEY,
    meeting_id      INTEGER NOT NULL REFERENCES meeting(meeting_id),
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    attendance_status VARCHAR(30)
);

CREATE TABLE meeting_minutes (
    minutes_id      INTEGER PRIMARY KEY,
    meeting_id      INTEGER NOT NULL REFERENCES meeting(meeting_id),
    content         TEXT,
    recorded_by     INTEGER REFERENCES users(user_id),
    recorded_at     TIMESTAMP
);

CREATE TABLE agenda (
    agenda_id       INTEGER PRIMARY KEY,
    meeting_id      INTEGER NOT NULL REFERENCES meeting(meeting_id),
    sequence_no     INTEGER,
    topic           VARCHAR(255)
);

CREATE TABLE room_booking (
    booking_id      INTEGER PRIMARY KEY,
    room_id         INTEGER NOT NULL REFERENCES room(room_id),
    meeting_id      INTEGER NOT NULL REFERENCES meeting(meeting_id),
    booked_at       TIMESTAMP
);

CREATE TABLE equipment_booking (
    booking_id      INTEGER PRIMARY KEY,
    equipment_id    INTEGER NOT NULL REFERENCES equipment(equipment_id),
    meeting_id      INTEGER NOT NULL REFERENCES meeting(meeting_id),
    booked_at       TIMESTAMP
);

CREATE TABLE exam (
    exam_id         INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    meeting_id      INTEGER REFERENCES meeting(meeting_id),
    exam_type       VARCHAR(30),
    exam_date       DATE
);

CREATE TABLE exam_result (
    exam_result_id  INTEGER PRIMARY KEY,
    exam_id         INTEGER NOT NULL REFERENCES exam(exam_id),
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    result          VARCHAR(30),  -- pass / fail / revision_required
    score           DECIMAL(5,2),
    comment         VARCHAR(1000)
);

CREATE TABLE thesis_evaluation_score (
    score_id        INTEGER PRIMARY KEY,
    exam_result_id  INTEGER NOT NULL REFERENCES exam_result(exam_result_id),
    criteria_id     INTEGER NOT NULL REFERENCES thesis_evaluation_criteria(criteria_id),
    score           DECIMAL(5,2),
    scorer_id       INTEGER REFERENCES lecturers(lecturer_id)
);

-- ---------------------------------------------------------------------
-- 6. Advisor & Committee
-- ---------------------------------------------------------------------
CREATE TABLE advisor (
    advisor_id      INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    advisor_role    VARCHAR(30),  -- main / co-advisor
    appointed_at    TIMESTAMP
);

CREATE TABLE advisor_history (
    history_id      INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    action          VARCHAR(30),  -- assigned / removed / changed
    effective_date  DATE,
    remark          VARCHAR(500)
);

CREATE TABLE committee (
    committee_id    INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    committee_role  VARCHAR(30),  -- chair / member / external
    appointed_at    TIMESTAMP
);

CREATE TABLE committee_history (
    history_id      INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    action          VARCHAR(30),
    effective_date  DATE,
    remark          VARCHAR(500)
);

CREATE TABLE exam_committee (
    exam_committee_id INTEGER PRIMARY KEY,
    exam_id         INTEGER NOT NULL REFERENCES exam(exam_id),
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    role            VARCHAR(30)
);

CREATE TABLE external_examiner_assignment (
    assignment_id           INTEGER PRIMARY KEY,
    thesis_id               INTEGER NOT NULL REFERENCES thesis(thesis_id),
    external_examiner_id    INTEGER NOT NULL REFERENCES external_examiners(external_examiner_id),
    meeting_id              INTEGER REFERENCES meeting(meeting_id),
    role                    VARCHAR(30)
);

-- ---------------------------------------------------------------------
-- 7. Document & Notification
-- ---------------------------------------------------------------------
CREATE TABLE document_type (
    document_type_id INTEGER PRIMARY KEY,
    type_name       VARCHAR(100) NOT NULL,
    description     VARCHAR(255)
);

CREATE TABLE document (
    document_id      INTEGER PRIMARY KEY,
    thesis_id        INTEGER REFERENCES thesis(thesis_id),
    document_type_id INTEGER REFERENCES document_type(document_type_id),
    document_no      VARCHAR(50),    -- เลขที่เอกสารอัตโนมัติ (คำสั่ง/หนังสือ)
    file_path        VARCHAR(500),
    qr_code_data     VARCHAR(500),   -- payload สำหรับ QR ตรวจสอบเอกสาร
    is_signed        BOOLEAN DEFAULT 0,
    signed_file_path VARCHAR(500),   -- ฉบับลงนาม แยกจากฉบับร่าง (file_path)
    uploaded_by      INTEGER REFERENCES users(user_id),
    uploaded_at      TIMESTAMP,
    issued_at        TIMESTAMP
);

CREATE TABLE document_version (
    document_version_id INTEGER PRIMARY KEY,
    document_id     INTEGER NOT NULL REFERENCES document(document_id),
    version_no      INTEGER,
    file_path       VARCHAR(500),
    uploaded_at     TIMESTAMP
);

CREATE TABLE file_attachment (
    file_attachment_id INTEGER PRIMARY KEY,
    related_table   VARCHAR(50),
    related_id      VARCHAR(50),
    file_path       VARCHAR(500),
    uploaded_by     INTEGER REFERENCES users(user_id),
    uploaded_at     TIMESTAMP
);

CREATE TABLE notification (
    notification_id INTEGER PRIMARY KEY,
    user_id         INTEGER NOT NULL REFERENCES users(user_id),
    template_id     INTEGER REFERENCES notification_template(template_id),
    message         VARCHAR(500),
    is_read         BOOLEAN DEFAULT 0,
    created_at      TIMESTAMP
);

CREATE TABLE notification_channel (
    channel_id      INTEGER PRIMARY KEY,
    channel_name    VARCHAR(30) NOT NULL,  -- email / sms / inapp
    description     VARCHAR(255)
);

CREATE TABLE email_log (
    log_id          INTEGER PRIMARY KEY,
    notification_id INTEGER REFERENCES notification(notification_id),
    recipient_email VARCHAR(100),
    status          VARCHAR(30),
    sent_at         TIMESTAMP
);

CREATE TABLE sms_log (
    log_id          INTEGER PRIMARY KEY,
    notification_id INTEGER REFERENCES notification(notification_id),
    recipient_phone VARCHAR(20),
    status          VARCHAR(30),
    sent_at         TIMESTAMP
);

-- ---------------------------------------------------------------------
-- 8. Workflow & Approval
-- ---------------------------------------------------------------------
CREATE TABLE workflow (
    workflow_id     INTEGER PRIMARY KEY,
    workflow_name   VARCHAR(100) NOT NULL,
    description     VARCHAR(255)
);

CREATE TABLE workflow_step (
    step_id         INTEGER PRIMARY KEY,
    workflow_id     INTEGER NOT NULL REFERENCES workflow(workflow_id),
    step_no         INTEGER NOT NULL,
    step_name       VARCHAR(150),
    approver_role_id INTEGER REFERENCES roles(role_id)
);

CREATE TABLE workflow_instance (
    instance_id     INTEGER PRIMARY KEY,
    workflow_id     INTEGER NOT NULL REFERENCES workflow(workflow_id),
    thesis_id       INTEGER REFERENCES thesis(thesis_id),
    current_step_id INTEGER REFERENCES workflow_step(step_id),
    status          VARCHAR(30),
    started_at      TIMESTAMP
);

CREATE TABLE approval (
    approval_id     INTEGER PRIMARY KEY,
    workflow_id     INTEGER NOT NULL REFERENCES workflow(workflow_id),
    thesis_id       INTEGER REFERENCES thesis(thesis_id),
    approver_id     INTEGER NOT NULL REFERENCES users(user_id),
    step_no         INTEGER,
    status          VARCHAR(30),  -- pending / approved / rejected
    decided_at      TIMESTAMP,
    remark          VARCHAR(500)
);

CREATE TABLE approval_history (
    history_id      INTEGER PRIMARY KEY,
    approval_id     INTEGER NOT NULL REFERENCES approval(approval_id),
    previous_status VARCHAR(30),
    new_status      VARCHAR(30),
    changed_by      INTEGER REFERENCES users(user_id),
    changed_at      TIMESTAMP
);

CREATE TABLE signature (
    signature_id    INTEGER PRIMARY KEY,
    approval_id     INTEGER NOT NULL REFERENCES approval(approval_id),
    signer_id       INTEGER NOT NULL REFERENCES users(user_id),
    signed_at       TIMESTAMP,
    signature_data  VARCHAR(500)
);

-- ---------------------------------------------------------------------
-- 9. Publication & Ethics
-- ---------------------------------------------------------------------
CREATE TABLE publication_type (
    publication_type_id INTEGER PRIMARY KEY,
    type_name       VARCHAR(50) NOT NULL   -- journal / conference / book_chapter
);

CREATE TABLE publication (
    publication_id       INTEGER PRIMARY KEY,
    thesis_id            INTEGER NOT NULL REFERENCES thesis(thesis_id),
    publication_type_id  INTEGER REFERENCES publication_type(publication_type_id),
    title                 VARCHAR(500),
    venue_name             VARCHAR(255),  -- ชื่อวารสารหรือการประชุม
    indexed_database       VARCHAR(100),  -- ฐานข้อมูลที่วารสารอยู่ (Scopus/WoS/TCI ...)
    doi                     VARCHAR(100),
    submitted_at            DATE,
    accepted_at             DATE,
    published_at            DATE,
    status                  VARCHAR(30),   -- submitted / under_review / accepted / published
    evidence_file_path      VARCHAR(500),  -- หลักฐานการตอบรับ
    reference_url           VARCHAR(500)
);

CREATE TABLE publication_author (
    author_id       INTEGER PRIMARY KEY,
    publication_id  INTEGER NOT NULL REFERENCES publication(publication_id),
    author_name     VARCHAR(150),
    author_order    INTEGER
);

CREATE TABLE ethics_committee (
    committee_member_id INTEGER PRIMARY KEY,
    lecturer_id     INTEGER NOT NULL REFERENCES lecturers(lecturer_id),
    role            VARCHAR(50)
);

CREATE TABLE ethics (
    ethics_id       INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    certificate_no  VARCHAR(100),
    approved_at     DATE,
    expiry_date     DATE
);

CREATE TABLE ethics_review (
    review_id       INTEGER PRIMARY KEY,
    ethics_id       INTEGER NOT NULL REFERENCES ethics(ethics_id),
    reviewer_id     INTEGER NOT NULL REFERENCES ethics_committee(committee_member_id),
    review_result   VARCHAR(30),
    reviewed_at     TIMESTAMP,
    comment         VARCHAR(1000)
);

-- ---------------------------------------------------------------------
-- 10. Financial
-- ---------------------------------------------------------------------
CREATE TABLE fee (
    fee_id          INTEGER PRIMARY KEY,
    fee_name        VARCHAR(150) NOT NULL,
    amount          DECIMAL(12,2),
    applicable_program_id INTEGER REFERENCES programs(program_id)
);

CREATE TABLE fee_payment (
    payment_id      INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    fee_id          INTEGER NOT NULL REFERENCES fee(fee_id),
    amount_paid     DECIMAL(12,2),
    paid_at         TIMESTAMP,
    payment_method  VARCHAR(30)
);

CREATE TABLE invoice (
    invoice_id      INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    fee_id          INTEGER NOT NULL REFERENCES fee(fee_id),
    invoice_no      VARCHAR(50),
    issued_at       TIMESTAMP,
    due_date        DATE,
    status          VARCHAR(30)
);

-- ---------------------------------------------------------------------
-- 11. Graduation
-- ---------------------------------------------------------------------
CREATE TABLE graduation_request (
    request_id      INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    requested_at    TIMESTAMP,
    status          VARCHAR(30)
);

CREATE TABLE graduation_approval (
    approval_id     INTEGER PRIMARY KEY,
    graduation_request_id INTEGER NOT NULL REFERENCES graduation_request(request_id),
    approver_id     INTEGER NOT NULL REFERENCES users(user_id),
    decision        VARCHAR(30),
    decided_at      TIMESTAMP
);

CREATE TABLE degree_certificate (
    certificate_id  INTEGER PRIMARY KEY,
    student_id      VARCHAR(15) NOT NULL REFERENCES students(student_id),
    certificate_no  VARCHAR(50),
    issued_date     DATE,
    degree_conferred VARCHAR(150)
);

CREATE TABLE convocation (
    convocation_id  INTEGER PRIMARY KEY,
    ceremony_date   DATE,
    location        VARCHAR(255),
    academic_year   INTEGER
);

CREATE TABLE library_submission (
    submission_id   INTEGER PRIMARY KEY,
    thesis_id       INTEGER NOT NULL REFERENCES thesis(thesis_id),
    submitted_at    TIMESTAMP,
    call_number     VARCHAR(50),
    status          VARCHAR(30)
);

-- ---------------------------------------------------------------------
-- 12. Reporting
-- ---------------------------------------------------------------------
CREATE TABLE report_template (
    template_id     INTEGER PRIMARY KEY,
    report_name     VARCHAR(150) NOT NULL,
    report_type     VARCHAR(50),
    query_definition TEXT
);

CREATE TABLE report_log (
    log_id          INTEGER PRIMARY KEY,
    report_template_id INTEGER NOT NULL REFERENCES report_template(template_id),
    generated_by    INTEGER REFERENCES users(user_id),
    generated_at    TIMESTAMP,
    file_path       VARCHAR(500),
    parameters      TEXT
);
