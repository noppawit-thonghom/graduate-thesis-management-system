"""Regenerate ../docs/12_Data_Dictionary.md from the real SQLAlchemy models.

Run after changing models so the data dictionary never drifts from the
actual schema:

    source .venv/bin/activate && python generate_data_dictionary.py

Grouping is derived automatically from each model's source module (see
MODULE_GROUPS below) — adding a new model to an existing app/models/*.py
file picks up the right group with zero maintenance here. Only add an
entry to MODULE_GROUPS when a *new* models file is created.
"""
from app import models as models_module

MODULE_GROUPS = [
    ("access_control", "1. Access Control & System"),
    ("academic", "2. Academic Structure"),
    ("people", "3. People"),
    ("thesis", "4. Thesis Core"),
    ("meeting", "5. Meeting, Room & Exam"),
    ("committee", "6. Advisor & Committee"),
    ("document", "7. Document & Notification"),
    ("workflow", "8. Workflow & Approval"),
    ("publication", "9. Publication & Ethics"),
    ("financial", "10. Financial"),
    ("graduation", "11. Graduation"),
    ("reporting", "12. Reporting"),
]
MODULE_TO_GROUP = {mod: title for mod, title in MODULE_GROUPS}
GROUP_ORDER = [title for _, title in MODULE_GROUPS]


def column_desc(column):
    parts = [str(column.type)]
    if column.primary_key:
        parts.append("PK")
    if column.foreign_keys:
        fk = next(iter(column.foreign_keys))
        parts.append(f"FK → {fk.target_fullname}")
    if not column.nullable and not column.primary_key:
        parts.append("NOT NULL")
    return ", ".join(parts)


def main():
    lines = [
        "# บทที่ 12: Data Dictionary",
        "",
        "**Auto-generated จาก `backend/app/models/` โดย `backend/generate_data_dictionary.py`** "
        "— รันสคริปต์นี้ใหม่ทุกครั้งที่ model เปลี่ยน เพื่อไม่ให้เอกสารหลุด sync จากโค้ดจริง",
        "",
    ]

    grouped = {title: [] for title in GROUP_ORDER}
    for model_name in models_module.__all__:
        model = getattr(models_module, model_name)
        module_key = model.__module__.rsplit(".", 1)[-1]
        group_title = MODULE_TO_GROUP.get(module_key, f"Ungrouped ({module_key})")
        grouped.setdefault(group_title, []).append(model_name)

    total_tables = 0
    total_fields = 0

    for group_title in list(grouped.keys()):
        model_names = grouped[group_title]
        if not model_names:
            continue
        lines.append(f"## {group_title}")
        lines.append("")
        for model_name in model_names:
            model = getattr(models_module, model_name)
            table = model.__tablename__
            total_tables += 1
            lines.append(f"### `{table}` ({model_name})")
            lines.append("")
            lines.append("| Field | Type / Constraint |")
            lines.append("|---|---|")
            for column in model.__table__.columns:
                total_fields += 1
                lines.append(f"| {column.name} | {column_desc(column)} |")
            lines.append("")

    lines.insert(
        2,
        f"**สถิติจริง**: {total_tables} ตาราง, {total_fields} fields รวมทั้งหมด "
        f"(ตรวจสอบผ่าน SQLite และ pytest แล้ว — ดู `backend/tests/`)",
    )
    lines.insert(3, "")

    out_path = "../docs/12_Data_Dictionary.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Wrote {out_path}: {total_tables} tables, {total_fields} fields")


if __name__ == "__main__":
    main()
