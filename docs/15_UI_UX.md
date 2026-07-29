# บทที่ 15: การออกแบบ UI/UX

## 15.1 หน้าจอที่ implement จริง (9 หน้า, `frontend/`)

| หน้า | ไฟล์ | Role ที่เห็นในเมนู | ทดสอบแล้ว |
|---|---|---|---|
| Login | `index.html` | ทุกคน (ก่อน login) | ✅ screenshot จริง |
| Dashboard | `dashboard.html` | ทุก role (มี panel เฉพาะ role เพิ่ม) | ✅ screenshot จริง (แสดงข้อมูลจริงจาก DB) |
| Students | `students.html` | graduate_office, chairperson, admin | ✅ screenshot จริง (CRUD ทำงานจริง) |
| Thesis | `thesis.html` | ทุก role | ✅ E2E harness (create + list) |
| Committee | `committee.html` | graduate_office, chairperson, admin | ✅ E2E harness (appoint + list) |
| Eligibility | `eligibility.html` | graduate_office, chairperson, admin | ✅ E2E harness (form submit → real API result) |
| Documents | `documents.html` | graduate_office, chairperson, admin | ✅ screenshot จริง (ออกเอกสาร + list + download button) |
| Reports | `reports.html` | graduate_office, chairperson, executive, admin | ✅ screenshot + apiDownload ทดสอบทั้ง 3 format |
| Notifications | `notifications.html` | ทุก role | ✅ screenshot จริง (มุมมอง admin ว่างเปล่า vs มุมมอง student ที่มีข้อความจริง) |

ทุกหน้าทดสอบผ่าน headless Chrome จริง (ไม่ใช่แค่ curl) — ดูวิธีการทดสอบใน
[`docs/19_Testing.md`](19_Testing.md)

## 15.2 หลักการออกแบบ UX ที่ใช้จริง

- **ไม่มี framework/build step**: เปิดไฟล์ตรงจาก static server ได้ทันที ลด friction ตอน deploy
- **Role-aware navigation**: `frontend/js/nav.js` กรอง nav link ตาม `role` ที่เก็บใน
  `localStorage` (อ่านจาก JWT claim ตอน login) — เช่น role `student` จะไม่เห็นเมนู
  "Students"/"Committee"
- **Route guard**: ทุกหน้ายกเว้น login เรียก `requireAuth()` ก่อน render (`frontend/js/api.js`)
  ถ้าไม่มี token จะ redirect กลับ `index.html` ทันที
- **Error handling ที่มองเห็นได้**: ทุกฟอร์มมี `.error-text` element แสดงข้อความ error จาก API
  ตรง ๆ (ไม่ swallow exception เงียบ ๆ)
- **Responsive table**: ทุกตารางอยู่ใน `.table-wrap { overflow-x: auto }` ป้องกัน horizontal
  scroll ของทั้งหน้า
- **Dark mode**: `css/style.css` ใช้ `@media (prefers-color-scheme: dark)` รองรับ theme
  ของเบราว์เซอร์ผู้ใช้อัตโนมัติ
- **Auth-protected download**: `apiDownload()` (`js/api.js`) fetch ไฟล์ผ่าน Blob + `Authorization`
  header แทน `<a href>` ธรรมดา เพราะ endpoint export/download ต้องใช้ JWT — ปุ่มดาวน์โหลดใน
  `documents.html`/`reports.html` ใช้ pattern นี้ทั้งคู่

## 15.3 Visual Redesign (หลัง feedback ว่า UI ดูไม่ professional)

รีดีไซน์ครั้งใหญ่จาก topbar + flat card แบบเดิม เป็น sidebar layout สไตล์ SaaS admin จริง:

- **Sidebar navigation** (`renderNav()` ใน `nav.js`) แทน topbar เดิม — มี icon (inline SVG,
  ไม่พึ่ง icon font ภายนอก), active state, avatar + role badge + logout ที่ sidebar footer
- **Design tokens ผ่าน CSS custom properties**: สี (primary/success/danger/warning/info พร้อม
  soft-background คู่กัน), spacing, radius, shadow — กำหนดครั้งเดียวใน `:root` ของ
  `css/style.css` ใช้ซ้ำทุกหน้า ปรับ dark mode อัตโนมัติผ่าน `prefers-color-scheme`
- **Status badge ที่สื่อความหมายด้วยสี**: `statusBadge()` (`nav.js`) map สถานะ (draft/approved/
  rejected/active/graduated ฯลฯ) ไปยังสีที่เหมาะสมอัตโนมัติ ใช้ร่วมกันทุกหน้า (dashboard,
  students, thesis, committee)
- **Empty state ที่มีข้อความช่วยเหลือ** แทน `<td>ยังไม่มีข้อมูล</td>` เฉย ๆ — บอกผู้ใช้ว่าต้องทำ
  อะไรต่อ (เช่น "เพิ่มคนแรกด้วยฟอร์มด้านบน")
- **Skeleton loading state** บน dashboard stat cards ระหว่างรอ API ตอบกลับ
- **Responsive**: breakpoint ที่ 820px ยุบ sidebar เป็นแถบเมนูแนวนอนที่ scroll ได้ (แทนที่จะซ่อน
  หรือ hamburger menu) — ทดสอบแล้วที่ viewport 390×844 (มือถือ) ไม่มี horizontal scroll ของทั้ง
  หน้า (`overflow-x: hidden` บน `html, body`)
- **ฟอร์มจัดกลุ่มด้วย `<fieldset>`**: เช่น `students.html` แยกเป็น "ข้อมูลพื้นฐาน" /
  "ข้อมูลการศึกษา" / "ผลสอบภาษาอังกฤษ/วัดคุณสมบัติ" แทนฟอร์มยาวก้อนเดียว — ลด cognitive load

**ทดสอบยืนยันด้วย screenshot จริง** ทั้ง light mode, dark mode (`--force-dark-mode`), และ mobile
viewport ผ่าน headless Chrome — ดู [`docs/19_Testing.md`](19_Testing.md)

## 15.4 Data Completeness Fix

Feedback อีกจุดคือฟอร์มเก็บข้อมูลไม่ครบทั้งที่ schema มี field รองรับแล้ว (จาก Phase 7) —
แก้โดยขยาย 2 ฟอร์มหลัก:

- **`thesis.html`**: เพิ่ม keywords, background, objectives, research_questions, scope,
  conceptual_framework, methodology, expected_benefits (fieldset "รายละเอียดงานวิจัย")
- **`students.html`**: เพิ่ม phone, curriculum_id, admission_year, study_expire_date,
  english_test_type/score/date, qualifying_exam_status (fieldset แยกตามหมวด)

ตารางแสดงผลก็อัปเดตให้เห็นข้อมูลใหม่เหล่านี้ด้วย (เช่น คอลัมน์ English test score และสถานะ
สอบวัดคุณสมบัติในหน้า students) ไม่ใช่แค่เก็บเข้า DB เงียบ ๆ

## 15.5 ตัวอย่างหน้าจอจริง

- **Dashboard (role=admin)**: Sidebar แสดงครบ 8 เมนู, stat cards จาก `GET /api/dashboard/summary`
  บวก panel "มุมมองผู้บริหาร" จาก `GET /api/dashboard/executive` (เพราะ admin ก็เข้าถึง
  executive dashboard ได้) — ทดสอบด้วยข้อมูลจริงที่เชื่อมกันครบ (program→student+user→
  lecturer+user→thesis→advisor→committee→document→proposal approve)
- **Notifications (role=student จริง)**: หลัง assign-advisor และ proposal approve เกิดขึ้น
  หน้า notifications ของนักศึกษาที่ผูก `user_id` แสดงข้อความภาษาไทยที่ถูกต้อง 2 รายการ
  เรียงจากใหม่ไปเก่า — ยืนยันว่า notification trigger ทำงานจริงตลอด chain ไม่ใช่แค่ backend

## 15.6 ข้อจำกัดที่ทราบ

- Wireframe แบบ ASCII ใน `prototype/*.md` เป็น design ตั้งต้นก่อนเขียนโค้ดจริง — หน้าจอจริงที่
  implement (`frontend/*.html`) ยึดโครงเดียวกันแต่ปรับให้เรียบง่ายกว่า design เดิม
- ยังไม่มีหน้าจอสำหรับ resource อื่นที่เหลือ (เช่น meeting scheduling form, publication,
  ethics, financial) — ใช้ API ตรงผ่าน Postman ได้ แต่ยังไม่มี UI (ดู 21_Future_Work.md)
- Notifications page กรอง user ฝั่ง client (ดึงทั้งหมดแล้วกรองด้วย JS) เพราะ backend ยังไม่รองรับ
  filter query param — ใช้ได้จริงแต่ไม่ scale กับข้อมูลจำนวนมาก (ดู 21_Future_Work.md)
- Mobile รองรับแบบ **responsive web** เท่านั้น (sidebar ยุบเป็นแถบเมนู scroll ได้ที่ ≤820px) —
  ยังไม่ใช่ PWA/native app และยังไม่ได้แยก port/deployment เฉพาะสำหรับมือถือตามที่มีการเอ่ยถึง
  ไว้ในบทสนทนา (คำขอนั้นถูก interrupt ก่อนจะเริ่มทำ — ยังเป็นตัวเลือกที่ทำต่อได้ถ้าต้องการ)
