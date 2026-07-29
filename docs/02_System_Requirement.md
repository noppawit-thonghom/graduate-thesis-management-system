# บทที่ 2: ความต้องการของระบบ (System Requirement)

## 2.1 Functional Requirement

สถานะ **✅ = implement และทดสอบแล้ว**, **⏳ = ยังไม่ implement (ดู 21_Future_Work.md)**

| # | Requirement | สถานะ | หลักฐาน |
|---|---|---|---|
| FR-01 | ผู้ใช้ล็อกอินด้วย username/password ได้รับ JWT | ✅ | `POST /api/login`, `backend/tests/test_auth.py` |
| FR-02 | ระบบตรวจสอบสิทธิ์ตาม role (RBAC) | ✅ | `role_required()`, `backend/tests/test_rbac.py` |
| FR-03 | จัดการข้อมูลนักศึกษา (CRUD) | ✅ | `/api/students`, `frontend/students.html` |
| FR-04 | เสนอ/แก้ไขหัวข้อวิทยานิพนธ์ | ✅ | `/api/thesis`, `/api/proposal`, `frontend/thesis.html` |
| FR-05 | อนุมัติ/ปฏิเสธหัวข้อวิทยานิพนธ์ พร้อม audit | ✅ | `POST /api/proposal/<id>/approve|reject` |
| FR-06 | แต่งตั้งอาจารย์ที่ปรึกษา | ✅ | `POST /api/thesis/<id>/assign-advisor` |
| FR-07 | แต่งตั้งกรรมการสอบ | ✅ | `POST /api/committee/appoint`, `frontend/committee.html` |
| FR-08 | จัดตารางสอบ (สร้าง meeting + exam พร้อมกัน) | ✅ | `POST /api/defense/schedule` |
| FR-09 | Dashboard สรุปสถานะวิทยานิพนธ์/ตารางสอบ/คำร้องรออนุมัติ | ✅ | `GET /api/dashboard/summary`, `frontend/dashboard.html` |
| FR-10 | จัดการผู้ใช้งานและสิทธิ์ (admin) | ✅ | `/api/users`, `/api/role_permissions` |
| FR-11 | CRUD ทุกตารางในระบบ (ห้อง, อุปกรณ์, ทุนการศึกษา, สิ่งพิมพ์, จริยธรรม, ฯลฯ) | ✅ | generic CRUD ทุกตาราง (`backend/app/api/crud_factory.py`) |
| FR-12 | ส่งอีเมล/SMS แจ้งเตือนจริง | ⏳ | มีตาราง `email_log`/`sms_log` แต่ไม่มี integration จริง |
| FR-13 | สร้างรายงาน PDF/Excel/Word จริง | ⏳ | มีตาราง `report_template`/`report_log` แต่ไม่มี rendering engine |
| FR-14 | มุมมองข้อมูลเฉพาะของนักศึกษาที่ login (self-service scoping) | ⏳ | generic CRUD ยังไม่กรองตาม `user_id` ของผู้ล็อกอิน |

## 2.2 Non-Functional Requirement

| หมวด | ข้อกำหนด | สถานะการ implement |
|---|---|---|
| Security | Password ต้องเก็บเป็น hash ไม่เก็บ plaintext | ✅ `werkzeug.security.generate_password_hash` |
| Security | API ต้องไม่ leak password hash ออกไปแม้ใน field อื่น | ✅ `User.to_dict()` ตัด `password_hash` ออกเสมอ (มี test คุ้มครอง) |
| Security | Endpoint ที่มีผลกระทบสูงต้องจำกัด role | ✅ `role_required()` บน users/role_permissions/workflow actions |
| Reliability | Schema ต้องรันได้จริงโดยไม่มี FK ผิดลำดับ | ✅ ตรวจสอบด้วย `sqlite3 < schema.sql` |
| Maintainability | API spec ต้องไม่หลุด sync จากโค้ดจริง | ✅ `generate_openapi.py`, `generate_data_dictionary.py` — auto-gen จาก source of truth เดียวกัน |
| Testability | ต้องมี automated test ครอบคลุม auth/RBAC/CRUD/workflow | ✅ pytest 58 tests ผ่านทั้งหมด (`backend/tests/`) |
| Portability | Database ต้องรองรับได้มากกว่า 1 dialect | ✅ `database/schema.sql` (neutral), `mysql.sql`, `postgresql.sql` |
| Usability | Frontend ต้องใช้งานได้จริงในเบราว์เซอร์ ไม่ใช่แค่ mockup | ✅ ตรวจสอบด้วย headless Chrome E2E (10/10 ผ่าน) + screenshot |
| Performance | List endpoint ต้องรองรับ pagination ไม่ดึงทั้งตารางทีเดียว | ✅ generic CRUD list มี `page`/`per_page` (สูงสุด 200/หน้า) |
| Scalability | รองรับ deployment แบบ container | ⏳ วางแผนใน Phase 6 / `docs/20_Deployment.md` |

## 2.3 Business Rule

จาก schema และ workflow endpoints ที่ implement จริง:

- วิทยานิพนธ์หนึ่งเรื่อง (`thesis`) ผูกกับนักศึกษาหนึ่งคน (`student_id` NOT NULL FK)
- สถานะ `thesis.status` เปลี่ยนแปลงผ่าน workflow action เท่านั้นในกรณีอนุมัติ (เช่น
  `approve_proposal` จะเซ็ต `thesis.status = "approved"` พร้อมกับ `proposal.status`)
- กรรมการสอบ (`committee.committee_role`) จำกัดค่าที่ใช้จริงเป็น `chair` / `member` / `external`
  (บังคับผ่าน enum ใน `api/OpenAPI.yaml`, ไม่ได้บังคับระดับ DB constraint — ดู 21_Future_Work.md)
- การจัดตารางสอบ (`POST /api/defense/schedule`) ต้องสร้าง `meeting` และ `exam` พร้อมกันเสมอ
  ไม่อนุญาตให้มี exam ที่ไม่ผูกกับ meeting ใด ๆ ผ่าน endpoint นี้
- เฉพาะ role `admin` เท่านั้นที่สร้าง/แก้ไข/ลบผู้ใช้งานได้ (`/api/users`)
- เฉพาะ role `chairperson`/`admin` เท่านั้นที่อนุมัติ/ปฏิเสธหัวข้อและแต่งตั้งอาจารย์ที่ปรึกษาได้
- เฉพาะ role `graduate_office`/`admin` เท่านั้นที่จัดตารางสอบได้
