"""Tests for the N1 note generator (src/notes/generate.py). No network: the Gemini call is replaced by a fake."""

import io
import json
import urllib.error

import pytest

from notes import generate as g

TURNS = [{"turn_id": 1, "speaker": "doctor", "language": "en", "text": "Any fever?"},
         {"turn_id": 2, "speaker": "patient", "language": "tw", "text": "Daabi.", "gloss_en": "No."},
         {"turn_id": 3, "speaker": "doctor", "language": "en", "text": "Take paracetamol 1 g every 8 hours."}]
SCRIPT = {"consultation_id": "c99", "turns": TURNS}
GOOD = json.dumps({"note": [{"section": "subjective", "text": "No fever.", "supported_by": [1, 2]},
                            {"section": "plan", "text": "Paracetamol 1 g every 8 hours.", "supported_by": [3]}]})


def test_prompt_has_turn_ids_and_languages_but_never_the_gloss():
    p = g.build_prompt(TURNS)
    assert "[2] patient (tw): Daabi." in p and "gloss" not in p.split("Now the real consultation")[1]
    assert "No." not in p.split("Now the real consultation")[1].replace("Daabi.", "")


def test_empty_transcript_is_refused():
    with pytest.raises(ValueError):
        g.build_prompt([])


def test_parse_good_answer_numbers_the_sentences():
    note, problems = g.parse_note(GOOD, {1, 2, 3})
    assert [s["id"] for s in note] == ["s1", "s2"] and note[0]["supported_by"] == [1, 2] and problems == []


def test_parse_tolerates_code_fences_and_chatter():
    note, _ = g.parse_note("Here you go:\n```json\n" + GOOD + "\n```", {1, 2, 3})
    assert len(note) == 2


def test_parse_keeps_citation_to_missing_turn_for_n2_but_reports_it():
    answer = json.dumps({"note": [{"section": "plan", "text": "X-ray.", "supported_by": [9]}]})
    note, problems = g.parse_note(answer, {1, 2, 3})
    assert note[0]["supported_by"] == [9] and "do not exist" in problems[0]


def test_parse_drops_bad_items_and_bad_citations():
    answer = json.dumps({"note": [{"section": "history", "text": "x", "supported_by": [1]},
                                  {"section": "plan", "text": " ", "supported_by": [1]},
                                  {"section": "Plan", "text": "Rest.", "supported_by": ["3", "three"]}]})
    note, problems = g.parse_note(answer, {1, 2, 3})
    assert note == [{"id": "s1", "section": "plan", "text": "Rest.", "supported_by": [3]}] and len(problems) == 3


@pytest.mark.parametrize("bad", ["", "no json here", '{"note": "text"}', '{"note": []}', "{broken"])
def test_unusable_answers_raise(bad):
    with pytest.raises(g.NoteParseError):
        g.parse_note(bad, {1})


def test_generate_records_a_failed_parse_instead_of_crashing():
    rec = g.generate(SCRIPT, g.EchoBackend(answer="sorry, I cannot help"))
    assert rec["note"] == [] and rec["problems"][0].startswith("parse failed")
    assert rec["model"] == "none" and len(rec["prompt_sha256"]) == 16


def test_generate_with_good_answer():
    rec = g.generate(SCRIPT, g.EchoBackend(answer=GOOD))
    assert len(rec["note"]) == 2 and rec["temperature"] == 0


def test_gemini_needs_a_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        g.GeminiBackend("some-model")


def test_gemini_request_shape():
    req = g.GeminiBackend("m-1", api_key="k").request("hi")
    body = json.loads(req.data)
    assert req.full_url.endswith("/models/m-1:generateContent") and req.get_header("X-goog-api-key") == "k"
    assert body["generationConfig"] == {"temperature": 0, "responseMimeType": "application/json"}


def test_gemini_retries_on_rate_limit(monkeypatch):
    calls = []

    def fake_urlopen(req, timeout):
        calls.append(1)
        if len(calls) == 1:
            raise urllib.error.HTTPError(req.full_url, 429, "rate limit", {}, None)
        return io.BytesIO(json.dumps({"candidates": [{"content": {"parts": [{"text": GOOD}]}}]}).encode())

    monkeypatch.setattr(g.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(g.time, "sleep", lambda s: None)
    assert g.GeminiBackend("m", api_key="k").complete("p") == GOOD and len(calls) == 2


def test_gemini_does_not_retry_a_bad_key(monkeypatch):
    def fake_urlopen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 403, "forbidden", {}, None)

    monkeypatch.setattr(g.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(urllib.error.HTTPError):
        g.GeminiBackend("m", api_key="k").complete("p")


def test_model_must_be_pinned():
    with pytest.raises(ValueError, match="pin"):
        g.make_backend("gemini", None)


def test_cli_with_echo_backend(tmp_path):
    path = tmp_path / "c99.json"
    path.write_text(json.dumps(SCRIPT))
    g.main([str(path), "--backend", "echo", "--out-dir", str(tmp_path / "out")])
    rec = json.loads((tmp_path / "out" / "c99_note.json").read_text())
    assert rec["problems"] and (tmp_path / "out" / "c99_prompt.txt").exists()


def test_prompt_asks_for_digits():
    # review on #15: the gold facts and note_metrics anchor on digits ("4 tablets"), so "four" must become 4
    assert "four -> 4" in g.build_prompt([{"turn_id": 1, "speaker": "doctor", "language": "en", "text": "Hi."}])


@pytest.mark.parametrize("answer, reason", [
    ({"promptFeedback": {"blockReason": "SAFETY"}}, "SAFETY"),
    ({"candidates": [{"finishReason": "SAFETY", "content": {"parts": []}}]}, "SAFETY"),
    ({"candidates": [{}]}, "unknown"),
])
def test_blocked_or_empty_gemini_answer_is_a_failed_note_not_a_crash(monkeypatch, answer, reason):
    monkeypatch.setattr(g.urllib.request, "urlopen", lambda req, timeout: io.BytesIO(json.dumps(answer).encode()))
    record = g.generate(SCRIPT, g.GeminiBackend("m", api_key="k"))
    assert record["note"] == [] and record["problems"][0].startswith("parse failed") and reason in record["problems"][0]


def test_timeouts_are_retried_then_recorded(monkeypatch):
    calls, waits = [], []

    def fake_urlopen(req, timeout):
        calls.append(1)
        raise TimeoutError("timed out")

    monkeypatch.setattr(g.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(g.time, "sleep", waits.append)
    record = g.generate(SCRIPT, g.GeminiBackend("m", api_key="k"))
    assert len(calls) == 4 and waits == [5, 15, 60]
    assert record["problems"][0].startswith("parse failed: no answer after 4 tries")


def test_a_bad_key_still_stops_the_whole_run(monkeypatch):
    def fake_urlopen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 403, "forbidden", {}, None)

    monkeypatch.setattr(g.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(urllib.error.HTTPError):
        g.generate(SCRIPT, g.GeminiBackend("m", api_key="k"))
