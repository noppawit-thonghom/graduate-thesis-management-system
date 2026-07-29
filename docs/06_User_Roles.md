# บทที่ 6: บทบาทผู้ใช้งาน (User Roles)

## 6.1 รายชื่อ Role (ตรงกับ `roles` table / seeded ใน `backend/seed.py`)

| Role (`role_name`) | คำอธิบาย |
|---|---|
| `student` | นักศึกษา |
| `advisor` | อาจารย์ที่ปรึกษา |
| `chairperson` | ประธานหลักสูตร |
| `committee` | กรรมการสอบ |
| `graduate_office` | เจ้าหน้าที่งานบัณฑิตศึกษา |
| `executive` | ผู้บริหาร |
| `admin` | ผู้ดูแลระบบ |

## 6.2 สิทธิ์การใช้งานของแต่ละ Role (Permission Matrix ตามที่บังคับจริงในโค้ด)

RBAC implement ผ่าน `role_required()` decorator (`backend/app/auth/decorators.py`) ซึ่งอ่าน
`role` claim จาก JWT — บังคับเฉพาะ endpoint ที่มีผลกระทบสูงเท่านั้น ส่วน generic CRUD (ตารางอื่น
ทั้งหมด) เปิดให้ทุก role ที่ login เข้าถึงได้ (ยังไม่มี fine-grained per-table permission — ดู
[`docs/21_Future_Work.md`](21_Future_Work.md))

| Endpoint | student | advisor | chairperson | committee | graduate_office | executive | admin |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `GET/POST/PUT/DELETE /api/users` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| `GET/POST/DELETE /api/role_permissions` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| `POST /api/proposal/<id>/approve\|reject` | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ✅ |
| `POST /api/thesis/<id>/assign-advisor` | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ✅ |
| `POST /api/defense/schedule` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ |
| `POST /api/committee/appoint` | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ | ✅ |
| `GET /api/dashboard/summary` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `POST /api/eligibility/check` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `POST /api/documents/generate/advisor-order` | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ✅ |
| `POST /api/documents/generate/committee-order` | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ | ✅ |
| `POST /api/revision_item/<id>/verify` | ❌ | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| `GET /api/dashboard/officer` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ |
| `GET /api/dashboard/chairperson` | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ✅ |
| `GET /api/dashboard/executive` | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| generic CRUD ตารางอื่นทั้งหมด (`/api/students`, `/api/thesis`, ...) | ✅* | ✅* | ✅* | ✅* | ✅* | ✅* | ✅* |

\* เปิดให้ทุก role ที่ login แก้ไขได้เท่ากัน — เป็นข้อจำกัดที่ทราบและบันทึกไว้ ไม่ใช่ความตั้งใจ
ด้าน security ระดับ production

ยืนยันพฤติกรรมนี้ด้วย automated test จริงใน `backend/tests/test_rbac.py`:
- `test_users_list_requires_admin` — role `student` ได้ 403
- `test_users_list_rejects_no_token` — ไม่มี token ได้ 401
- `test_generic_crud_open_to_any_authenticated_role` — role `student` เข้า `/api/roles` ได้ 200
- `test_defense_schedule_requires_graduate_office_or_admin` — role `student` ได้ 403

## 6.3 ความสัมพันธ์ระหว่าง Role กับ Business Process

ดูคอลัมน์ "Role ที่ทำได้" ในตารางที่ [`docs/05_Business_Process.md § 5.3`](05_Business_Process.md#53-คำอธิบายแต่ละขั้นตอน)
