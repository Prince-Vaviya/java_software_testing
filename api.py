"""FastAPI HTTP endpoint for English-to-Hindi translation (used by JMeter load tests)."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.translator import DEFAULT_MODEL_NAME, EnglishToHindiTranslator
from src.validator import ValidationError

_translator: EnglishToHindiTranslator | None = None


def get_translator() -> EnglishToHindiTranslator:
    """Lazily initialize and reuse a single translator instance."""
    global _translator
    if _translator is None:
        _translator = EnglishToHindiTranslator(DEFAULT_MODEL_NAME)
    return _translator


@asynccontextmanager
async def lifespan(_app: FastAPI):
    get_translator()
    yield


app = FastAPI(
    title="English-to-Hindi Translator API",
    version="0.1.0",
    lifespan=lifespan,
)


class TranslateRequest(BaseModel):
    text: str | None = ""


class TranslateResponse(BaseModel):
    source_text: str
    translated_text: str
    chunks_count: int
    latency_ms: float
    model_name: str
    unicode_report: dict[str, object]


@app.get("/health")
def health() -> dict[str, str]:
    """Readiness check used by JMeter and CI startup scripts."""
    return {"status": "ok", "model": DEFAULT_MODEL_NAME}


@app.post("/translate", response_model=TranslateResponse)
def translate(payload: TranslateRequest) -> TranslateResponse:
    """Validate input text and return Hindi translation with metrics."""
    try:
        result = get_translator().translate(payload.text)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return TranslateResponse(
        source_text=result.source_text,
        translated_text=result.translated_text,
        chunks_count=result.chunks_count,
        latency_ms=result.latency_ms,
        model_name=result.model_name,
        unicode_report=result.unicode_report,
    )

