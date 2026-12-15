"""Medical-term recall, drug recall and dose recall for ASR output (PLAN task V1, used in X1 and X2).

In one sentence: of the medical words the speaker said, what share did the ASR write down correctly?

Why here: WER treats "the" and "amlodipine" the same. In a clinical note a lost drug name or dose matters far more,
so we count those words on their own.

  recall = hits / terms in the reference
  hits   = for each term, min(times in reference, times in hypothesis)   (a term said twice must be heard twice)

Worked example (term list contains "amlodipine" and "headache"):
  reference  "amlodipine for the headache"     terms: amlodipine, headache   -> 2
  hypothesis "am a lot of being for the headache"  terms: headache           -> 1 hit
  term recall = 1 / 2 = 0.50

Matching rules (written down so anyone can re-check by hand):
- Both texts and every term are normalised with wer.normalise (ADR-6), so "Artemether-lumefantrine" and
  "artemether lumefantrine" are the same two words.
- Terms can be several words ("blood pressure"). We scan left to right and always take the LONGEST term that
  starts at the current word, so "blood pressure" is one hit, not also "blood" and "pressure".
- Position is ignored: a term that appears anywhere in the hypothesis counts. This is a known limit: it cannot see a
  term moved to the wrong place. WER already penalises word order.
- A dose is a number followed directly by a dose unit from the term list (category dose_unit), e.g. "500 mg",
  "2 puffs". "500 mg" said but "50 mg" written is a dose miss, even though "mg" was heard.
"""

from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from evaluation.wer import words

DEFAULT_TERMS_CSV = Path(__file__).with_name("medical_terms.csv")


@dataclass(frozen=True)
class TermList:
    """term (normalised, as a tuple of words) -> category, e.g. ("blood", "pressure") -> "clinical"."""

    categories: dict[tuple[str, ...], str]

    @property
    def longest(self) -> int:
        return max((len(t) for t in self.categories), default=0)

    def of_category(self, category: str) -> set[tuple[str, ...]]:
        return {t for t, c in self.categories.items() if c == category}


def load_terms(csv_path: str | Path = DEFAULT_TERMS_CSV) -> TermList:
    """Read the term list CSV (columns term, category). Fails loudly if the file or columns are missing."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"{path}: term list not found (built by data_scripts/medical_terms/, PLAN V1)")
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not {"term", "category"} <= set(reader.fieldnames or []):
            raise ValueError(f"{path}: need columns 'term' and 'category'")
        categories: dict[tuple[str, ...], str] = {}
        for row in reader:
            key = tuple(words(row["term"]))
            if key:
                categories[key] = row["category"]
    if not categories:
        raise ValueError(f"{path}: the term list is empty")
    return TermList(categories)


def find_terms(text: str, terms: TermList, category: str | None = None) -> Counter:
    """Count the terms in a text, longest match first. Optionally keep only one category."""
    tokens = words(text)
    found: Counter = Counter()
    i = 0
    while i < len(tokens):
        for size in range(min(terms.longest, len(tokens) - i), 0, -1):
            candidate = tuple(tokens[i : i + size])
            if candidate in terms.categories:
                if category is None or terms.categories[candidate] == category:
                    found[" ".join(candidate)] += 1
                i += size
                break
        else:
            i += 1
    return found


def find_doses(text: str, terms: TermList) -> Counter:
    """Count "number unit" pairs such as "500 mg" (unit = a dose_unit term of one word)."""
    units = {t[0] for t in terms.of_category("dose_unit") if len(t) == 1}
    tokens = words(text)
    found: Counter = Counter()
    for first, second in zip(tokens, tokens[1:]):
        if first.isdigit() and second in units:
            found[f"{first} {second}"] += 1
    return found


@dataclass
class RecallCounts:
    hits: int = 0
    total: int = 0
    missed: Counter = field(default_factory=Counter)  # term -> how many times it was missed

    @property
    def recall(self) -> float:
        if self.total == 0:
            raise ValueError("recall is undefined: the references contain none of these terms")
        return self.hits / self.total

    def __add__(self, other: "RecallCounts") -> "RecallCounts":
        return RecallCounts(self.hits + other.hits, self.total + other.total, self.missed + other.missed)


def _recall(ref: Counter, hyp: Counter) -> RecallCounts:
    hits = sum(min(n, hyp[t]) for t, n in ref.items())
    missed = Counter({t: n - min(n, hyp[t]) for t, n in ref.items() if n > hyp[t]})
    return RecallCounts(hits=hits, total=sum(ref.values()), missed=missed)


def term_recall(reference: str, hypothesis: str, terms: TermList, category: str | None = None) -> RecallCounts:
    """Term recall for one clip (all terms, or one category such as "drug")."""
    return _recall(find_terms(reference, terms, category), find_terms(hypothesis, terms, category))


def dose_recall(reference: str, hypothesis: str, terms: TermList) -> RecallCounts:
    """Dose recall for one clip: "number unit" pairs from the reference found in the hypothesis."""
    return _recall(find_doses(reference, terms), find_doses(hypothesis, terms))


def corpus_recall(pairs: list[tuple[str, str]], terms: TermList, kind: str = "all") -> RecallCounts:
    """Sum hits and totals over many clips, then divide once (like corpus WER).

    kind: "all" (every term), "dose" (number + unit), or a category name such as "drug".
    """
    total = RecallCounts()
    for reference, hypothesis in pairs:
        if kind == "dose":
            total = total + dose_recall(reference, hypothesis, terms)
        else:
            total = total + term_recall(reference, hypothesis, terms, None if kind == "all" else kind)
    return total
