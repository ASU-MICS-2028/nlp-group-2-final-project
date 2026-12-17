"""T2: MMS adapter tests with a FAKE processor and model: no download. The real run is in evidence/t2-*.summary.txt."""

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from asr_twi.mms_model import make_mms_transcriber  # noqa: E402


class FakeProcessor:
    def __init__(self):
        self.calls = []

    def __call__(self, samples, sampling_rate, return_tensors):
        self.calls.append((samples, sampling_rate, return_tensors))
        return {"input_values": torch.zeros(1, len(samples))}

    def decode(self, ids):
        # letters for ids 0..2; the fake model always picks id 1 then 2
        return " " + "".join("_ab"[i] for i in ids.tolist()) + " "


class FakeOutput:
    def __init__(self, logits):
        self.logits = logits


class FakeModel:
    def __call__(self, input_values):
        logits = torch.zeros(1, 2, 3)
        logits[0, 0, 1] = 1.0
        logits[0, 1, 2] = 1.0
        return FakeOutput(logits)


def fake_build(loads):
    def build(model_name, lang):
        loads.append((model_name, lang))
        return FakeProcessor(), FakeModel(), "cpu"

    return build


def test_loads_model_once_with_the_language_adapter():
    loads = []
    transcribe = make_mms_transcriber("aka", build=fake_build(loads))
    for _ in range(3):
        transcribe(np.zeros(16_000, dtype=np.float64), 16_000)
    assert loads == [("facebook/mms-1b-all", "aka")]


def test_picks_best_letter_per_slice_and_strips_spaces():
    transcribe = make_mms_transcriber("aka", build=fake_build([]))
    assert transcribe(np.zeros(1_600, dtype=np.float32), 16_000) == "ab"


def test_wrong_sample_rate_fails_loudly():
    transcribe = make_mms_transcriber("aka", build=fake_build([]))
    with pytest.raises(ValueError, match="16000 Hz"):
        transcribe(np.zeros(800, dtype=np.float32), 8_000)


def test_make_transcriber_routes_mms_prefix(monkeypatch):
    import asr_twi.mms_model as mms
    from demo.whisper_model import make_transcriber

    seen = []
    monkeypatch.setattr(mms, "make_mms_transcriber", lambda lang: seen.append(lang) or (lambda s, r: "x"))
    assert make_transcriber("mms:aka")(np.zeros(10), 16_000) == "x"
    assert seen == ["aka"]
