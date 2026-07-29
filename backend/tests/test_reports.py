def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def _seed_basic(client, admin_token):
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
            "status": "graduated",
        },
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/thesis",
        json={"student_id": "6500001", "title_th": "t", "status": "completed"},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/lecturers",
        json={"lecturer_id": 1, "first_name": "A", "last_name": "B", "email": "a@example.com"},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/degree_certificate",
        json={
            "certificate_id": 1,
            "student_id": "6500001",
            "certificate_no": "CERT-001",
            "issued_date": "2026-06-01",
        },
        headers=auth_headers(admin_token),
    )


def test_students_by_status_csv(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get(
        "/api/reports/students-by-status?format=csv", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    assert res.mimetype == "text/csv"
    text = res.data.decode("utf-8-sig")
    assert "6500001" in text
    assert "completed" in text


def test_students_by_status_xlsx(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get(
        "/api/reports/students-by-status?format=xlsx", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    assert res.data[:2] == b"PK"  # xlsx is a zip archive


def test_students_by_status_pdf(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get(
        "/api/reports/students-by-status?format=pdf", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    assert res.data[:5] == b"%PDF-"


def test_invalid_format_rejected(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get(
        "/api/reports/students-by-status?format=doc", headers=auth_headers(admin_token)
    )
    assert res.status_code == 400


def test_lecturer_workload_report(client, admin_token):
    _seed_basic(client, admin_token)
    client.post(
        "/api/thesis/1/assign-advisor",
        json={"lecturer_id": 1},
        headers=auth_headers(admin_token),
    )
    res = client.get(
        "/api/reports/lecturer-workload?format=csv", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    text = res.data.decode("utf-8-sig")
    assert "1" in text.splitlines()[1].split(",")[0]


def test_graduates_report_includes_certificate(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get("/api/reports/graduates?format=csv", headers=auth_headers(admin_token))
    text = res.data.decode("utf-8-sig")
    assert "CERT-001" in text


def test_report_generation_logs_report_log(client, admin_token):
    _seed_basic(client, admin_token)
    client.get("/api/reports/students-by-status?format=csv", headers=auth_headers(admin_token))
    res = client.get("/api/report_log", headers=auth_headers(admin_token))
    assert res.get_json()["total"] >= 1
