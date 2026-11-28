"""Web app: serves the website (frontend/) and the API (POST /ask).

Run from the project root:
    python app.py          (or:  uvicorn app:app)
then open http://127.0.0.1:8000
"""
import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.generate import ask, get_provider
from src.retrieval import HybridRetriever

ROOT = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT / "frontend"

RATE_LIMIT_PER_MIN = 20  # per visitor (IP address); protects your API quota


@asynccontextmanager
async def lifespan(app):
    # runs once when the server starts: load the model, the index and BM25
    print("Loading the search index and the model (takes a few seconds)...")
    app.state.retriever = HybridRetriever()
    app.state.lock = threading.Lock()  # one question at a time: simple and safe for a demo
    print("Ready. LLM provider:", get_provider())
    yield


app = FastAPI(title="Saudi Labor Law Assistant", lifespan=lifespan)

_recent_requests = defaultdict(deque)


def check_rate_limit(ip):
    now, window = time.time(), _recent_requests[ip]
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= RATE_LIMIT_PER_MIN:
        raise HTTPException(status_code=429, detail="عدد الطلبات كبير. انتظر دقيقة ثم أعد المحاولة.")
    window.append(now)


class Question(BaseModel):
    text: str = Field(min_length=3, max_length=500)


@app.get("/health")
def health():
    return {"status": "ok", "provider": get_provider()}


@app.post("/ask")
def ask_endpoint(question: Question, request: Request):
    check_rate_limit(request.client.host if request.client else "unknown")
    try:
        with request.app.state.lock:
            return ask(request.app.state.retriever, question.text.strip())
    except RuntimeError as exc:  # e.g. Ollama not running, Gemini limit reached
        print("[ask] model error:", exc)
        raise HTTPException(status_code=503, detail="تعذّر توليد الجواب حاليًا. حاول بعد قليل.")
    except Exception as exc:
        print("[ask] error:", repr(exc))
        raise HTTPException(status_code=500, detail="حدث خطأ في الخادم.")


# the website: must be mounted LAST so it doesn't hide the API routes above
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)