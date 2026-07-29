# บทที่ 10: ER Diagram

## สถานะ diagram

ไฟล์ `diagrams/ERD.drawio` เป็น canvas เปล่าพร้อมวาด — ความสัมพันธ์ทั้งหมดด้านล่างดึงมาจาก
FOREIGN KEY จริงใน [`database/schema.sql`](../database/schema.sql) (ตรวจสอบผ่าน SQLite แล้ว
ไม่มี forward-reference error)

## 10.1 ภาพรวม: 92 ตาราง แบ่งเป็น 12 กลุ่ม

| กลุ่ม | จำนวนตาราง | ตารางหลัก |
|---|---|---|
| 1. Access Control & System | 11 | roles, permissions, users, audit_log, role_delegation |
| 2. Academic Structure | 7 | faculties, departments, programs, curriculum |
| 3. People | 13 | students, lecturers, scholarships |
| 4. Thesis Core | 14 | thesis, proposal, thesis_version, thesis_title_history, revision_item, progress_report, eligibility_rule, eligibility_check_log |
| 5. Meeting, Room & Exam | 11 | meeting, room, exam, exam_result |
| 6. Advisor & Committee | 6 | advisor, committee, exam_committee |
| 7. Document & Notification | 8 | document, notification, email_log |
| 8. Workflow & Approval | 6 | workflow, approval, signature |
| 9. Publication & Ethics | 6 | publication, ethics |
| 10. Financial | 3 | fee, fee_payment, invoice |
| 11. Graduation | 5 | graduation_request, degree_certificate |
| 12. Reporting | 2 | report_template, report_log |

ดูรายชื่อ field ทุกตัวใน [`docs/12_Data_Dictionary.md`](12_Data_Dictionary.md)
(auto-generated จาก model จริง, 521 fields รวม)

## 10.2 ความสัมพันธ์หลัก (Core Relationships)

```
students ──< thesis ──< proposal ──< proposal_revision
              │  │
              │  ├──< advisor >── lecturers
              │  ├──< committee >── lecturers
              │  ├──< meeting ──< exam ──< exam_result
              │  ├──< document
              │  ├──< publication
              │  └──< ethics
              │
programs ──< students
programs ──< curriculum ──< courses ──< course_registration >── students

roles ──< users ──< students / lecturers (user_id FK, optional)
roles >──< permissions   (ผ่าน role_permissions, composite PK)

workflow ──< workflow_step
workflow ──< approval ──< approval_history
approval ──< signature
```

## 10.3 Composite-key Table

มีตารางเดียวในทั้ง 92 ตารางที่ใช้ composite primary key: `role_permissions`
(`role_id`, `permission_id`) — เป็นเหตุผลที่ endpoint นี้ต้องเขียน blueprint แยก
(`backend/app/api/role_permissions.py`) แทนการใช้ generic CRUD factory ซึ่งรองรับเฉพาะ
single-column primary key (ดู [`docs/13_System_Architecture.md`](13_System_Architecture.md))
