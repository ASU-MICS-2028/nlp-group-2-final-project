"""Note quality against the gold key facts of a script (PLAN task V1; used in X3, X4, X6, X7).

In one sentence: we check which gold facts a generated note contains (fact recall) and which note sentences no gold
fact backs up (unsupported sentences, our measure of invented content).

Why here: RQ3 asks how ASR errors turn into lost or invented facts in a note. WER cannot see that; these scores can.

IMPORTANT, so the numbers stay honest: this is the EVALUATOR. It reads the gold `key_facts`, which the system never
sees. Nana's grounding check (N2) is the SYSTEM: it only sees the transcript. The two must never share code, or the
system would be marked by its own rule.

Definitions
- fact recall      = gold facts found in the note / gold facts in the script
- unsupported rate = note sentences with no support / note sentences
- A fact is FOUND if at least one note sentence passes all three tests below.
- A sentence is SUPPORTED if all four hold:
  (1) it matches at least one gold fact;
  (2) every number in it appears in a gold fact that the sentence matched (so "8 tablets" next to the right drug
      name is caught, even if 8 appears elsewhere in the script, e.g. "every 8 hours");
  (3) every drug name in it (drug words of the medical term list) appears in some gold fact of the script;
  (4) it does not CONTRADICT a gold fact: no part of it matches a fact with the opposite polarity
      ("Vomited yesterday; cough." against the gold fact "no cough").

The three tests for "sentence S contains fact F" (all must pass):
1. Anchors: every number in F, and every word of F that is in the medical term list, appears in S.
   "4 tablets twice daily for 3 days" needs 4, 3 and "tablets" in S, so "8 tablets ..." fails.
2. Coverage: at least MIN_COVERAGE (60%) of F's content words (not stop words, not negation words) appear in S.
3. Polarity: F is negative ("no cough") exactly when S negates one of the matched words. A negation word negates a
   word if it comes at most NEGATION_WINDOW (3) words before it, with no comma, full stop, semicolon or "but" between.
   So "Vomited yesterday; cough." does NOT contain "no cough"; it CONTRADICTS it. Exception: if the matched words
   sit inside an "if"/"unless" clause in S or F ("return if fever"), polarity differs but it is NOT a contradiction,
   because a safety-net instruction talks about the future, not about now.

Two words are the same if they are equal, or both have 5+ letters and share the first STEM_LETTERS (5) letters
("worse"/"worsen", "vomited"/"vomiting"). Before that, a few clinical abbreviations are expanded (ABBREVIATIONS),
everyday phrases are mapped to note wording (PHRASES: "twice a day" -> "twice daily", "percent" -> "%"), and number
words become digits (NUMBER_WORDS: "four" -> "4"), because doctors say "four tablets" and notes write "4 tablets".

Worked example (c01): fact f11 = "4 tablets twice daily for 3 days"
  S = "Artemether-lumefantrine, 4 tablets twice daily for 3 days."  -> anchors 4, 3, tablets present;
      content words tablets, twice, daily, days all present (4/4 = 100%); no negation in either -> FOUND
  S = "Artemether-lumefantrine, 8 tablets twice daily for 3 days."  -> anchor 4 missing -> not found
  The second sentence still matches f10 (the drug), but the number 8 is in no fact it matched, so it is UNSUPPORTED.

Known limits (say them in the report): string rules, not meaning. "1000 mg" does not match "1 g"; a paraphrase
with new words ("high temperature" for "fever") can be missed. The rules and thresholds were set on our reference
notes before any LLM note existed; evidence/v1-note-metrics-validation.txt shows how they behave.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from evaluation.term_recall import TermList, find_terms

MIN_COVERAGE = 0.6
NEGATION_WINDOW = 3
STEM_LETTERS = 5

CONDITIONALS = {"if", "unless"}
NEGATORS = {"no", "not", "denies", "denied", "without", "never", "nil", "none"}
SCOPE_BREAKS = {",", ".", ";", ":", "!", "?", "but"}
STOP_WORDS = {
    "a", "an", "the", "of", "for", "to", "in", "on", "at", "with", "and", "or", "is", "are", "was", "were", "be",
    "been", "has", "have", "had", "if", "as", "by", "from", "this", "that", "it", "its", "his", "her", "their",
    "patient", "patients", "reports", "reported", "says", "said", "also", "any", "known",
}
ABBREVIATIONS = {
    "bp": "blood pressure",
    "bd": "twice daily",
    "bid": "twice daily",
    "tds": "three times daily",
    "tid": "three times daily",
    "od": "once daily",
    "prn": "as needed",
    "rdt": "rapid diagnostic test",
    "temp": "temperature",
    "tabs": "tablets",
    "uti": "urinary tract infection",
    "htn": "hypertension",
    "tab": "tablet",
    "wks": "weeks",
    "hrs": "hours",
}

NUMBER_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
    "nine": "9", "ten": "10", "eleven": "11", "twelve": "12", "fourteen": "14", "fifteen": "15", "twenty": "20",
    "thirty": "30", "forty": "40", "fifty": "50", "hundred": "100",
}
# Same meaning, different words, common in consultations and notes. Applied before tokenising, longest first.
PHRASES = {
    "three times a day": "three times daily",
    "twice a day": "twice daily",
    "once a day": "once daily",
    "times a day": "times daily",
    "a day": "daily",
    "per day": "daily",
    "every day": "daily",
    "percent": "%",
    "oxygen saturation": "spo2",
}

_TOKEN = re.compile(r"\d+(?:\.\d+)?|[^\W\d_]+(?:'[^\W\d_]+)?|[.,;:!?]")
_ABBREV = re.compile(r"\b(" + "|".join(ABBREVIATIONS) + r")\b")
_PHRASE = re.compile(r"\b(" + "|".join(sorted(PHRASES, key=len, reverse=True)) + r")(?!\w)")
_NUMBER_WORD = re.compile(r"\b(" + "|".join(NUMBER_WORDS) + r")\b")


def tokens(text: str) -> list[str]:
    """Lower-case tokens: numbers (decimals kept: "38.9"), words, and the punctuation that ends a negation's reach.

    "5mg" becomes "5", "mg"; "168/100" becomes "168", "100"; "BP" becomes "blood", "pressure";
    "four tablets twice a day" becomes "4", "tablets", "twice", "daily".
    """
    text = unicodedata.normalize("NFC", text).lower()
    text = _ABBREV.sub(lambda m: ABBREVIATIONS[m.group(1)], text)
    text = _PHRASE.sub(lambda m: PHRASES[m.group(1)], text)
    text = _NUMBER_WORD.sub(lambda m: NUMBER_WORDS[m.group(1)], text)
    return _TOKEN.findall(text)


def is_number(token: str) -> bool:
    return token[0].isdigit()


def stem(token: str) -> str:
    return token[:STEM_LETTERS] if len(token) >= STEM_LETTERS and not is_number(token) else token


def content_words(toks: list[str]) -> list[str]:
    return [t for t in toks if t not in STOP_WORDS and t not in NEGATORS and t not in SCOPE_BREAKS]


def is_negated(toks: list[str], position: int) -> bool:
    """True if a negation word sits at most NEGATION_WINDOW tokens before `position`, with no scope break between."""
    for back in range(1, NEGATION_WINDOW + 1):
        i = position - back
        if i < 0 or toks[i] in SCOPE_BREAKS:
            return False
        if toks[i] in NEGATORS:
            return True
    return False


def is_conditional(toks: list[str], position: int) -> bool:
    """True if the word sits inside an "if ..." or "unless ..." clause (no scope break between them).

    "return if fever" talks about a fever that may come later, so it neither states nor denies a fever now.
    """
    for i in range(position - 1, -1, -1):
        if toks[i] in SCOPE_BREAKS:
            return False
        if toks[i] in CONDITIONALS:
            return True
    return False


def numbers_in(text: str) -> set[str]:
    return {t for t in tokens(text) if is_number(t)}


def drugs_in(text: str, terms: TermList) -> set[str]:
    return set(find_terms(text, terms, category="drug"))


def anchors(fact: str, terms: TermList) -> set[str]:
    """Numbers and single medical-term words of a fact, compared by stem."""
    single_terms = {t[0] for t in terms.categories if len(t) == 1}
    return {stem(t) for t in content_words(tokens(fact)) if is_number(t) or t in single_terms}


@dataclass
class FactMatch:
    found: bool
    reason: str  # "ok", "anchor missing: ...", "coverage 0.40", "polarity"

    @property
    def contradicts(self) -> bool:
        """Same words and numbers as the fact, opposite polarity: the sentence says the opposite of the fact."""
        return self.reason == "polarity"


def match_fact(fact: str, sentence: str, terms: TermList) -> FactMatch:
    """Does this one sentence contain this one fact? Applies the three tests in the module docstring."""
    s_toks = tokens(sentence)
    s_stems = [stem(t) for t in s_toks]
    f_toks = tokens(fact)
    f_content = content_words(f_toks)
    if not f_content:
        raise ValueError(f"fact {fact!r} has no content words")

    missing = sorted(anchors(fact, terms) - set(s_stems))
    if missing:
        return FactMatch(False, "anchor missing: " + ", ".join(missing))

    hit_words = [w for w in f_content if stem(w) in s_stems]
    coverage = len(hit_words) / len(f_content)
    if coverage < MIN_COVERAGE:
        return FactMatch(False, f"coverage {coverage:.2f}")

    fact_negative = any(t in NEGATORS for t in f_toks)
    hit_stems = {stem(w) for w in hit_words}
    s_hits = [i for i, st in enumerate(s_stems) if st in hit_stems]
    sentence_negative = any(is_negated(s_toks, i) for i in s_hits)
    if fact_negative != sentence_negative:
        f_stems = [stem(t) for t in f_toks]
        f_hits = [i for i, st in enumerate(f_stems) if st in hit_stems]
        if any(is_conditional(s_toks, i) for i in s_hits) or any(is_conditional(f_toks, i) for i in f_hits):
            return FactMatch(False, "conditional")  # different context, not a contradiction
        return FactMatch(False, "polarity")
    return FactMatch(True, "ok")


@dataclass
class SentenceCheck:
    sentence_id: str
    text: str
    matched_facts: list[str]
    unknown_numbers: list[str]
    unknown_drugs: list[str]
    contradicted_facts: list[str] = field(default_factory=list)

    @property
    def supported(self) -> bool:
        return (
            bool(self.matched_facts)
            and not self.unknown_numbers
            and not self.unknown_drugs
            and not self.contradicted_facts
        )

    @property
    def reason(self) -> str:
        if self.supported:
            return "supported"
        parts = []
        if not self.matched_facts:
            parts.append("matches no gold fact")
        if self.unknown_numbers:
            parts.append("number not in a matched gold fact: " + ", ".join(self.unknown_numbers))
        if self.unknown_drugs:
            parts.append("drug not in gold facts: " + ", ".join(self.unknown_drugs))
        if self.contradicted_facts:
            parts.append("contradicts gold fact: " + ", ".join(self.contradicted_facts))
        return "; ".join(parts)


@dataclass
class NoteScore:
    consultation_id: str
    facts_total: int
    facts_found: list[str]
    facts_missing: list[str]
    sentences: list[SentenceCheck] = field(default_factory=list)
    missing_by_type: dict[str, int] = field(default_factory=dict)

    @property
    def fact_recall(self) -> float:
        return len(self.facts_found) / self.facts_total

    @property
    def unsupported(self) -> list[SentenceCheck]:
        return [s for s in self.sentences if not s.supported]

    @property
    def unsupported_rate(self) -> float:
        if not self.sentences:
            raise ValueError("unsupported rate is undefined for an empty note")
        return len(self.unsupported) / len(self.sentences)


def note_sentences(note: dict | list) -> list[dict]:
    """Accept a note as a list of sentences, or a dict with "sentences" (architecture interface 3) or
    "reference_note"/"note" (our script and planted-error files). Each sentence needs "id" and "text"."""
    if isinstance(note, list):
        sentences = note
    else:
        for key in ("sentences", "note", "reference_note"):
            if key in note:
                sentences = note[key]
                break
        else:
            raise ValueError("note has no 'sentences', 'note' or 'reference_note' list")
    for s in sentences:
        if "id" not in s or "text" not in s:
            raise ValueError(f"note sentence without 'id' or 'text': {s!r}")
    return sentences


def score_note(note: dict | list, script: dict, terms: TermList) -> NoteScore:
    """Score one generated note against one script's gold key facts."""
    facts = script.get("key_facts") or []
    if not facts:
        raise ValueError(f"script {script.get('consultation_id')!r} has no key_facts")
    sentences = note_sentences(note)
    gold_drugs = drugs_in(" ; ".join(f["value"] for f in facts), terms)
    fact_numbers = {f["fact_id"]: numbers_in(f["value"]) for f in facts}

    found: list[str] = []
    checks = [SentenceCheck(s["id"], s["text"], [], [], []) for s in sentences]
    for fact in facts:
        hit = False
        for check in checks:
            result = match_fact(fact["value"], check.text, terms)
            if result.found:
                check.matched_facts.append(fact["fact_id"])
                hit = True
            elif result.contradicts:
                check.contradicted_facts.append(fact["fact_id"])
        if hit:
            found.append(fact["fact_id"])
    for check in checks:
        allowed = set().union(*(fact_numbers[f] for f in check.matched_facts)) if check.matched_facts else set()
        check.unknown_numbers = sorted(numbers_in(check.text) - allowed)
        check.unknown_drugs = sorted(drugs_in(check.text, terms) - gold_drugs)

    missing = [f["fact_id"] for f in facts if f["fact_id"] not in found]
    by_type: dict[str, int] = {}
    for f in facts:
        if f["fact_id"] in missing:
            by_type[f["type"]] = by_type.get(f["type"], 0) + 1
    return NoteScore(script.get("consultation_id", "?"), len(facts), found, missing, checks, by_type)


@dataclass
class FlagCounts:
    """Confusion counts for a flag (X5). Positive = "this sentence should be flagged"."""

    tp: int = 0
    fp: int = 0
    fn: int = 0
    tn: int = 0

    @property
    def precision(self) -> float:
        return self.tp / (self.tp + self.fp) if self.tp + self.fp else float("nan")

    @property
    def recall(self) -> float:
        return self.tp / (self.tp + self.fn) if self.tp + self.fn else float("nan")

    @property
    def f1(self) -> float:
        p, r = self.precision, self.recall
        return 2 * p * r / (p + r) if p + r else 0.0

    @property
    def false_flag_rate(self) -> float:
        """Share of TRUE sentences that were wrongly flagged: FP / (FP + TN)."""
        return self.fp / (self.fp + self.tn) if self.fp + self.tn else float("nan")

    def __add__(self, other: "FlagCounts") -> "FlagCounts":
        return FlagCounts(self.tp + other.tp, self.fp + other.fp, self.fn + other.fn, self.tn + other.tn)


def flag_counts(predicted: list[bool], expected: list[bool]) -> FlagCounts:
    """Compare predicted flags with the expected ones, sentence by sentence (same order, same length)."""
    if len(predicted) != len(expected):
        raise ValueError(f"{len(predicted)} predictions for {len(expected)} sentences")
    c = FlagCounts()
    for p, e in zip(predicted, expected):
        if p and e:
            c.tp += 1
        elif p and not e:
            c.fp += 1
        elif e:
            c.fn += 1
        else:
            c.tn += 1
    return c
