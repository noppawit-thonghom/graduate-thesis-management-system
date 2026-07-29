def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_create_and_list_program(client, admin_token):
    res = client.post(
        "/api/programs",
        json={"program_id": 1, "program_name": "Computer Science", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 201
    assert res.get_json()["program_name"] == "Computer Science"

    res = client.get("/api/programs", headers=auth_headers(admin_token))
    assert res.status_code == 200
    assert res.get_json()["total"] == 1


def test_get_missing_record_returns_404(client, admin_token):
    res = client.get("/api/programs/999", headers=auth_headers(admin_token))
    assert res.status_code == 404


def test_update_and_delete_record(client, admin_token):
    client.post(
        "/api/programs",
        json={"program_id": 2, "program_name": "Old Name", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )

    res = client.put(
        "/api/programs/2", json={"program_name": "New Name"}, headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    assert res.get_json()["program_name"] == "New Name"

    res = client.delete("/api/programs/2", headers=auth_headers(admin_token))
    assert res.status_code == 204

    res = client.get("/api/programs/2", headers=auth_headers(admin_token))
    assert res.status_code == 404


def test_string_primary_key_table(client, admin_token):
    client.post(
        "/api/programs",
        json={"program_id": 1, "program_name": "CS", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )
    res = client.post(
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
    assert res.status_code == 201

    res = client.get("/api/students/6500001", headers=auth_headers(admin_token))
    assert res.status_code == 200
    assert res.get_json()["first_name"] == "Test"


def test_generic_crud_coerces_date_strings(client, admin_token):
    res = client.post(
        "/api/semester",
        json={
            "semester_id": 1,
            "academic_year": 2568,
            "term": 1,
            "start_date": "2025-08-01",
            "end_date": "2025-12-15",
        },
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 201, res.get_data(as_text=True)
    assert res.get_json()["start_date"] == "2025-08-01"


def test_generic_crud_rejects_invalid_date_string(client, admin_token):
    res = client.post(
        "/api/semester",
        json={"semester_id": 2, "academic_year": 2568, "term": 1, "start_date": "not-a-date"},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 400
