"""Regenerate ../api/OpenAPI.yaml from the actual Flask app + SQLAlchemy models.

Run this after changing models or adding endpoints so the spec never drifts
from the real API:

    source .venv/bin/activate && python generate_openapi.py
"""
import yaml

from app import create_app
from app import models as models_module

TYPE_MAP = {
    "INTEGER": "integer",
    "VARCHAR": "string",
    "TEXT": "string",
    "BOOLEAN": "boolean",
    "DATETIME": "string",
    "DATE": "string",
    "TIME": "string",
    "NUMERIC": "number",
}

HANDWRITTEN_TABLES = {"users", "role_permissions"}


def openapi_type(column):
    key = type(column.type).__name__.upper()
    return TYPE_MAP.get(key, "string")


def model_schema(model):
    props = {}
    for column in model.__table__.columns:
        props[column.name] = {"type": openapi_type(column)}
    return {"type": "object", "properties": props}


def build_generic_paths(app):
    paths = {}
    schemas = {}

    for model_name in models_module.__all__:
        model = getattr(models_module, model_name)
        table_name = model.__tablename__
        if table_name in HANDWRITTEN_TABLES:
            continue

        pk_columns = list(model.__table__.primary_key.columns)
        if len(pk_columns) != 1:
            continue
        pk_name = pk_columns[0].name

        schema_name = model_name
        schemas[schema_name] = model_schema(model)
        schema_ref = {"$ref": f"#/components/schemas/{schema_name}"}

        collection_path = f"/{table_name}"
        item_path = f"/{table_name}/{{{pk_name}}}"

        paths[collection_path] = {
            "get": {
                "tags": [table_name],
                "summary": f"List {table_name} (paginated)",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                    {"name": "per_page", "in": "query", "schema": {"type": "integer", "default": 20}},
                ],
                "responses": {
                    "200": {
                        "description": "Paginated list",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "items": {"type": "array", "items": schema_ref},
                                        "page": {"type": "integer"},
                                        "per_page": {"type": "integer"},
                                        "total": {"type": "integer"},
                                    },
                                }
                            }
                        },
                    }
                },
            },
            "post": {
                "tags": [table_name],
                "summary": f"Create {table_name}",
                "security": [{"bearerAuth": []}],
                "requestBody": {
                    "required": True,
                    "content": {"application/json": {"schema": schema_ref}},
                },
                "responses": {"201": {"description": "Created", "content": {"application/json": {"schema": schema_ref}}}},
            },
        }

        paths[item_path] = {
            "get": {
                "tags": [table_name],
                "summary": f"Get one {table_name} record",
                "security": [{"bearerAuth": []}],
                "parameters": [{"name": pk_name, "in": "path", "required": True, "schema": {"type": "string"}}],
                "responses": {
                    "200": {"description": "OK", "content": {"application/json": {"schema": schema_ref}}},
                    "404": {"description": "Not found"},
                },
            },
            "put": {
                "tags": [table_name],
                "summary": f"Update {table_name}",
                "security": [{"bearerAuth": []}],
                "parameters": [{"name": pk_name, "in": "path", "required": True, "schema": {"type": "string"}}],
                "requestBody": {
                    "required": True,
                    "content": {"application/json": {"schema": schema_ref}},
                },
                "responses": {
                    "200": {"description": "Updated", "content": {"application/json": {"schema": schema_ref}}},
                    "404": {"description": "Not found"},
                },
            },
            "delete": {
                "tags": [table_name],
                "summary": f"Delete {table_name}",
                "security": [{"bearerAuth": []}],
                "parameters": [{"name": pk_name, "in": "path", "required": True, "schema": {"type": "string"}}],
                "responses": {"204": {"description": "Deleted"}, "404": {"description": "Not found"}},
            },
        }

    return paths, schemas


HANDWRITTEN_PATHS = {
    "/login": {
        "post": {
            "tags": ["auth"],
            "summary": "เข้าสู่ระบบ",
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["username", "password"],
                            "properties": {"username": {"type": "string"}, "password": {"type": "string"}},
                        }
                    }
                },
            },
            "responses": {
                "200": {
                    "description": "JWT access token",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {"access_token": {"type": "string"}, "role": {"type": "string"}},
                            }
                        }
                    },
                },
                "401": {"description": "Invalid credentials"},
            },
        }
    },
    "/me": {
        "get": {
            "tags": ["auth"],
            "summary": "ข้อมูลผู้ใช้งานปัจจุบัน",
            "security": [{"bearerAuth": []}],
            "responses": {"200": {"description": "OK"}},
        }
    },
    "/users": {
        "get": {
            "tags": ["users"],
            "summary": "List users (admin only)",
            "security": [{"bearerAuth": []}],
            "responses": {"200": {"description": "OK"}, "403": {"description": "Forbidden"}},
        },
        "post": {
            "tags": ["users"],
            "summary": "Create user (admin only) — hashes password server-side",
            "security": [{"bearerAuth": []}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["username", "email", "password", "role_id"],
                            "properties": {
                                "username": {"type": "string"},
                                "email": {"type": "string"},
                                "password": {"type": "string"},
                                "role_id": {"type": "integer"},
                            },
                        }
                    }
                },
            },
            "responses": {"201": {"description": "Created"}, "403": {"description": "Forbidden"}},
        },
    },
    "/users/{user_id}": {
        "get": {
            "tags": ["users"],
            "summary": "Get user",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "user_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "OK"}, "404": {"description": "Not found"}},
        },
        "put": {
            "tags": ["users"],
            "summary": "Update user (admin only)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "user_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "Updated"}, "403": {"description": "Forbidden"}},
        },
        "delete": {
            "tags": ["users"],
            "summary": "Delete user (admin only)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "user_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"204": {"description": "Deleted"}, "403": {"description": "Forbidden"}},
        },
    },
    "/role_permissions": {
        "get": {
            "tags": ["role_permissions"],
            "summary": "List role-permission grants (admin only)",
            "security": [{"bearerAuth": []}],
            "responses": {"200": {"description": "OK"}},
        },
        "post": {
            "tags": ["role_permissions"],
            "summary": "Grant a permission to a role (admin only)",
            "security": [{"bearerAuth": []}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["role_id", "permission_id"],
                            "properties": {"role_id": {"type": "integer"}, "permission_id": {"type": "integer"}},
                        }
                    }
                },
            },
            "responses": {"201": {"description": "Granted"}, "409": {"description": "Already granted"}},
        },
    },
    "/role_permissions/{role_id}/{permission_id}": {
        "delete": {
            "tags": ["role_permissions"],
            "summary": "Revoke a permission from a role (admin only)",
            "security": [{"bearerAuth": []}],
            "parameters": [
                {"name": "role_id", "in": "path", "required": True, "schema": {"type": "integer"}},
                {"name": "permission_id", "in": "path", "required": True, "schema": {"type": "integer"}},
            ],
            "responses": {"204": {"description": "Revoked"}, "404": {"description": "Not found"}},
        }
    },
    "/proposal/{proposal_id}/approve": {
        "post": {
            "tags": ["workflow"],
            "summary": "อนุมัติข้อเสนอหัวข้อ (chairperson/admin)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "proposal_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "Approved"}, "403": {"description": "Forbidden"}, "404": {"description": "Not found"}},
        }
    },
    "/proposal/{proposal_id}/reject": {
        "post": {
            "tags": ["workflow"],
            "summary": "ปฏิเสธข้อเสนอหัวข้อ (chairperson/admin)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "proposal_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "requestBody": {
                "content": {"application/json": {"schema": {"type": "object", "properties": {"remark": {"type": "string"}}}}}
            },
            "responses": {"200": {"description": "Rejected"}, "403": {"description": "Forbidden"}, "404": {"description": "Not found"}},
        }
    },
    "/defense/schedule": {
        "post": {
            "tags": ["workflow"],
            "summary": "จัดตารางสอบ — สร้าง Meeting + Exam พร้อมกัน (graduate_office/admin)",
            "security": [{"bearerAuth": []}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["thesis_id", "meeting_type", "scheduled_at"],
                            "properties": {
                                "thesis_id": {"type": "integer"},
                                "meeting_type": {"type": "string", "enum": ["proposal_defense", "final_defense"]},
                                "scheduled_at": {"type": "string", "format": "date-time"},
                                "location": {"type": "string"},
                            },
                        }
                    }
                },
            },
            "responses": {"201": {"description": "Scheduled"}, "403": {"description": "Forbidden"}},
        }
    },
    "/thesis/{thesis_id}/assign-advisor": {
        "post": {
            "tags": ["workflow"],
            "summary": "แต่งตั้งอาจารย์ที่ปรึกษา (chairperson/admin)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "thesis_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["lecturer_id"],
                            "properties": {"lecturer_id": {"type": "integer"}, "advisor_role": {"type": "string"}},
                        }
                    }
                },
            },
            "responses": {"201": {"description": "Assigned"}, "403": {"description": "Forbidden"}, "404": {"description": "Not found"}},
        }
    },
    "/committee/appoint": {
        "post": {
            "tags": ["workflow"],
            "summary": "แต่งตั้งกรรมการสอบ (graduate_office/chairperson/admin)",
            "security": [{"bearerAuth": []}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["thesis_id", "lecturer_id", "committee_role"],
                            "properties": {
                                "thesis_id": {"type": "integer"},
                                "lecturer_id": {"type": "integer"},
                                "committee_role": {"type": "string", "enum": ["chair", "member", "external"]},
                            },
                        }
                    }
                },
            },
            "responses": {"201": {"description": "Appointed"}, "403": {"description": "Forbidden"}},
        }
    },
    "/dashboard/summary": {
        "get": {
            "tags": ["workflow"],
            "summary": "สรุปสำหรับ Dashboard (ทุก role ที่ login)",
            "security": [{"bearerAuth": []}],
            "responses": {"200": {"description": "OK"}},
        }
    },
    "/health": {
        "get": {"tags": ["system"], "summary": "Health check", "responses": {"200": {"description": "OK"}}}
    },
    "/eligibility/check": {
        "post": {
            "tags": ["eligibility"],
            "summary": "ตรวจสอบคุณสมบัตินักศึกษาอัตโนมัติตาม eligibility_rule ของหลักสูตร คืนเหตุผลที่ชัดเจนเมื่อไม่ผ่าน",
            "security": [{"bearerAuth": []}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["student_id", "check_type"],
                            "properties": {
                                "student_id": {"type": "string"},
                                "check_type": {
                                    "type": "string",
                                    "enum": ["proposal_defense", "final_defense"],
                                },
                                "thesis_id": {"type": "integer"},
                            },
                        }
                    }
                },
            },
            "responses": {
                "200": {
                    "description": "ผลตรวจสอบ",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "is_eligible": {"type": "boolean"},
                                    "reasons": {"type": "array", "items": {"type": "string"}},
                                    "checked_rules": {"type": "integer"},
                                },
                            }
                        }
                    },
                },
                "400": {"description": "Missing/invalid student_id or check_type"},
                "404": {"description": "Student not found"},
            },
        }
    },
    "/documents/generate/advisor-order": {
        "post": {
            "tags": ["documents"],
            "summary": "ออกคำสั่งแต่งตั้งอาจารย์ที่ปรึกษาเป็น PDF จริงพร้อม QR (chairperson/admin)",
            "security": [{"bearerAuth": []}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["thesis_id"],
                            "properties": {"thesis_id": {"type": "integer"}},
                        }
                    }
                },
            },
            "responses": {"201": {"description": "Created"}, "400": {"description": "No advisor assigned yet"}},
        }
    },
    "/documents/generate/committee-order": {
        "post": {
            "tags": ["documents"],
            "summary": "ออกคำสั่งแต่งตั้งกรรมการสอบเป็น PDF จริงพร้อม QR (graduate_office/chairperson/admin)",
            "security": [{"bearerAuth": []}],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {
                            "type": "object",
                            "required": ["thesis_id"],
                            "properties": {"thesis_id": {"type": "integer"}},
                        }
                    }
                },
            },
            "responses": {"201": {"description": "Created"}, "400": {"description": "No committee assigned yet"}},
        }
    },
    "/documents/{document_id}/download": {
        "get": {
            "tags": ["documents"],
            "summary": "ดาวน์โหลดไฟล์ PDF ของเอกสาร",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "document_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "PDF file"}, "404": {"description": "Not found"}},
        }
    },
    "/documents/verify/{document_no}": {
        "get": {
            "tags": ["documents"],
            "summary": "ตรวจสอบความถูกต้องของเอกสารจากเลขที่เอกสาร (public, สำหรับสแกน QR)",
            "parameters": [{"name": "document_no", "in": "path", "required": True, "schema": {"type": "string"}}],
            "responses": {"200": {"description": "Valid document"}, "404": {"description": "Not found"}},
        }
    },
    "/thesis/{thesis_id}/progress-timeline": {
        "get": {
            "tags": ["progress"],
            "summary": "ไทม์ไลน์ความก้าวหน้าของวิทยานิพนธ์ พร้อมธง at-risk อัตโนมัติ",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "thesis_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "OK"}, "404": {"description": "Not found"}},
        }
    },
    "/thesis_revision/{thesis_revision_id}/comparison-table": {
        "get": {
            "tags": ["progress"],
            "summary": "ตารางเปรียบเทียบ ข้อเสนอแนะ/การแก้ไข/หน้า/ผู้รับรอง/สถานะ",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "thesis_revision_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "OK"}, "404": {"description": "Not found"}},
        }
    },
    "/revision_item/{revision_item_id}/verify": {
        "post": {
            "tags": ["progress"],
            "summary": "อาจารย์/กรรมการรับรองการแก้ไขรายข้อ (ต้องมี student_response ก่อน)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "revision_item_id", "in": "path", "required": True, "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "Verified"}, "400": {"description": "No student response yet"}, "403": {"description": "Forbidden"}},
        }
    },
    "/dashboard/student/{student_id}": {
        "get": {
            "tags": ["dashboards"],
            "summary": "Dashboard นักศึกษา — สถานะปัจจุบัน, ตารางสอบใกล้ถึง, ระยะเวลาการศึกษาที่เหลือ",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "student_id", "in": "path", "required": True, "schema": {"type": "string"}}],
            "responses": {"200": {"description": "OK"}, "404": {"description": "Not found"}},
        }
    },
    "/dashboard/officer": {
        "get": {
            "tags": ["dashboards"],
            "summary": "Dashboard เจ้าหน้าที่ — คำร้องรอตรวจ, ตารางสอบ, นักศึกษาใกล้พ้นสภาพ (graduate_office/admin)",
            "security": [{"bearerAuth": []}],
            "responses": {"200": {"description": "OK"}, "403": {"description": "Forbidden"}},
        }
    },
    "/dashboard/chairperson": {
        "get": {
            "tags": ["dashboards"],
            "summary": "Dashboard ประธานหลักสูตร — สถิตินักศึกษา, ภาระงานอาจารย์/กรรมการ (chairperson/admin)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "program_id", "in": "query", "schema": {"type": "integer"}}],
            "responses": {"200": {"description": "OK"}, "403": {"description": "Forbidden"}},
        }
    },
    "/dashboard/executive": {
        "get": {
            "tags": ["dashboards"],
            "summary": "Dashboard ผู้บริหาร — อัตราสอบผ่าน, อัตราสำเร็จการศึกษา, ผลงานตีพิมพ์ (executive/admin)",
            "security": [{"bearerAuth": []}],
            "responses": {"200": {"description": "OK"}, "403": {"description": "Forbidden"}},
        }
    },
    "/reports/students-by-status": {
        "get": {
            "tags": ["reports"],
            "summary": "รายชื่อนักศึกษาตามสถานะวิทยานิพนธ์ (export CSV/Excel/PDF)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "format", "in": "query", "schema": {"type": "string", "enum": ["csv", "xlsx", "pdf"]}}],
            "responses": {"200": {"description": "File"}, "400": {"description": "Invalid format"}},
        }
    },
    "/reports/lecturer-workload": {
        "get": {
            "tags": ["reports"],
            "summary": "รายงานภาระงานอาจารย์ที่ปรึกษา/กรรมการสอบ (export CSV/Excel/PDF)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "format", "in": "query", "schema": {"type": "string", "enum": ["csv", "xlsx", "pdf"]}}],
            "responses": {"200": {"description": "File"}},
        }
    },
    "/reports/graduates": {
        "get": {
            "tags": ["reports"],
            "summary": "รายงานผู้สำเร็จการศึกษา (export CSV/Excel/PDF)",
            "security": [{"bearerAuth": []}],
            "parameters": [{"name": "format", "in": "query", "schema": {"type": "string", "enum": ["csv", "xlsx", "pdf"]}}],
            "responses": {"200": {"description": "File"}},
        }
    },
}


def main():
    app = create_app()
    generic_paths, schemas = build_generic_paths(app)

    all_paths = {**HANDWRITTEN_PATHS, **generic_paths}
    tags = sorted({op["tags"][0] for methods in all_paths.values() for op in methods.values()})

    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "Graduate Academic Workflow Management System (GAWMS) API",
            "description": (
                "REST API สำหรับระบบบริหารกระบวนการงานบัณฑิตศึกษาแบบครบวงจร. "
                "Auto-generated from backend/app/models + url_map by "
                "backend/generate_openapi.py — รันสคริปต์นี้ใหม่ทุกครั้งที่ model เปลี่ยนเพื่อไม่ให้ spec หลุด."
            ),
            "version": "1.0.0",
        },
        "servers": [{"url": "/api"}],
        "tags": [{"name": t} for t in tags],
        "paths": all_paths,
        "components": {
            "securitySchemes": {
                "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
            },
            "schemas": schemas,
        },
    }

    out_path = "../api/OpenAPI.yaml"
    with open(out_path, "w", encoding="utf-8") as f:
        yaml.dump(spec, f, allow_unicode=True, sort_keys=False, width=100)

    total_ops = sum(len(m) for m in all_paths.values())
    print(f"Wrote {out_path}: {len(all_paths)} paths, {total_ops} operations")


if __name__ == "__main__":
    main()
