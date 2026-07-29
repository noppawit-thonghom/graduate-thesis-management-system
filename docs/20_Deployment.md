# บทที่ 20: การติดตั้งระบบ (Deployment)

## สถานะ: ✅ implement และทดสอบผ่านจริงด้วย Docker

ต่างจากตอนร่างบทนี้ครั้งแรก (ตอนนั้นยังเป็นแผนงาน) — ตอนนี้ containerization ทำเสร็จและทดสอบ
end-to-end จริงแล้ว: **browser → Nginx → Gunicorn → MySQL** ผ่านทั้ง 5 container จริง
(`db`, `redis`, `mailpit`, `backend`, `nginx`) ด้วย `docker compose up` — รวมถึงการส่งอีเมลจริง
ไปยัง Mailpit ตอนอนุมัติหัวข้อ (ดู 20.5 bug #2 และ [`docs/16_Workflow.md § 16.4`](16_Workflow.md))

## 20.1 Local Development (ไม่ใช้ Docker)

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python seed.py
python run.py            # http://127.0.0.1:5000

# Frontend
cd frontend
python3 -m http.server 8080   # http://127.0.0.1:8080
```

ดูรายละเอียดใน [`backend/README.md`](../backend/README.md) และ
[`frontend/README.md`](../frontend/README.md)

## 20.2 Docker Compose (ทดสอบผ่านจริง)

```bash
cp .env.example .env      # แก้ค่า secret ก่อนใช้จริง อย่าใช้ default ใน production
docker compose up -d --build
```

Service ทั้ง 5 ตัว:

| Service | Image | บทบาท |
|---|---|---|
| `db` | `mysql:8` | ฐานข้อมูลจริง (แทน SQLite ที่ใช้ตอน dev/test) พร้อม healthcheck |
| `redis` | `redis:7-alpine` | จองไว้ตามแผนสถาปัตยกรรมเดิม ([`docs/13_System_Architecture.md`](13_System_Architecture.md)) — ยังไม่มีโค้ด backend ใช้งานจริง |
| `mailpit` | `axllent/mailpit` | fake SMTP catcher — จำลองการส่งอีเมลจริงในเครื่อง ไม่ต้องมีบัญชีอีเมลภายนอก (web UI ที่ port 8025) |
| `backend` | build จาก `backend/Dockerfile` | Flask ผ่าน Gunicorn (`gunicorn.conf.py`, 2 workers), รอ `db`+`mailpit` ก่อนเริ่ม, รัน `seed.py` อัตโนมัติตอน start (idempotent) |
| `nginx` | `nginx:alpine` | serve static frontend + reverse proxy `/api/` → `backend:8000` (`deploy/nginx.conf`) |

**ทดสอบจริงแล้ว** (headless Chrome + curl ผ่าน `http://127.0.0.1:8090`):
- `GET /api/health` → `{"status":"ok"}`
- `POST /api/login` (ผ่าน MySQL จริง ไม่ใช่ SQLite) → ได้ JWT
- `GET /api/dashboard/summary` พร้อม token → 200
- `POST /api/programs` (generic CRUD) → 201
- `GET /api/users` ไม่มี token → 401 (RBAC ทำงานถูกต้องแม้อยู่หลัง Nginx)
- `POST /api/proposal/<id>/approve` → ส่งอีเมลจริงไปยัง Mailpit → ตรวจสอบผ่าน
  `GET http://127.0.0.1:8025/api/v1/messages` เจอเนื้อหาภาษาไทยที่ถูกต้อง (ดู
  [`docs/19_Testing.md § 19.4b`](19_Testing.md))

## 20.3 Frontend API Base ต่างกันตาม Environment

`frontend/js/config.js` (ค่า default, commit จริง) ไม่ตั้งค่าอะไร → `api.js` fallback ไปที่
`http://127.0.0.1:5000/api` (ใช้ตอน local dev ที่ frontend/backend คนละ port, พึ่ง CORS)

ใน Docker, `docker-compose.yml` mount `frontend/js/config.docker.js` ทับ `js/config.js`
ในคอนเทนเนอร์ nginx เท่านั้น (ไม่กระทบไฟล์บนเครื่อง dev) ซึ่งตั้ง
`window.GAWMS_API_BASE = "/api"` — เพราะ Nginx serve frontend และ proxy `/api` บน origin
เดียวกัน ไม่ต้องพึ่ง CORS ข้าม port อีกต่อไป — ยืนยันแล้วด้วย
`curl http://127.0.0.1:8090/js/config.js` คืนไฟล์ override ตัวที่ถูกต้อง

## 20.4 CI Pipeline

`.github/workflows/ci.yml` (repo นี้ผ่าน `git init` แล้ว — ใช้งานได้ทันทีที่ push ขึ้น GitHub)
มี 3 job:

1. `backend-tests` — รัน pytest 58 tests บน Python 3.12
2. `frontend-syntax-check` — `node --check` ทุกไฟล์ JS
3. `docker-build` — build backend image + validate `docker compose config` (รันหลัง
   `backend-tests` ผ่านเท่านั้น)

## 20.5 Bug ที่พบและแก้ระหว่างทดสอบ Docker จริง

**#1 — backend container restart loop ตอน `docker compose up` ครั้งแรก:**

```
RuntimeError: 'cryptography' package is required for sha256_password or
caching_sha2_password auth methods
```

สาเหตุ: MySQL 8 ใช้ `caching_sha2_password` เป็น default auth plugin ซึ่ง PyMySQL ต้องการ
package `cryptography` เพิ่มเติม (ไม่จำเป็นตอนทดสอบกับ SQLite เพราะไม่ใช้ auth plugin นี้)
แก้: เพิ่ม `cryptography==43.0.1` ใน `backend/requirements.txt` แล้ว rebuild image

**#2, #3 — พบตอนทดสอบฟีเจอร์ส่งอีเมลจริงผ่าน MySQL/Mailpit** (schema drift บน volume เดิม +
FK constraint ที่ SQLite ไม่บังคับแต่ MySQL บังคับจริง) — รายละเอียดเต็มใน
[`docs/19_Testing.md § 19.5`](19_Testing.md) bug #6 และ #7

## 20.6 Environment Configuration

| Environment | DATABASE_URL | หมายเหตุ |
|---|---|---|
| Development | `sqlite:///gawms.db` | ค่า default ใน `config.py` |
| Testing (automated) | `sqlite:///<tempfile>` | ตั้งอัตโนมัติโดย `tests/conftest.py` |
| Docker Compose | `mysql+pymysql://gawms:***@db:3306/gawms` | ตั้งใน `docker-compose.yml` ผ่าน `.env`; `MAIL_SERVER=mailpit`, `MAIL_PORT=1025` |
| Production จริง | เปลี่ยน host เป็น managed MySQL/PostgreSQL | ต้องตั้ง `SECRET_KEY`/`JWT_SECRET_KEY` ใหม่, เปิด TLS ที่ Nginx, และเปลี่ยน `MAIL_SERVER`/`MAIL_PORT` เป็นผู้ให้บริการอีเมลจริง |

## 20.7 Checklist ก่อน production จริง

- [x] Docker image build ผ่าน (`docker build -t gawms-backend ./backend`)
- [x] Full stack ทดสอบผ่าน Nginx reverse proxy จริง
- [x] CI workflow พร้อมใช้ (รอ push ขึ้น GitHub)
- [ ] เปลี่ยน `SECRET_KEY`/`JWT_SECRET_KEY` เป็นค่าสุ่มยาว ≥32 bytes (ห้ามใช้ `.env.example`)
- [ ] ตั้งค่า TLS ที่ Nginx (ปัจจุบัน `deploy/nginx.conf` เป็น HTTP เท่านั้น)
- [ ] จำกัด CORS ให้เฉพาะ origin ของ frontend จริง (ตอนนี้เปิดกว้างสำหรับ dev)
- [ ] เพิ่ม rate limiting บน `/api/login`
- [ ] ปิดช่องโหว่ generic CRUD เปิดกว้าง (ดู [`docs/18_Security.md § 18.9`](18_Security.md))
- [ ] ตั้ง backup schedule สำหรับ `db_data` volume / managed database จริง
- [ ] เปลี่ยน `MAIL_SERVER`/`MAIL_PORT` จาก Mailpit เป็นผู้ให้บริการอีเมลจริง (SendGrid/SES/ฯลฯ)
