from fastapi.testclient import TestClient

from app import book, checks, engine, llm
from app.main import app

LINE = "Leaves prepare food by the process of photosynthesis."
PASSAGES = [("a.pdf", LINE + " Roots absorb water from the soil.")]


def fake_ai(monkeypatch, *answers):
    replies = [{"query": "leaves food photosynthesis", "request": "how", "picture": ""}, *answers]
    monkeypatch.setattr(book, "load_passages", lambda: PASSAGES)
    monkeypatch.setattr(llm, "ask_json", lambda *a, **k: replies.pop(0))


def good(answer):
    return {"covered": True, "answer_en": "Leaves use photosynthesis.", "answer": answer, "source_lines": [LINE]}


def test_missing_terms():
    assert checks.missing_terms("Photosynthesis happens.", "प्रकाश संश्लेषण", ["photosynthesis"]) == ["photosynthesis"]
    assert checks.missing_terms("Photosynthesis happens.", "photosynthesis होता है", ["photosynthesis"]) == []


def test_invented_quotes_are_dropped():
    assert checks.real_lines([LINE, "Leaves are made of pure gold."], PASSAGES) == [LINE]


def test_translated_term_is_retried(monkeypatch):
    fake_ai(monkeypatch, good("पत्तियाँ प्रकाश संश्लेषण करती हैं"), good("पत्तियाँ photosynthesis करती हैं"))
    result = engine.explain("hi", text="पत्तियाँ भोजन कैसे बनाती हैं?")
    assert result["terms_missing"] == [] and "photosynthesis" in result["answer"]
    assert result["source_lines"] == [LINE]


def test_not_covered(monkeypatch):
    fake_ai(monkeypatch, {"covered": False})
    result = engine.explain("en", text="Who won the match?")
    assert result["covered"] is False and result["source_lines"] == []


def test_api(monkeypatch):
    fake_ai(monkeypatch, good("x"))
    client = TestClient(app)
    reply = client.post("/api/explain", data={"language": "en", "text": "How do leaves make food?"})
    assert reply.status_code == 200 and reply.json()["source_lines"] == [LINE]
    assert client.post("/api/explain", data={"language": "en"}).status_code == 400
