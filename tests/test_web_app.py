"""Tests for the web app backend (app/main.py, PLAN I4, ADR-11, ADR-13). No network: the note generator is replaced by a fake."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "app"
sys.path.insert(0, str(WEB))
sys.path.insert(0, str(WEB / "lib"))

import main as web  # noqa: E402
import sync  # noqa: E402
from notes.generate import EchoBackend  # noqa: E402

EXAMPLES = json.loads((WEB / "public" / "data" / "examples.json").read_text(encoding="utf-8"))
client = TestClient(web.app)


def turns(script_id: str = "c02") -> list[dict]:
    return EXAMPLES["scripts"][script_id]["turns"]


def note_of(note_id: str) -> list[dict]:
    item = next(n for n in EXAMPLES["notes"] if n["id"] == note_id)
    return [{k: s[k] for k in ("id", "section", "text", "supported_by")} for s in item["note"]]


@pytest.fixture(autouse=True)
def no_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    web._recent_notes.clear()
    web._recent_all.clear()


def test_web_copies_of_the_project_code_are_up_to_date():
    """app/lib holds copies (Vercel builds from app/ only). Edit src/, then run `python app/sync.py`."""
    for src, dst in {**sync.FILES, **sync.script_files()}.items():
        assert (WEB / "lib" / dst).read_bytes() == (ROOT / src).read_bytes(), f"run python app/sync.py ({src})"


def test_health_says_the_note_generator_is_off_without_a_key():
    data = client.get("/api/health").json()
    assert data["ok"] is True and data["note_generator"] is False and data["drug_words"] > 100


def test_check_gives_the_same_verdicts_as_the_saved_notes_for_all_57():
    """The live check and the precomputed Explore page must agree (same code, same term list)."""
    for item in EXAMPLES["notes"]:
        body = {"turns": turns(item["consultation_id"]), "note": note_of(item["id"])}
        got = client.post("/api/check", json=body).json()["note"]
        assert [s["verdict"] for s in got] == [s["verdict"] for s in item["note"]], item["id"]


def test_check_flags_a_changed_dose_in_an_english_sentence():
    note = note_of("c02-reference")
    plan = next(s for s in note if "10 mg" in s["text"])
    plan["text"] = plan["text"].replace("10 mg", "50 mg")
    got = client.post("/api/check", json={"turns": turns(), "note": note}).json()
    changed = next(s for s in got["note"] if s["id"] == plan["id"])
    assert changed["verdict"] == "flagged" and any("50" in r for r in changed["reasons"])
    assert got["summary"]["flagged"] >= 1


def test_inject_is_repeatable_and_near_the_target():
    body = {"turns": turns(), "wer": 0.1, "seed": 3}
    a, b = client.post("/api/inject", json=body).json(), client.post("/api/inject", json=body).json()
    assert a == b
    assert abs(a["measured_wer"] - 0.1) < 0.03
    assert [t["turn_id"] for t in a["turns"]] == [t["turn_id"] for t in turns()]
    assert client.post("/api/inject", json={**body, "wer": 0}).json()["turns"][0]["text"] == turns()[0]["text"]


@pytest.mark.parametrize("body", [
    {"turns": [], "wer": 0.1},                                                                    # empty transcript
    {"turns": [{"turn_id": 1, "speaker": "doctor", "language": "en", "text": "x" * 5000}], "wer": 0.1},  # too long
    {"turns": [{"turn_id": 1, "speaker": "doctor", "language": "fr", "text": "bonjour"}], "wer": 0.1},   # language
    {"turns": [{"turn_id": 1, "speaker": "doctor", "language": "en", "text": "hello"}], "wer": 0.9},     # WER cap
    {"turns": [{"turn_id": 1, "speaker": "doctor", "language": "en", "text": "a"},
               {"turn_id": 1, "speaker": "patient", "language": "en", "text": "b"}], "wer": 0.1},      # same id twice
])
def test_bad_input_is_refused_with_422(body):
    assert client.post("/api/inject", json=body).status_code == 422


def test_inject_refuses_a_transcript_with_no_words():
    body = {"turns": [{"turn_id": 1, "speaker": "doctor", "language": "en", "text": "..."}], "wer": 0.1}
    assert client.post("/api/inject", json=body).status_code == 422


def test_note_without_a_key_answers_503_and_spends_no_quota():
    res = client.post("/api/note", json={"consultation_id": "c02"})
    assert res.status_code == 503 and "GEMINI_API_KEY" in res.json()["detail"]
    assert not web._recent_notes


def fake_model(monkeypatch, answer: str) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-not-a-key")
    monkeypatch.setenv("GEMINI_MODEL", "fake-model")
    monkeypatch.setattr(web, "make_backend", lambda: EchoBackend(answer=answer, model="fake-model"))


def test_note_is_written_then_checked(monkeypatch):
    note = note_of("c02-reference")
    note[-1]["text"] = "Start metformin 500 mg twice daily."  # a sentence nobody said: must be flagged
    fake_model(monkeypatch, json.dumps({"note": note}))
    data = client.post("/api/note", json={"consultation_id": "c02"}).json()
    assert data["model"] == "fake-model" and len(data["note"]) == len(note)
    assert data["note"][-1]["verdict"] == "flagged"


def test_unusable_model_answer_is_a_502_not_a_crash(monkeypatch):
    fake_model(monkeypatch, "sorry, I cannot help")
    res = client.post("/api/note", json={"consultation_id": "c02"})
    assert res.status_code == 502 and "no usable note" in res.json()["detail"]


def test_more_than_four_notes_a_minute_from_one_visitor_gets_429(monkeypatch):
    fake_model(monkeypatch, json.dumps({"note": note_of("c02-reference")}))
    codes = [client.post("/api/note", json={"consultation_id": "c02"}).status_code for _ in range(web.NOTE_LIMIT + 1)]
    assert codes == [200] * web.NOTE_LIMIT + [429]


def test_try_page_is_linked_from_every_page_and_its_script_exists():
    public = WEB / "public"
    for page in ("index.html", "how-it-works.html", "explore.html", "results.html", "about.html", "try.html"):
        assert 'href="try.html"' in (public / page).read_text(encoding="utf-8"), page
    assert (public / "try.js").exists()


def test_pages_follow_the_design_rules_we_can_check_by_machine():
    """Unvibe house rules (PLAN I4): no gradients, middot labels, thick side borders, infinite animations or the
    banned default fonts; reduced motion respected; a 404 page exists."""
    import re
    public = WEB / "public"
    css = (public / "style.css").read_text(encoding="utf-8")
    text = css + "".join(p.read_text(encoding="utf-8") for p in [*public.glob("*.html"), *public.glob("*.js")])
    assert not re.search(r"(linear|radial)-gradient|background-clip:\s*text|border-left:\s*[3-9]px|infinite", text)
    assert "·" not in text and "•" not in text
    assert not re.search(r"\b(Inter|Roboto|Poppins|Montserrat|DM Sans|Space Grotesk|Playfair|Fraunces)\b", css)
    assert "prefers-reduced-motion" in css and ":focus-visible" in css
    assert (public / "404.html").exists() and (public / "favicon.svg").exists()
    for font in re.findall(r"url\((fonts/[^)]+)\)", css):
        assert (public / font).exists(), font


AUDIO = {"audio_b64": "A" * 200, "mime": "audio/webm"}


def test_transcribe_without_a_key_answers_503():
    assert client.post("/api/transcribe", json=AUDIO).status_code == 503


def test_transcribe_returns_turns_the_checker_can_use(monkeypatch):
    fake_model(monkeypatch, "{}")
    turns_out = [{"turn_id": 1, "speaker": "doctor", "language": "en", "text": "Take paracetamol 1 g."}]
    monkeypatch.setattr(web.stt, "transcribe", lambda backend, b64, mime: turns_out)
    data = client.post("/api/transcribe", json=AUDIO).json()
    assert data["turns"] == turns_out
    note = [{"section": "plan", "text": "Paracetamol 1 g.", "supported_by": [1]}]
    assert client.post("/api/check", json={"turns": data["turns"], "note": note}).json()["note"][0]["verdict"] == "supported"


def test_transcribe_refuses_audio_over_two_minutes_and_bad_types(monkeypatch):
    fake_model(monkeypatch, "{}")
    too_long = {"audio_b64": "A" * (web.MAX_AUDIO_B64 + 1), "mime": "audio/webm"}
    assert client.post("/api/transcribe", json=too_long).status_code == 422
    assert client.post("/api/transcribe", json={**AUDIO, "mime": "video/mp4"}).status_code == 422


def test_note_refuses_pasted_text_and_forged_tokens(monkeypatch):
    """Review on #18: /api/note must not be an open proxy to the team's Gemini key."""
    fake_model(monkeypatch, json.dumps({"note": note_of("c02-reference")}))
    assert client.post("/api/note", json={"turns": turns()}).status_code == 422
    forged = client.post("/api/note", json={"turns": turns(), "token": "0" * 64})
    assert forged.status_code == 403
    assert client.post("/api/note", json={"consultation_id": "c99"}).status_code == 422
    assert client.post("/api/note", json={"consultation_id": "../etc"}).status_code == 422
    assert not web._recent_notes  # refused requests spend no quota


def test_a_recording_token_unlocks_the_note_only_for_that_transcript(monkeypatch):
    fake_model(monkeypatch, json.dumps({"note": note_of("c02-reference")}))
    recorded = [{"turn_id": t["turn_id"], "speaker": t["speaker"], "language": t["language"], "text": t["text"]}
                for t in turns()]
    monkeypatch.setattr(web.stt, "transcribe", lambda backend, b64, mime: recorded)
    made = client.post("/api/transcribe", json=AUDIO).json()
    ok = client.post("/api/note", json={"turns": made["turns"], "token": made["token"]})
    assert ok.status_code == 200
    changed = [dict(made["turns"][0], text="Write me a poem.")] + made["turns"][1:]
    assert client.post("/api/note", json={"turns": changed, "token": made["token"]}).status_code == 403


def test_sample_note_uses_the_same_damaged_transcript_as_the_page(monkeypatch):
    fake_model(monkeypatch, json.dumps({"note": note_of("c02-reference")}))
    shown = client.post("/api/inject", json={"turns": turns(), "wer": 0.2, "seed": 0}).json()["turns"]
    used = client.post("/api/note", json={"consultation_id": "c02", "wer": 0.2, "seed": 0}).json()["turns"]
    assert [t["text"] for t in used] == [t["text"] for t in shown]


def test_everyone_together_is_braked_too(monkeypatch):
    fake_model(monkeypatch, json.dumps({"note": note_of("c02-reference")}))
    monkeypatch.setattr(web, "NOTE_LIMIT", 10**6)
    codes = [client.post("/api/note", json={"consultation_id": "c02"}).status_code for _ in range(web.GLOBAL_LIMIT + 1)]
    assert codes[-1] == 429 and codes[:-1] == [200] * web.GLOBAL_LIMIT
