def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def _seed_program_and_student(client, admin_token, student_id="6500001"):
    client.post(
        "/api/programs",
        json={"program_id": 1, "program_name": "CS", "degree_level": "Master"},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/students",
        json={
            "student_id": student_id,
            "first_name": "Test",
            "last_name": "User",
            "email": "test@example.com",
            "program_id": 1,
            "status": "active",
        },
        headers=auth_headers(admin_token),
    )
    return student_id


def test_eligibility_check_fails_with_specific_reasons(client, admin_token):
    student_id = _seed_program_and_student(client, admin_token)
    client.post(
        "/api/eligibility_rule",
        json={
            "rule_id": 1,
            "program_id": 1,
            "rule_type": "proposal_defense",
            "rule_key": "min_gpa",
            "rule_value": "3.0",
        },
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/eligibility_rule",
        json={
            "rule_id": 2,
            "program_id": 1,
            "rule_type": "proposal_defense",
            "rule_key": "requires_advisor",
            "rule_value": "true",
        },
        headers=auth_headers(admin_token),
    )

    res = client.post(
        "/api/eligibility/check",
        json={"student_id": student_id, "check_type": "proposal_defense"},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 200
    body = res.get_json()
    assert body["is_eligible"] is False
    assert body["checked_rules"] == 2
    assert any("เกรดเฉลี่ย" in r for r in body["reasons"])
    assert any("อาจารย์ที่ปรึกษา" in r for r in body["reasons"])


def test_eligibility_check_passes_when_rules_met(client, admin_token):
    student_id = _seed_program_and_student(client, admin_token, "6500002")
    client.post(
        "/api/eligibility_rule",
        json={
            "rule_id": 3,
            "program_id": 1,
            "rule_type": "proposal_defense",
            "rule_key": "min_credits",
            "rule_value": "0",
        },
        headers=auth_headers(admin_token),
    )

    res = client.post(
        "/api/eligibility/check",
        json={"student_id": student_id, "check_type": "proposal_defense"},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 200
    body = res.get_json()
    assert body["is_eligible"] is True
    assert body["reasons"] == []


def test_eligibility_check_requires_valid_check_type(client, admin_token):
    student_id = _seed_program_and_student(client, admin_token, "6500003")
    res = client.post(
        "/api/eligibility/check",
        json={"student_id": student_id, "check_type": "bogus"},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 400


def test_assign_advisor_blocks_ineligible_lecturer(client, admin_token):
    student_id = _seed_program_and_student(client, admin_token, "6500004")
    res = client.post(
        "/api/thesis",
        json={"student_id": student_id, "title_th": "test", "status": "draft"},
        headers=auth_headers(admin_token),
    )
    thesis_id = res.get_json()["thesis_id"]

    client.post(
        "/api/lecturers",
        json={
            "lecturer_id": 1,
            "first_name": "Not",
            "last_name": "Eligible",
            "email": "ne@example.com",
            "advisor_eligible": False,
        },
        headers=auth_headers(admin_token),
    )

    res = client.post(
        f"/api/thesis/{thesis_id}/assign-advisor",
        json={"lecturer_id": 1},
        headers=auth_headers(admin_token),
    )
    assert res.status_code == 400
    assert "ไม่มีคุณสมบัติ" in res.get_json()["error"]


def test_assign_advisor_blocks_over_workload(client, admin_token):
    student_id = _seed_program_and_student(client, admin_token, "6500005")
    client.post(
        "/api/lecturers",
        json={
            "lecturer_id": 2,
            "first_name": "Busy",
            "last_name": "Advisor",
            "email": "busy@example.com",
        },
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/eligibility_rule",
        json={
            "rule_id": 4,
            "program_id": 1,
            "rule_type": "advisor_appointment",
            "rule_key": "max_workload",
            "rule_value": "1",
        },
        headers=auth_headers(admin_token),
    )

    thesis_ids = []
    for i in range(2):
        res = client.post(
            "/api/thesis",
            json={"student_id": student_id, "title_th": f"t{i}", "status": "draft"},
            headers=auth_headers(admin_token),
        )
        thesis_ids.append(res.get_json()["thesis_id"])

    res1 = client.post(
        f"/api/thesis/{thesis_ids[0]}/assign-advisor",
        json={"lecturer_id": 2},
        headers=auth_headers(admin_token),
    )
    assert res1.status_code == 201

    res2 = client.post(
        f"/api/thesis/{thesis_ids[1]}/assign-advisor",
        json={"lecturer_id": 2},
        headers=auth_headers(admin_token),
    )
    assert res2.status_code == 400
    assert "ภาระงาน" in res2.get_json()["error"]
