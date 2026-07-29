# Graduate Academic Workflow Management System (GAWMS)

> ระบบบริหารกระบวนการงานบัณฑิตศึกษาแบบครบวงจร (เดิมชื่อ Graduate Thesis Management System)

Enterprise Information System สำหรับบริหารจัดการกระบวนการทั้งหมดของงานบัณฑิตศึกษา ตั้งแต่การรับเข้า
การแต่งตั้งอาจารย์ที่ปรึกษา การเสนอหัวข้อ การสอบหัวข้อ การสอบจบ การเผยแพร่ผลงาน การส่งเล่ม
จนถึงการสำเร็จการศึกษา ออกแบบให้ครอบคลุมทั้งมิติวิชาการและมิติบริหารงานของมหาวิทยาลัย

เหมาะสำหรับใช้เป็นหัวข้อวิทยานิพนธ์ระดับปริญญาโท/เอก และต่อยอดเป็นระบบใช้งานจริงได้ — **ไม่ใช่แค่
เอกสารวางแผน** ระบบนี้มี backend + frontend ที่รันได้จริงและทดสอบแล้ว (ดู §สถานะด้านล่าง)

## โครงสร้างโปรเจกต์

```
Graduate-Thesis-Management-System/
│
├── README.md
│
├── docs/                     เอกสาร 21 บท + ภาคผนวก — เนื้อหาอ้างอิงของจริงที่ implement แล้ว
│
├── database/                 schema.sql (92 ตาราง, ทดสอบผ่าน SQLite), mysql.sql, postgresql.sql
│
├── api/                      OpenAPI.yaml + Postman.json (auto-generated จาก backend จริง)
│
├── diagrams/                 UML / BPMN diagrams (.drawio) — canvas เปล่า รอวาด
│
├── prototype/                UI wireframe ตั้งต้น (ASCII) ต่อ role
│
├── backend/                  Flask REST API ที่รันได้จริง (92 models, RBAC, 482 operations, 58 tests)
│
├── frontend/                 Vanilla JS 9 หน้า ที่ต่อกับ backend จริง (ทดสอบด้วย headless Chrome)
│
├── deploy/                   nginx.conf สำหรับ reverse proxy
│
├── docker-compose.yml         db (MySQL) + redis + mailpit + backend (Gunicorn) + nginx — ทดสอบผ่านจริง
│
└── .github/workflows/         CI: pytest + JS syntax check + docker build
```

## สถานะจริง (ตรวจสอบแล้ว ไม่ใช่แผนงาน)

| ส่วน | สถานะ | หลักฐาน |
|---|---|---|
| Database schema | ✅ 92 ตาราง / 521 fields | `database/schema.sql`, ทดสอบผ่าน `sqlite3` |
| Backend API | ✅ 208 paths / 482 operations, JWT + RBAC | `backend/`, `api/OpenAPI.yaml` |
| Rule engine / eligibility check | ✅ ตรวจสอบคุณสมบัติอัตโนมัติต่อหลักสูตร พร้อมเหตุผลเจาะจง | `backend/app/api/eligibility.py` |
| Document generation | ✅ ออกคำสั่ง PDF จริงพร้อม QR + ฟอนต์ไทย | `backend/app/services/document_generator.py` |
| Progress tracking / revision comparison | ✅ ไทม์ไลน์ + ตารางเปรียบเทียบการแก้ไข | `backend/app/api/progress.py` |
| Role dashboards (4 แบบ) + Report engine | ✅ export CSV/Excel/PDF จริง | `backend/app/api/dashboards.py`, `reports.py` |
| Notification triggers | ✅ in-app + **อีเมลจริง** (จำลองผ่าน Mailpit ในเครื่อง) อัตโนมัติจาก workflow event | `backend/app/services/notifier.py`, `mailer.py` |
| Automated tests | ✅ 58 pytest ผ่านทั้งหมด | `backend/tests/` |
| Frontend | ✅ 9 หน้า ทดสอบด้วย headless Chrome จริง (E2E ผ่านทั้งหมด) | `frontend/` |
| เอกสาร 21 บท | ✅ เขียนครบ อ้างอิงของจริง | `docs/` |
| Deployment (Docker/CI) | ✅ 5 container จริง (MySQL/Redis/Mailpit/Gunicorn/Nginx) ทดสอบผ่าน E2E | `docker-compose.yml`, `docs/20_Deployment.md` |

เริ่มต้นใช้งานจริง: ดู [`backend/README.md`](backend/README.md), [`frontend/README.md`](frontend/README.md)
หรือรันทั้ง stack ด้วย `cp .env.example .env && docker compose up -d --build` แล้วเปิด
http://127.0.0.1:8090 (เว็บ) และ http://127.0.0.1:8025 (Mailpit — ดูอีเมลที่ระบบส่งจริง)

## ขอบเขตของระบบ (Scope)

- **System Analysis** — Problem Statement, Objectives, Scope, Stakeholder, Requirement, SWOT
- **Business Process** — ตั้งแต่นักศึกษาเสนอหัวข้อจนถึงสำเร็จการศึกษา
- **Use Case** — ครอบคลุมทุก role, map ตรงกับ endpoint จริง
- **Database** — ระดับ Enterprise 92 ตาราง / 521 fields
- **API** — REST API 208 paths / 482 operations พร้อม OpenAPI/Swagger (auto-generated)
- **Rule Engine** — ตรวจสอบคุณสมบัตินักศึกษาอัตโนมัติต่อหลักสูตร พร้อมเหตุผลที่ชัดเจน
- **Document Engine** — ออกคำสั่งแต่งตั้ง/หนังสือเป็น PDF จริงพร้อม QR + เลขที่เอกสารอัตโนมัติ
- **Report Engine** — export CSV/Excel/PDF จริง (ไม่ใช่แค่ metadata)
- **UI** — 9 หน้าที่ implement จริง (login, dashboard ต่อ role, students, thesis, committee, eligibility, documents, reports, notifications)
- **Security** — RBAC, JWT, password hashing (PDPA/Encryption/Backup ยังเป็นแผน — ดู `docs/18_Security.md`)
- **Testing** — pytest (unit/integration) + headless-browser E2E จริง
- **Deployment** — Docker, Nginx, Gunicorn, MySQL, Redis ทดสอบผ่านจริงด้วย `docker compose`;
  CI (GitHub Actions) พร้อมใช้งานทันทีที่ push ขึ้น GitHub

ดูรายละเอียดข้อจำกัดและแผนต่อยอดทั้งหมดใน [`docs/21_Future_Work.md`](docs/21_Future_Work.md)
