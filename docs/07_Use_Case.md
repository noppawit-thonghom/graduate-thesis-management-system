# บทที่ 7: Use Case

## 7.1 Use Case Diagram

ยังไม่ได้วาดใน `diagrams/UseCase.drawio` (canvas เปล่า) — ตารางด้านล่างคือ use case
ที่ map ตรงกับ endpoint จริงทั้งหมด ใช้แทน diagram ชั่วคราวได้

## 7.2 รายการ Use Case ที่ implement จริง (map กับ endpoint จริง)

| Use Case | Actor | Endpoint จริง | ทดสอบแล้ว? |
|---|---|---|---|
| เข้าสู่ระบบ | ทุก role | `POST /api/login` | ✅ `test_auth.py` |
| ดูข้อมูลตนเอง | ทุก role | `GET /api/me` | ✅ `test_auth.py` |
| จัดการผู้ใช้งาน | admin | `/api/users` (GET/POST/PUT/DELETE) | ✅ `test_rbac.py` |
| ให้/ถอนสิทธิ์ role | admin | `/api/role_permissions` | ⚠️ ไม่มี test โดยตรง (manual verified) |
| จัดการข้อมูลนักศึกษา | ทุก role ที่ login | `/api/students` | ✅ `test_crud.py` |
| เสนอหัวข้อวิทยานิพนธ์ | ทุก role ที่ login | `POST /api/thesis`, `POST /api/proposal` | ✅ `test_workflow.py` |
| อนุมัติหัวข้อ | chairperson, admin | `POST /api/proposal/<id>/approve` | ✅ `test_workflow.py` |
| ปฏิเสธหัวข้อ | chairperson, admin | `POST /api/proposal/<id>/reject` | ✅ (endpoint implement, ทดสอบผ่าน manual curl) |
| แต่งตั้งอาจารย์ที่ปรึกษา | chairperson, admin | `POST /api/thesis/<id>/assign-advisor` | ✅ `test_workflow.py` |
| แต่งตั้งกรรมการสอบ | graduate_office, chairperson, admin | `POST /api/committee/appoint` | ✅ browser E2E harness |
| จัดตารางสอบ | graduate_office, admin | `POST /api/defense/schedule` | ✅ `test_workflow.py` (พบและแก้ bug จริงระหว่างทดสอบ) |
| ดู Dashboard สรุป | ทุก role | `GET /api/dashboard/summary` | ✅ `test_workflow.py` + browser E2E |
| จัดการห้อง/อุปกรณ์สอบ | ทุก role ที่ login | `/api/room`, `/api/equipment`, `/api/room_booking`, `/api/equipment_booking` | ⚠️ generic CRUD, ไม่มี test เฉพาะ |
| บันทึกผลสอบ | ทุก role ที่ login | `/api/exam_result`, `/api/thesis_evaluation_score` | ⚠️ generic CRUD, ไม่มี test เฉพาะ |
| จัดการทุนการศึกษา | ทุก role ที่ login | `/api/scholarships`, `/api/scholarship_applications` | ⚠️ generic CRUD, ไม่มี test เฉพาะ |
| บันทึกสิ่งพิมพ์/จริยธรรม | ทุก role ที่ login | `/api/publication`, `/api/ethics` | ⚠️ generic CRUD, ไม่มี test เฉพาะ |
| ยื่นคำร้องสำเร็จการศึกษา | ทุก role ที่ login | `/api/graduation_request`, `/api/graduation_approval` | ⚠️ generic CRUD, ไม่มี test เฉพาะ |
| ออกใบรับรอง | ทุก role ที่ login | `/api/degree_certificate` | ⚠️ generic CRUD, ไม่มี test เฉพาะ |

⚠️ = endpoint ใช้งานได้จริง (generic CRUD pattern เดียวกับที่ทดสอบแล้วใน `test_crud.py`)
แต่ไม่มี test เจาะจงต่อ resource นี้โดยตรง

## 7.3 Use Case Description ตัวอย่าง (Schedule Defense)

| หัวข้อ | รายละเอียด |
|---|---|
| Use Case ID | UC-08 |
| Actor | graduate_office, admin |
| Precondition | มี `thesis` ที่ status เหมาะสม (เช่น `approved`) อยู่ในระบบแล้ว |
| Main Flow | เจ้าหน้าที่เรียก `POST /api/defense/schedule` พร้อม `thesis_id`, `meeting_type`, `scheduled_at` → ระบบสร้าง `meeting` แล้ว flush เพื่อได้ `meeting_id` → สร้าง `exam` ผูกกับ `meeting_id` นั้น → commit ทั้งคู่พร้อมกัน |
| Alternative Flow | ถ้า `scheduled_at` ไม่ใช่ ISO-8601 datetime ที่ถูกต้อง → คืน `400` พร้อมข้อความ error (แก้ไขหลังพบ bug จริงระหว่างทดสอบ) |
| Postcondition | มี `meeting` + `exam` ใหม่ผูกกับ thesis เดียวกัน, response คืนทั้งสอง object |
