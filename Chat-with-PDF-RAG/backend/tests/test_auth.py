def test_register_and_login(client):
    creds = {"email": "a@example.com", "password": "password123"}
    assert client.post("/auth/register", json=creds).status_code == 201
    r = client.post("/auth/login", json=creds)
    assert r.status_code == 200
    token = r.json()["access_token"]
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json()["email"] == "a@example.com"


def test_duplicate_email_rejected(client):
    creds = {"email": "a@example.com", "password": "password123"}
    client.post("/auth/register", json=creds)
    assert client.post("/auth/register", json=creds).status_code == 409


def test_wrong_password_rejected(client):
    creds = {"email": "a@example.com", "password": "password123"}
    client.post("/auth/register", json=creds)
    r = client.post("/auth/login", json={**creds, "password": "wrongpass1"})
    assert r.status_code == 401


def test_short_password_and_bad_email_rejected(client):
    assert client.post("/auth/register", json={"email": "a@example.com", "password": "short"}).status_code == 422
    assert client.post("/auth/register", json={"email": "nope", "password": "password123"}).status_code == 422


def test_protected_routes_need_token(client):
    assert client.get("/documents").status_code == 401
    assert client.get("/chats").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401
