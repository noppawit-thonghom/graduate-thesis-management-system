# GAWMS Backend (Flask)

Flask + SQLAlchemy backend implementing the schema in `../database/schema.sql`
(92 tables). Every model gets a generic REST CRUD blueprint automatically
(`app/api/crud_factory.py`); a few resources (`users`, `role_permissions`,
workflow actions, eligibility rule engine, document/report generation,
role dashboards, progress tracking, and notification triggers) have
hand-written blueprints with real business logic and RBAC checks.

## Setup (local, SQLite)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # for local SQLite dev you can skip
                                   # psycopg2-binary / PyMySQL if they fail to build
cp .env.example .env
python seed.py     # creates roles + admin/admin1234
python run.py       # http://127.0.0.1:5000
```

## Setup (Docker, MySQL — matches production shape)

```bash
cd ..   # repo root
cp .env.example .env
docker compose up -d --build
# frontend + API both served through Nginx at http://127.0.0.1:8090
# Mailpit (fake SMTP catcher — see "Email" below) at http://127.0.0.1:8025
```

This runs 5 containers (`db` = MySQL 8, `redis`, `mailpit`, `backend` = this Flask app under
Gunicorn, `nginx` = reverse proxy + static frontend). The backend entrypoint runs `seed.py`
automatically (idempotent) before starting Gunicorn. See `../docs/20_Deployment.md`.

**Note**: if you already had the stack running before a schema change (e.g. pulling a newer
version of this repo), `db.create_all()` will NOT add new columns to existing tables in the
MySQL volume — run `docker compose down -v` to drop the volume and let it rebuild from the
current schema (this bit us once for real; see docs/19_Testing.md § 19.5 bug #6).

## Auth

```bash
curl -X POST http://127.0.0.1:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin1234"}'
```

Use the returned `access_token` as `Authorization: Bearer <token>` on every
other request. Roles: `student`, `advisor`, `chairperson`, `committee`,
`graduate_office`, `executive`, `admin` (see docs/06_User_Roles.md).

## Notable endpoints beyond generic CRUD

- `POST /api/proposal/<id>/approve` / `reject` — chairperson/admin only (notifies student)
- `POST /api/defense/schedule` — graduate_office/admin, creates a Meeting + Exam (notifies student + advisors)
- `POST /api/thesis/<id>/assign-advisor` — chairperson/admin, checks eligibility + workload (notifies both)
- `POST /api/committee/appoint` — graduate_office/chairperson/admin (notifies lecturer)
- `POST /api/eligibility/check` — data-driven rule engine per program, specific failure reasons
- `POST /api/documents/generate/advisor-order` / `committee-order` — real PDF + QR code, Thai font
- `GET /api/documents/<id>/download`, `GET /api/documents/verify/<no>` (public)
- `GET /api/thesis/<id>/progress-timeline`, `GET /api/thesis_revision/<id>/comparison-table`
- `POST /api/revision_item/<id>/verify` — advisor/committee sign-off (notifies student)
- `GET /api/dashboard/summary` — any authenticated user
- `GET /api/dashboard/{student/<id>,officer,chairperson,executive}` — role-specific dashboards
- `GET /api/reports/{students-by-status,lecturer-workload,graduates}?format=csv|xlsx|pdf`

## Email

`app/services/notifier.py` sends a real email (via `app/services/mailer.py` / `smtplib`)
alongside every in-app notification, to whatever `MAIL_SERVER`/`MAIL_PORT` point at. In
Docker that's the bundled `mailpit` service — a real SMTP catcher with zero external
account needed, viewable at http://127.0.0.1:8025. Outside Docker (`python run.py`),
`MAIL_SERVER` defaults to `localhost:1025`; run Mailpit standalone if you want to see mail
locally too (`docker run -p 1025:1025 -p 8025:8025 axllent/mailpit`), otherwise sends just
fail gracefully and get logged as `status="failed"` in `email_log`. Point `MAIL_SERVER` at
a real provider's SMTP and this same code delivers real mail — no code changes needed.

Every other table in the schema (roles, students, lecturers, thesis,
meeting, document, publication, ethics, fee, graduation_request, ...) is
reachable at `/api/<table_name>` with `GET` (list, paginated), `GET /<id>`,
`POST`, `PUT /<id>`, `DELETE /<id>` — all requiring a valid JWT.

## Switching database

Set `DATABASE_URL` in `.env`, e.g.:

- MySQL: `mysql+pymysql://user:pass@localhost/gawms`
- PostgreSQL: `postgresql+psycopg2://user:pass@localhost/gawms`

Then load the matching dialect file from `../database/` (`mysql.sql` /
`postgresql.sql`) instead of relying on SQLAlchemy's `db.create_all()`.
