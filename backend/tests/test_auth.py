from app.main import create_app
from fastapi.testclient import TestClient


def test_register_sets_http_only_session_cookie(test_client: TestClient) -> None:
    response = test_client.post(
        "/api/auth/register",
        json={"email": "user@example.com", "password": "strong-password"},
    )

    assert response.status_code == 201
    assert response.json()["email"] == "user@example.com"
    cookie = response.headers["set-cookie"]
    assert "session_id=" in cookie
    assert "HttpOnly" in cookie


def test_login_rejects_invalid_credentials_without_account_hint(test_client: TestClient) -> None:
    response = test_client.post(
        "/api/auth/login",
        json={"email": "missing@example.com", "password": "bad-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_logout_revokes_session(test_client: TestClient) -> None:
    test_client.post(
        "/api/auth/register",
        json={"email": "logout@example.com", "password": "strong-password"},
    )

    logout_response = test_client.post("/api/auth/logout")
    me_response = test_client.get("/api/auth/me")

    assert logout_response.status_code == 204
    assert me_response.status_code == 401


def test_create_app_factory_exists() -> None:
    assert create_app()
