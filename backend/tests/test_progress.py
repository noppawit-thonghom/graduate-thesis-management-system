from datetime import datetime, timedelta


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def _seed_thesis(client, admin_token, student_id="6500001"):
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
    res = client.post(
        "/api/thesis",
        json={"student_id": student_id, "title_th": "t", "status": "draft"},
        headers=auth_headers(admin_token),
    )
    return res.get_json()["thesis_id"]


def test_progress_timeline_empty(client, admin_token):
    thesis_id = _seed_thesis(client, admin_token)
    res = client.get(
        f"/api/thesis/{thesis_id}/progress-timeline", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    body = res.get_json()
    assert body["report_count"] == 0
    assert body["latest_progress_percent"] is None


def test_progress_timeline_flags_stale_reports_as_at_risk(client, admin_token):
    thesis_id = _seed_thesis(client, admin_token)
    old_date = (datetime.utcnow() - timedelta(days=200)).isoformat()
    client.post(
        "/api/progress_report",
        json={
            "progress_report_id": 1,
            "thesis_id": thesis_id,
            "report_period": "2025-Q1",
            "progress_percent": "20",
            "submitted_at": old_date,
        },
        headers=auth_headers(admin_token),
    )

    res = client.get(
        f"/api/thesis/{thesis_id}/progress-timeline", headers=auth_headers(admin_token)
    )
    body = res.get_json()
    assert body["report_count"] == 1
    assert body["is_at_risk"] is True
    assert "รายงานความก้าวหน้า" in body["risk_reason"]


def test_progress_timeline_not_at_risk_with_recent_report(client, admin_token):
    thesis_id = _seed_thesis(client, admin_token)
    recent_date = datetime.utcnow().isoformat()
    client.post(
        "/api/progress_report",
        json={
            "progress_report_id": 1,
            "thesis_id": thesis_id,
            "report_period": "2026-Q1",
            "progress_percent": "80",
            "submitted_at": recent_date,
        },
        headers=auth_headers(admin_token),
    )

    res = client.get(
        f"/api/thesis/{thesis_id}/progress-timeline", headers=auth_headers(admin_token)
    )
    body = res.get_json()
    assert body["is_at_risk"] is False
    assert body["latest_progress_percent"] == 80.0


def test_revision_comparison_table_and_verify_flow(client, admin_token):
    thesis_id = _seed_thesis(client, admin_token, "6500002")
    client.post(
        "/api/thesis_revision",
        json={"thesis_revision_id": 1, "thesis_id": thesis_id, "revision_no": 1, "status": "pending"},
        headers=auth_headers(admin_token),
    )
    client.post(
        "/api/revision_item",
        json={
            "revision_item_id": 1,
            "thesis_revision_id": 1,
            "comment": "แก้บทที่ 2",
            "page_ref": "p.20",
            "status": "pending",
        },
        headers=auth_headers(admin_token),
    )

    res = client.get(
        "/api/thesis_revision/1/comparison-table", headers=auth_headers(admin_token)
    )
    body = res.get_json()
    assert body["total_items"] == 1
    assert body["pending_items"] == 1
    assert body["all_approved"] is False

    # cannot verify before student responds
    res = client.post(
        "/api/revision_item/1/verify", headers=auth_headers(admin_token)
    )
    assert res.status_code == 400

    client.put(
        "/api/revision_item/1",
        json={"student_response": "แก้ไขแล้วตามหน้า 20"},
        headers=auth_headers(admin_token),
    )

    res = client.post(
        "/api/revision_item/1/verify", headers=auth_headers(admin_token)
    )
    assert res.status_code == 200
    assert res.get_json()["status"] == "approved"

    res = client.get(
        "/api/thesis_revision/1/comparison-table", headers=auth_headers(admin_token)
    )
    assert res.get_json()["all_approved"] is True


def test_verify_revision_item_requires_role(client, student_token):
    res = client.post(
        "/api/revision_item/1/verify", headers=auth_headers(student_token)
    )
    assert res.status_code == 403
