"""Ayamra Bilingual Notes web app (PLAN I4, ADR-11): FastAPI backend for the project website.

The pages in public/ are plain HTML/CSS/JS. This backend adds the live part of the "Try it" page:
  GET  /api/health   is the backend up, and is the note generator configured?
  POST /api/inject   damage a transcript to a chosen word error rate (X3 error injector, same seed = same output)
  POST /api/check    check a note against its transcript, sentence by sentence (N2 grounding check, no key needed)
  POST /api/transcribe  turn a short browser recording into transcript turns (Gemini speech-to-text, not our
                     Whisper: the free host cannot run a speech model; same key as /api/note; audio is not stored)
  POST /api/note     write a note with the N1 note generator (Gemini), then check it (needs GEMINI_API_KEY and
                     GEMINI_MODEL set as host secrets; never in code, never in chat)

The code it runs is a copy of src/ made by app/sync.py (see that file for why).
Run locally (from app/):  uvicorn main:app --reload   then open http://127.0.0.1:8000/
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import sys
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))

from evaluation.error_injector import drug_words_from_terms, inject  # noqa: E402
from demo import transcribe as stt  # noqa: E402
from notes import generate as n1  # noqa: E402
from notes.grounding import check_note, load_drugs  # noqa: E402

TERMS = HERE / "lib" / "medical_terms.csv"
SCRIPTS = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((HERE / "lib" / "consultations").glob("c*.json"))}
DRUGS = load_drugs(TERMS)
INJECT_DRUGS = drug_words_from_terms(TERMS)

# Limits: a consultation script has 10-20 turns; these leave room and stop someone pasting a book.
MAX_TURNS, MAX_TURN_CHARS, MAX_SENTENCES, MAX_SENTENCE_CHARS = 60, 1500, 80, 600
MAX_WER = 0.5
# /api/note spends the free Gemini quota, so each visitor gets a few notes a minute. The counter lives in memory, so
# it is per server instance (a serverless host may run several): a brake for one visitor, not a hard global cap.
NOTE_LIMIT, NOTE_WINDOW_SECONDS = 4, 60
_recent_notes: dict[str, deque] = defaultdict(deque)
# A second brake for all visitors together (also per instance): protects the shared free quota before marking.
GLOBAL_LIMIT, GLOBAL_WINDOW_SECONDS = 30, 600
_recent_all: deque = deque()

app = FastAPI(title="Ayamra Bilingual Notes", docs_url="/api/docs", openapi_url="/api/openapi.json")


class Turn(BaseModel):
    turn_id: int = Field(ge=1, le=1000)
    speaker: Literal["doctor", "patient", "nurse", "relative", "other"]
    language: Literal["en", "tw", "mixed"]
    text: str = Field(min_length=1, max_length=MAX_TURN_CHARS)
    gloss_en: str | None = Field(default=None, max_length=MAX_TURN_CHARS)


class Sentence(BaseModel):
    id: str = Field(default="?", max_length=20)
    section: Literal["subjective", "objective", "assessment", "plan"]
    text: str = Field(min_length=1, max_length=MAX_SENTENCE_CHARS)
    supported_by: list[int] = Field(default_factory=list, max_length=20)


class Transcript(BaseModel):
    turns: list[Turn] = Field(min_length=1, max_length=MAX_TURNS)


class InjectRequest(Transcript):
    wer: float = Field(ge=0, le=MAX_WER)
    seed: int = Field(default=0, ge=0, le=10**6)


class CheckRequest(Transcript):
    note: list[Sentence] = Field(min_length=1, max_length=MAX_SENTENCES)
    use_gloss: bool = False  # oracle ablation: read the Twi turns through their English glosses


MAX_AUDIO_B64 = 3_000_000  # about 2 minutes of browser audio (Opus); the host's request limit is a little higher


class TranscribeRequest(BaseModel):
    audio_b64: str = Field(min_length=100, max_length=MAX_AUDIO_B64)
    mime: str = Field(max_length=60)


class NoteRequest(BaseModel):
    """Two ways in, so no arbitrary text reaches Gemini (review on #18):
    - consultation_id (+ wer, seed): one of our fictional scripts; the server loads it and runs the injector itself;
    - turns + token: a transcript that /api/transcribe made from a recording; the token proves it came from there."""
    consultation_id: str | None = Field(default=None, pattern=r"^c\d{2}$")
    wer: float = Field(default=0, ge=0, le=MAX_WER)
    seed: int = Field(default=0, ge=0, le=10**6)
    turns: list[Turn] | None = Field(default=None, min_length=1, max_length=MAX_TURNS)
    token: str | None = Field(default=None, max_length=128)
    use_gloss: bool = False


def _turns(req: Transcript) -> list[dict]:
    turns = [t.model_dump(exclude_none=True) for t in req.turns]
    ids = [t["turn_id"] for t in turns]
    if len(set(ids)) != len(ids):
        raise HTTPException(422, "turn_id values must be unique")
    return turns


def _check(note: list[dict], turns: list[dict], use_gloss: bool) -> list[dict]:
    verdicts = check_note(note, turns, tiers="ab", drugs=DRUGS, use_gloss=use_gloss)
    return [{**s, "verdict": v.verdict, "reasons": v.reasons, "coverage": v.coverage} for s, v in zip(note, verdicts)]


def _summary(checked: list[dict]) -> dict:
    counts = {"supported": 0, "flagged": 0, "unverifiable": 0}
    for s in checked:
        counts[s["verdict"]] += 1
    return counts


def note_settings() -> tuple[str | None, str | None]:
    return os.environ.get("GEMINI_API_KEY") or None, os.environ.get("GEMINI_MODEL") or None


def make_backend() -> n1.Backend:
    """The note generator: Gemini with a short retry budget, so a visitor waits at most about a minute."""
    key, model = note_settings()
    if not key or not model:
        raise HTTPException(503, "The note generator is not switched on here (no GEMINI_API_KEY / GEMINI_MODEL). "
                                 "The grounding check still works on our saved notes.")
    return n1.GeminiBackend(model, api_key=key, retries=2, timeout=50)


def _signing_key() -> bytes:
    key, _ = note_settings()
    return hashlib.sha256(b"ayamra-transcript-token:" + (key or "").encode()).digest()


def sign_turns(turns: list[dict]) -> str:
    """HMAC of the transcript, so /api/note can tell a transcript made by /api/transcribe from pasted text."""
    body = json.dumps(turns, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return hmac.new(_signing_key(), body, hashlib.sha256).hexdigest()


def _rate_limit(request: Request) -> None:
    # On Vercel, x-forwarded-for / x-vercel-forwarded-for are set by Vercel and a client's own value is overwritten
    # (vercel.com/docs/headers/request-headers, checked 2026-12-16); locally we fall back to the socket address.
    who = (request.headers.get("x-vercel-forwarded-for") or request.headers.get("x-forwarded-for")
           or (request.client.host if request.client else "?")).split(",")[0]
    now = time.monotonic()
    while _recent_all and now - _recent_all[0] > GLOBAL_WINDOW_SECONDS:
        _recent_all.popleft()
    if len(_recent_all) >= GLOBAL_LIMIT:
        raise HTTPException(429, "The live demo is busy (shared free quota). Please try again in a few minutes, or "
                                 "load a sample with our hand-written note.")
    recent = _recent_notes[who.strip()]
    while recent and now - recent[0] > NOTE_WINDOW_SECONDS:
        recent.popleft()
    if len(recent) >= NOTE_LIMIT:
        raise HTTPException(429, f"At most {NOTE_LIMIT} notes a minute per visitor; please wait a moment.")
    recent.append(now)
    _recent_all.append(now)


@app.get("/api/health")
def health() -> dict:
    key, model = note_settings()
    return {"ok": True, "note_generator": bool(key and model), "model": model if key and model else None,
            "drug_words": len(DRUGS)}


@app.post("/api/inject")
def api_inject(req: InjectRequest) -> dict:
    turns = _turns(req)
    try:
        result = inject([t["text"] for t in turns], req.wer, req.seed, drug_words=INJECT_DRUGS)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    damaged = [{**t, "text": text} for t, text in zip(turns, result.turns)]
    return {"turns": damaged, "target_wer": req.wer, "measured_wer": round(result.measured_wer, 4),
            "n_words": result.n_words, "seed": req.seed}


@app.post("/api/check")
def api_check(req: CheckRequest) -> dict:
    turns = _turns(req)
    note = [s.model_dump() for s in req.note]
    checked = _check(note, turns, req.use_gloss)
    return {"note": checked, "summary": _summary(checked), "use_gloss": req.use_gloss}


@app.post("/api/transcribe")
def api_transcribe(req: TranscribeRequest, request: Request) -> dict:
    backend = make_backend()
    _rate_limit(request)
    try:
        turns = stt.transcribe(backend, req.audio_b64, req.mime)
    except ValueError as exc:
        raise HTTPException(422, f"Could not use this recording: {exc}") from None
    except n1.BackendError as exc:
        raise HTTPException(502, f"Speech-to-text gave no transcript: {exc}") from None
    except Exception as exc:  # HTTP or network failure: say so plainly
        code = getattr(exc, "code", None)
        raise HTTPException(502, f"Speech-to-text failed ({'HTTP ' + str(code) if code else type(exc).__name__}).") from None
    return {"turns": turns, "model": backend.model, "token": sign_turns(turns)}


@app.post("/api/note")
def api_note(req: NoteRequest, request: Request) -> dict:
    if req.consultation_id is not None:
        script = SCRIPTS.get(req.consultation_id)
        if script is None:
            raise HTTPException(422, f"unknown consultation {req.consultation_id}")
        turns = [dict(t) for t in script["turns"]]
        if req.wer > 0:
            damaged = inject([t["text"] for t in turns], req.wer, req.seed, drug_words=INJECT_DRUGS)
            turns = [{**t, "text": text} for t, text in zip(turns, damaged.turns)]
    elif req.turns is not None and req.token:
        turns = [t.model_dump(exclude_none=True) for t in req.turns]
        if not hmac.compare_digest(sign_turns(turns), req.token):
            raise HTTPException(403, "This transcript was not made by our recorder here; notes are written only for "
                                     "our sample consultations and for recordings made on this page.")
    else:
        raise HTTPException(422, "send a consultation_id, or the turns and token from /api/transcribe")
    backend = make_backend()
    _rate_limit(request)
    try:
        record = n1.generate({"consultation_id": "web", "turns": turns}, backend)
    except Exception as exc:  # config errors (bad key, wrong model id) re-raise from generate(): say so plainly
        code = getattr(exc, "code", None)
        raise HTTPException(502, f"The note generator failed ({'HTTP ' + str(code) if code else type(exc).__name__})."
                                 " Showing a saved note is the fallback.") from None
    if not record["note"]:
        raise HTTPException(502, "The model gave no usable note: " + "; ".join(record["problems"]))
    checked = _check(record["note"], turns, req.use_gloss)
    return {"note": checked, "summary": _summary(checked), "problems": record["problems"], "turns": turns,
            "model": record["model"], "seconds": record["seconds"], "prompt_sha256": record["prompt_sha256"]}


# Local runs serve the pages too. On Vercel, public/ is served by its CDN and is left out of this function.
PUBLIC = HERE / "public"
if PUBLIC.is_dir():
    app.mount("/", StaticFiles(directory=PUBLIC, html=True), name="public")
