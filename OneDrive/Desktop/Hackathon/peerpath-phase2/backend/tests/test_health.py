from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert isinstance(body["key_set"], bool)


def test_web_page_loads():
    page = client.get("/")
    assert page.status_code == 200
    assert "PeerPath" in page.text
