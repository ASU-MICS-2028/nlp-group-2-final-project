"""N1: note generator. Transcript turns in, English SOAP note out, every sentence citing its turns.

Output format (the contract N2's grounding check reads):
    [{"id": "s1", "section": "subjective", "text": "Fever for 3 days.", "supported_by": [2]}, ...]

The model is NOT chosen here: ADR-3 decides it. Every model sits behind one tiny interface (`complete(prompt) -> str`),
so swapping it changes no other code:
  gemini        Google Gemini API over HTTPS (key in the GEMINI_API_KEY environment variable, never in code/chat)
  transformers  an open instruction-tuned model run locally, e.g. on Colab (needs `transformers` + a GPU)
  echo          returns a fixed answer; for tests and dry runs only

Route: the Twi turns go to the model as Twi ("direct" route). The translate-first route (N4) is cut, so the prompt
never contains the scripts' English glosses.

Run (from src/):
  python -m notes.generate ../data_scripts/consultations/c01.json --backend gemini --model <pinned model id> \
      --out-dir ../evidence/n1
Temperature is 0, the model id is pinned, the exact prompt is saved next to each note, so a run can be repeated.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Protocol

SECTIONS = ("subjective", "objective", "assessment", "plan")

INSTRUCTIONS = """You write the clinical note for a consultation at a Ghanaian clinic.
The doctor speaks English. The patient speaks Twi, English, or a mix.
Write an English SOAP note: subjective, objective, assessment, plan.

Rules:
1. Write short sentences, one fact or a few closely related facts per sentence.
2. Use only what was said in the transcript. Do not add tests, drugs, doses, history or advice that nobody said.
3. Write numbers as digits (four -> 4, one week -> 1 week) and keep their value exactly as said (doses, durations,
   temperatures, blood pressure).
4. Keep negatives: if the patient says they do NOT have something, write "No ...".
5. Every sentence must cite the turn number(s) it comes from in "supported_by".
6. Answer with JSON only, in this shape:
{"note": [{"section": "subjective", "text": "...", "supported_by": [2]}, ...]}

Example (a different, fictional consultation):
Transcript:
[1] doctor (en): What brings you in today?
[2] patient (mixed): Me sisi yɛ me ya, back pain, for one week.
[3] doctor (en): Any weakness in your legs?
[4] patient (tw): Daabi.
[5] doctor (en): Take ibuprofen 400 mg three times daily after food for 5 days.
Answer:
{"note": [{"section": "subjective", "text": "Back pain for 1 week.", "supported_by": [2]},
          {"section": "subjective", "text": "No leg weakness.", "supported_by": [3, 4]},
          {"section": "assessment", "text": "Back pain.", "supported_by": [2]},
          {"section": "plan", "text": "Ibuprofen 400 mg three times daily after food for 5 days.", "supported_by": [5]}]}
"""


class NoteParseError(ValueError):
    """The model's answer could not be turned into a note."""


class Backend(Protocol):
    name: str
    model: str

    def complete(self, prompt: str) -> str: ...


def format_transcript(turns: list[dict]) -> str:
    """One line per turn: [id] speaker (language): text. Glosses are never included (direct route)."""
    return "\n".join(f"[{t['turn_id']}] {t.get('speaker', 'unknown')} ({t.get('language', 'en')}): {t['text']}"
                     for t in turns)


def build_prompt(turns: list[dict]) -> str:
    if not turns:
        raise ValueError("empty transcript: nothing to write a note from")
    return f"{INSTRUCTIONS}\nNow the real consultation.\nTranscript:\n{format_transcript(turns)}\nAnswer:\n"


def _json_block(text: str) -> dict:
    """Read the JSON object in a model answer; tolerates ```json fences and text around the object."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start == -1 or end <= start:
            raise NoteParseError("no JSON object in the model answer") from None
        try:
            return json.loads(cleaned[start:end + 1])
        except json.JSONDecodeError as exc:
            raise NoteParseError(f"invalid JSON in the model answer: {exc}") from None


def parse_note(text: str, turn_ids: set[int]) -> tuple[list[dict], list[str]]:
    """Turn the model answer into note sentences. Returns (sentences, problems).
    A sentence with an unknown section or no text is dropped and reported. Citations are kept as the model gave
    them, even to turns that do not exist: judging citations is N2's job, so we must not silently repair them."""
    data = _json_block(text)
    items = data.get("note") if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise NoteParseError('the answer has no "note" list')
    sentences, problems = [], []
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            problems.append(f"item {i}: not an object, dropped")
            continue
        section = str(item.get("section", "")).strip().lower()
        text_ = str(item.get("text", "")).strip()
        if section not in SECTIONS:
            problems.append(f"item {i}: unknown section {section!r}, dropped")
            continue
        if not text_:
            problems.append(f"item {i}: empty text, dropped")
            continue
        cited = []
        for c in item.get("supported_by") or []:
            try:
                cited.append(int(c))
            except (TypeError, ValueError):
                problems.append(f"item {i}: citation {c!r} is not a turn number, ignored")
        missing = [c for c in cited if c not in turn_ids]
        if missing:
            problems.append(f"item {i}: cites turn(s) {missing} that do not exist (kept for N2 to flag)")
        sentences.append({"id": f"s{len(sentences) + 1}", "section": section, "text": text_, "supported_by": cited})
    if not sentences:
        raise NoteParseError("the answer has no usable sentences")
    return sentences, problems


# ---- backends ----
@dataclass
class EchoBackend:
    answer: str
    name: str = "echo"
    model: str = "none"

    def complete(self, prompt: str) -> str:
        return self.answer


class BackendError(RuntimeError):
    """The model gave no usable answer for this one script (blocked, empty, or no reply after retries)."""


# waits between retries in seconds; free-tier limits are per minute, so the last wait is a full minute
RETRY_WAITS = (5, 15, 60)
CONFIG_ERRORS = (400, 401, 403, 404)  # bad request, bad key, no access, wrong model id: stop the whole run


@dataclass
class GeminiBackend:
    """Gemini REST generateContent (https://ai.google.dev/api/generate-content). temperature 0, JSON answer."""
    model: str
    api_key: str | None = None
    retries: int = 4
    timeout: int = 120
    name: str = "gemini"
    url: str = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def __post_init__(self) -> None:
        self.api_key = self.api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not set (put it in .env or a Colab secret; never in code or chat)")

    def request(self, prompt: str) -> urllib.request.Request:
        body = {"contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
        return urllib.request.Request(self.url.format(model=self.model), data=json.dumps(body).encode(),
                                      headers={"Content-Type": "application/json", "x-goog-api-key": self.api_key},
                                      method="POST")

    def complete(self, prompt: str) -> str:
        for attempt in range(self.retries):
            try:
                with urllib.request.urlopen(self.request(prompt), timeout=self.timeout) as response:
                    data = json.load(response)
                return self.answer_text(data)
            except urllib.error.HTTPError as exc:
                # 429 = free-tier rate limit, 5xx = server busy: wait and retry. Other HTTP errors stop.
                if exc.code not in (429, 500, 503) or attempt == self.retries - 1:
                    raise
                time.sleep(RETRY_WAITS[min(attempt, len(RETRY_WAITS) - 1)])
            except (urllib.error.URLError, TimeoutError) as exc:  # network down or no answer in time: also retry
                if attempt == self.retries - 1:
                    raise BackendError(f"no answer after {self.retries} tries: {exc}") from exc
                time.sleep(RETRY_WAITS[min(attempt, len(RETRY_WAITS) - 1)])
        raise RuntimeError("unreachable")

    @staticmethod
    def answer_text(data: dict) -> str:
        """The text of the first candidate. No candidate (prompt blocked, e.g. by the safety filter) or no text
        (answer stopped, e.g. finishReason SAFETY) raises BackendError with Gemini's reason, so the note is
        recorded as failed instead of stopping the batch."""
        candidates = data.get("candidates") or []
        if not candidates:
            reason = (data.get("promptFeedback") or {}).get("blockReason", "no candidates")
            raise BackendError(f"no answer from the model (prompt blocked: {reason})")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts)
        if not text.strip():
            raise BackendError(f"empty answer (finishReason: {candidates[0].get('finishReason', 'unknown')})")
        return text


@dataclass
class TransformersBackend:
    """An open model run locally (Colab T4). Loaded lazily so tests and the gemini route need no torch."""
    model: str
    max_new_tokens: int = 800
    name: str = "transformers"

    def complete(self, prompt: str) -> str:
        from transformers import pipeline  # imported here on purpose: heavy, optional

        if not hasattr(self, "_pipe"):
            self._pipe = pipeline("text-generation", model=self.model, device_map="auto")
        out = self._pipe([{"role": "user", "content": prompt}], max_new_tokens=self.max_new_tokens,
                         do_sample=False, return_full_text=False)
        text = out[0]["generated_text"]
        if isinstance(text, list):  # some versions return the whole chat; the answer is the last message
            text = text[-1].get("content", "") if text else ""
        return str(text)


def make_backend(name: str, model: str | None) -> Backend:
    if name == "echo":
        return EchoBackend(answer='{"note": []}')
    if not model:
        raise ValueError("--model is required: pin the exact model id from ADR-3")
    return GeminiBackend(model) if name == "gemini" else TransformersBackend(model)


def generate(script: dict, backend: Backend) -> dict:
    """Write the note for one consultation script. Returns a record with the note, problems and provenance."""
    turns = script["turns"]
    prompt = build_prompt(turns)
    started = time.time()
    failure = None
    try:
        raw = backend.complete(prompt)
    except urllib.error.HTTPError as exc:
        if exc.code in CONFIG_ERRORS:
            raise  # every script would fail the same way: stop and fix the key or model id
        raw, failure = "", f"HTTP {exc.code} after retries"
    except (BackendError, urllib.error.URLError, TimeoutError) as exc:
        raw, failure = "", str(exc)
    seconds = round(time.time() - started, 2)
    record = {"consultation_id": script.get("consultation_id"), "backend": backend.name, "model": backend.model,
              "date": date.today().isoformat(), "temperature": 0, "seconds": seconds,
              "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest()[:16], "raw_answer": raw}
    if failure:  # counted like a bad JSON answer: a failed note, not a skipped one
        record["note"], record["problems"] = [], [f"parse failed: {failure}"]
        return record
    try:
        record["note"], record["problems"] = parse_note(raw, {t["turn_id"] for t in turns})
    except NoteParseError as exc:  # keep the failure visible: it counts as a failed note, not a skipped one
        record["note"], record["problems"] = [], [f"parse failed: {exc}"]
    return record


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("scripts", nargs="+", type=Path, help="consultation script JSON files")
    ap.add_argument("--backend", choices=["gemini", "transformers", "echo"], required=True)
    ap.add_argument("--model", help="exact model id, pinned in ADR-3")
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args(argv)
    backend = make_backend(args.backend, args.model)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for path in args.scripts:
        script = json.loads(path.read_text(encoding="utf-8"))
        record = generate(script, backend)
        out = args.out_dir / f"{script['consultation_id']}_note.json"
        out.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (args.out_dir / f"{script['consultation_id']}_prompt.txt").write_text(build_prompt(script["turns"]),
                                                                               encoding="utf-8")
        print(f"{path.name}: {len(record['note'])} sentences, {len(record['problems'])} problem(s), "
              f"{record['seconds']} s -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
