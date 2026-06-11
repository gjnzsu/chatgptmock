from fastapi.testclient import TestClient


def _register(client: TestClient, email: str) -> None:
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "strong-password"},
    )
    assert response.status_code == 201


def test_conversation_created_with_first_message_title(test_client: TestClient) -> None:
    _register(test_client, "chat@example.com")

    response = test_client.post(
        "/api/conversations",
        json={
            "message": "Help me design a small React application with a sidebar.",
            "provider": "openai",
            "model": "gpt-4.1-mini",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Help me design a small React application with a sidebar."
    assert data["default_provider"] == "openai"
    assert data["default_model"] == "gpt-4.1-mini"


def test_history_is_user_isolated(client_factory) -> None:
    first = client_factory()
    second = client_factory()
    _register(first, "first@example.com")
    _register(second, "second@example.com")
    first.post(
        "/api/conversations",
        json={
            "message": "First user's private chat",
            "provider": "openai",
            "model": "gpt-4.1-mini",
        },
    )

    response = second.get("/api/conversations")

    assert response.status_code == 200
    assert response.json() == []
