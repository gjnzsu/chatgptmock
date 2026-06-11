from fastapi.testclient import TestClient


def _register(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={"email": "provider@example.com", "password": "strong-password"},
    )
    assert response.status_code == 201


def test_available_models_only_include_configured_providers(test_client: TestClient) -> None:
    _register(test_client)

    response = test_client.get("/api/models")

    assert response.status_code == 200
    assert response.json() == {
        "models": [
            {"provider": "openai", "model": "gpt-4.1-mini", "label": "OpenAI GPT-4.1 mini"},
            {"provider": "deepseek", "model": "deepseek-chat", "label": "DeepSeek Chat"},
        ]
    }


def test_chat_rejects_oversized_message(test_client: TestClient) -> None:
    _register(test_client)

    response = test_client.post(
        "/api/chat/stream",
        json={"message": "x" * 8001, "provider": "openai", "model": "gpt-4.1-mini"},
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "Message exceeds 8000 character limit"


def test_chat_stream_persists_assistant_provider_metadata(test_client: TestClient) -> None:
    _register(test_client)

    response = test_client.post(
        "/api/chat/stream",
        json={"message": "Say hello", "provider": "openai", "model": "gpt-4.1-mini"},
    )

    assert response.status_code == 200
    assert "data:" in response.text
    history = test_client.get("/api/conversations").json()
    conversation = test_client.get(f"/api/conversations/{history[0]['id']}").json()
    assistant = conversation["messages"][-1]
    assert assistant["role"] == "assistant"
    assert assistant["provider"] == "openai"
    assert assistant["model"] == "gpt-4.1-mini"
