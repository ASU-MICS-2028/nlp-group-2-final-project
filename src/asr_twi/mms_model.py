"""T2: Meta's MMS speech model with its Akan adapter, as a zero-shot Twi baseline (ADR-2 candidate, Check 5).

It has the same shape as the Whisper adapter: (samples, sample_rate) -> text, so `evaluation.run_eval` can run it
on the Twi test manifest with no other change:
  python -m evaluation.run_eval <test.csv> --model mms:aka --out evidence/t2-mms-1b-all-aka

How MMS differs from Whisper, in plain words: MMS-1b-all is one big speech model plus a small "adapter" per language.
We load the `aka` (Akan) adapter, so the model only writes Akan letters. It reads the whole clip at once and picks the
most likely letter for each short slice of audio (CTC), then joins them; there is no 30 s window and no language guess.

Facts from Check 5 (evidence/f0-feasibility-checks.md): licence cc-by-nc-4.0, not gated, adapter file
`adapter.aka.safetensors`. Loading follows the Transformers MMS docs (target_lang + ignore_mismatched_sizes).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np

MMS_MODEL = "facebook/mms-1b-all"
MMS_SAMPLE_RATE = 16_000

Transcriber = Callable[[np.ndarray, int], str]


def _pick_device() -> str:
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def _build_mms(model_name: str, lang: str) -> tuple[Any, Any, str]:
    """Load processor + model with the language adapter. Downloads about 4 GB the first time."""
    from transformers import AutoProcessor, Wav2Vec2ForCTC  # heavy, imported only here

    processor = AutoProcessor.from_pretrained(model_name, target_lang=lang)
    model = Wav2Vec2ForCTC.from_pretrained(model_name, target_lang=lang, ignore_mismatched_sizes=True)
    device = _pick_device()
    model.to(device).eval()
    return processor, model, device


def make_mms_transcriber(
    lang: str = "aka",
    model_name: str = MMS_MODEL,
    build: Callable[[str, str], tuple[Any, Any, str]] = _build_mms,
) -> Transcriber:
    """Load MMS ONCE with the `lang` adapter and return a transcribe function. `build` is swapped only in tests."""
    processor, model, device = build(model_name, lang)

    def transcribe(samples: np.ndarray, sample_rate: int) -> str:
        if sample_rate != MMS_SAMPLE_RATE:  # load_and_check already gives 16 kHz; fail loudly if not
            raise ValueError(f"MMS needs {MMS_SAMPLE_RATE} Hz audio, got {sample_rate}")
        import torch

        inputs = processor(np.asarray(samples, dtype=np.float32), sampling_rate=sample_rate, return_tensors="pt")
        with torch.no_grad():
            logits = model(**{k: v.to(device) for k, v in inputs.items()}).logits
        ids = torch.argmax(logits, dim=-1)[0].cpu()
        return str(processor.decode(ids)).strip()

    return transcribe
