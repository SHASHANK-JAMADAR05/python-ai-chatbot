import pytest
from fastapi.testclient import TestClient
import database
import main


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(database, "DB_FILE", str(tmp_path / "test.db"))
    monkeypatch.setattr(main, "ask", lambda history: "test answer")
    monkeypatch.setattr(main, "transcribe", lambda path: " spoken question")
    database.init_db()
    main.limiter.reset()
    return TestClient(main.app)


def test_home(client):
    assert client.get("/").status_code == 200


def test_ask_creates_a_thread(client):
    data = client.post("/ask", json={"text": "hello"}).json()
    assert data["answer"] == "test answer"
    assert client.get("/threads").json()[0]["title"] == "hello"


def test_follow_up_stays_in_same_thread(client):
    first = client.post("/ask", json={"text": "one"}).json()
    client.post("/ask", json={"text": "two", "thread_id": first["thread_id"]})
    messages = client.get("/threads/" + first["thread_id"]).json()
    assert [m["question"] for m in messages] == ["one", "two"]
    assert len(client.get("/threads").json()) == 1


def test_audio_question(client):
    response = client.post("/ask-audio", files={"file": ("voice.webm", b"fake audio")})
    assert response.json()["question"] == "spoken question"
    assert client.get("/threads").json()[0]["is_voice"] is True


def test_history_is_private(client):
    data = client.post("/ask", json={"text": "my secret"}).json()
    other = TestClient(main.app)
    assert other.get("/threads").json() == []
    assert other.get("/threads/" + data["thread_id"]).json() == []


def test_clear_history(client):
    client.post("/ask", json={"text": "hello"})
    client.delete("/history")
    assert client.get("/threads").json() == []


def test_rate_limit(client):
    for _ in range(3):
        client.post("/ask", json={"text": "hi"})
    assert client.post("/ask", json={"text": "hi"}).status_code == 429
