def test_login_success(client):
    res = client.post("/api/login", json={"username": "admin", "password": "admin1234"})
    assert res.status_code == 200
    assert res.get_json()["role"] == "admin"


def test_login_wrong_password(client):
    res = client.post("/api/login", json={"username": "admin", "password": "wrong"})
    assert res.status_code == 401


def test_login_missing_fields(client):
    res = client.post("/api/login", json={"username": "admin"})
    assert res.status_code == 400


def test_me_requires_token(client):
    res = client.get("/api/me")
    assert res.status_code == 401


def test_me_returns_current_user_without_password_hash(client, admin_token):
    res = client.get("/api/me", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["username"] == "admin"
    assert "password_hash" not in body
