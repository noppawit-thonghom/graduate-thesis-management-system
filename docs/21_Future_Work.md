# บทที่ 21: ข้อจำกัดและงานในอนาคต (Future Work)

## 21.1 ข้อจำกัดของระบบปัจจุบัน (Limitations) — สรุปรวมจากทุกบท

| # | ข้อจำกัด | รายละเอียดเพิ่มเติม |
|---|---|---|
| 1 | Generic CRUD ไม่กรองข้อมูลตามผู้ใช้ (no per-student/per-lecturer scoping) | ทุก role ที่ login เห็นข้อมูลทุกคนในตารางเดียวกัน — ดู [`docs/18_Security.md`](18_Security.md) |
| 2 | Permission model ไม่ dynamic | role check เป็น hardcoded string ใน decorator ไม่ได้ query จากตาราง `permissions` จริง |
| 3 | Workflow engine ทั่วไปยังไม่ walk อัตโนมัติ | `workflow_step`/`workflow_instance` มีแต่ยังต้อง manual insert — [`docs/16_Workflow.md`](16_Workflow.md) |
| 4 | ไม่มี state-transition guard บน `thesis.status` | เปลี่ยนสถานะข้ามขั้นได้ผ่าน generic CRUD โดยไม่ validate ลำดับ |
| 5 | Diagram ยังเป็น canvas เปล่า | `diagrams/*.drawio` ทั้ง 6 ไฟล์รอวาดจริง (มีผังข้อความแทนใน docs/08, 09, 10) |
| 6 | Redis ยังไม่ถูกใช้งานจริง | provision ไว้ใน `docker-compose.yml` ตามแผนสถาปัตยกรรม แต่ไม่มีโค้ด backend เชื่อมต่อ (caching/queue) |
| 7 | ไม่มี rate limiting / brute-force protection | โดยเฉพาะ `/api/login` |
| 8 | mysql.sql / postgresql.sql ยังแปลงไม่ครบ | มีตัวอย่าง 2 ตารางต่อไฟล์ ที่เหลือใช้ SQLAlchemy `db.create_all()` แทนได้ |
| 9 | ไม่มี business rule enum ระดับ DB constraint | เช่น `committee_role` บังคับผ่าน OpenAPI enum เท่านั้น ไม่ใช่ CHECK constraint |
| 10 | SMS/LINE ยังไม่ส่งจริง (อีเมลส่งจริงแล้ว — จำลองผ่าน Mailpit) | ไม่มี SMS/LINE gateway integration — ต้องมี credential บริการภายนอกจริง ดู [`docs/16_Workflow.md § 16.4`](16_Workflow.md) |
| 11 | Report engine มีแค่ 3 รายงาน | จาก 17 รายงานใน spec เดิม — pattern เพิ่มรายงานใหม่ทำได้เร็ว แต่ยังไม่ได้ทำครบ ดู [`docs/17_Report.md § 17.3`](17_Report.md) |
| 12 | Document generation มีแค่ 2 ประเภท | คำสั่งแต่งตั้งที่ปรึกษา/กรรมการเท่านั้น — หนังสือเชิญกรรมการภายนอก, แบบประเมิน, ใบรับรอง ฯลฯ ยังไม่ทำ |
| 13 | ไม่มี e-signature จริง | `document.is_signed`/`signed_file_path` มี field รองรับแล้วแต่ไม่มี integration กับบริการเซ็นเอกสารจริง |
| 14 | Eligibility rule evaluator รองรับ rule_key ที่กำหนดไว้ล่วงหน้าเท่านั้น | เพิ่ม `rule_key` ใหม่ต้องแก้โค้ด `eligibility.py::_evaluate_rule()` ไม่ใช่ config ล้วน ๆ |
| 15 | ไม่มีการเชื่อมต่อระบบภายนอก | ระบบทะเบียน/บุคลากร/ห้องสมุด/ตรวจการคัดลอก ฯลฯ ตามที่ระบุใน spec ข้อ 11 — ไม่มีระบบจริงให้เชื่อม |
| 16 | `db.create_all()` ไม่ migrate schema บน database ที่มีอยู่แล้ว | เพิ่ม column ใหม่ให้ table เดิม (เช่น Phase 7) จะไม่ถูกเพิ่มเข้า MySQL volume ที่มีอยู่ก่อน — ต้อง `docker compose down -v` (ลบ volume) หรือใช้ Flask-Migrate จริงจัง — พบจาก bug จริงตอนทดสอบ ดู [`docs/19_Testing.md § 19.5`](19_Testing.md) |

## 21.2 สิ่งที่ทำเสร็จแล้วจริง (เดิมเคยเป็นช่องว่าง)

| งาน | Phase | หลักฐาน |
|---|---|---|
| ✅ Containerization + CI | 6 | [`docs/20_Deployment.md`](20_Deployment.md) |
| ✅ Rule engine + eligibility check อัตโนมัติ พร้อมเหตุผลเจาะจง | 8 | `backend/app/api/eligibility.py` |
| ✅ Document generation (PDF+QR+เลขที่เอกสารอัตโนมัติ) | 9 | `backend/app/services/document_generator.py` |
| ✅ Progress tracking + revision comparison table | 10 | `backend/app/api/progress.py` |
| ✅ Role-specific dashboards (นักศึกษา/เจ้าหน้าที่/ประธานหลักสูตร/ผู้บริหาร) | 11 | `backend/app/api/dashboards.py` |
| ✅ Report engine (CSV/Excel/PDF export จริง) | 11 | `backend/app/api/reports.py` |
| ✅ Notification triggers อัตโนมัติจาก workflow events | 12 | `backend/app/services/notifier.py` |
| ✅ Frontend ครบ 9 หน้ารองรับฟีเจอร์ทั้งหมดข้างต้น | 13 | `frontend/*.html` |
| ✅ ส่งอีเมลจริง (จำลองผ่าน Mailpit ในเครื่อง ไม่ต้องมีบัญชีอีเมลจริง) | 15 | `backend/app/services/mailer.py`, `docker-compose.yml` (`mailpit` service) |

## 21.3 แนวทางพัฒนาต่อยอด (เรียงตามลำดับความสำคัญที่แนะนำ)

1. **Per-user data scoping** — เพิ่ม query filter ใน generic CRUD ตาม `user_id`/`role` เช่น
   student เห็นเฉพาะ thesis ของตัวเอง (ต้องเพิ่ม relationship `Student.user_id` → JWT identity)
2. **Dynamic permission** — เชื่อม `role_permissions` เข้ากับ `role_required()` แทน hardcoded list
3. **State-transition guard** — เขียน state machine validator สำหรับ `thesis.status`
4. **ขยาย report engine** — เพิ่มรายงานที่เหลือจาก 17 รายการใน spec โดยใช้ pattern เดิม
5. **SMS/LINE delivery จริง** — เชื่อม gateway จริง (ต้องมี credential ภายนอกจริง — อีเมลทำแล้ว)
6. **วาด diagram จริง** — แปลงผังข้อความใน docs/08-10 เป็น .drawio ที่มีภาพจริง
7. **เพิ่ม UI สำหรับ resource ที่เหลือ** — meeting scheduling form, publication, ethics, financial
8. **ใช้งาน Redis จริง** — session cache หรือ background job queue (Celery/RQ) แทนที่จะจอง service ไว้เฉยๆ
9. **e-signature integration** — เชื่อมบริการเซ็นเอกสารจริงสำหรับ `document.signed_file_path`
10. **ตั้ง Flask-Migrate จริงจัง** — แทนที่ `db.create_all()` เพื่อ migrate schema บน database ที่มีข้อมูลอยู่แล้วได้ปลอดภัย (ข้อจำกัด #16)

## 21.4 บทสรุป

โปรเจกต์นี้เริ่มจากไฟล์ planning เดียว (`Graduate-Thesis-Management-System.rtf`) แล้วขยายผ่าน
14 phase เป็นระบบที่ใช้งานได้จริง ครอบคลุมทั้ง database (92 ตาราง/521 fields), backend API
(482 operations รวม rule engine, document/report generation, notification triggers,
การส่งอีเมลจริงแบบจำลองในเครื่อง), frontend (9 หน้า), และเอกสารประกอบ 21 บท — ทุก chapter
ในเอกสารชุดนี้อ้างอิงจากของจริงที่ implement และทดสอบแล้ว (pytest 58 tests, browser E2E
หลายรอบ, Docker/MySQL end-to-end พบและแก้ bug จริง 7 จุด) แทนที่จะเป็นแผนงานเชิงทฤษฎี
เหมือนไฟล์ต้นฉบับ

ช่องว่างที่เหลือ (21.1) ล้วนเป็นงานต่อยอดที่ทำได้บน foundation ที่มีอยู่ ไม่ต้องออกแบบ
สถาปัตยกรรมใหม่ — โดยเฉพาะ generic CRUD pattern และ auto-generated documentation
(`generate_openapi.py`, `generate_data_dictionary.py`) ที่ทำให้การขยายระบบในอนาคตไม่ทำให้
เอกสารหลุด sync จากโค้ดจริงอีกต่อไป
