# บทที่ 9: Sequence Diagram

## สถานะ diagram

ไฟล์ `diagrams/Sequence.drawio` เป็น canvas เปล่าพร้อมวาด — ผังข้อความด้านล่างสร้างจาก
โค้ดจริงใน `backend/app/api/workflow_actions.py` และยืนยันด้วย automated test

## 9.1 Proposal Approval Sequence (ตรงกับ `test_approve_proposal_updates_thesis_status`)

```
Chairperson        Flask API              Database
    │                   │                     │
    │ POST /proposal/1/approve                │
    │──────────────────▶│                     │
    │                   │ SELECT proposal(1)  │
    │                   │────────────────────▶│
    │                   │◀────────────────────│
    │                   │ SELECT thesis(...)  │
    │                   │────────────────────▶│
    │                   │◀────────────────────│
    │                   │ UPDATE proposal.status='approved'
    │                   │ UPDATE thesis.status='approved'
    │                   │ INSERT approval(...) │
    │                   │────────────────────▶│
    │                   │◀────── commit ───────│
    │◀── 200 {proposal} │                     │
```

## 9.2 Defense Scheduling Sequence (ตรงกับ `test_defense_schedule_creates_meeting_and_exam`)

```
Graduate Office     Flask API              Database
    │                   │                     │
    │ POST /defense/schedule                  │
    │  {thesis_id, meeting_type, scheduled_at}│
    │──────────────────▶│                     │
    │                   │ parse scheduled_at   │
    │                   │ (datetime.fromisoformat)
    │                   │ INSERT meeting        │
    │                   │────────────────────▶│
    │                   │◀── flush (get meeting_id)
    │                   │ INSERT exam(meeting_id)
    │                   │────────────────────▶│
    │                   │◀────── commit ───────│
    │◀ 201 {meeting,exam}│                     │
```

## 9.3 Generic CRUD Sequence (ใช้ร่วมกันทั้ง 90 ตาราง)

```
Client              Flask (crud_factory)    Database
    │                   │                     │
    │ POST /api/<table>│                     │
    │──────────────────▶│                     │
    │                   │ verify JWT           │
    │                   │ coerce date/datetime │
    │                   │  string fields        │
    │                   │ INSERT <table>        │
    │                   │────────────────────▶│
    │                   │◀────── commit ───────│
    │◀── 201 {record}   │                     │
```

## 9.4 Actor Chain (ภาพรวมตามที่ระบุใน planning เดิม)

```
Student → System → Advisor → Chairperson → Graduate Office → Committee → Database
```

Mapping จริง: `Student`/`Advisor`/... คือ *role ของผู้เรียก API* ไม่ใช่ actor แยกระบบ —
ทุกคนเรียกผ่าน Flask API เดียวกัน (`System`) ซึ่งบังคับ RBAC ก่อน touch `Database` เสมอ
