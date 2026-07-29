# Prototype: Admin Portal

## ภาพรวม
หน้าจอสำหรับผู้ดูแลระบบ ใช้บริหารจัดการผู้ใช้งาน สิทธิ์การเข้าถึง และการตั้งค่าระบบ

## หน้าจอหลัก
- User Management (สร้าง/แก้ไข/ปิดใช้งานผู้ใช้)
- Role & Permission Management (RBAC)
- Program / Curriculum Management
- System Settings
- Audit Log Viewer
- Backup & Restore

## Wireframe (โครงร่าง)

```
┌─────────────────────────────────────────────┐
│ User Management                              │
│  [+ Add User]  [Search........]              │
│  ┌───────────────────────────────────────┐   │
│  │ Username | Role | Status | Actions      │   │
│  └───────────────────────────────────────┘   │
├─────────────────────────────────────────────┤
│ Audit Log                                    │
│  วันที่ | ผู้ใช้ | Action | รายละเอียด          │
└─────────────────────────────────────────────┘
```
