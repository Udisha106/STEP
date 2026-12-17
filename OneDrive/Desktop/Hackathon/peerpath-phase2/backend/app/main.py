from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

from . import config, engine, llm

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


# Keep this last: it serves the web app for every other address.
app.mount("/", StaticFiles(directory=config.WEB_DIR, html=True), name="web")
