from fastapi.testclient import TestClient

from app.main import app


def test_login_success_and_me() -> None:
    client = TestClient(app)

    login_response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "admin123"},
    )

    assert login_response.status_code == 200
    body = login_response.json()
    assert body["code"] == 0
    assert body["data"]["token_type"] == "bearer"
    assert body["data"]["user"]["username"] == "admin"

    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {body['data']['access_token']}"},
    )

    assert me_response.status_code == 200
    me_body = me_response.json()
    assert me_body["code"] == 0
    assert me_body["data"]["username"] == "admin"
    assert me_body["data"]["roles"] == ["admin"]


def test_login_rejects_invalid_password() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "wrong"},
    )

    assert response.status_code == 401
    assert response.json() == {
        "code": 40110,
        "message": "invalid username or password",
        "data": None,
    }


def test_me_requires_token() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json() == {"code": 40100, "message": "not authenticated", "data": None}


def test_me_rejects_invalid_token() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid-token"})

    assert response.status_code == 401
    assert response.json() == {"code": 40101, "message": "invalid token", "data": None}
