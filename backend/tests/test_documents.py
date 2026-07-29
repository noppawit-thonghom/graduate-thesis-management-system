import os
import shutil

import pytest

from app.services.document_generator import DOCUMENTS_DIR


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def _cleanup_generated_pdfs():
    yield
    if os.path.isdir(DOCUMENTS_DIR):
        shutil.rmtree(DOCUMENTS_DIR)


def _seed_thesis_with_advisor_and_committee(client, admin_token):
    client.post(
        "/api/programs",
        json={"program_id": 1, "program_name": "CS", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/students",
        json={
            "student_id": "6500001",
            "first_name": "Test",
            "last_name": "User",
            "email": "test@example.com",
            "program_id": 1,
            "status": "active",
        },
        headers=auth_headers(admin_token),
    )
    res = client.post(
        "/api/thesis",
        json={"student_id": "6500001", "title_th": "หัวข้อทดสอบ", "status": "approved"},
        headers=auth_headers(admin_token),
    )
    thesis_id = res.get_json()["thesis_id"]

    client.post(
        "/api/lecturers",
        json={"lecturer_id": 1, "first_name": "A", "last_name": "B", "email": "a@example.com"},
        headers=auth_headers(admin_token),
    )
    client.post(
        f"/api/thesis/{thesis_id}/assign-advisor",
        json={"lecturer_id": 1},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/committee/appoint",
        json={"thesis_id": thesis_id, "lecturer_id": 1, "committee_role": "chair"},
        headers=auth_headers(admin_token),
    )
    return thesis_id


def test_generate_advisor_order_produces_real_pdf(client, admin_token):
    thesis_id = _seed_thesis_with_advisor_and_committee(client, admin_token)

    res = client.post(
        "/api/documents/generate/advisor-order",
        json={"thesis_id": thesis_id},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 201
    body = res.get_json()
    assert body["document_no"].startswith("ADV-")
    assert body["qr_code_data"] == f"GAWMS-DOC:{body['document_no']}"

    with open(body["file_path"], "rb") as f:
        pdf_bytes = f.read()
    assert pdf_bytes[:5] == b"%PDF-"
    # Helvetica (reportlab's base14 default) has no Thai glyphs — it would
    # silently render Thai text as black boxes. Assert the embedded font is
    # actually the Thai-capable one, not a silent fallback to Helvetica.
    assert b"NotoSansThai" in pdf_bytes


def test_generate_advisor_order_requires_advisor_assigned(client, admin_token):
    client.post(
        "/api/programs",
        json={"program_id": 1, "program_name": "CS", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/students",
        json={
            "student_id": "6500002",
            "first_name": "No",
            "last_name": "Advisor",
            "email": "na@example.com",
            "program_id": 1,
            "status": "active",
        },
        headers=auth_headers(admin_token),
    )
    res = client.post(
        "/api/thesis",
        json={"student_id": "6500002", "title_th": "x", "status": "draft"},
        headers=auth_headers(admin_token),
    )
    thesis_id = res.get_json()["thesis_id"]

    res = client.post(
        "/api/documents/generate/advisor-order",
        json={"thesis_id": thesis_id},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 400


def test_download_and_verify_document(client, admin_token):
    thesis_id = _seed_thesis_with_advisor_and_committee(client, admin_token)
    res = client.post(
        "/api/documents/generate/committee-order",
        json={"thesis_id": thesis_id},
        headers=auth_headers(admin_token),
    )
    document = res.get_json()

    download_res = client.get(
        f"/api/documents/{document['document_id']}/download",
        headers=auth_headers(admin_token),
    )
    assert download_res.status_code == 200
    assert download_res.data[:5] == b"%PDF-"

    verify_res = client.get(f"/api/documents/verify/{document['document_no']}")
    assert verify_res.status_code == 200
    assert verify_res.get_json()["valid"] is True

    missing_res = client.get("/api/documents/verify/NOT-A-REAL-DOC")
    assert missing_res.status_code == 404


def test_document_generation_requires_role(client, student_token):
    res = client.post(
        "/api/documents/generate/advisor-order",
        json={"thesis_id": 1},
        headers=auth_headers(student_token),
    )
    assert res.status_code == 403
