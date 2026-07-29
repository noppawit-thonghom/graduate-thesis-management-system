# บทที่ 3: การศึกษาความเป็นไปได้ (Feasibility Study)

## 3.1 Technical Feasibility

พิสูจน์แล้วว่าเป็นไปได้จริง ไม่ใช่การประเมินเชิงทฤษฎี — สแตกที่เลือกใช้ทำงานได้จริงตลอด pipeline:

- **Backend**: Python 3.14 + Flask 3 + SQLAlchemy — เขียน model ครบ 92 ตารางและรันได้จริง
- **Database**: ออกแบบ dialect-neutral แล้ว port เป็น MySQL/PostgreSQL ได้ (`database/`) —
  ทดสอบ schema จริงด้วย SQLite ก่อนโดยไม่มี FK ผิดลำดับ
- **Auth**: Flask-JWT-Extended ใช้งานร่วมกับ RBAC decorator ได้ลื่นไหล ไม่ต้อง query DB ซ้ำ
  ทุก request (claim ฝังใน JWT)
- **Frontend**: ไม่จำเป็นต้องใช้ framework หนัก — vanilla JS + fetch ต่อกับ REST API ได้ตรงไปตรงมา
  ทดสอบแล้วว่า cross-origin (คนละ port) ทำงานได้ด้วย flask-cors

**ความเสี่ยงทางเทคนิคที่พบจริงระหว่างพัฒนา** (และวิธีแก้): generic CRUD ที่รับ JSON payload ตรง ๆ
เข้า SQLAlchemy model พบว่า SQLite ปฏิเสธ string สำหรับ column ชนิด Date/DateTime/Time
(ต้องแปลงเป็น Python `date`/`datetime`/`time` obj ก่อน) — แก้แล้วที่
`backend/app/api/crud_factory.py` (ฟังก์ชัน `_coerce_payload`) และมี regression test คุ้มครอง
ใน `backend/tests/test_crud.py`

## 3.2 Operational Feasibility

- ทีมพัฒนาคนเดียวก็ดูแลได้: generic CRUD blueprint สร้าง endpoint อัตโนมัติจาก model
  ไม่ต้องเขียน boilerplate ซ้ำ 92 ครั้ง
- การเพิ่มตารางใหม่ = เพิ่ม SQLAlchemy model 1 ไฟล์ + import ใน `app/models/__init__.py`
  แล้ว endpoint และ OpenAPI/Data Dictionary จะตามมาอัตโนมัติเมื่อรัน generator สคริปต์
- Onboarding ผู้ใช้งานจริง (เจ้าหน้าที่บัณฑิตศึกษา) ต้องการ training เพิ่มเติมสำหรับ workflow
  การอนุมัติ เพราะเป็นการเปลี่ยนจากกระดาษ/อีเมลมาเป็นระบบ

## 3.3 Economic Feasibility

Stack ที่เลือกทั้งหมดเป็น open-source ไม่มีค่า license (Flask, SQLAlchemy, MySQL/PostgreSQL,
Nginx, Docker) ต้นทุนหลักคือค่า infrastructure (server/hosting) และเวลาพัฒนา ซึ่งลดลงได้มากจาก
generic CRUD pattern (implement ครั้งเดียวใช้ได้ทั้ง 92 ตาราง แทนที่จะเขียนแยกทีละตาราง)

## 3.4 Schedule Feasibility

โปรเจกต์นี้พัฒนาแบบ phase-by-phase ทดสอบจริงทุก phase ก่อนไปต่อ:

1. Database schema (92 ตาราง) — ทดสอบด้วย SQLite
2. Flask backend (models, auth, RBAC, CRUD) — ทดสอบด้วย curl + pytest
3. OpenAPI spec (auto-generated) — ตรวจสอบ parse ผ่าน PyYAML
4. Frontend (9 หน้า) — ทดสอบด้วย headless Chrome E2E
5. เอกสารฉบับเต็ม (บทนี้) — อ้างอิงของจริงที่ทดสอบแล้วเท่านั้น
6. Deployment/testing config — อยู่ระหว่างดำเนินการ

การทำแบบ phase-by-phase พร้อมทดสอบจริงทุก phase ช่วยลดความเสี่ยงที่จะพบปัญหาสถาปัตยกรรม
ใหญ่ตอนท้ายโปรเจกต์

## 3.5 Risk Analysis

| ความเสี่ยง | โอกาส | ผลกระทบ | แนวทางลด |
|---|---|---|---|
| Generic CRUD เปิดกว้างเกินไป (ทุก authenticated user แก้ทุกตารางได้) | สูง | กลาง | จำกัด role เฉพาะ endpoint ที่กระทบสูงแล้ว (users, workflow actions) ส่วนตารางอื่นเป็น TODO ด้าน fine-grained permission |
| ไม่มีการกรอง per-student ใน generic CRUD | สูง | กลาง | ระบุไว้ชัดใน 21_Future_Work.md ต้องทำก่อน production จริง |
| JWT secret key สั้นเกินไปใน dev config | กลาง (เฉพาะ dev) | สูงถ้าใช้ค่า default ใน prod | `.env.example` เตือนให้เปลี่ยน, README กำชับ |
| Field/endpoint ที่ documented ไม่ตรงกับโค้ดจริงเมื่อโค้ดเปลี่ยน | กลาง | สูง (เอกสารผิดอันตรายกว่าไม่มีเอกสาร) | แก้ด้วย auto-generation (OpenAPI, Data Dictionary) แทนการเขียนมือ |
| Report/document engine รองรับแค่บางประเภท (3 รายงาน, 2 เอกสาร) | กลาง | ต่ำ (pattern ขยายง่าย) | โครงสร้าง `export()`/`_issue_document()` ออกแบบให้เพิ่มประเภทใหม่ได้เร็ว — ดู 21_Future_Work.md |

## 3.6 SWOT Analysis

| | เอื้อ (Helpful) | เป็นโทษ (Harmful) |
|---|---|---|
| **ภายใน (Internal)** | **Strengths**: generic CRUD ลดงานซ้ำ, auto-gen เอกสารไม่หลุด sync, มี automated test จริง (พบ+แก้ bug จริง 7 จุดระหว่างพัฒนา รวมถึง bug ที่ตรวจพบด้วยการดูผลลัพธ์จริงไม่ใช่แค่ status code), มี rule engine/document engine/report engine/การส่งอีเมลจริง (จำลองผ่าน Mailpit) ที่ใช้งานได้จริง | **Weaknesses**: ยังไม่มี fine-grained permission ต่อ record, SMS/LINE ยังไม่ส่งจริง |
| **ภายนอก (External)** | **Opportunities**: ต่อยอดเป็นระบบ GAWMS เต็มรูปแบบใช้งานได้หลายมหาวิทยาลัย, เปิด API ให้ระบบอื่นเชื่อมต่อ, foundation รองรับการเพิ่ม report/document ประเภทใหม่ได้เร็ว | **Threats**: ความคาดหวังสูงจาก spec ที่ขยายเพิ่มระหว่างทาง อาจทำให้ประเมิน progress ผิดถ้าไม่ยึดของจริงเป็นหลัก (ทุกบทในเอกสารนี้จึงระบุสถานะ ✅/⚠️/❌ กำกับไว้เสมอ) |
