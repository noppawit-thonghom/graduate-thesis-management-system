# บทที่ 13: สถาปัตยกรรมระบบ (System Architecture)

## 13.1 Architecture Overview

```
frontend/ (vanilla JS, 9 pages)
   │ fetch + JWT Bearer, CORS
   ▼
backend/app/__init__.py  — create_app() factory
   ├── extensions.py       (db, jwt, migrate, cors singletons)
   ├── models/             (92 SQLAlchemy models, 12 module files)
   ├── auth/
   │    ├── routes.py       (/login, /me)
   │    └── decorators.py   (role_required)
   └── api/
        ├── crud_factory.py    (generic CRUD → 90 tables)
        ├── users.py            (hand-written: password hashing, admin-only)
        ├── role_permissions.py (hand-written: composite PK)
        ├── workflow_actions.py (hand-written: multi-step business logic)
        └── __init__.py         (register_api: wires everything together)
   │
   ▼ SQLAlchemy ORM
database/  (SQLite dev / MySQL / PostgreSQL prod)
```

## 13.2 Technology Stack (จริง, ตรวจสอบเวอร์ชันแล้ว)

| Layer | เทคโนโลยี | หมายเหตุ |
|---|---|---|
| Backend framework | Flask 3.0.3 | app factory pattern |
| ORM | Flask-SQLAlchemy 3.1.1 | model = 1 source of truth สำหรับ schema, OpenAPI, data dictionary |
| Auth | Flask-JWT-Extended 4.6.0 | JWT + custom claim (`role`) |
| DB migration | Flask-Migrate 4.0.7 | ติดตั้งแล้ว, ยังไม่ได้สร้าง migration จริง (ใช้ `db.create_all()` แทนใน dev) |
| CORS | Flask-Cors 4.0.1 | เปิดกว้างสำหรับ dev (frontend คนละ port) |
| DB driver | PyMySQL, psycopg2-binary | สำหรับ production MySQL/PostgreSQL |
| WSGI server | Gunicorn 22.0.0 | ระบุใน requirements, ยังไม่ได้ตั้งค่า deployment จริง (Phase 6) |
| Frontend | Vanilla JS + fetch, ไม่มี framework/build step | ตั้งใจให้ deploy ง่าย (static file) |
| Dev/test DB | SQLite | ใช้ในทุก automated test (`backend/tests/`) |

## 13.3 Key Design Pattern: Generic CRUD Factory

`backend/app/api/crud_factory.py` คือหัวใจของสถาปัตยกรรม — แทนที่จะเขียน Flask route
5 ตัว (list/get/create/update/delete) ซ้ำ 84 ครั้งด้วยมือ ใช้ `make_crud_blueprint(name, model, pk_name)`
สร้างให้อัตโนมัติจาก SQLAlchemy model:

```python
for model_name in models_module.__all__:
    model = getattr(models_module, model_name)
    pk_columns = list(model.__table__.primary_key.columns)
    if len(pk_columns) != 1:
        continue  # composite-key table ต้องเขียน blueprint แยก (เช่น role_permissions)
    blueprint = make_crud_blueprint(model.__tablename__, model, pk_columns[0].name)
    app.register_blueprint(blueprint)
```

ผลลัพธ์คือ 482 operations จาก 92 model โดยไม่มี boilerplate ซ้ำ — resource ที่ต้องการ
business logic เพิ่มเติม (`users`, `role_permissions`, workflow actions) จะ *ไม่* ผ่าน factory
นี้ แต่เขียน blueprint เฉพาะแทน (ดู `_HANDWRITTEN_TABLES` ใน `app/api/__init__.py`)

## 13.4 Single Source of Truth → Auto-generated Artifacts

เพื่อไม่ให้เอกสารหลุด sync จากโค้ด (ปัญหาที่พบบ่อยในโปรเจกต์เอกสารหนัก) จึงเขียน generator
2 ตัวที่อ่านจาก `app/models/` โดยตรง:

| Generator | Output | รันด้วย |
|---|---|---|
| `backend/generate_openapi.py` | `api/OpenAPI.yaml` (208 paths, 482 ops) | อ่าน `app.url_map` จริง + column type ของแต่ละ model |
| `backend/generate_data_dictionary.py` | `docs/12_Data_Dictionary.md` (92 ตาราง, 521 fields) | อ่าน `model.__table__.columns` ตรง ๆ |

**กติกา**: หลังแก้ไข model ใดๆ ให้รันทั้งสองสคริปต์ใหม่ก่อน commit เอกสาร

## 13.5 Deployment Architecture

ยังไม่ implement เต็มรูปแบบ (Phase 6) — ดูแผนใน [`docs/20_Deployment.md`](20_Deployment.md)
