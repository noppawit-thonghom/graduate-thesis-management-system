# บทที่ 19: การทดสอบระบบ (Testing)

ทุกอย่างในบทนี้คือสิ่งที่ทำจริงระหว่างพัฒนา ไม่ใช่แผนทดสอบเชิงทฤษฎี — และการทดสอบเหล่านี้
**พบและแก้ bug จริง 7 จุด** (ดู 19.5)

## 19.1 Unit / Integration Test (pytest)

`backend/tests/` มี automated test **58 รายการ ผ่านทั้งหมด**:

| ไฟล์ | ครอบคลุม | จำนวน test |
|---|---|---|
| `test_auth.py` | login สำเร็จ/ผิด, missing fields, `/me` ไม่มี token, password_hash ไม่หลุด | 5 |
| `test_rbac.py` | 401/403/200 ตาม role, generic CRUD เปิดกว้าง, workflow action จำกัด role | 5 |
| `test_crud.py` | create/list/get 404/update/delete, string PK, date coercion (2 กรณี) | 8 |
| `test_workflow.py` | defense schedule, assign advisor, approve proposal, dashboard summary | 4 |
| `test_eligibility.py` | rule engine ผ่าน/ไม่ผ่านพร้อมเหตุผล, advisor eligibility/workload guard | 5 |
| `test_documents.py` | PDF generation จริง, ฟอนต์ไทย, download, verify, RBAC | 4 |
| `test_progress.py` | progress timeline + at-risk flag, revision comparison + verify flow | 5 |
| `test_dashboards.py` | dashboard 4 role, RBAC, ข้อมูลจริงจาก DB | 6 |
| `test_reports.py` | export CSV/XLSX/PDF จริง, invalid format, report_log audit | 7 |
| `test_notifications.py` | notify() trigger จาก 5 workflow event, unlinked-user no-op, email_log | 8 |
| `test_mailer.py` | send_email สำเร็จ/ล้มเหลว (mocked SMTP, ไม่พึ่ง Mailpit รันอยู่) | 3 |

รันด้วย:
```bash
cd backend && source .venv/bin/activate && python -m pytest tests/ -v
# 58 passed
```

Fixture (`tests/conftest.py`) สร้าง SQLite แยกต่างหากต่อ test (ผ่าน `tempfile.mkstemp`)
ไม่แตะ dev database จริง — seed roles + admin/student user ก่อนทุก test

## 19.2 Schema Validation

```bash
sqlite3 gawms_test.db < database/schema.sql   # ต้องรันผ่านโดยไม่มี FK forward-reference error
```
ตรวจสอบแล้วว่า 92 ตารางสร้างสำเร็จเรียงลำดับถูกต้อง (ดู [`docs/11_Database_Design.md`](11_Database_Design.md))

## 19.3 API Manual/Integration Test (curl)

ทดสอบ end-to-end จริงด้วย curl หลายรอบตลอดโปรเจกต์: login → `/api/me` → generic CRUD
list/create → workflow action → สร้าง user role `student` แล้วยืนยัน RBAC, รวมถึง seed ข้อมูล
เชื่อมโยงจริง (program → student+user → lecturer+user → thesis → advisor → committee →
document → proposal approve) เพื่อทดสอบ notification จริงข้าม role

## 19.4 Browser End-to-End Test (headless Chrome)

เนื่องจาก frontend เป็น static file ที่พึ่ง `fetch` ข้าม origin จึงทดสอบด้วย **Chrome จริงแบบ
headless** (ไม่ใช่แค่ curl) ผ่าน CLI `--headless=new --dump-dom` และ `--screenshot` — ทำ 2 รอบ:

**รอบที่ 1 (Phase 4 — หน้าเดิม 5 หน้า)**: test harness page รัน sequence login → dashboard
summary → create student → list students → create thesis → list thesis → create lecturer →
appoint committee → list committee → RBAC check → **10/10 PASS** พร้อม screenshot login/
dashboard/students

**รอบที่ 2 (Phase 13 — หน้าใหม่ 4 หน้า)**: test harness รัน sequence eligibility check →
apiDownload ทั้ง 3 format (csv/xlsx/pdf) → login เป็น `stu1`/`lec1` (ผู้ใช้ที่ผูก `user_id` จริง)
→ ตรวจว่า notification ที่ trigger จาก assign-advisor/appoint-committee/document-generate/
proposal-approve ปรากฏถูกต้อง → **8/8 PASS** พร้อม screenshot dashboard (role panel),
documents, reports, notifications (ทั้งมุมมอง admin และมุมมอง student จริง)

ทุก screenshot ยืนยันว่า UI render ถูกต้อง (รวมถึงข้อความภาษาไทย) และเชื่อมต่อ API ได้จริง
ไม่ใช่แค่ JS syntax ผ่าน

## 19.4b Docker/MySQL End-to-End Email Test

หลังเพิ่มการส่งอีเมลจริง (จำลองผ่าน Mailpit — ดู [`docs/16_Workflow.md § 16.4`](16_Workflow.md))
ทดสอบเต็ม stack จริงด้วย `docker compose up` (MySQL + Mailpit + Gunicorn + Nginx):

1. login → สร้าง program/user/student → สร้าง thesis → สร้าง proposal → **อนุมัติ proposal**
   ผ่าน `POST /api/proposal/<id>/approve` บน `http://127.0.0.1:8090` (Nginx จริง ไม่ใช่ Flask dev server)
2. เช็ค `GET http://127.0.0.1:8025/api/v1/messages` (Mailpit REST API) → พบอีเมลจริง 1 ฉบับ
   หัวเรื่อง "แจ้งเตือนจากระบบ GAWMS" เนื้อหาภาษาไทยถูกต้อง ส่งถึง `student.jane@example.com`
3. เช็ค `GET /api/email_log` → `status: "sent"` ตรงกับที่ Mailpit รับจริง
4. ถ่าย screenshot หน้าเว็บ Mailpit (`http://127.0.0.1:8025`) ยืนยันภาพจริงว่าอีเมลอยู่ใน inbox

ระหว่างทดสอบรอบนี้เจอ bug จริง 2 จุดที่ pytest (SQLite) ไม่เคยจับได้ — ดู #6 และ #7 ใน 19.5

## 19.5 Bug ที่พบและแก้ระหว่างการทดสอบจริง

| # | Bug | พบด้วย | สาเหตุ | การแก้ |
|---|---|---|---|---|
| 1 | `POST /api/defense/schedule` คืน 500 เมื่อส่ง `scheduled_at` เป็น ISO string | pytest (`test_defense_schedule_creates_meeting_and_exam`) | SQLite ปฏิเสธ string สำหรับ column ชนิด `DateTime`/`Date` โดยตรง | เพิ่ม `datetime.fromisoformat()` parse ก่อน insert ใน `workflow_actions.py` |
| 2 | Generic CRUD ทุกตารางที่มี field ชนิด Date/DateTime/Time พังแบบเดียวกัน | เขียน regression test เพิ่มเจาะจง (`test_generic_crud_coerces_date_strings`) หลังพบ bug #1 | `crud_factory.py` ส่ง JSON string ตรงเข้า SQLAlchemy model โดยไม่แปลงชนิด | เพิ่ม `_coerce_payload()` ใน `crud_factory.py` ที่ detect column type แล้วแปลง string → `date`/`datetime`/`time` อัตโนมัติ พร้อมคืน 400 ถ้า format ผิด |
| 3 | Backend container restart loop ตอน `docker compose up` ครั้งแรก | ทดสอบ Docker stack จริง (Phase 6) | MySQL 8 ใช้ `caching_sha2_password` เป็น default auth plugin ซึ่ง PyMySQL ต้องการ package `cryptography` เพิ่ม | เพิ่ม `cryptography==43.0.1` ใน `requirements.txt` แล้ว rebuild image |
| 4 | `POST /api/documents/generate/advisor-order` คืน 500: `TypeError: expected str, bytes or os.PathLike object, not BytesIO` | pytest (`test_generate_advisor_order_produces_real_pdf`) | reportlab's `drawImage()` รับ `BytesIO` ตรง ๆ ไม่ได้ ต้องห่อด้วย `ImageReader` | แก้ `document_generator.py` ให้ใช้ `ImageReader(qr_buffer)` แทน `io.BytesIO(...)` ตรง ๆ |
| 5 | ข้อความภาษาไทยในเอกสาร PDF เรนเดอร์เป็น**กล่องดำ**ทั้งหมด (missing glyphs) | ตรวจสอบด้วยสายตาจริงผ่าน `qlmanage` thumbnail (byte-header check `%PDF-` เพียงอย่างเดียวไม่จับ bug นี้) | ฟอนต์ default ของ reportlab (Helvetica, base14) ไม่มี glyph ภาษาไทย | ดาวน์โหลด Noto Sans Thai (OFL license) จาก google/fonts มาฝังในโปรเจกต์ (`backend/app/services/fonts/`) แล้ว `pdfmetrics.registerFont()` ก่อนใช้งาน — เพิ่ม regression test เช็คว่า PDF bytes มี `b"NotoSansThai"` ฝังอยู่จริง |
| 6 | `POST /api/thesis` คืน 500: `Unknown column 'keywords' in 'field list'` บน MySQL จริง | ทดสอบ Docker/MySQL end-to-end หลังเพิ่มฟีเจอร์อีเมล (Phase 7 เพิ่ม column ใหม่ทีหลัง) | MySQL volume เดิมถูกสร้างจาก schema เก่าตอนทดสอบ Phase 6 — `db.create_all()` สร้างเฉพาะ**ตารางที่ยังไม่มี** ไม่ ALTER ตารางที่มีอยู่แล้วให้มี column ใหม่ | `docker compose down -v` ลบ volume เดิมแล้วให้ `db.create_all()` สร้างใหม่จาก schema ปัจจุบัน — บันทึกเป็นข้อจำกัดถาวรใน [`docs/21_Future_Work.md` ข้อ 16](21_Future_Work.md) (ทางแก้ระยะยาวคือตั้ง Flask-Migrate จริงจัง) |
| 7 | `POST /api/proposal/<id>/approve` คืน 500: FK constraint fails บน `approval.workflow_id` | ทดสอบ Docker/MySQL end-to-end เดียวกัน (ต่อจาก bug #6) | โค้ดเดิม hardcode `workflow_id=1` โดยไม่เช็คว่ามีแถวนั้นจริง — SQLite (ที่ pytest ใช้) ไม่บังคับ FK constraint โดย default เลยไม่เคยพังในเทสต์ แต่ MySQL บังคับจริง | เพิ่ม `_get_or_create_workflow(name)` ใน `workflow_actions.py` (pattern เดียวกับ `_get_or_create_document_type` ใน Phase 9) แทนเลข hardcode |

ทั้ง 7 bug ถูกจับได้ **ก่อน** ส่งมอบ เพราะมี automated test จริง + การตรวจสอบด้วยสายตาจริง +
การทดสอบกับ MySQL จริง (ไม่ใช่แค่ SQLite) — นี่คือเหตุผลที่บทนี้เน้นว่า "ทดสอบแล้วจริง" ไม่ใช่แค่
"เขียนแผนทดสอบไว้" โดยเฉพาะ bug #5-7 แสดงให้เห็นว่าการเช็คแค่ status code/byte header หรือ
ทดสอบกับ SQLite อย่างเดียวไม่พอ — dialect และสถานะ database ที่ต่างกันเผยบั๊กที่ซ่อนอยู่ได้

## 19.6 สิ่งที่ยังไม่ได้ทดสอบ (ช่องว่างที่ทราบ)

- Performance/load testing — ไม่ได้ทำ (ระบบยังอยู่ระดับ prototype/scaffold)
- Security penetration testing — ไม่ได้ทำ
- Resource อื่นที่ใช้ generic CRUD (เช่น `room`, `equipment`, `publication`, `ethics`) มี
  automated test เพียงบางส่วน (ผ่าน pattern เดียวกับที่ทดสอบใน `test_crud.py` แต่ไม่ได้เขียน
  test แยกทุกตาราง)
- Report/document ที่เหลือนอกจาก 3 รายงาน + 2 ประเภทเอกสารที่มี — ยังไม่มี
