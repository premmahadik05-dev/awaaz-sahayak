import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import stats
from .engine import SCHEMES, match

app = FastAPI(
    title="Awaaz Sahayak API",
    description="Voice-first government scheme finder for India. Speak your situation, hear what you qualify for.",
    version="1.1.0",
)
STATIC = Path(__file__).with_name("static")


class Query(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, examples=["मेरी फसल बारिश से बर्बाद हो गई, मैं 45 साल का किसान हूं"])
    lang: str = Field("hi", pattern="^(hi|mr|en|gu|bn|ta|te)$")


class Feedback(BaseModel):
    helpful: bool


# ---------- pages ----------
@app.get("/", include_in_schema=False)
def landing():
    return FileResponse(STATIC / "landing.html")


@app.get("/app", include_in_schema=False)
def voice_app():
    return FileResponse(STATIC / "index.html")


@app.get("/stats", include_in_schema=False)
def stats_page():
    return FileResponse(STATIC / "stats.html")


@app.get("/manifest.webmanifest", include_in_schema=False)
def manifest():
    return FileResponse(STATIC / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
def service_worker():
    return FileResponse(STATIC / "sw.js", media_type="application/javascript")


# ---------- API ----------
@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "schemes": len(SCHEMES), "llm": bool(os.getenv("LLM_API_KEY"))}


@app.post("/api/ask", tags=["assistant"], summary="Match a spoken situation to eligible schemes")
def ask(q: Query):
    result = match(q.text, q.lang)
    stats.record_query(q.lang, result)
    return result


@app.post("/api/feedback", tags=["assistant"], summary="Was this answer helpful? (anonymous)")
def feedback(f: Feedback):
    stats.record_feedback(f.helpful)
    return {"ok": True}


@app.get("/api/stats", tags=["impact"], summary="Anonymous usage counters for the impact dashboard")
def get_stats():
    return stats.snapshot()


@app.get("/api/schemes", tags=["knowledge base"], summary="All schemes in the knowledge base")
def schemes(lang: str = "en"):
    lang = lang if lang in ("hi", "mr", "en", "gu", "bn", "ta", "te") else "en"
    return [
        {"id": s["id"], "name": s["name"][lang], "summary": s["summary"][lang], "tags": s["tags"],
         "min_age": s["min_age"], "max_age": s["max_age"], "state": s["state"], "url": s["url"]}
        for s in SCHEMES
    ]


app.mount("/static", StaticFiles(directory=STATIC), name="static")
