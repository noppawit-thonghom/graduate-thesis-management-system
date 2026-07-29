# บทที่ 18: ความปลอดภัย (Security)

สถานะ **✅ = implement และมี automated test คุ้มครอง**, **⚠️ = implement บางส่วน**,
**⏳ = ยังไม่ implement**

## 18.1 RBAC (Role-Based Access Control) — ✅

`role_required(*role_names)` decorator (`backend/app/auth/decorators.py`) เรียก
`verify_jwt_in_request()` แล้วเช็ค `role` claim ใน JWT — ใช้จริงบน endpoint ที่กระทบสูง
(users, role_permissions, workflow actions) ทดสอบแล้วว่า block role ที่ไม่ตรง (403) และ
ไม่มี token (401) ใน `backend/tests/test_rbac.py`

## 18.2 Permission Model — ⚠️

มีตาราง `roles`/`permissions`/`role_permissions` ครบ และ endpoint จัดการ
(`/api/role_permissions`, admin only) แต่**ยังไม่ได้เชื่อม**เข้ากับ `role_required()` จริง —
ปัจจุบัน role check เป็น hardcoded string list ในแต่ละ endpoint (เช่น
`@role_required("chairperson", "admin")`) ไม่ได้ query จากตาราง `permissions` แบบ dynamic
นี่คือ fine-grained permission ที่ควรทำต่อ (ดู 21_Future_Work.md)

## 18.3 Authentication (JWT) — ✅

- `flask_jwt_extended.create_access_token` ออก token อายุ 8 ชั่วโมง
  (`JWT_ACCESS_TOKEN_EXPIRES` ใน `config.py`)
- Token มี custom claim `role` ฝังอยู่ ไม่ต้อง query DB ซ้ำทุก request เพื่อเช็คสิทธิ์
- ทดสอบแล้ว: login ผิด password ได้ 401, login field ไม่ครบได้ 400
  (`backend/tests/test_auth.py`)

## 18.4 Password Storage — ✅

- `werkzeug.security.generate_password_hash` / `check_password_hash` — ไม่เก็บ plaintext
- `User.to_dict()` override เพื่อตัด `password_hash` ออกจาก response **เสมอ** แม้ผ่าน
  `/api/me` หรือ audit endpoint ใด ๆ — มี test คุ้มครอง
  (`test_me_returns_current_user_without_password_hash`)

## 18.5 Audit Log — ⚠️

ตาราง `audit_log` มีอยู่และเข้าถึงได้ผ่าน generic CRUD แต่**ไม่มีการเขียนอัตโนมัติ**เมื่อเกิด
เหตุการณ์สำคัญ (เช่น การอนุมัติ/ลบข้อมูล) ตอนนี้ audit trail ที่มีจริงคือตาราง `approval`
(ซึ่ง `approve_proposal()` insert record ให้อัตโนมัติ) — `audit_log` ทั่วไปยังต้อง insert เอง

## 18.6 PDPA Compliance — ⏳

ไม่มีการ implement เฉพาะสำหรับ พ.ร.บ.คุ้มครองข้อมูลส่วนบุคคล (เช่น consent tracking,
data retention policy, right-to-be-forgotten endpoint) เป็นข้อกำหนดเชิง compliance
ที่ยังไม่ถูกแปลงเป็นโค้ด — ต้องออกแบบเพิ่มก่อนใช้งานจริงกับข้อมูลนักศึกษาจริง

## 18.7 Encryption — ⏳

- In-transit: ขึ้นกับการตั้งค่า TLS ที่ reverse proxy (Nginx) ตอน deploy จริง — ยังไม่ตั้งค่า
  (Phase 6)
- At-rest: ไม่มีการเข้ารหัสข้อมูลใน DB เพิ่มเติมนอกเหนือจาก password hashing

## 18.8 Backup & Disaster Recovery — ⏳

ยังไม่มี backup strategy ที่ automate — เป็นส่วนหนึ่งของ deployment plan ใน
[`docs/20_Deployment.md`](20_Deployment.md)

## 18.9 สรุปช่องโหว่ที่ทราบแล้วและตั้งใจเก็บไว้เป็น future work

| ช่องโหว่ | ผลกระทบ | เหตุผลที่ยังไม่แก้ |
|---|---|---|
| Generic CRUD เปิดให้ทุก authenticated user แก้ทุกตารางได้ | ทุก role แก้ข้อมูลของ role อื่นได้ (เช่น student แก้ข้อมูล lecturer ได้) | ต้องออกแบบ fine-grained permission ต่อ table/field ก่อน ซึ่งเป็นงานใหญ่แยกออกมา |
| ไม่มี rate limiting บน `/api/login` | เสี่ยง brute-force password | ยังไม่ทำ, แนะนำเพิ่ม `flask-limiter` ก่อน production |
| JWT secret key สั้นใน dev config (`InsecureKeyLengthWarning`) | risk เฉพาะถ้าใช้ค่า default จริงใน prod | `.env.example` เตือนแล้วให้เปลี่ยนค่า |
