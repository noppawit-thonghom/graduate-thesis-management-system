def test_users_list_requires_admin(client, student_token):
    res = client.get("/api/users", headers={"Authorization": f"Bearer {student_token}"})
    assert res.status_code == 403


def test_users_list_allows_admin(client, admin_token):
    res = client.get("/api/users", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200


def test_users_list_rejects_no_token(client):
    res = client.get("/api/users")
    assert res.status_code == 401


def test_generic_crud_open_to_any_authenticated_role(client, student_token):
    res = client.get("/api/roles", headers={"Authorization": f"Bearer {student_token}"})
    assert res.status_code == 200


def test_defense_schedule_requires_graduate_office_or_admin(client, student_token):
    res = client.post(
        "/api/defense/schedule",
        json={"thesis_id": 1, "meeting_type": "proposal_defense", "scheduled_at": "2026-01-01T09:00:00"},
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert res.status_code == 403
