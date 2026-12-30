import pytest
from fastapi.testclient import TestClient
import database
import main


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_FILE", str(tmp_path / "test.db"))
    monkeypatch.setattr(main, "ask", lambda history: "test answer")
    database.init_db()
    main.limiter.reset()
    return TestClient(main.app)


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200


def test_ask_saves_history(client):
    response = client.post("/ask", json={"text": "hello"})
    assert response.json() == {"answer": "test answer"}
    history = client.get("/history").json()
    assert history[0][0] == "hello"


def test_history_is_private(client):
    client.post("/ask", json={"text": "my secret"})
    other = TestClient(main.app)
    assert other.get("/history").json() == []


def test_rate_limit(client):
    for _ in range(3):
        client.post("/ask", json={"text": "hi"})
    response = client.post("/ask", json={"text": "hi"})
    assert response.status_code == 429