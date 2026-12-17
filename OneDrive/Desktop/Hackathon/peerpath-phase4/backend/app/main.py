from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import config, db, engine, llm, tutor

app = FastAPI(title="PeerPath")
MAX_IMAGE = 8 * 1024 * 1024


@app.get("/api/health")
def health():
    return {"status": "ok", "key_set": bool(config.GEMINI_API_KEY), "model": config.GEMINI_MODEL,
            "chapters": len(list(config.CHAPTER_DIR.glob("*.pdf")))}


@app.post("/api/explain")
def explain(language: str = Form(...), level: str = Form("normal"), text: str = Form(""),
            image: Optional[UploadFile] = File(None)):
    if language not in engine.LANGUAGES:
        raise HTTPException(400, "Choose English, Hindi, Tamil or Telugu.")
    data = image.file.read(MAX_IMAGE + 1) if image else None
    if data and (len(data) > MAX_IMAGE or image.content_type not in ("image/jpeg", "image/png", "image/webp")):
        raise HTTPException(400, "Send a JPG, PNG or WEBP photo under 8 MB.")
    if not data and not text.strip():
        raise HTTPException(400, "Type a question or add a photo.")
    try:
        return engine.explain(language, level, text.strip()[:2000], data, image.content_type if data else None)
    except llm.AIError as error:
        raise HTTPException(error.status, error.message)


class Lesson(BaseModel):
    learner: str = Field(min_length=1, max_length=30)
    topic: str = Field(min_length=2, max_length=200)
    known: str = Field("", max_length=1000)
    language: str = "en"


class Answers(BaseModel):
    session_id: int
    answers: list[int]


@app.post("/api/tutor/start")
def tutor_start(lesson: Lesson):
    if lesson.language not in engine.LANGUAGES:
        raise HTTPException(400, "Choose English, Hindi, Tamil or Telugu.")
    try:
        return tutor.start(lesson.learner.strip().lower(), lesson.topic, lesson.known, lesson.language)
    except llm.AIError as error:
        raise HTTPException(error.status, error.message)


@app.post("/api/tutor/quiz")
def tutor_quiz(body: Answers):
    try:
        return tutor.grade(body.session_id, body.answers)
    except llm.AIError as error:
        raise HTTPException(error.status, error.message)


@app.get("/api/report")
def report(days: int = 7):
    return {"days": days, "confusions": db.report(min(max(days, 1), 90))}


# Keep this last: it serves the web app for every other address.
app.mount("/", StaticFiles(directory=config.WEB_DIR, html=True), name="web")
