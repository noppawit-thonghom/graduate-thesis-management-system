# บทที่ 11: การออกแบบฐานข้อมูล (Database Design)

## 11.1 หลักการออกแบบ / Normalization

- ออกแบบระดับ 3NF: ทุกตาราง lookup แยกออกจากตารางธุรกรรม (เช่น `document_type`,
  `publication_type`, `notification_channel` แยกจาก `document`/`publication`/`notification`)
- History แยกออกจาก current-state เสมอ (เช่น `advisor` เก็บ assignment ปัจจุบัน,
  `advisor_history` เก็บ audit trail ของการเปลี่ยนแปลง — เช่นเดียวกับ `committee`/`committee_history`)
- ตารางเชื่อมความสัมพันธ์ many-to-many ใช้ junction table เสมอ (`role_permissions`,
  `course_registration`, `publication_author`)

**หมายเหตุความคลาดเคลื่อนจาก planning เดิม**: ตอนวางแผนแรกตั้งเป้า "800-1200 fields" —
ของจริงที่ implement และตรวจสอบผ่าน SQLAlchemy คือ **521 fields ใน 92 ตาราง**
(ดู [`docs/12_Data_Dictionary.md`](12_Data_Dictionary.md)) ซึ่งยังคงครอบคลุมทุก module
ที่ระบุไว้ตั้งแต่ต้น เพียงแต่ไม่ได้ over-normalize เกินความจำเป็นของแต่ละตาราง

## 11.2 รายชื่อตารางหลัก (92 ตาราง, 12 กลุ่ม)

ดูตารางสรุปแบบเต็มใน [`docs/10_ER_Diagram.md § 10.1`](10_ER_Diagram.md#101-ภาพรวม-92-ตาราง-แบ่งเป็น-12-กลุ่ม)

## 11.3 ความสัมพันธ์ระหว่างตาราง

ดู [`docs/10_ER_Diagram.md § 10.2`](10_ER_Diagram.md#102-ความสัมพันธ์หลัก-core-relationships)

## 11.4 Dialect Portability

| ไฟล์ | Dialect | สถานะ |
|---|---|---|
| [`database/schema.sql`](../database/schema.sql) | Neutral (ใช้จริงกับ SQLite ในการทดสอบ) | ✅ ทดสอบผ่าน `sqlite3 < schema.sql`, ครบ 92 ตาราง |
| [`database/mysql.sql`](../database/mysql.sql) | MySQL 8 (AUTO_INCREMENT, InnoDB, utf8mb4) | ⚠️ ตัวอย่าง 2 ตาราง, ที่เหลือ TODO แปลง pattern เดียวกัน |
| [`database/postgresql.sql`](../database/postgresql.sql) | PostgreSQL (SERIAL, TIMESTAMPTZ) | ⚠️ ตัวอย่าง 2 ตาราง, ที่เหลือ TODO แปลง pattern เดียวกัน |
| `backend/app/models/*.py` | SQLAlchemy ORM (dialect-agnostic) | ✅ ครบ 92 ตาราง ใช้จริงใน backend ทั้งหมด |

**ในทางปฏิบัติ**: การรัน backend จริงไม่ได้พึ่ง `mysql.sql`/`postgresql.sql` โดยตรง —
SQLAlchemy สร้างตารางจาก model ผ่าน `db.create_all()` (ดู `backend/seed.py`) ซึ่งใช้ได้กับทุก
dialect ที่ตั้งค่าใน `DATABASE_URL` เลย ไฟล์ `.sql` ทั้งสองมีไว้สำหรับทีมที่ต้องการรัน DDL ตรง ๆ
นอกเหนือจาก ORM
