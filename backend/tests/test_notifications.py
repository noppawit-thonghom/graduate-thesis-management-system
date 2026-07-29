def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def _all_notification_messages(client, admin_token):
    res = client.get("/api/notification?per_page=200", headers=auth_headers(admin_token))
    return [item["message"] for item in res.get_json()["items"]]


def _seed_with_linked_users(client, admin_token):
    """Creates a student and a lecturer, each linked to a real `users` row,
    since notify() no-ops when user_id is None (unlinked records)."""
    client.post(
        "/api/programs",
        json={"program_id": 1, "program_name": "CS", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )

    stu_user = client.post(
        "/api/users",
        json={
            "username": "stu_link",
            "email": "stu_link@example.com",
            "password": "pass1234",
            "role_id": 1,
        },
        headers=auth_headers(admin_token),
    ).get_json()

    lec_user = client.post(
        "/api/users",
        json={
            "username": "lec_link",
            "email": "lec_link@example.com",
            "password": "pass1234",
            "role_id": 2,
        },
        headers=auth_headers(admin_token),
    ).get_json()

    client.post(
        "/api/students",
        json={
            "student_id": "6500001",
            "user_id": stu_user["user_id"],
            "first_name": "Test",
            "last_name": "User",
            "email": "test@example.com",
            "program_id": 1,
            "status": "active",
        },
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/lecturers",
        json={
            "lecturer_id": 1,
            "user_id": lec_user["user_id"],
            "first_name": "A",
            "last_name": "B",
            "email": "a@example.com",
        },
        headers=auth_headers(admin_token),
    )

    res = client.post(
        "/api/thesis",
        json={"student_id": "6500001", "title_th": "หัวข้อทดสอบ", "status": "draft"},
        headers=auth_headers(admin_token),
    )
    thesis_id = res.get_json()["thesis_id"]
    return thesis_id


def test_assign_advisor_notifies_lecturer_and_student(client, admin_token):
    thesis_id = _seed_with_linked_users(client, admin_token)
    client.post(
        f"/api/thesis/{thesis_id}/assign-advisor",
        json={"lecturer_id": 1},
        headers=auth_headers(admin_token),
    )
    messages = _all_notification_messages(client, admin_token)
    assert any("อาจารย์ที่ปรึกษา" in m for m in messages)
    assert len(messages) == 2  # one to lecturer, one to student


def test_approve_and_reject_proposal_notify_student(client, admin_token):
    thesis_id = _seed_with_linked_users(client, admin_token)
    proposal_id = client.post(
        "/api/proposal",
        json={"thesis_id": thesis_id, "status": "submitted"},
        headers=auth_headers(admin_token),
    ).get_json()["proposal_id"]

    client.post(
        f"/api/proposal/{proposal_id}/approve", headers=auth_headers(admin_token)
    )
    messages = _all_notification_messages(client, admin_token)
    assert any("อนุมัติ" in m for m in messages)


def test_reject_proposal_notifies_with_reason(client, admin_token):
    thesis_id = _seed_with_linked_users(client, admin_token)
    proposal_id = client.post(
        "/api/proposal",
        json={"thesis_id": thesis_id, "status": "submitted"},
        headers=auth_headers(admin_token),
    ).get_json()["proposal_id"]

    client.post(
        f"/api/proposal/{proposal_id}/reject",
        json={"remark": "ขอบเขตกว้างเกินไป"},
        headers=auth_headers(admin_token),
    )
    messages = _all_notification_messages(client, admin_token)
    assert any("ขอบเขตกว้างเกินไป" in m for m in messages)


def test_defense_schedule_notifies_student_and_advisor(client, admin_token):
    thesis_id = _seed_with_linked_users(client, admin_token)
    client.post(
        f"/api/thesis/{thesis_id}/assign-advisor",
        json={"lecturer_id": 1},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/defense/schedule",
        json={
            "thesis_id": thesis_id,
            "meeting_type": "proposal_defense",
            "scheduled_at": "2026-08-01T09:00:00",
        },
        headers=auth_headers(admin_token),
    )
    messages = _all_notification_messages(client, admin_token)
    assert any("กำหนดสอบ" in m for m in messages)
    assert any("มีนัดสอบ" in m for m in messages)


def test_appoint_committee_notifies_lecturer(client, admin_token):
    thesis_id = _seed_with_linked_users(client, admin_token)
    client.post(
        "/api/committee/appoint",
        json={"thesis_id": thesis_id, "lecturer_id": 1, "committee_role": "chair"},
        headers=auth_headers(admin_token),
    )
    messages = _all_notification_messages(client, admin_token)
    assert any("กรรมการสอบ" in m for m in messages)


def test_document_generation_notifies_lecturer(client, admin_token):
    thesis_id = _seed_with_linked_users(client, admin_token)
    client.post(
        f"/api/thesis/{thesis_id}/assign-advisor",
        json={"lecturer_id": 1},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/documents/generate/advisor-order",
        json={"thesis_id": thesis_id},
        headers=auth_headers(admin_token),
    )
    messages = _all_notification_messages(client, admin_token)
    assert any("ออกเอกสาร" in m for m in messages)


def test_unlinked_student_does_not_crash_notification(client, admin_token):
    """Student/lecturer with no linked users row (user_id=None) — notify()
    should silently no-op rather than raising or creating a broken row."""
    client.post(
        "/api/programs",
        json={"program_id": 1, "program_name": "CS", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/students",
        json={
            "student_id": "6500099",
            "first_name": "No",
            "last_name": "Link",
            "email": "nl@example.com",
            "program_id": 1,
            "status": "active",
        },
        headers=auth_headers(admin_token),
    )
    res = client.post(
        "/api/thesis",
        json={"student_id": "6500099", "title_th": "x", "status": "draft"},
        headers=auth_headers(admin_token),
    )
    thesis_id = res.get_json()["thesis_id"]
    proposal_id = client.post(
        "/api/proposal",
        json={"thesis_id": thesis_id, "status": "submitted"},
        headers=auth_headers(admin_token),
    ).get_json()["proposal_id"]

    res = client.post(
        f"/api/proposal/{proposal_id}/approve", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    assert _all_notification_messages(client, admin_token) == []


def test_notify_logs_email_attempt(client, admin_token):
    """notify() should log an email_log row alongside every notification —
    status is "failed" here since no SMTP catcher runs during pytest (see
    docker-compose.yml's mailpit service for the real end-to-end path),
    but the attempt must still be logged, not silently skipped."""
    thesis_id = _seed_with_linked_users(client, admin_token)
    client.post(
        f"/api/thesis/{thesis_id}/assign-advisor",
        json={"lecturer_id": 1},
        headers=auth_headers(admin_token),
    )

    res = client.get("/api/email_log?per_page=200", headers=auth_headers(admin_token))
    items = res.get_json()["items"]
    assert len(items) == 2  # one to lecturer, one to student
    assert all(item["recipient_email"] in ("lec_link@example.com", "stu_link@example.com") for item in items)
    assert all(item["status"] in ("sent", "failed") for item in items)
