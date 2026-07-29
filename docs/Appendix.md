# ภาคผนวก (Appendix)

## A. อภิธานศัพท์ (Glossary)

| คำศัพท์ | ความหมายในบริบทระบบนี้ |
|---|---|
| GAWMS | Graduate Academic Workflow Management System — ชื่อเต็มของระบบ |
| Generic CRUD | Pattern ที่สร้าง REST endpoint (list/get/create/update/delete) อัตโนมัติจาก SQLAlchemy model โดยไม่ต้องเขียนโค้ดซ้ำต่อตาราง |
| RBAC | Role-Based Access Control — จำกัดสิทธิ์ endpoint ตาม role ที่ฝังใน JWT claim |
| Workflow Action | Endpoint ที่มี business logic เฉพาะเกินกว่า CRUD ธรรมดา (เช่น สร้างหลาย record พร้อมกันแบบ atomic) |
| Single Source of Truth | หลักการที่ให้ SQLAlchemy model เป็นแหล่งข้อมูลเดียวที่ใช้ generate ทั้ง API spec และ data dictionary อัตโนมัติ |

## B. เอกสารอ้างอิง (References)

- ไฟล์ต้นฉบับ planning: `Graduate-Thesis-Management-System.rtf` (จุดเริ่มต้นของโปรเจกต์)
- Flask documentation: https://flask.palletsprojects.com/
- SQLAlchemy documentation: https://docs.sqlalchemy.org/
- OpenAPI 3.0.3 specification

## C. Quick Reference — สถิติจริงของระบบ ณ วันที่เอกสารนี้เขียน

| รายการ | จำนวนจริง | แหล่งตรวจสอบ |
|---|---|---|
| ตารางฐานข้อมูล | 92 | `database/schema.sql`, ทดสอบผ่าน SQLite |
| Fields รวมทั้งหมด | 521 | `docs/12_Data_Dictionary.md` (auto-generated) |
| API paths | 208 | `api/OpenAPI.yaml` (auto-generated) |
| API operations | 482 | `api/OpenAPI.yaml` (auto-generated) |
| Automated test (pytest) | 58 (ผ่านทั้งหมด) | `backend/tests/` |
| Browser E2E assertions | 18+ (ผ่านทั้งหมด) | headless Chrome test harness ทั้ง Phase 4 และ Phase 13 (ดู docs/19) |
| Frontend pages | 9 | `frontend/*.html` |
| User roles | 7 | `docs/06_User_Roles.md` |
| Bug พบและแก้ระหว่างทดสอบ | 7 | `docs/19_Testing.md § 19.5` |
| Docker services | 5 (db, redis, mailpit, backend, nginx) | `docker-compose.yml`, ทดสอบผ่านจริงด้วย browser E2E |
| CI jobs | 3 (backend-tests, frontend-syntax-check, docker-build) | `.github/workflows/ci.yml` |

## D. โครงสร้าง Repository

```
Graduate-Thesis-Management-System/
├── README.md
├── docs/                21 บท + ภาคผนวก (ไฟล์นี้)
├── database/            schema.sql (neutral), mysql.sql, postgresql.sql, sample_data.sql
├── api/                 OpenAPI.yaml + Postman.json (auto-generated จาก backend จริง)
├── diagrams/             6 ไฟล์ .drawio (canvas เปล่า รอวาด — มีผังข้อความแทนใน docs/08-10)
├── prototype/            wireframe ตั้งต้น (ASCII) ต่อ role
├── backend/              Flask app จริง (models, auth, RBAC, generic CRUD, workflow actions,
│                         eligibility rule engine, document/report generators, notifier, tests)
├── frontend/             vanilla JS 9 หน้า (login, dashboard, students, thesis, committee,
│                         eligibility, documents, reports, notifications)
├── deploy/               nginx.conf (reverse proxy: static frontend + /api → backend)
├── docker-compose.yml    db (MySQL) + redis + mailpit + backend (Gunicorn) + nginx — ทดสอบผ่านจริง
└── .github/workflows/    CI: pytest + JS syntax check + docker build
```

## E. คำสั่งที่ใช้บ่อย

```bash
# รัน backend
cd backend && source .venv/bin/activate && python run.py

# รัน test ทั้งหมด
cd backend && source .venv/bin/activate && python -m pytest tests/ -v

# regenerate เอกสารให้ตรงกับโค้ดล่าสุด
cd backend && source .venv/bin/activate
python generate_openapi.py
python generate_data_dictionary.py

# รัน frontend
cd frontend && python3 -m http.server 8080

# รันทั้ง stack ด้วย Docker (MySQL + Redis + Mailpit + Gunicorn + Nginx)
cp .env.example .env
docker compose up -d --build
# → http://127.0.0.1:8090  (เว็บ)
# → http://127.0.0.1:8025  (Mailpit — ดูอีเมลที่ระบบ "ส่ง" จริง)
```
