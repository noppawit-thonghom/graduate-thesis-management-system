def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def _seed_thesis(client, admin_token):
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
        json={"student_id": "6500001", "title_th": "หัวข้อทดสอบ", "status": "draft"},
        headers=auth_headers(admin_token),
    )
    return res.get_json()["thesis_id"]


def test_defense_schedule_creates_meeting_and_exam(client, admin_token):
    thesis_id = _seed_thesis(client, admin_token)

    res = client.post(
        "/api/defense/schedule",
        json={
            "thesis_id": thesis_id,
            "meeting_type": "proposal_defense",
            "scheduled_at": "2026-08-01T09:00:00",
            "location": "Room 301",
        },
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 201
    body = res.get_json()
    assert body["meeting"]["thesis_id"] == thesis_id
    assert body["exam"]["thesis_id"] == thesis_id


def test_assign_advisor(client, admin_token):
    thesis_id = _seed_thesis(client, admin_token)
    client.post(
        "/api/lecturers",
        json={"lecturer_id": 1, "first_name": "A", "last_name": "B", "email": "a@example.com"},
        headers=auth_headers(admin_token),
    )

    res = client.post(
        f"/api/thesis/{thesis_id}/assign-advisor",
        json={"lecturer_id": 1, "advisor_role": "main"},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 201
    assert res.get_json()["lecturer_id"] == 1


def test_approve_proposal_updates_thesis_status(client, admin_token):
    thesis_id = _seed_thesis(client, admin_token)
    res = client.post(
        "/api/proposal",
        json={"thesis_id": thesis_id, "status": "submitted"},
        headers=auth_headers(admin_token),
    )
    proposal_id = res.get_json()["proposal_id"]

    res = client.post(
        f"/api/proposal/{proposal_id}/approve", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    assert res.get_json()["status"] == "approved"

    res = client.get(f"/api/thesis/{thesis_id}", headers=auth_headers(admin_token))
    assert res.get_json()["status"] == "approved"


def test_dashboard_summary(client, admin_token):
    _seed_thesis(client, admin_token)
    res = client.get("/api/dashboard/summary", headers=auth_headers(admin_token))
    assert res.status_code == 200
    body = res.get_json()
    assert body["thesis_by_status"]["draft"] == 1
