from collections.abc import Callable, Iterator

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client_factory(tmp_path, monkeypatch) -> Iterator[Callable[[], TestClient]]:
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("SESSION_SECRET", "test-secret")
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-deepseek-key")
    monkeypatch.setenv("USE_MOCK_PROVIDERS", "true")

    from app.main import create_app

    clients: list[TestClient] = []

    def make_client() -> TestClient:
        client = TestClient(create_app())
        clients.append(client)
        return client

    yield make_client

    for client in clients:
        client.close()


@pytest.fixture()
def test_client(client_factory) -> TestClient:
    return client_factory()
