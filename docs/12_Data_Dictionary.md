# บทที่ 12: Data Dictionary

**สถิติจริง**: 92 ตาราง, 521 fields รวมทั้งหมด (ตรวจสอบผ่าน SQLite และ pytest แล้ว — ดู `backend/tests/`)

**Auto-generated จาก `backend/app/models/` โดย `backend/generate_data_dictionary.py`** — รันสคริปต์นี้ใหม่ทุกครั้งที่ model เปลี่ยน เพื่อไม่ให้เอกสารหลุด sync จากโค้ดจริง

## 1. Access Control & System

### `roles` (Role)

| Field | Type / Constraint |
|---|---|
| role_id | INTEGER, PK |
| role_name | VARCHAR(50), NOT NULL |
| description | VARCHAR(255) |

### `permissions` (Permission)

| Field | Type / Constraint |
|---|---|
| permission_id | INTEGER, PK |
| permission_name | VARCHAR(100), NOT NULL |
| description | VARCHAR(255) |

### `role_permissions` (RolePermission)

| Field | Type / Constraint |
|---|---|
| role_id | INTEGER, PK, FK → roles.role_id |
| permission_id | INTEGER, PK, FK → permissions.permission_id |

### `users` (User)

| Field | Type / Constraint |
|---|---|
| user_id | INTEGER, PK |
| username | VARCHAR(50), NOT NULL |
| email | VARCHAR(100), NOT NULL |
| password_hash | VARCHAR(255), NOT NULL |
| role_id | INTEGER, FK → roles.role_id, NOT NULL |
| is_active | BOOLEAN, NOT NULL |
| created_at | DATETIME |
| updated_at | DATETIME |

### `user_session` (UserSession)

| Field | Type / Constraint |
|---|---|
| session_id | INTEGER, PK |
| user_id | INTEGER, FK → users.user_id, NOT NULL |
| token | VARCHAR(500), NOT NULL |
| ip_address | VARCHAR(45) |
| user_agent | VARCHAR(255) |
| created_at | DATETIME |
| expires_at | DATETIME |

### `system_setting` (SystemSetting)

| Field | Type / Constraint |
|---|---|
| setting_key | VARCHAR(100), PK |
| setting_value | VARCHAR(500) |
| description | VARCHAR(255) |
| updated_at | DATETIME |

### `announcement` (Announcement)

| Field | Type / Constraint |
|---|---|
| announcement_id | INTEGER, PK |
| title | VARCHAR(255), NOT NULL |
| content | TEXT |
| target_role_id | INTEGER, FK → roles.role_id |
| published_by | INTEGER, FK → users.user_id |
| published_at | DATETIME |
| expires_at | DATETIME |

### `faq` (Faq)

| Field | Type / Constraint |
|---|---|
| faq_id | INTEGER, PK |
| question | VARCHAR(500), NOT NULL |
| answer | TEXT |
| category | VARCHAR(100) |
| sort_order | INTEGER |

### `notification_template` (NotificationTemplate)

| Field | Type / Constraint |
|---|---|
| template_id | INTEGER, PK |
| template_code | VARCHAR(50), NOT NULL |
| subject | VARCHAR(255) |
| body | TEXT |
| channel | VARCHAR(30) |

### `audit_log` (AuditLog)

| Field | Type / Constraint |
|---|---|
| audit_id | INTEGER, PK |
| user_id | INTEGER, FK → users.user_id |
| action | VARCHAR(100), NOT NULL |
| table_name | VARCHAR(100) |
| record_id | VARCHAR(50) |
| old_value | TEXT |
| new_value | TEXT |
| created_at | DATETIME |

### `role_delegation` (RoleDelegation)

| Field | Type / Constraint |
|---|---|
| delegation_id | INTEGER, PK |
| delegator_user_id | INTEGER, FK → users.user_id, NOT NULL |
| delegate_user_id | INTEGER, FK → users.user_id, NOT NULL |
| role_id | INTEGER, FK → roles.role_id, NOT NULL |
| start_date | DATE, NOT NULL |
| end_date | DATE, NOT NULL |
| reason | VARCHAR(500) |
| is_active | BOOLEAN |

## 2. Academic Structure

### `faculties` (Faculty)

| Field | Type / Constraint |
|---|---|
| faculty_id | INTEGER, PK |
| faculty_name | VARCHAR(150), NOT NULL |

### `departments` (Department)

| Field | Type / Constraint |
|---|---|
| department_id | INTEGER, PK |
| faculty_id | INTEGER, FK → faculties.faculty_id, NOT NULL |
| department_name | VARCHAR(150), NOT NULL |

### `programs` (Program)

| Field | Type / Constraint |
|---|---|
| program_id | INTEGER, PK |
| department_id | INTEGER, FK → departments.department_id |
| program_name | VARCHAR(150), NOT NULL |
| degree_level | VARCHAR(50) |

### `curriculum` (Curriculum)

| Field | Type / Constraint |
|---|---|
| curriculum_id | INTEGER, PK |
| program_id | INTEGER, FK → programs.program_id, NOT NULL |
| curriculum_name | VARCHAR(150), NOT NULL |
| effective_year | INTEGER |

### `courses` (Course)

| Field | Type / Constraint |
|---|---|
| course_id | INTEGER, PK |
| curriculum_id | INTEGER, FK → curriculum.curriculum_id, NOT NULL |
| course_code | VARCHAR(20), NOT NULL |
| course_name | VARCHAR(150), NOT NULL |
| credits | INTEGER |

### `semester` (Semester)

| Field | Type / Constraint |
|---|---|
| semester_id | INTEGER, PK |
| academic_year | INTEGER, NOT NULL |
| term | INTEGER, NOT NULL |
| start_date | DATE |
| end_date | DATE |

### `academic_calendar` (AcademicCalendar)

| Field | Type / Constraint |
|---|---|
| calendar_id | INTEGER, PK |
| semester_id | INTEGER, FK → semester.semester_id, NOT NULL |
| event_name | VARCHAR(150) |
| event_date | DATE |
| event_type | VARCHAR(50) |

## 3. People

### `students` (Student)

| Field | Type / Constraint |
|---|---|
| student_id | VARCHAR(15), PK |
| user_id | INTEGER, FK → users.user_id |
| first_name | VARCHAR(100), NOT NULL |
| last_name | VARCHAR(100), NOT NULL |
| email | VARCHAR(100), NOT NULL |
| program_id | INTEGER, FK → programs.program_id, NOT NULL |
| phone | VARCHAR(20) |
| curriculum_id | INTEGER, FK → curriculum.curriculum_id |
| admission_year | INTEGER |
| status | VARCHAR(30) |
| english_test_type | VARCHAR(50) |
| english_test_score | VARCHAR(20) |
| english_test_date | DATE |
| qualifying_exam_status | VARCHAR(30) |
| qualifying_exam_date | DATE |
| study_expire_date | DATE |

### `lecturers` (Lecturer)

| Field | Type / Constraint |
|---|---|
| lecturer_id | INTEGER, PK |
| user_id | INTEGER, FK → users.user_id |
| department_id | INTEGER, FK → departments.department_id |
| first_name | VARCHAR(100), NOT NULL |
| last_name | VARCHAR(100), NOT NULL |
| email | VARCHAR(100), NOT NULL |
| phone | VARCHAR(20) |
| academic_rank | VARCHAR(50) |
| highest_degree | VARCHAR(100) |
| is_external | BOOLEAN |
| advisor_eligible | BOOLEAN |
| chairperson_eligible | BOOLEAN |

### `lecturer_expertise` (LecturerExpertise)

| Field | Type / Constraint |
|---|---|
| expertise_id | INTEGER, PK |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| expertise_area | VARCHAR(150) |

### `lecturer_workload` (LecturerWorkload)

| Field | Type / Constraint |
|---|---|
| workload_id | INTEGER, PK |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| semester_id | INTEGER, FK → semester.semester_id, NOT NULL |
| advisee_count | INTEGER |
| committee_count | INTEGER |

### `lecturer_availability` (LecturerAvailability)

| Field | Type / Constraint |
|---|---|
| availability_id | INTEGER, PK |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| day_of_week | VARCHAR(10) |
| start_time | TIME |
| end_time | TIME |

### `external_examiners` (ExternalExaminer)

| Field | Type / Constraint |
|---|---|
| external_examiner_id | INTEGER, PK |
| first_name | VARCHAR(100), NOT NULL |
| last_name | VARCHAR(100), NOT NULL |
| affiliation | VARCHAR(255) |
| email | VARCHAR(100) |
| phone | VARCHAR(20) |
| expertise_area | VARCHAR(150) |
| tax_id | VARCHAR(20) |
| bank_account | VARCHAR(50) |

### `scholarships` (Scholarship)

| Field | Type / Constraint |
|---|---|
| scholarship_id | INTEGER, PK |
| scholarship_name | VARCHAR(150), NOT NULL |
| sponsor | VARCHAR(150) |
| amount | NUMERIC(12, 2) |
| semester_id | INTEGER, FK → semester.semester_id |

### `scholarship_applications` (ScholarshipApplication)

| Field | Type / Constraint |
|---|---|
| application_id | INTEGER, PK |
| scholarship_id | INTEGER, FK → scholarships.scholarship_id, NOT NULL |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| status | VARCHAR(30) |
| submitted_at | DATETIME |

### `course_registration` (CourseRegistration)

| Field | Type / Constraint |
|---|---|
| registration_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| course_id | INTEGER, FK → courses.course_id, NOT NULL |
| semester_id | INTEGER, FK → semester.semester_id, NOT NULL |
| grade | VARCHAR(5) |

### `student_status_history` (StudentStatusHistory)

| Field | Type / Constraint |
|---|---|
| history_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| status | VARCHAR(30), NOT NULL |
| effective_date | DATE |
| remark | VARCHAR(500) |

### `gpa_record` (GpaRecord)

| Field | Type / Constraint |
|---|---|
| gpa_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| semester_id | INTEGER, FK → semester.semester_id, NOT NULL |
| gpa | NUMERIC(3, 2) |
| cumulative_gpa | NUMERIC(3, 2) |

### `leave_of_absence` (LeaveOfAbsence)

| Field | Type / Constraint |
|---|---|
| leave_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| semester_id | INTEGER, FK → semester.semester_id, NOT NULL |
| reason | VARCHAR(500) |
| status | VARCHAR(30) |
| approved_by | INTEGER, FK → users.user_id |

### `extension_request` (ExtensionRequest)

| Field | Type / Constraint |
|---|---|
| extension_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| reason | VARCHAR(500) |
| requested_semesters | INTEGER |
| status | VARCHAR(30) |
| approved_by | INTEGER, FK → users.user_id |

## 4. Thesis Core

### `thesis` (Thesis)

| Field | Type / Constraint |
|---|---|
| thesis_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| title_th | VARCHAR(500) |
| title_en | VARCHAR(500) |
| keywords | VARCHAR(500) |
| background | TEXT |
| objectives | TEXT |
| research_questions | TEXT |
| scope | TEXT |
| conceptual_framework | TEXT |
| methodology | TEXT |
| expected_benefits | TEXT |
| status | VARCHAR(30), NOT NULL |
| created_at | DATETIME |
| updated_at | DATETIME |

### `thesis_title_history` (ThesisTitleHistory)

| Field | Type / Constraint |
|---|---|
| history_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| old_title_th | VARCHAR(500) |
| old_title_en | VARCHAR(500) |
| new_title_th | VARCHAR(500) |
| new_title_en | VARCHAR(500) |
| changed_by | INTEGER, FK → users.user_id |
| changed_at | DATETIME |

### `thesis_version` (ThesisVersion)

| Field | Type / Constraint |
|---|---|
| version_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| version_no | INTEGER |
| file_path | VARCHAR(500) |
| uploaded_at | DATETIME |

### `proposal` (Proposal)

| Field | Type / Constraint |
|---|---|
| proposal_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| submitted_at | DATETIME |
| status | VARCHAR(30), NOT NULL |
| remark | VARCHAR(500) |

### `proposal_revision` (ProposalRevision)

| Field | Type / Constraint |
|---|---|
| revision_id | INTEGER, PK |
| proposal_id | INTEGER, FK → proposal.proposal_id, NOT NULL |
| revision_no | INTEGER |
| comment | VARCHAR(1000) |
| submitted_at | DATETIME |

### `topic_change_request` (TopicChangeRequest)

| Field | Type / Constraint |
|---|---|
| request_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| old_title | VARCHAR(500) |
| new_title | VARCHAR(500) |
| reason | VARCHAR(500) |
| status | VARCHAR(30) |
| requested_at | DATETIME |

### `thesis_revision` (ThesisRevision)

| Field | Type / Constraint |
|---|---|
| thesis_revision_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| revision_no | INTEGER |
| requested_by | INTEGER, FK → lecturers.lecturer_id |
| due_date | DATE |
| status | VARCHAR(30) |
| comment | VARCHAR(1000) |

### `revision_item` (RevisionItem)

| Field | Type / Constraint |
|---|---|
| revision_item_id | INTEGER, PK |
| thesis_revision_id | INTEGER, FK → thesis_revision.thesis_revision_id, NOT NULL |
| comment | VARCHAR(1000) |
| student_response | VARCHAR(1000) |
| page_ref | VARCHAR(100) |
| verified_by | INTEGER, FK → lecturers.lecturer_id |
| status | VARCHAR(30) |

### `thesis_grade` (ThesisGrade)

| Field | Type / Constraint |
|---|---|
| grade_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| grade | VARCHAR(10) |
| graded_by | INTEGER, FK → lecturers.lecturer_id |
| graded_at | DATETIME |

### `thesis_evaluation_criteria` (ThesisEvaluationCriteria)

| Field | Type / Constraint |
|---|---|
| criteria_id | INTEGER, PK |
| criteria_name | VARCHAR(150), NOT NULL |
| max_score | NUMERIC(5, 2) |
| category | VARCHAR(50) |

### `similarity_check` (SimilarityCheck)

| Field | Type / Constraint |
|---|---|
| check_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| version_id | INTEGER, FK → thesis_version.version_id |
| similarity_percent | NUMERIC(5, 2) |
| checked_at | DATETIME |
| report_path | VARCHAR(500) |

### `progress_report` (ProgressReport)

| Field | Type / Constraint |
|---|---|
| progress_report_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| report_period | VARCHAR(30) |
| progress_percent | NUMERIC(5, 2) |
| plan_summary | TEXT |
| advisor_meeting_date | DATE |
| advisor_comment | TEXT |
| ethics_status | VARCHAR(30) |
| data_collection_status | VARCHAR(30) |
| data_analysis_status | VARCHAR(30) |
| writing_status | VARCHAR(30) |
| risk_note | TEXT |
| submitted_at | DATETIME |

### `eligibility_rule` (EligibilityRule)

| Field | Type / Constraint |
|---|---|
| rule_id | INTEGER, PK |
| program_id | INTEGER, FK → programs.program_id, NOT NULL |
| rule_type | VARCHAR(50), NOT NULL |
| rule_key | VARCHAR(100), NOT NULL |
| rule_value | VARCHAR(255), NOT NULL |
| description | VARCHAR(500) |

### `eligibility_check_log` (EligibilityCheckLog)

| Field | Type / Constraint |
|---|---|
| check_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| thesis_id | INTEGER, FK → thesis.thesis_id |
| check_type | VARCHAR(50), NOT NULL |
| is_eligible | BOOLEAN, NOT NULL |
| failed_reasons | TEXT |
| checked_at | DATETIME |

## 5. Meeting, Room & Exam

### `room` (Room)

| Field | Type / Constraint |
|---|---|
| room_id | INTEGER, PK |
| room_name | VARCHAR(100), NOT NULL |
| building | VARCHAR(100) |
| capacity | INTEGER |

### `equipment` (Equipment)

| Field | Type / Constraint |
|---|---|
| equipment_id | INTEGER, PK |
| equipment_name | VARCHAR(100), NOT NULL |
| is_available | BOOLEAN |

### `meeting` (Meeting)

| Field | Type / Constraint |
|---|---|
| meeting_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| meeting_type | VARCHAR(30) |
| scheduled_at | DATETIME |
| location | VARCHAR(255) |
| exam_format | VARCHAR(20) |
| online_link | VARCHAR(500) |
| proctor_id | INTEGER, FK → lecturers.lecturer_id |
| document_due_date | DATE |
| status | VARCHAR(30) |

### `meeting_attendee` (MeetingAttendee)

| Field | Type / Constraint |
|---|---|
| attendee_id | INTEGER, PK |
| meeting_id | INTEGER, FK → meeting.meeting_id, NOT NULL |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| attendance_status | VARCHAR(30) |

### `meeting_minutes` (MeetingMinutes)

| Field | Type / Constraint |
|---|---|
| minutes_id | INTEGER, PK |
| meeting_id | INTEGER, FK → meeting.meeting_id, NOT NULL |
| content | TEXT |
| recorded_by | INTEGER, FK → users.user_id |
| recorded_at | DATETIME |

### `agenda` (Agenda)

| Field | Type / Constraint |
|---|---|
| agenda_id | INTEGER, PK |
| meeting_id | INTEGER, FK → meeting.meeting_id, NOT NULL |
| sequence_no | INTEGER |
| topic | VARCHAR(255) |

### `room_booking` (RoomBooking)

| Field | Type / Constraint |
|---|---|
| booking_id | INTEGER, PK |
| room_id | INTEGER, FK → room.room_id, NOT NULL |
| meeting_id | INTEGER, FK → meeting.meeting_id, NOT NULL |
| booked_at | DATETIME |

### `equipment_booking` (EquipmentBooking)

| Field | Type / Constraint |
|---|---|
| booking_id | INTEGER, PK |
| equipment_id | INTEGER, FK → equipment.equipment_id, NOT NULL |
| meeting_id | INTEGER, FK → meeting.meeting_id, NOT NULL |
| booked_at | DATETIME |

### `exam` (Exam)

| Field | Type / Constraint |
|---|---|
| exam_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| meeting_id | INTEGER, FK → meeting.meeting_id |
| exam_type | VARCHAR(30) |
| exam_date | DATE |

### `exam_result` (ExamResult)

| Field | Type / Constraint |
|---|---|
| exam_result_id | INTEGER, PK |
| exam_id | INTEGER, FK → exam.exam_id, NOT NULL |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| result | VARCHAR(30) |
| score | NUMERIC(5, 2) |
| comment | VARCHAR(1000) |

### `thesis_evaluation_score` (ThesisEvaluationScore)

| Field | Type / Constraint |
|---|---|
| score_id | INTEGER, PK |
| exam_result_id | INTEGER, FK → exam_result.exam_result_id, NOT NULL |
| criteria_id | INTEGER, FK → thesis_evaluation_criteria.criteria_id, NOT NULL |
| score | NUMERIC(5, 2) |
| scorer_id | INTEGER, FK → lecturers.lecturer_id |

## 6. Advisor & Committee

### `advisor` (Advisor)

| Field | Type / Constraint |
|---|---|
| advisor_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| advisor_role | VARCHAR(30) |
| appointed_at | DATETIME |

### `advisor_history` (AdvisorHistory)

| Field | Type / Constraint |
|---|---|
| history_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| action | VARCHAR(30) |
| effective_date | DATE |
| remark | VARCHAR(500) |

### `committee` (Committee)

| Field | Type / Constraint |
|---|---|
| committee_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| committee_role | VARCHAR(30) |
| appointed_at | DATETIME |

### `committee_history` (CommitteeHistory)

| Field | Type / Constraint |
|---|---|
| history_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| action | VARCHAR(30) |
| effective_date | DATE |
| remark | VARCHAR(500) |

### `exam_committee` (ExamCommittee)

| Field | Type / Constraint |
|---|---|
| exam_committee_id | INTEGER, PK |
| exam_id | INTEGER, FK → exam.exam_id, NOT NULL |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| role | VARCHAR(30) |

### `external_examiner_assignment` (ExternalExaminerAssignment)

| Field | Type / Constraint |
|---|---|
| assignment_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| external_examiner_id | INTEGER, FK → external_examiners.external_examiner_id, NOT NULL |
| meeting_id | INTEGER, FK → meeting.meeting_id |
| role | VARCHAR(30) |

## 7. Document & Notification

### `document_type` (DocumentType)

| Field | Type / Constraint |
|---|---|
| document_type_id | INTEGER, PK |
| type_name | VARCHAR(100), NOT NULL |
| description | VARCHAR(255) |

### `document` (Document)

| Field | Type / Constraint |
|---|---|
| document_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id |
| document_type_id | INTEGER, FK → document_type.document_type_id |
| document_no | VARCHAR(50) |
| file_path | VARCHAR(500) |
| qr_code_data | VARCHAR(500) |
| is_signed | BOOLEAN |
| signed_file_path | VARCHAR(500) |
| uploaded_by | INTEGER, FK → users.user_id |
| uploaded_at | DATETIME |
| issued_at | DATETIME |

### `document_version` (DocumentVersion)

| Field | Type / Constraint |
|---|---|
| document_version_id | INTEGER, PK |
| document_id | INTEGER, FK → document.document_id, NOT NULL |
| version_no | INTEGER |
| file_path | VARCHAR(500) |
| uploaded_at | DATETIME |

### `file_attachment` (FileAttachment)

| Field | Type / Constraint |
|---|---|
| file_attachment_id | INTEGER, PK |
| related_table | VARCHAR(50) |
| related_id | VARCHAR(50) |
| file_path | VARCHAR(500) |
| uploaded_by | INTEGER, FK → users.user_id |
| uploaded_at | DATETIME |

### `notification` (Notification)

| Field | Type / Constraint |
|---|---|
| notification_id | INTEGER, PK |
| user_id | INTEGER, FK → users.user_id, NOT NULL |
| template_id | INTEGER, FK → notification_template.template_id |
| message | VARCHAR(500) |
| is_read | BOOLEAN |
| created_at | DATETIME |

### `notification_channel` (NotificationChannel)

| Field | Type / Constraint |
|---|---|
| channel_id | INTEGER, PK |
| channel_name | VARCHAR(30), NOT NULL |
| description | VARCHAR(255) |

### `email_log` (EmailLog)

| Field | Type / Constraint |
|---|---|
| log_id | INTEGER, PK |
| notification_id | INTEGER, FK → notification.notification_id |
| recipient_email | VARCHAR(100) |
| status | VARCHAR(30) |
| sent_at | DATETIME |

### `sms_log` (SmsLog)

| Field | Type / Constraint |
|---|---|
| log_id | INTEGER, PK |
| notification_id | INTEGER, FK → notification.notification_id |
| recipient_phone | VARCHAR(20) |
| status | VARCHAR(30) |
| sent_at | DATETIME |

## 8. Workflow & Approval

### `workflow` (Workflow)

| Field | Type / Constraint |
|---|---|
| workflow_id | INTEGER, PK |
| workflow_name | VARCHAR(100), NOT NULL |
| description | VARCHAR(255) |

### `workflow_step` (WorkflowStep)

| Field | Type / Constraint |
|---|---|
| step_id | INTEGER, PK |
| workflow_id | INTEGER, FK → workflow.workflow_id, NOT NULL |
| step_no | INTEGER, NOT NULL |
| step_name | VARCHAR(150) |
| approver_role_id | INTEGER, FK → roles.role_id |

### `workflow_instance` (WorkflowInstance)

| Field | Type / Constraint |
|---|---|
| instance_id | INTEGER, PK |
| workflow_id | INTEGER, FK → workflow.workflow_id, NOT NULL |
| thesis_id | INTEGER, FK → thesis.thesis_id |
| current_step_id | INTEGER, FK → workflow_step.step_id |
| status | VARCHAR(30) |
| started_at | DATETIME |

### `approval` (Approval)

| Field | Type / Constraint |
|---|---|
| approval_id | INTEGER, PK |
| workflow_id | INTEGER, FK → workflow.workflow_id, NOT NULL |
| thesis_id | INTEGER, FK → thesis.thesis_id |
| approver_id | INTEGER, FK → users.user_id, NOT NULL |
| step_no | INTEGER |
| status | VARCHAR(30) |
| decided_at | DATETIME |
| remark | VARCHAR(500) |

### `approval_history` (ApprovalHistory)

| Field | Type / Constraint |
|---|---|
| history_id | INTEGER, PK |
| approval_id | INTEGER, FK → approval.approval_id, NOT NULL |
| previous_status | VARCHAR(30) |
| new_status | VARCHAR(30) |
| changed_by | INTEGER, FK → users.user_id |
| changed_at | DATETIME |

### `signature` (Signature)

| Field | Type / Constraint |
|---|---|
| signature_id | INTEGER, PK |
| approval_id | INTEGER, FK → approval.approval_id, NOT NULL |
| signer_id | INTEGER, FK → users.user_id, NOT NULL |
| signed_at | DATETIME |
| signature_data | VARCHAR(500) |

## 9. Publication & Ethics

### `publication_type` (PublicationType)

| Field | Type / Constraint |
|---|---|
| publication_type_id | INTEGER, PK |
| type_name | VARCHAR(50), NOT NULL |

### `publication` (Publication)

| Field | Type / Constraint |
|---|---|
| publication_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| publication_type_id | INTEGER, FK → publication_type.publication_type_id |
| title | VARCHAR(500) |
| venue_name | VARCHAR(255) |
| indexed_database | VARCHAR(100) |
| doi | VARCHAR(100) |
| submitted_at | DATE |
| accepted_at | DATE |
| published_at | DATE |
| status | VARCHAR(30) |
| evidence_file_path | VARCHAR(500) |
| reference_url | VARCHAR(500) |

### `publication_author` (PublicationAuthor)

| Field | Type / Constraint |
|---|---|
| author_id | INTEGER, PK |
| publication_id | INTEGER, FK → publication.publication_id, NOT NULL |
| author_name | VARCHAR(150) |
| author_order | INTEGER |

### `ethics_committee` (EthicsCommittee)

| Field | Type / Constraint |
|---|---|
| committee_member_id | INTEGER, PK |
| lecturer_id | INTEGER, FK → lecturers.lecturer_id, NOT NULL |
| role | VARCHAR(50) |

### `ethics` (Ethics)

| Field | Type / Constraint |
|---|---|
| ethics_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| certificate_no | VARCHAR(100) |
| approved_at | DATE |
| expiry_date | DATE |

### `ethics_review` (EthicsReview)

| Field | Type / Constraint |
|---|---|
| review_id | INTEGER, PK |
| ethics_id | INTEGER, FK → ethics.ethics_id, NOT NULL |
| reviewer_id | INTEGER, FK → ethics_committee.committee_member_id, NOT NULL |
| review_result | VARCHAR(30) |
| reviewed_at | DATETIME |
| comment | VARCHAR(1000) |

## 10. Financial

### `fee` (Fee)

| Field | Type / Constraint |
|---|---|
| fee_id | INTEGER, PK |
| fee_name | VARCHAR(150), NOT NULL |
| amount | NUMERIC(12, 2) |
| applicable_program_id | INTEGER, FK → programs.program_id |

### `fee_payment` (FeePayment)

| Field | Type / Constraint |
|---|---|
| payment_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| fee_id | INTEGER, FK → fee.fee_id, NOT NULL |
| amount_paid | NUMERIC(12, 2) |
| paid_at | DATETIME |
| payment_method | VARCHAR(30) |

### `invoice` (Invoice)

| Field | Type / Constraint |
|---|---|
| invoice_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| fee_id | INTEGER, FK → fee.fee_id, NOT NULL |
| invoice_no | VARCHAR(50) |
| issued_at | DATETIME |
| due_date | DATE |
| status | VARCHAR(30) |

## 11. Graduation

### `graduation_request` (GraduationRequest)

| Field | Type / Constraint |
|---|---|
| request_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| requested_at | DATETIME |
| status | VARCHAR(30) |

### `graduation_approval` (GraduationApproval)

| Field | Type / Constraint |
|---|---|
| approval_id | INTEGER, PK |
| graduation_request_id | INTEGER, FK → graduation_request.request_id, NOT NULL |
| approver_id | INTEGER, FK → users.user_id, NOT NULL |
| decision | VARCHAR(30) |
| decided_at | DATETIME |

### `degree_certificate` (DegreeCertificate)

| Field | Type / Constraint |
|---|---|
| certificate_id | INTEGER, PK |
| student_id | VARCHAR(15), FK → students.student_id, NOT NULL |
| certificate_no | VARCHAR(50) |
| issued_date | DATE |
| degree_conferred | VARCHAR(150) |

### `convocation` (Convocation)

| Field | Type / Constraint |
|---|---|
| convocation_id | INTEGER, PK |
| ceremony_date | DATE |
| location | VARCHAR(255) |
| academic_year | INTEGER |

### `library_submission` (LibrarySubmission)

| Field | Type / Constraint |
|---|---|
| submission_id | INTEGER, PK |
| thesis_id | INTEGER, FK → thesis.thesis_id, NOT NULL |
| submitted_at | DATETIME |
| call_number | VARCHAR(50) |
| status | VARCHAR(30) |

## 12. Reporting

### `report_template` (ReportTemplate)

| Field | Type / Constraint |
|---|---|
| template_id | INTEGER, PK |
| report_name | VARCHAR(150), NOT NULL |
| report_type | VARCHAR(50) |
| query_definition | TEXT |

### `report_log` (ReportLog)

| Field | Type / Constraint |
|---|---|
| log_id | INTEGER, PK |
| report_template_id | INTEGER, FK → report_template.template_id, NOT NULL |
| generated_by | INTEGER, FK → users.user_id |
| generated_at | DATETIME |
| file_path | VARCHAR(500) |
| parameters | TEXT |

