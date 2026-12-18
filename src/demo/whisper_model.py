# From nlp-group-2-prosit-3/src/demo/whisper_model.py, copied 2026-12-15 (PLAN P0.5).
"""The real speech model for the demo and for M2/S1 runs (ADR-1, proposed: openai/whisper-small, zero-shot).

It keeps the same shape as the stub: (samples, sample_rate) -> text, so the pipeline does not change.
The heavy libraries (transformers, torch) are imported only when a model is built, so the tests and the
stub demo run without them. Install them with: pip install -r requirements-model.txt

Settings below are our choices, not facts:
- language "english": AfriSpeech-200 is English spoken with African accents (dataset card), so we stop
  Whisper from guessing a different language on short or noisy clips.
- chunk_length_s 30: Whisper reads 30-second windows (model card); longer audio is cut into 30 s chunks.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any

import numpy as np

DEFAULT_MODEL = "openai/whisper-small"
FALLBACK_MODELS = ("openai/whisper-base", "openai/whisper-tiny")  # same code, smaller (ADR-1)
CHUNK_SECONDS = 30
# Loop guard (opt-in, model name "guard:<model>"): cap the tokens the model may write for a clip so a repetition
# loop cannot run on. Chosen on the 205 DEV clips only (data/e1): the longest true transcript there uses 5.76
# Whisper tokens per second, so 8 tokens/s + 24 leaves every dev transcript at least 2.3x room. Not tuned on test.
GUARD_TOKENS_PER_SECOND = 8
GUARD_EXTRA_TOKENS = 24

Transcriber = Callable[[np.ndarray, int], str]


def max_new_tokens_for(seconds: float) -> int:
    """The most tokens a clip of this length may produce under the loop guard (counts up to one 30 s window)."""
    return int(GUARD_TOKENS_PER_SECOND * min(max(seconds, 0.0), CHUNK_SECONDS)) + GUARD_EXTRA_TOKENS


def _build_hf_pipeline(model_name: str, device: str | int | None) -> Any:
    """Load a Hugging Face ASR pipeline. Downloads the weights the first time (needs internet)."""
    from transformers import pipeline  # imported here on purpose, see module docstring

    if device is None:
        try:
            import torch

            device = 0 if torch.cuda.is_available() else "cpu"
        except ImportError:
            device = "cpu"
    return pipeline("automatic-speech-recognition", model=model_name, device=device)


def make_whisper_transcriber(
    model_name: str = DEFAULT_MODEL,
    device: str | int | None = None,
    build_pipeline: Callable[[str, str | int | None], Any] = _build_hf_pipeline,
    loop_guard: bool = False,
) -> Transcriber:
    """Load the model ONCE and return a function the demo and the eval script can call many times.

    `build_pipeline` is only swapped in tests (a fake that needs no download).
    """
    asr = build_pipeline(model_name, device)

    def transcribe(samples: np.ndarray, sample_rate: int) -> str:
        kwargs: dict[str, Any] = {"language": "english", "task": "transcribe"}
        if loop_guard:
            kwargs["max_new_tokens"] = max_new_tokens_for(len(samples) / sample_rate)
        output = asr(
            {"raw": np.asarray(samples, dtype=np.float32), "sampling_rate": sample_rate},
            chunk_length_s=CHUNK_SECONDS,
            generate_kwargs=kwargs,
        )
        return str(output.get("text", "")).strip()

    return transcribe


def make_transcriber(name: str | None = None) -> Transcriber:
    """Pick a model by name: "stub" (no download), "rnn:<checkpoint>" (ours), "guard:<model>" (Whisper with the
    loop guard) or a Hugging Face model id.

    With no name, reads the DEMO_MODEL environment variable, default "stub" so the demo always starts.
    """
    name = (name or os.environ.get("DEMO_MODEL") or "stub").strip()
    if name == "stub":
        from demo.stub_model import stub_transcribe

        return stub_transcribe
    if name.startswith("rnn:"):  # our own S1 model: "rnn:<path to checkpoint>"
        from models.rnn_ctc import make_rnn_transcriber

        return make_rnn_transcriber(name[len("rnn:"):])
    if name.startswith("mms:"):  # T2: Meta MMS-1b-all with a language adapter, e.g. "mms:aka" for Akan
        from asr_twi.mms_model import make_mms_transcriber

        return make_mms_transcriber(name[len("mms:"):])
    if name.startswith("guard:"):  # Whisper with the loop guard, e.g. "guard:openai/whisper-small"
        return make_whisper_transcriber(name[len("guard:"):], loop_guard=True)
    return make_whisper_transcriber(name)
