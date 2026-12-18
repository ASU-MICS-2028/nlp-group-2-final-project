# From nlp-group-2-prosit-3/tests/test_whisper_model.py, copied 2026-12-15 (PLAN P0.5).
"""Whisper adapter tests with a FAKE pipeline: no download, no torch. The real model is checked by hand (see learnings)."""

import numpy as np
import pytest

from demo.stub_model import stub_transcribe
from demo.whisper_model import CHUNK_SECONDS, make_transcriber, make_whisper_transcriber, max_new_tokens_for


class FakePipeline:
    def __init__(self, text=" Take two tablets daily. "):
        self.text = text
        self.calls = []

    def __call__(self, inputs, **kwargs):
        self.calls.append((inputs, kwargs))
        return {"text": self.text}


def test_adapter_passes_audio_and_settings_and_strips_text():
    fake = FakePipeline()
    built = []
    transcribe = make_whisper_transcriber("openai/whisper-tiny", build_pipeline=lambda m, d: built.append(m) or fake)
    text = transcribe(np.zeros(16_000, dtype=np.float64), 16_000)
    assert text == "Take two tablets daily."
    assert built == ["openai/whisper-tiny"]
    inputs, kwargs = fake.calls[0]
    assert inputs["sampling_rate"] == 16_000
    assert inputs["raw"].dtype == np.float32
    assert kwargs["chunk_length_s"] == CHUNK_SECONDS
    assert kwargs["generate_kwargs"] == {"language": "english", "task": "transcribe"}


def test_model_is_loaded_once_for_many_clips():
    loads = []
    transcribe = make_whisper_transcriber("m", build_pipeline=lambda m, d: loads.append(m) or FakePipeline())
    for _ in range(3):
        transcribe(np.zeros(100, dtype=np.float32), 16_000)
    assert loads == ["m"]


def test_missing_text_key_gives_empty_string():
    transcribe = make_whisper_transcriber("m", build_pipeline=lambda m, d: (lambda inputs, **kw: {}))
    assert transcribe(np.zeros(100, dtype=np.float32), 16_000) == ""


def test_stub_is_the_default(monkeypatch):
    monkeypatch.delenv("DEMO_MODEL", raising=False)
    assert make_transcriber() is stub_transcribe
    monkeypatch.setenv("DEMO_MODEL", "stub")
    assert make_transcriber() is stub_transcribe


def test_real_model_needs_transformers_installed(monkeypatch):
    # Without transformers the real model fails loudly at load time, not silently later.
    import sys

    monkeypatch.setitem(sys.modules, "transformers", None)
    with pytest.raises(ImportError):
        make_transcriber("openai/whisper-small")


def test_guard_is_off_by_default():
    fake = FakePipeline()
    make_whisper_transcriber("m", build_pipeline=lambda m, d: fake)(np.zeros(16_000), 16_000)
    assert "max_new_tokens" not in fake.calls[0][1]["generate_kwargs"]


def test_loop_guard_caps_tokens_by_clip_length():
    fake = FakePipeline()
    transcribe = make_whisper_transcriber("m", build_pipeline=lambda m, d: fake, loop_guard=True)
    transcribe(np.zeros(10 * 16_000), 16_000)  # 10 s -> 8*10 + 24
    assert fake.calls[0][1]["generate_kwargs"]["max_new_tokens"] == 104
    assert fake.calls[0][1]["generate_kwargs"]["language"] == "english"  # the other settings are kept


def test_token_cap_counts_at_most_one_window_and_never_goes_below_the_floor():
    assert max_new_tokens_for(0.0) == 24
    assert max_new_tokens_for(-3.0) == 24
    assert max_new_tokens_for(30.0) == max_new_tokens_for(300.0) == 8 * 30 + 24


def test_guard_prefix_builds_a_guarded_whisper(monkeypatch):
    seen = {}

    def fake_make(name, loop_guard=False, **kw):
        seen.update(name=name, loop_guard=loop_guard)
        return lambda samples, sr: ""

    monkeypatch.setattr("demo.whisper_model.make_whisper_transcriber", fake_make)
    make_transcriber("guard:openai/whisper-small")
    assert seen == {"name": "openai/whisper-small", "loop_guard": True}
