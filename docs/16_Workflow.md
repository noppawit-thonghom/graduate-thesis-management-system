# บทที่ 16: Workflow

## 16.1 Workflow Engine (schema)

ตาราง `workflow` / `workflow_step` / `workflow_instance` / `approval` / `approval_history` /
`signature` (กลุ่ม "8. Workflow & Approval" ใน schema) ออกแบบไว้เป็น generic workflow engine
ที่รองรับ multi-step approval ใด ๆ — ปัจจุบัน**เข้าถึงได้ผ่าน generic CRUD เท่านั้น**
ยังไม่มี engine ที่ walk ผ่าน `workflow_step` อัตโนมัติ (เช่น auto-advance ไป step ถัดไปเมื่อ
step ปัจจุบันอนุมัติแล้ว) — นี่คือช่องว่างที่ตั้งใจเก็บไว้เป็น future work

## 16.2 Business Logic ที่ implement จริง (ไม่ผ่าน generic workflow engine)

สอง endpoint ต่อไปนี้เขียน logic เฉพาะตรง ๆ ใน `workflow_actions.py` แทนที่จะเดินผ่าน
`workflow_step` เพราะ flow ไม่ซับซ้อนพอที่จะคุ้มกับ overhead ของ generic engine:

```python
# proposal approve → เปลี่ยน 2 สถานะ + insert audit record แบบ atomic
proposal.status = "approved"
thesis.status = "approved"
approval = Approval(..., status="approved", decided_at=datetime.utcnow())
db.session.commit()
```

```python
# defense schedule → สร้าง 2 record ผูกกันแบบ atomic (flush เพื่อได้ FK ก่อน commit)
meeting = Meeting(...); db.session.add(meeting); db.session.flush()
exam = Exam(meeting_id=meeting.meeting_id, ...)
db.session.commit()
```

## 16.3 State Machine ของ `thesis.status`

```
draft → proposed → approved → defense → revision → completed
                       ↑___________________|
                   (ถ้าสอบไม่ผ่าน กลับไป revision แล้ววนสอบใหม่)
```

สถานะที่ implement เปลี่ยนแปลงจริงในโค้ด: `approve_proposal()` เปลี่ยน `thesis.status` เป็น
`"approved"` เท่านั้น — การเปลี่ยนสถานะอื่น ๆ (defense/revision/completed) ยังทำผ่าน generic
CRUD (`PUT /api/thesis/<id>`) โดยตรง ไม่มี validation ว่าเปลี่ยนสถานะตามลำดับที่ถูกต้อง
(ดู 21_Future_Work.md — ควรเพิ่ม state-transition guard)

## 16.4 Notification Flow

### ✅ In-app notification: implement และทดสอบผ่านจริง

`backend/app/services/notifier.py` มีฟังก์ชัน `notify(user_id, message)` เดียวที่ทุก workflow
endpoint เรียกใช้เมื่อเกิดเหตุการณ์สำคัญ — สร้างแถวใน `notification` table อัตโนมัติ **ไม่ต้อง
สร้างเองผ่าน generic CRUD อีกต่อไป**:

| เหตุการณ์ | ผู้รับแจ้งเตือน | Endpoint ที่ trigger |
|---|---|---|
| อนุมัติ/ปฏิเสธหัวข้อ | นักศึกษา (พร้อมเหตุผลถ้าปฏิเสธ) | `POST /api/proposal/<id>/approve\|reject` |
| จัดตารางสอบ | นักศึกษา + อาจารย์ที่ปรึกษาทุกคน | `POST /api/defense/schedule` |
| แต่งตั้งอาจารย์ที่ปรึกษา | อาจารย์ที่ได้รับแต่งตั้ง + นักศึกษา | `POST /api/thesis/<id>/assign-advisor` |
| แต่งตั้งกรรมการสอบ | กรรมการที่ได้รับแต่งตั้ง | `POST /api/committee/appoint` |
| ออกเอกสารคำสั่ง | อาจารย์/กรรมการที่เกี่ยวข้อง | `POST /api/documents/generate/*` |
| รับรองการแก้ไข | นักศึกษา | `POST /api/revision_item/<id>/verify` |

`notify()` เป็น no-op เงียบ ๆ ถ้า `user_id` เป็น `None` (เช่น student/lecturer record ที่ยังไม่ได้
ผูกกับ `users` account) — ทดสอบเจาะจงไว้ว่าไม่ throw exception ใน
`backend/tests/test_notifications.py::test_unlinked_student_does_not_crash_notification`

ดูได้ที่หน้า `frontend/notifications.html` (ดึงผ่าน `/api/me` เพื่อรู้ตัวตน แล้วกรอง
`/api/notification` ฝั่ง client — ดู [`docs/21_Future_Work.md`](21_Future_Work.md) เรื่อง
per-user filtering ฝั่ง backend ที่ยังไม่ทำ)

### ✅ Email: ส่งจริงแบบ "จำลองในเครื่อง" (local simulation) — ทดสอบผ่าน end-to-end จริง

`backend/app/services/mailer.py` ส่ง SMTP email **จริง** ผ่าน `smtplib` — แต่ชี้ไปที่
[Mailpit](https://github.com/axllent/mailpit) ซึ่งเป็น fake SMTP catcher ที่รันในเครื่องเอง
(service `mailpit` ใน `docker-compose.yml`) แทนผู้ให้บริการอีเมลจริงภายนอก หลักการเดียวกับที่
ตัดสินใจไม่ทำ Firebase Cloud Functions ก่อนหน้านี้ในโปรเจกต์ (ต้องพึ่งบัญชี/credential จริง) —
ต่างกันตรงที่ Mailpit ทำให้ "ส่งอีเมลจริง" ทดสอบได้เต็มรูปแบบในเครื่องเปล่า ๆ โดยไม่ต้องมี
บัญชีอีเมลจริงเลย

`notify()` เรียก `send_email()` ให้ทุกครั้งที่มี `user.email` (ดึงจากตาราง `users`) แล้วบันทึกผล
ลง `email_log` (`status = sent/failed`) — ทดสอบยืนยันแล้วว่า**ส่งจริงและรับจริง** ผ่าน
`docker compose up` เต็ม stack (MySQL + Mailpit + Gunicorn + Nginx): อนุมัติหัวข้อ →
เปิด http://127.0.0.1:8025 (Mailpit web UI) → เห็นอีเมลภาษาไทยที่ถูกต้องจริงในกล่องขาเข้า —
ดู [`docs/19_Testing.md § 19.5`](19_Testing.md)

ระหว่าง pytest (ไม่มี Mailpit รันอยู่) `send_email()` fail แบบ graceful (`status="failed"`
ใน `email_log` แต่ไม่ throw exception) — ทดสอบทั้งสอง path (mock สำเร็จ/ล้มเหลว) ใน
`backend/tests/test_mailer.py`

### ⏳ ยังไม่ implement: SMS/LINE และการส่งอีเมลไปยังผู้ให้บริการจริงภายนอก

ตาราง `notification_template` / `notification_channel` / `sms_log` มีครบและเข้าถึงได้ผ่าน
generic CRUD แต่**ไม่มีการส่ง SMS/LINE จริง** (ไม่มี gateway integration) และการส่งอีเมลไปยัง
ผู้ให้บริการจริง (SendGrid/SES/Gmail SMTP ฯลฯ) ยังไม่ได้ทำ — แค่เปลี่ยนค่า `MAIL_SERVER`/
`MAIL_PORT` ใน environment ก็ใช้ `mailer.py` เดิมส่งไปยังผู้ให้บริการจริงได้ทันที (โค้ดไม่ต้องแก้)
แต่ต้องมี credential จริงซึ่งอยู่นอกเหนือขอบเขตที่ทดสอบได้ในเครื่องเปล่า ๆ — ดู
[`docs/21_Future_Work.md`](21_Future_Work.md)
