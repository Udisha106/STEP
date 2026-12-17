from fastapi.testclient import TestClient

from app import book, db, llm
from app.main import app

LINE = "Leaves prepare food by the process of photosynthesis."


def test_lesson_quiz_and_report(monkeypatch, tmp_path):
    question = {"question": "Where is food made?", "options": ["Leaves", "Roots", "Soil"],
                "answer": 0, "concept": "Food making"}
    reply = {"covered": True, "misconception": "Thinks plants eat soil.", "concept": "food making",
             "explanation_en": "Leaves use photosynthesis.", "source_lines": [LINE], "quiz": [question] * 3}
    monkeypatch.setattr(db, "DB_FILE", tmp_path / "t.db")
    monkeypatch.setattr(book, "load_passages", lambda: [("a.pdf", LINE)])
    monkeypatch.setattr(llm, "ask_json", lambda *a, **k: reply)
    client = TestClient(app)

    lesson = client.post("/api/tutor/start", json={"learner": "S01", "topic": "leaves", "known": "soil"}).json()
    assert lesson["covered"] and "answer" not in lesson["quiz"][0]

    score = client.post("/api/tutor/quiz", json={"session_id": lesson["session_id"], "answers": [0, 1, 1]}).json()
    assert score["score"] == 1 and score["results"][1]["right_answer"] == "Leaves"

    client.post("/api/tutor/quiz", json={"session_id": lesson["session_id"], "answers": [1, 1, 1]})
    top = client.get("/api/report").json()["confusions"][0]
    assert top == {**top, "concept": "food making", "learners": 1, "mistakes": 3, "repeated_by": 1}
