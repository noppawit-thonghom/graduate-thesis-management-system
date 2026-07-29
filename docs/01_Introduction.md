# บทที่ 1: บทนำ (Introduction)

## 1.1 Problem Statement

กระบวนการบริหารจัดการวิทยานิพนธ์ระดับบัณฑิตศึกษาในหลายมหาวิทยาลัยยังพึ่งพาการประสานงาน
ผ่านเอกสารกระดาษ อีเมล และสเปรดชีตแยกส่วนระหว่างหน่วยงาน (นักศึกษา, อาจารย์ที่ปรึกษา,
ประธานหลักสูตร, กรรมการสอบ, งานบัณฑิตศึกษา) ทำให้:

- ไม่มีสถานะกลาง (single source of truth) ของแต่ละวิทยานิพนธ์ — ต้องถามหลายฝ่ายเพื่อรู้ว่าอยู่ขั้นตอนไหน
- การแต่งตั้งอาจารย์ที่ปรึกษา/กรรมการสอบ และการอนุมัติหัวข้อ ทำผ่านเอกสารเวียนที่ตรวจสอบย้อนหลังยาก
- ไม่มี audit trail ว่าใครอนุมัติ/ปฏิเสธอะไร เมื่อไร
- การจัดตารางสอบและห้อง/อุปกรณ์ทำแบบ manual เสี่ยงชนกัน

## 1.2 Objectives

สถานะ **✅ = implement แล้ว**, **⚠️ = บางส่วน**, **❌ = ยังไม่ implement**

| # | วัตถุประสงค์ | สถานะ | หมายเหตุ |
|---|---|---|---|
| 1 | ให้นักศึกษายื่นคำร้องและติดตามสถานะผ่านระบบออนไลน์ | ⚠️ | เสนอหัวข้อ/proposal ทำได้ผ่าน `POST /api/thesis`, `/api/proposal` และมี dashboard เฉพาะนักศึกษา + notification อัตโนมัติแล้ว (`GET /api/dashboard/student/<id>`) แต่ยังไม่มีแนวคิด "คำร้อง" ทั่วไปสำหรับทุกประเภท (คำร้องขยายเวลา/ลาพัก มีตารางแล้วแต่ไม่มี UI) และยังไม่กรองข้อมูล generic CRUD เฉพาะของนักศึกษาคนนั้น (no per-student scoping — ดู [`docs/21_Future_Work.md`](21_Future_Work.md)) |
| 2 | ตรวจสอบคุณสมบัตินักศึกษาโดยอัตโนมัติ | ✅ | Rule engine จริง (`POST /api/eligibility/check`) ประเมินกฎที่ config ต่อหลักสูตรได้ (`eligibility_rule`) พร้อมเหตุผลเจาะจง ไม่ใช่แค่ "ไม่ผ่านเงื่อนไข" — ทดสอบผ่าน 5 automated tests |
| 3 | ลดการใช้เอกสารกระดาษและการกรอกข้อมูลซ้ำ | ⚠️ | ข้อมูลอยู่ใน DB กลาง + ออกเอกสารคำสั่งเป็น PDF อัตโนมัติแล้ว (ลดขั้นตอนกระดาษของคำสั่ง) แต่ยังไม่มี document **upload** จริงจากฝั่งนักศึกษา (มีแค่ metadata table) |
| 4 | เชื่อมโยงข้อมูลนักศึกษา อาจารย์ หลักสูตร และผลการศึกษา | ✅ | 92 ตาราง เชื่อม FK ครบ: `students`↔`programs`↔`curriculum`↔`courses`↔`course_registration`↔`gpa_record`, `students`↔`lecturers` ผ่าน `advisor`/`committee` |
| 5 | สนับสนุนการพิจารณาของอาจารย์ที่ปรึกษา ประธานหลักสูตร และคณะกรรมการ | ⚠️ | มี endpoint อนุมัติ/ปฏิเสธของ chairperson, assign-advisor, และ revision comparison + verify workflow ให้อาจารย์/กรรมการรับรองการแก้ไขทีละรายการแล้ว แต่ยังไม่มี workflow ให้ advisor comment ก่อนส่งต่อ chairperson (ตอนนี้ chairperson อนุมัติตรงได้เลย) |
| 6 | สร้างคำสั่งแต่งตั้งกรรมการ หนังสือเชิญ และเอกสารประกอบโดยอัตโนมัติ | ⚠️ | ออกคำสั่งแต่งตั้งอาจารย์ที่ปรึกษา/กรรมการเป็น PDF จริงพร้อม QR + เลขที่เอกสารอัตโนมัติแล้ว (`POST /api/documents/generate/*`) แต่หนังสือเชิญกรรมการภายนอก/แบบประเมิน/ใบรับรองยังไม่ทำ — ดู [`docs/17_Report.md`](17_Report.md) |
| 7 | เก็บประวัติการอนุมัติและการแก้ไขอย่างตรวจสอบย้อนหลังได้ | ⚠️ | ตาราง `approval` บันทึกอัตโนมัติเมื่อ approve/reject, `revision_item.verified_by` บันทึกผู้รับรองการแก้ไขแต่ละรายการ แต่ `audit_log` ทั่วไปยังไม่ auto-populate ทุก action — ดู [`docs/18_Security.md § 18.5`](18_Security.md) |
| 8 | สร้างรายงานสำหรับผู้บริหารและงานประกันคุณภาพ | ✅ | Dashboard แยก 4 role (นักศึกษา/เจ้าหน้าที่/ประธานหลักสูตร/ผู้บริหาร) + report engine export CSV/Excel/PDF จริง 3 รายงาน — ดู [`docs/17_Report.md`](17_Report.md) |

รายการ "งานต่อยอดที่แนะนำ" ที่เกี่ยวข้องโดยตรงกับช่องว่างข้างต้นอยู่ใน
[`docs/21_Future_Work.md § 21.3`](21_Future_Work.md)

## 1.3 Scope

ระบบที่ implement จริงในโปรเจกต์นี้ (ดูสรุปสถานะที่ [`docs/21_Future_Work.md`](21_Future_Work.md))
ครอบคลุม:

- ฐานข้อมูล 92 ตาราง 521 fields ([`database/schema.sql`](../database/schema.sql))
- REST API 208 paths / 482 operations พร้อม JWT auth + RBAC ([`backend/`](../backend/))
- Frontend เว็บ 9 หน้า ครอบคลุม login, dashboard (แยก role), students, thesis, committee,
  eligibility, documents, reports, notifications ([`frontend/`](../frontend/))
- Workflow endpoints เฉพาะ: อนุมัติ/ปฏิเสธหัวข้อ, จัดตารางสอบ, แต่งตั้งอาจารย์ที่ปรึกษา,
  แต่งตั้งกรรมการ, ตรวจสอบคุณสมบัติอัตโนมัติ, ออกเอกสารคำสั่ง, รับรองการแก้ไข
- Notification อัตโนมัติเมื่อเกิดเหตุการณ์สำคัญ (in-app เท่านั้น — ดู 21_Future_Work.md)

นอก scope ของเวอร์ชันนี้ (ดูรายละเอียดใน [`docs/21_Future_Work.md`](21_Future_Work.md)):
การส่งอีเมล/SMS/LINE จริง (มีแค่ in-app notification), การกรองข้อมูลแบบ per-student ใน
generic CRUD, dynamic permission จากตาราง `permissions`, และ workflow engine ทั่วไปที่ยัง
ต้อง manual insert

## 1.4 Stakeholder

| Stakeholder | บทบาทในระบบ (role ใน RBAC) |
|---|---|
| นักศึกษา | `student` |
| อาจารย์ที่ปรึกษา | `advisor` |
| ประธานหลักสูตร | `chairperson` |
| กรรมการสอบ | `committee` |
| เจ้าหน้าที่งานบัณฑิตศึกษา | `graduate_office` |
| ผู้บริหาร | `executive` |
| ผู้ดูแลระบบ | `admin` |

ดูรายละเอียดสิทธิ์แต่ละ role ใน [`docs/06_User_Roles.md`](06_User_Roles.md)

## 1.5 Significance of the Study

ระบบนี้ไม่ได้จำกัดเฉพาะ "ระบบบริหารวิทยานิพนธ์" ทั่วไป แต่ออกแบบให้ครอบคลุมกระบวนการ
งานบัณฑิตศึกษาทั้งวงจร (ตั้งแต่การแต่งตั้งอาจารย์ที่ปรึกษา จนถึงการสำเร็จการศึกษาและออกใบรับรอง)
ทำให้เหมาะสำหรับใช้เป็นหัวข้อวิทยานิพนธ์ระดับปริญญาโท/เอก และมีศักยภาพต่อยอดเป็นระบบใช้งานจริง

## 1.6 Expected Outcomes

- ระบบที่ deploy และใช้งานได้จริง (ทดสอบแล้วด้วย automated test 20 รายการ + browser E2E test)
- เอกสารประกอบครบ 21 บท + ภาคผนวก ที่ตรงกับสิ่งที่ implement จริง (ไม่ใช่แค่แผนงาน)
- Data model และ API design ที่ขยายต่อยอดได้ (generic CRUD pattern ครอบคลุมทุกตาราง)
