# บทที่ 8: Activity Diagram

## สถานะ diagram

ไฟล์ `diagrams/Activity.drawio` เป็น canvas เปล่าพร้อมวาด (ยังไม่ได้ทำ) — เนื้อหาด้านล่างคือ
activity flow แบบข้อความที่ตรงกับโค้ดจริง 100% ใช้เป็น input สำหรับวาด diagram ต่อได้ทันที

## 8.1 Proposal Module

```
[Start] → เสนอหัวข้อ (POST /api/thesis, POST /api/proposal)
        → ประธานหลักสูตรตรวจสอบ
        ◇ อนุมัติ? 
            → Yes: POST /api/proposal/<id>/approve
                   → thesis.status = "approved", proposal.status = "approved"
                   → insert approval record
            → No: POST /api/proposal/<id>/reject
                   → proposal.status = "rejected" (พร้อม remark)
        → [End]
```

## 8.2 Defense Module

```
[Start] → เจ้าหน้าที่เรียก POST /api/defense/schedule
        → สร้าง meeting (status="scheduled")
        → flush เพื่อได้ meeting_id
        → สร้าง exam ผูกกับ meeting_id เดียวกัน
        → commit ทั้งคู่แบบ atomic
        → [End]
```

## 8.3 Approval Module

```
[Start] → workflow_id + thesis_id + approver_id ผ่าน generic CRUD (/api/approval)
        → หรือผ่าน business endpoint (proposal approve/reject)
        → บันทึก approval_history เมื่อสถานะเปลี่ยน (generic CRUD /api/approval_history)
        → [End]
```

## 8.4 Appointment Module (แต่งตั้งอาจารย์ที่ปรึกษา/กรรมการ)

```
[Start] → chairperson เรียก POST /api/thesis/<id>/assign-advisor
        → insert advisor record (advisor_role="main" default)
        → graduate_office/chairperson เรียก POST /api/committee/appoint
        → insert committee record (committee_role: chair/member/external)
        → [End]
```

## 8.5 Graduation Module

```
[Start] → POST /api/library_submission (generic CRUD, ส่งเล่ม)
        → POST /api/graduation_request (generic CRUD)
        → POST /api/graduation_approval (generic CRUD)
        → POST /api/degree_certificate (generic CRUD, ออกใบรับรอง)
        → [End]
```

หมายเหตุ: Graduation module ใช้ generic CRUD pattern (ไม่มี business-logic endpoint เฉพาะ
เหมือน proposal/defense) เพราะ flow ไม่มีการ "สร้างหลาย record พร้อมกันแบบ atomic" ที่ต้องมี
transaction พิเศษ — ดู [`docs/16_Workflow.md`](16_Workflow.md) สำหรับเกณฑ์ว่าเมื่อไรควรเขียน
custom endpoint เทียบกับใช้ generic CRUD
