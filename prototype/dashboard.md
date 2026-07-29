# Prototype: Dashboard

## ภาพรวม
Dashboard กลาง แสดงสรุปข้อมูลตามบทบาทผู้ใช้งาน (Student / Advisor / Committee / Graduate Office / Executive / Admin)

## Wireframe (โครงร่าง)

```
┌─────────────────────────────────────────────┐
│ Header: Logo | Search | Notification | User  │
├───────────┬───────────────────────────────────┤
│ Sidebar   │  Summary Cards                     │
│ - Menu 1  │  ┌────────┐ ┌────────┐ ┌────────┐  │
│ - Menu 2  │  │ Card 1 │ │ Card 2 │ │ Card 3 │  │
│ - Menu 3  │  └────────┘ └────────┘ └────────┘  │
│           │  Chart / Timeline                  │
│           │  Recent Activity List              │
└───────────┴───────────────────────────────────┘
```

## องค์ประกอบหลัก
- Summary Cards (จำนวนวิทยานิพนธ์ตามสถานะ, ตารางสอบใกล้ถึง, คำร้องรออนุมัติ)
- กราฟความก้าวหน้า (Progress Chart)
- รายการแจ้งเตือนล่าสุด
- Quick Actions ตาม Role
