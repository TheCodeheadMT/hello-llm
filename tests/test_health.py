import os
from types import SimpleNamespace

# main.py reads these at import time, so set them BEFORE importing the app
os.environ.setdefault("OPENAI_BASE_URL", "http://test.invalid/v1")
os.environ.setdefault("OPENAI_API_KEY", "test-key")

from fastapi.testclient import TestClient
from app import main

client = TestClient(main.app)


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_summarize_uses_model(monkeypatch):
    calls = {}

    def fake_create(**kwargs):
        calls.update(kwargs)
        msg = SimpleNamespace(content="- one\n- two\n- three")
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

    monkeypatch.setattr(main.client.chat.completions, "create", fake_create)
    r = client.post("/summarize", json={"text": "Kubernetes runs containers."})
    assert r.status_code == 200
    assert r.json() == {"summary": "- one\n- two\n- three"}
    assert calls["model"] == main.MODEL
    assert calls["messages"][1]["content"] == "Kubernetes runs containers."


def test_summarize_requires_text():
    assert client.post("/summarize", json={}).status_code == 422
