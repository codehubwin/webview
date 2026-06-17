def test_register_and_me(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "a@example.com", "password": "password123"},
    )
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["access_token"]
    assert body["refresh_token"]
    assert body["user"]["email"] == "a@example.com"

    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {body['access_token']}"},
    )
    assert me.status_code == 200
    assert me.get_json()["email"] == "a@example.com"


def test_duplicate_email_rejected(client):
    payload = {"email": "dup@example.com", "password": "password123"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 409


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "b@example.com", "password": "password123"},
    )
    bad = client.post(
        "/api/v1/auth/login",
        json={"email": "b@example.com", "password": "nope"},
    )
    assert bad.status_code == 401


def test_protected_requires_auth(client):
    assert client.get("/api/v1/resumes").status_code == 401


def test_refresh_flow(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "c@example.com", "password": "password123"},
    ).get_json()
    resp = client.post(
        "/api/v1/auth/refresh",
        headers={"Authorization": f"Bearer {reg['refresh_token']}"},
    )
    assert resp.status_code == 200
    assert resp.get_json()["access_token"]
