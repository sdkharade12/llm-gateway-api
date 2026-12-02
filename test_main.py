from fastapi.testclient import TestClient
import main

client = TestClient(main.app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}

def test_chat_with_mocked_llm(monkeypatch):
    monkeypatch.setattr(main, "call_llm", lambda *args, **kwargs: "hello from mock")
    r = client.post("/chat", json={"message": "hi"})
    assert r.status_code == 200
    body = r.json()
    assert body["reply"] == "hello from mock"
    assert "model" in body

def test_chat_rejects_empty_message():
    r = client.post("/chat", json={"message": ""})
    assert r.status_code == 422