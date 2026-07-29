# บทที่ 5: กระบวนการทางธุรกิจ (Business Process)

## 5.1 ภาพรวมกระบวนการ (End-to-End Flow)

```
นักศึกษา
   ↓  POST /api/thesis  (สร้าง thesis, status=draft)
เสนอหัวข้อ
   ↓  POST /api/proposal  (status=submitted)
อาจารย์ที่ปรึกษา
   ↓  POST /api/thesis/<id>/assign-advisor
ประธานหลักสูตร
   ↓  POST /api/proposal/<id>/approve  (หรือ /reject)
งานบัณฑิตศึกษา
   ↓  POST /api/committee/appoint
ประชุมกรรมการ / อนุมัติ / ออกคำสั่ง
   ↓  (generic CRUD: /api/approval, /api/workflow_instance)
สอบหัวข้อ
   ↓  POST /api/defense/schedule  (meeting_type=proposal_defense)
แก้ไข
   ↓  /api/thesis_revision (generic CRUD)
สอบจบ
   ↓  POST /api/defense/schedule  (meeting_type=final_defense)
ส่งเล่ม
   ↓  /api/library_submission (generic CRUD)
สำเร็จการศึกษา
   ↓  /api/graduation_request → /api/graduation_approval → /api/degree_certificate
```

ทุกลูกศรในผังนี้คือ endpoint ที่ implement และทดสอบจริงแล้ว (ไม่ใช่แผนงาน) — endpoint ที่มี
business logic เฉพาะ (approve/reject, defense/schedule, assign-advisor, committee/appoint)
มี automated test ใน `backend/tests/test_workflow.py`; ส่วนที่เหลือ (approval, workflow_instance,
thesis_revision, library_submission, graduation_*) ใช้ generic CRUD pattern

## 5.2 BPMN Diagram

Diagram แบบ BPMN เต็มรูปแบบยังไม่ได้วาดใน `diagrams/Activity.drawio` (ไฟล์ยังเป็น canvas เปล่า
พร้อมให้วาดต่อ) — ผังข้อความด้านบนคือ source of truth ชั่วคราวที่ตรงกับ endpoint จริง 100%

## 5.3 คำอธิบายแต่ละขั้นตอน

| ขั้นตอน | Endpoint | Role ที่ทำได้ | สิ่งที่เกิดขึ้นใน DB |
|---|---|---|---|
| เสนอหัวข้อ | `POST /api/thesis`, `POST /api/proposal` | ทุก role ที่ login (ยังไม่จำกัดเฉพาะ student — ดู 21_Future_Work) | insert `thesis`, `proposal` |
| แต่งตั้งอาจารย์ที่ปรึกษา | `POST /api/thesis/<id>/assign-advisor` | chairperson, admin | insert `advisor` |
| อนุมัติ/ปฏิเสธหัวข้อ | `POST /api/proposal/<id>/approve` \| `/reject` | chairperson, admin | update `proposal.status`, `thesis.status`, insert `approval` |
| แต่งตั้งกรรมการ | `POST /api/committee/appoint` | graduate_office, chairperson, admin | insert `committee` |
| จัดตารางสอบ | `POST /api/defense/schedule` | graduate_office, admin | insert `meeting` + `exam` (atomic, ผ่าน `db.session.flush()`) |
| ดูภาพรวม | `GET /api/dashboard/summary` | ทุก role ที่ login | aggregate query จาก `thesis`, `meeting`, `approval` |
