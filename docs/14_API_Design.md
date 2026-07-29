# บทที่ 14: การออกแบบ API (API Design)

REST API ที่ implement จริงใน `backend/` — spec เต็มอยู่ที่ `api/OpenAPI.yaml`
(auto-generated โดย `backend/generate_openapi.py` จาก models + url_map จริง
ดังนั้น spec จะไม่มีวันหลุด sync กับโค้ด) และ `api/Postman.json`

**สถิติจริง (ตรวจสอบแล้วด้วย `flask` url_map introspection):**
- 208 paths, 482 operations
- ครอบคลุมทั้ง 90 ตารางที่มี primary key เดี่ยว (generic CRUD) + 2 ตารางที่มี composite key
  (`role_permissions` — hand-written) + endpoint พิเศษที่มี business logic (eligibility,
  documents, progress, dashboards, reports)

## 14.1 หลักการออกแบบ API

- **Base path**: `/api`
- **Auth**: JWT Bearer token (`Authorization: Bearer <token>`), ออกโดย `POST /api/login`
- **RBAC**: ทุก endpoint ต้อง login (`@jwt_required`); endpoint ที่มีผลกระทบสูง
  (users, role_permissions, workflow actions) บังคับ role ด้วย `@role_required(...)`
  ดู `docs/06_User_Roles.md`
- **Generic CRUD pattern**: ทุกตารางใน schema (ยกเว้นที่ระบุด้านล่าง) ได้ endpoint แบบเดียวกันอัตโนมัติ
  จาก `backend/app/api/crud_factory.py`:

  | Method | Path | คำอธิบาย |
  |---|---|---|
  | GET | `/api/<table_name>` | list พร้อม pagination (`page`, `per_page`) |
  | GET | `/api/<table_name>/<id>` | ดึงรายการเดียว |
  | POST | `/api/<table_name>` | สร้างใหม่ |
  | PUT | `/api/<table_name>/<id>` | แก้ไข |
  | DELETE | `/api/<table_name>/<id>` | ลบ |

  เช่น `/api/students`, `/api/lecturers`, `/api/thesis`, `/api/meeting`,
  `/api/exam_result`, `/api/publication`, `/api/fee`, `/api/graduation_request` ฯลฯ

## 14.2 Endpoint ที่มี business logic เฉพาะ (hand-written)

| Method | Endpoint | Role | คำอธิบาย |
|---|---|---|---|
| POST | `/api/login` | - | เข้าสู่ระบบ ออก JWT |
| GET | `/api/me` | ทุก role | ข้อมูลผู้ใช้ปัจจุบัน |
| GET/POST/PUT/DELETE | `/api/users` | admin | จัดการผู้ใช้ + hash password |
| GET/POST/DELETE | `/api/role_permissions` | admin | ผูก/ถอด permission ↔ role (composite key) |
| POST | `/api/proposal/<id>/approve` | chairperson, admin | อนุมัติหัวข้อ + อัปเดตสถานะ thesis + บันทึก approval |
| POST | `/api/proposal/<id>/reject` | chairperson, admin | ปฏิเสธหัวข้อพร้อมเหตุผล |
| POST | `/api/defense/schedule` | graduate_office, admin | สร้าง meeting + exam พร้อมกันในทีเดียว |
| POST | `/api/thesis/<id>/assign-advisor` | chairperson, admin | แต่งตั้งอาจารย์ที่ปรึกษา |
| POST | `/api/committee/appoint` | graduate_office, chairperson, admin | แต่งตั้งกรรมการสอบ |
| GET | `/api/dashboard/summary` | ทุก role | สรุปจำนวน thesis ตามสถานะ, ตารางสอบใกล้ถึง, คำร้องรออนุมัติ |
| POST | `/api/eligibility/check` | ทุก role | ตรวจสอบคุณสมบัตินักศึกษาตาม `eligibility_rule` ของหลักสูตร พร้อมเหตุผลเจาะจง |
| POST | `/api/documents/generate/advisor-order` | chairperson, admin | ออกคำสั่งแต่งตั้งที่ปรึกษาเป็น PDF จริง+QR |
| POST | `/api/documents/generate/committee-order` | graduate_office, chairperson, admin | ออกคำสั่งแต่งตั้งกรรมการเป็น PDF จริง+QR |
| GET | `/api/documents/<id>/download` | ทุก role | ดาวน์โหลดไฟล์ PDF |
| GET | `/api/documents/verify/<document_no>` | - (public) | ตรวจสอบเอกสารจาก QR |
| GET | `/api/thesis/<id>/progress-timeline` | ทุก role | ไทม์ไลน์ความก้าวหน้า + ธง at-risk อัตโนมัติ |
| GET | `/api/thesis_revision/<id>/comparison-table` | ทุก role | ตารางเปรียบเทียบข้อเสนอแนะ/การแก้ไข |
| POST | `/api/revision_item/<id>/verify` | advisor, chairperson, committee, admin | รับรองการแก้ไขรายข้อ |
| GET | `/api/dashboard/student/<id>` \| `/officer` \| `/chairperson` \| `/executive` | ตาม role | Dashboard เฉพาะ role |
| GET | `/api/reports/students-by-status` \| `/lecturer-workload` \| `/graduates` | ทุก role | Export CSV/Excel/PDF |
| GET | `/api/health` | - | Health check |

## 14.3 Authentication & Authorization (JWT)

- Token ออกด้วย `flask_jwt_extended.create_access_token`, อายุ 8 ชั่วโมง
  (ตั้งค่าใน `backend/config.py` → `JWT_ACCESS_TOKEN_EXPIRES`)
- Claim `role` ฝังอยู่ใน JWT (`additional_claims`) ให้ `role_required()` decorator
  ตรวจสอบโดยไม่ต้อง query DB ซ้ำทุก request
- Password เก็บเป็น hash (`werkzeug.security.generate_password_hash`) ไม่เคย return
  `password_hash` ออกจาก API (ตัดออกใน `User.to_dict()`)

## 14.4 ทดสอบแล้วจริง

ทดสอบ end-to-end ด้วย curl: login → CRUD → workflow action → ตรวจ RBAC
(401 ไม่มี token / 403 role ไม่พอ / 200-201 สำเร็จ) ผ่านทั้งหมด — ดูรายละเอียดใน
`backend/README.md`
