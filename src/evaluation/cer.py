"""Character error rate (CER), PLAN task V1, ADR-6.

In one sentence: CER is WER counted on letters instead of words.

CER = (S + D + I) / N, where N is the number of characters in the normalised REFERENCE.

Why we need it here: one wrong letter in "amlodipine" makes the whole word wrong for WER, but CER shows the model
was close. CER is also the usual score for Twi, where spelling (ɛ, ɔ) varies.

Rules (ADR-6): the SAME normalisation as WER (wer.normalise: NFC, lower case, punctuation to spaces, one space
between words). Spaces between words count as characters, like jiwer.cer, so a missing word costs its letters
plus one space.

Worked example:
  reference  "fever"  ->  f e v e r          N = 5
  hypothesis "fiver"  ->  f i v e r          e->i is 1 S
  CER = (1 + 0 + 0) / 5 = 0.20     (WER for the same pair is 1 / 1 = 1.00)
"""

from __future__ import annotations

from evaluation.wer import ErrorCounts, align, normalise


def characters(text: str) -> list[str]:
    """Normalise like WER, then split into single characters (spaces between words included)."""
    return list(normalise(text))


def count_char_errors(reference: str, hypothesis: str) -> ErrorCounts:
    """S, D, I and N on characters. N = reference characters. Reuses the WER alignment table."""
    return align(characters(reference), characters(hypothesis))


def cer(reference: str, hypothesis: str) -> float:
    """CER for one clip. Raises ValueError if the reference is empty after normalising."""
    return count_char_errors(reference, hypothesis).wer


def corpus_cer(pairs: list[tuple[str, str]]) -> ErrorCounts:
    """Add up S, D, I and N over many pairs, then divide once (same rule as corpus WER). Use .wer on the result."""
    total = ErrorCounts()
    for reference, hypothesis in pairs:
        total = total + count_char_errors(reference, hypothesis)
    return total
