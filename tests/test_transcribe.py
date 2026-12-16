"""Tests for src/demo/transcribe.py (web app recording feature). No network: Gemini's HTTP answer is faked."""

from __future__ import annotations

import io
import json

import pytest

from demo import transcribe as stt
from notes.generate import BackendError, GeminiBackend

BACKEND = GeminiBackend("fake-model", api_key="test-not-a-key")


def gemini_answer(text: str) -> io.BytesIO:
    return io.BytesIO(json.dumps({"candidates": [{"content": {"parts": [{"text": text}]}}]}).encode())


def test_turns_are_numbered_and_odd_labels_are_made_safe():
    answer = json.dumps({"turns": [{"speaker": "Doctor", "language": "en", "text": "Any fever?"},
                                   {"speaker": "nurse aide", "language": "twi", "text": "Aane, nnansa."},
                                   {"speaker": "patient", "language": "tw", "text": "  "}]})
    assert stt.parse_turns(answer) == [
        {"turn_id": 1, "speaker": "doctor", "language": "en", "text": "Any fever?"},
        {"turn_id": 2, "speaker": "other", "language": "mixed", "text": "Aane, nnansa."},
    ]


def test_answer_without_turns_is_an_error():
    with pytest.raises(ValueError):
        stt.parse_turns('{"note": []}')


def test_request_sends_the_audio_inline_with_the_key_in_a_header_not_the_url():
    req = stt.build_request(BACKEND, "QUJD", "audio/webm")
    body = json.loads(req.data)
    assert body["contents"][0]["parts"][1] == {"inline_data": {"mime_type": "audio/webm", "data": "QUJD"}}
    assert req.get_header("X-goog-api-key") == "test-not-a-key" and "test-not-a-key" not in req.full_url


def test_transcribe_reads_gemini_and_strips_the_codec_from_the_type(monkeypatch):
    seen = {}

    def fake_urlopen(req, timeout):
        seen["mime"] = json.loads(req.data)["contents"][0]["parts"][1]["inline_data"]["mime_type"]
        return gemini_answer('{"turns": [{"speaker": "doctor", "language": "en", "text": "Hello."}]}')

    monkeypatch.setattr(stt.urllib.request, "urlopen", fake_urlopen)
    assert stt.transcribe(BACKEND, "QUJD", "audio/webm;codecs=opus")[0]["text"] == "Hello."
    assert seen["mime"] == "audio/webm"


def test_silence_and_unsupported_audio_are_refused(monkeypatch):
    monkeypatch.setattr(stt.urllib.request, "urlopen", lambda req, timeout: gemini_answer('{"turns": []}'))
    with pytest.raises(BackendError):
        stt.transcribe(BACKEND, "QUJD", "audio/webm")
    with pytest.raises(ValueError):
        stt.transcribe(BACKEND, "QUJD", "video/mp4")
