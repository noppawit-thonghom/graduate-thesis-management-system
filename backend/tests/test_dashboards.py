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
            "status": "active",
        },
        headers=auth_headers(admin_token),
    )
    res = client.post(
        "/api/thesis",
        json={"student_id": "6500001", "title_th": "t", "status": "approved"},
        headers=auth_headers(admin_token),
    )
    return res.get_json()["thesis_id"]


def test_student_dashboard(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get("/api/dashboard/student/6500001", headers=auth_headers(admin_token))
    assert res.status_code == 200
    body = res.get_json()
    assert body["thesis_count"] == 1
    assert body["current_thesis_status"] == "approved"


def test_student_dashboard_not_found(client, admin_token):
    res = client.get("/api/dashboard/student/nope", headers=auth_headers(admin_token))
    assert res.status_code == 404


def test_officer_dashboard_requires_role(client, student_token):
    res = client.get("/api/dashboard/officer", headers=auth_headers(student_token))
    assert res.status_code == 403


def test_officer_dashboard(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get("/api/dashboard/officer", headers=auth_headers(admin_token))
    assert res.status_code == 200
    body = res.get_json()
    assert body["theses_without_committee"] == 1


def test_chairperson_dashboard(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get("/api/dashboard/chairperson", headers=auth_headers(admin_token))
    assert res.status_code == 200
    assert res.get_json()["thesis_by_status"]["approved"] == 1


def test_executive_dashboard(client, admin_token):
    _seed_basic(client, admin_token)
    res = client.get("/api/dashboard/executive", headers=auth_headers(admin_token))
    assert res.status_code == 200
    body = res.get_json()
    assert body["total_students"] == 1
    assert body["approved_topics"] == 1
