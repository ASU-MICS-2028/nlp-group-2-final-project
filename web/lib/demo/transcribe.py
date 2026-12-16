"""Web app recording feature (PLAN I4, ADR-10): a short consultation recorded in the browser -> transcript turns.

Speech-to-text here is Gemini (the same key and model as the N1 note generator), NOT our fine-tuned Whisper: the free
web host cannot run a speech model. The page says so. The answer must be turns in the shape every other part of the
project reads: {turn_id, speaker, language, text}. Audio is sent once to Google and never stored by us.
"""

from __future__ import annotations

import json
import urllib.request

from notes.generate import BackendError, GeminiBackend, _json_block

AUDIO_TYPES = {"audio/webm", "audio/ogg", "audio/mp4", "audio/m4a", "audio/mpeg", "audio/mp3", "audio/wav", "audio/aac"}
SPEAKERS = {"doctor", "patient", "nurse", "relative", "other"}
LANGUAGES = {"en", "tw", "mixed"}

PROMPT = """This is a short recording of a consultation at a Ghanaian clinic. The doctor usually speaks English; the
patient may speak Twi, English, or a mix. Transcribe it word for word, in the language spoken (write Twi in Twi, with
ɛ and ɔ; do not translate). Split it into turns, one per change of speaker. Write numbers as said.
Answer with JSON only:
{"turns": [{"speaker": "doctor", "language": "en", "text": "..."}, {"speaker": "patient", "language": "tw", "text": "..."}]}
speaker is one of doctor, patient, nurse, relative, other. language is en, tw or mixed.
If there is no speech, answer {"turns": []}."""


def build_request(backend: GeminiBackend, audio_b64: str, mime: str) -> urllib.request.Request:
    body = {"contents": [{"parts": [{"text": PROMPT}, {"inline_data": {"mime_type": mime, "data": audio_b64}}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    return urllib.request.Request(backend.url.format(model=backend.model), data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json", "x-goog-api-key": backend.api_key},
                                  method="POST")


def parse_turns(text: str) -> list[dict]:
    """Model answer -> numbered turns. Unknown speaker/language labels become other/mixed; empty turns are dropped."""
    data = _json_block(text)
    items = data.get("turns") if isinstance(data, dict) else None
    if not isinstance(items, list):
        raise ValueError('the answer has no "turns" list')
    turns = []
    for item in items:
        if not isinstance(item, dict) or not str(item.get("text", "")).strip():
            continue
        speaker = str(item.get("speaker", "")).strip().lower()
        language = str(item.get("language", "")).strip().lower()
        turns.append({"turn_id": len(turns) + 1, "speaker": speaker if speaker in SPEAKERS else "other",
                      "language": language if language in LANGUAGES else "mixed", "text": str(item["text"]).strip()})
    return turns


def transcribe(backend: GeminiBackend, audio_b64: str, mime: str, timeout: int = 60) -> list[dict]:
    """One request, no retries (a visitor is waiting). Raises BackendError when the model gives nothing usable."""
    mime = mime.split(";")[0].strip().lower()
    if mime not in AUDIO_TYPES:
        raise ValueError(f"unsupported audio type {mime!r}")
    with urllib.request.urlopen(build_request(backend, audio_b64, mime), timeout=timeout) as response:
        data = json.load(response)
    turns = parse_turns(GeminiBackend.answer_text(data))
    if not turns:
        raise BackendError("no speech found in the recording")
    return turns
