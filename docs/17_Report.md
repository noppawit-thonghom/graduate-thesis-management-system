# บทที่ 17: รายงาน (Report)

## สถานะ: ✅ implement และทดสอบผ่านจริง (เดิมเป็นช่องว่าง ตอนนี้ทำแล้ว)

ตอนร่างบทนี้ครั้งแรกยังไม่มี report rendering engine — ตอนนี้มีแล้วและ export ได้จริงเป็น
**CSV, Excel (XLSX), และ PDF** ไม่ใช่แค่ metadata ตามที่ระบุไว้ในบทนี้เดิม

## 17.1 Report ที่ implement จริง (`backend/app/api/reports.py`)

| Endpoint | รายงาน | ตรงกับ spec ข้อ |
|---|---|---|
| `GET /api/reports/students-by-status` | รายชื่อนักศึกษาตามสถานะวิทยานิพนธ์ | รายงาน #1 |
| `GET /api/reports/lecturer-workload` | ภาระงานอาจารย์ที่ปรึกษา/กรรมการสอบ | รายงาน #6, #7 |
| `GET /api/reports/graduates` | รายชื่อผู้สำเร็จการศึกษา พร้อมเลขที่ใบรับรอง | รายงาน #15 |

ทุก endpoint รับ query param `?format=csv|xlsx|pdf` — ทดสอบแล้วว่าไฟล์ที่ได้เป็นของจริง
(CSV มี BOM ให้ Excel เปิดภาษาไทยถูกต้อง, XLSX เป็น zip archive จริงที่ขึ้นต้นด้วย `PK`, PDF
ขึ้นต้นด้วย `%PDF-` และเรนเดอร์ตารางด้วยฟอนต์ไทย NotoSansThai — ดู
[`docs/19_Testing.md § 19.5`](19_Testing.md))

## 17.2 สถาปัตยกรรม

`backend/app/services/report_generator.py` มีฟังก์ชัน `export(fmt, title, fieldnames, rows)`
ที่ dispatch ไปยัง `to_csv` / `to_xlsx` / `to_pdf_table` ตาม format — ทุก endpoint ใน
`reports.py` เพียง query ข้อมูลจริงจาก DB แล้วส่งต่อให้ `export()` ทำให้เพิ่ม report ใหม่ทำได้
เร็ว (query + fieldnames เท่านั้น ไม่ต้องเขียน export logic ซ้ำ)

ทุกครั้งที่ generate รายงาน ระบบสร้าง `report_template` (ถ้ายังไม่มี) และบันทึก `report_log`
(ใครสร้าง, เมื่อไร, ด้วย parameter อะไร) อัตโนมัติ — audit trail ของการสร้างรายงานเอง

## 17.3 รายงานที่ยังไม่ implement (จาก 17 รายการใน spec เดิม)

รายงานที่เหลือ (เช่น รายงาน SWOT, รายงานความเสี่ยง, รายงานเปรียบเทียบรายปี) ยังไม่ implement —
แต่ pattern ที่วางไว้ (`export()` + query) ทำให้เพิ่มได้ตรงไปตรงมาโดยไม่ต้องออกแบบสถาปัตยกรรมใหม่

## 17.4 หน้าจอ

`frontend/reports.html` — ปุ่มดาวน์โหลดแยกตาม format ต่อรายงาน ใช้
`apiDownload()` (`frontend/js/api.js`) ซึ่งดึงไฟล์ผ่าน `fetch` + Blob แทน `<a href>` ธรรมดา
เพราะต้องแนบ JWT Authorization header — ทดสอบผ่านจริงด้วย headless Chrome (ดู docs/19)
