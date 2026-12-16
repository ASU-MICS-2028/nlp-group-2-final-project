"""Grounding check for generated SOAP notes (PLAN task N2, ADR-4 tiers a and b).

The note generator (N1) writes each note sentence with the transcript turns it says it came from:
    {"id": "s3", "section": "subjective", "text": "No chest pain.", "supported_by": [6]}
This module checks every sentence against the transcript ONLY. It never reads the gold key facts
or the reference note, so it is a fair system (the V1 evaluator, which does read gold facts, is
separate code on purpose).

Tier a (citations): flag a sentence that cites no turn, or a turn id that does not exist.
Tier b (content): look inside the cited turns and flag a sentence when
  - a number in the sentence is not in the cited turns            (wrong dose, wrong finding)
  - a drug name in the sentence is not in the cited turns         (wrong drug)
  - a word is said with the opposite polarity in the cited turns  ("chest pain" vs "no chest pain")
  - too few of the sentence's content words appear there          (citation to an unrelated turn)

Three verdicts, not two:
  supported     every check could be done and passed
  flagged       a check failed on text the system can read (or a polarity clash was found)
  unverifiable  nothing failed, but part of the evidence is Twi the system cannot read
"unverifiable" exists because our transcripts are bilingual: an English-only checker cannot
confirm "Morning headaches." when the patient said it in Twi. How to treat it (flag or pass)
is a policy choice that V4 reports both ways.

Two things help with Twi without any translation model:
  1. Question context: when a cited turn answers the previous turn's question, the question is
     read too ("Do you have chest pain?" + "Daabi, ..." means no chest pain). Questions on their
     own are never evidence: a doctor asking "any diarrhoea?" does not support "No diarrhoea."
  2. "No" words: "daabi" (Twi) or "no" at the start of an answer to a yes/no question means the
     things asked about are absent. A "yes" is not used: "yes" to "ibuprofen or diclofenac?" does
     not say which one. Twi spelling follows the consultation scripts (Twi checked by Kobina).
use_gloss=True reads the English gloss of Twi/mixed turns instead. That is an ORACLE (a perfect
translation we do not have in the real pipeline) and is only used as an ablation in V4.

Worked example (c02, turn 6 is Twi):
  sentence "Chest pain; no leg swelling."  cites [6]
  turn 5 "Do you have chest pain or swelling of your legs?"  turn 6 "Daabi, me koko nyɛ me ya. ..."
  "daabi" answers a yes/no question, so chest/pain/swelling/legs are NEGATIVE in the evidence.
  The sentence says "chest pain" POSITIVE -> polarity clash -> flagged.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

# ---- settings (each one is explained in learnings/notes-grounding.md) ----
MIN_COVERAGE = 0.10   # share of content words that must appear in the cited turns; chosen on c01-c05 (V4)
STEM_LETTERS = 5      # words match on their first 5 letters ("allergies" ~ "allergic")
MIN_WORD_LEN = 3      # shorter words are not content words

NEGATORS = {"no", "not", "none", "never", "nothing", "without", "nor", "denies", "denied", "cannot",
            "can't", "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "won't", "daabi"}
CONDITIONALS = {"if", "unless", "whenever"}  # "return if fever" is advice, not a finding
NO_WORDS = {"no", "daabi"}
YES_NO_STARTS = {"do", "does", "did", "are", "is", "was", "were", "have", "has", "had", "could", "can",
                 "will", "would", "any", "anything"}
STOP_WORDS = {
    "the", "and", "for", "with", "you", "your", "his", "her", "him", "she", "they", "them", "their", "this",
    "that", "these", "those", "there", "here", "from", "into", "onto", "over", "under", "about", "after",
    "before", "are", "was", "were", "been", "being", "have", "has", "had", "will", "would", "can", "could",
    "should", "shall", "may", "might", "must", "also", "but", "any", "all", "some", "very", "just", "then",
    "than", "too", "what", "which", "who", "how", "when", "where", "why", "our", "ours", "its", "it's",
    "per", "via", "get", "got", "take", "takes", "taking", "use", "uses", "using", "give", "given", "gives",
    "today", "now", "yes", "okay", "doctor", "patient", "reports", "known", "currently",
} | NEGATORS | CONDITIONALS

NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
    "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
}
TENS = {"twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"}

TOKEN = re.compile(r"[^\W_]+(?:['’.][^\W_]+)*")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
# Clause ends: . ; ! ? (not the dot inside 38.9) and the word "but".
CLAUSE_END = re.compile(r"((?<!\d)[.;!?](?!\d)|\bbut\b)")


# ---- small text helpers ----
def tokens(text: str) -> list[str]:
    """Lower-case words and numbers. Hyphens and slashes split words: "168/100" -> "168", "100"."""
    text = unicodedata.normalize("NFC", text).lower().replace("’", "'")
    return TOKEN.findall(text.replace("-", " ").replace("/", " "))


def numbers_in(words: list[str]) -> set[str]:
    """Digits as written, plus number words turned into digits ("twenty four" -> "24")."""
    found, i = set(), 0
    while i < len(words):
        w = words[i]
        if NUMBER.fullmatch(w):
            found.add(str(float(w)) if "." in w else str(int(w)))
        elif w in NUMBER_WORDS:
            value = NUMBER_WORDS[w]
            if w in TENS and i + 1 < len(words) and NUMBER_WORDS.get(words[i + 1], 99) < 10:
                value += NUMBER_WORDS[words[i + 1]]
                i += 1
            found.add(str(value))
        i += 1
    return found


def stem(word: str) -> str:
    """First 5 letters, after a plural "s" is dropped: "legs" -> "leg", "allergies" -> "aller"."""
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    return word[:STEM_LETTERS]


def content_stems(words: list[str]) -> set[str]:
    return {stem(w) for w in words
            if len(w) >= MIN_WORD_LEN and w not in STOP_WORDS and w not in NUMBER_WORDS and not NUMBER.fullmatch(w)}


BACKWARD_NEGATORS = {"not", "never", "none", "nothing", "cannot", "can't", "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "won't"}
NEG_LOOKBACK = 3      # how far back "not"/"none" reach
ANSWER_WORD = re.compile(r"^\s*(no|yes|daabi|aane)\s*,", re.IGNORECASE)


@dataclass
class Clause:
    words: list[str]
    negated: set[int]   # positions of words inside the scope of a negator
    question: bool      # ends with "?"
    conditional: bool   # contains if/unless: advice, no polarity

    @property
    def negative(self) -> bool:
        return bool(self.negated)


def negation_scope(words: list[str]) -> set[int]:
    """A negator negates every word after it in the clause ("no headache, blurred vision or bleeding").
    "not", "none" and similar also negate up to 3 words before them ("my chest does not hurt",
    "as for cough, there is none")."""
    scope = set()
    for i, w in enumerate(words):
        if w in NEGATORS:
            scope.update(range(i + 1, len(words)))
            if w in BACKWARD_NEGATORS:
                scope.update(range(max(0, i - NEG_LOOKBACK), i))
    return scope


def clauses(text: str) -> list[Clause]:
    parts = CLAUSE_END.split(text)
    out = []
    for i in range(0, len(parts), 2):
        # "No, my period came two weeks ago": a leading "No," answers a question; it does not negate the clause.
        part = ANSWER_WORD.sub(" ", parts[i])
        words = tokens(part)
        if not words:
            continue
        end = parts[i + 1] if i + 1 < len(parts) else ""
        out.append(Clause(words, negation_scope(words), end == "?", any(w in CONDITIONALS for w in words)))
    return out


def is_yes_no_question(clause: Clause) -> bool:
    return clause.question and clause.words[0] in YES_NO_STARTS


def load_drugs(path: str | Path) -> frozenset[str]:
    """Drug words from the V1 medical term list (category == drug). Multi-word terms are split."""
    drugs = set()
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["category"].strip() == "drug":
                drugs.update(tokens(row["term"]))
    return frozenset(drugs)


# ---- evidence: what the system can read for one sentence ----
@dataclass
class Evidence:
    statements: list[list[str]] = field(default_factory=list)  # words the checker can read; questions left out
    negative: set[str] = field(default_factory=set)     # stems said with a negator in the evidence
    positive: set[str] = field(default_factory=set)     # stems said without one
    hidden_turns: list[int] = field(default_factory=list)   # cited Twi turns it cannot read
    partial_turns: list[int] = field(default_factory=list)  # Twi "no" answers: only the "no" is known

    @property
    def incomplete(self) -> bool:
        return bool(self.hidden_turns or self.partial_turns)

    @property
    def words(self) -> list[str]:
        return [w for ws in self.statements for w in ws]


def _add_statement(ev: Evidence, clause: Clause, negative_all: bool | None = None) -> None:
    """Add a clause's words, and the polarity of each content word (unless it is advice: "if ...")."""
    ev.statements.append(clause.words)
    if clause.conditional:
        return
    for i, w in enumerate(clause.words):
        negative = (i in clause.negated) if negative_all is None else negative_all
        (ev.negative if negative else ev.positive).update(content_stems([w]))


def gather(cited: list[int], turns: dict[int, dict], use_gloss: bool) -> Evidence:
    """Collect what the cited turns say. A question is not a statement, so question clauses are left
    out, except a yes/no question the next turn answers "no" ("Any fever?" "No." = no fever)."""
    ev = Evidence()
    order = sorted(turns)
    for tid in cited:
        turn = turns[tid]
        lang = turn.get("language", "en")
        if lang == "en":
            text = turn["text"]
        elif use_gloss and turn.get("gloss_en"):
            text = turn["gloss_en"]
        else:
            # Twi/mixed without translation: digits and English loan words (drug names) are still
            # visible, so keep the words, but record no polarity (Twi negation is not modelled).
            ev.hidden_turns.append(tid)
            ev.statements.append(tokens(turn["text"]))
            text = None
        if text is not None:
            for c in clauses(text):
                if not c.question:
                    _add_statement(ev, c)
        # Question context: the turn before, from the other speaker, answered with a plain "no".
        pos = order.index(tid)
        if pos == 0:
            continue
        prev = turns[order[pos - 1]]
        if prev.get("speaker") == turn.get("speaker"):
            continue
        prev_text = prev["text"] if prev.get("language", "en") == "en" else prev.get("gloss_en", "") if use_gloss else ""
        answer = tokens(turn["text"] if text is None else text)[:1]
        if not answer or answer[0] not in NO_WORDS:
            continue    # "yes" to "ibuprofen or diclofenac?" does not say which, so only "no" is used
        asked = [c for c in clauses(prev_text) if is_yes_no_question(c)]
        for c in asked:
            _add_statement(ev, c, negative_all=True)
        if asked and tid in ev.hidden_turns:
            ev.hidden_turns.remove(tid)
            ev.partial_turns.append(tid)
    return ev


# ---- the check ----
@dataclass
class Verdict:
    sentence_id: str
    text: str
    verdict: str                     # supported | flagged | unverifiable
    reasons: list[str] = field(default_factory=list)
    coverage: float | None = None

    @property
    def flagged(self) -> bool:
        return self.verdict == "flagged"


def check_sentence(sentence: dict, turns: dict[int, dict], *, tiers: str = "ab",
                   drugs: frozenset[str] = frozenset(), use_gloss: bool = False,
                   min_coverage: float = MIN_COVERAGE) -> Verdict:
    sid, text = sentence.get("id", "?"), sentence.get("text", "")
    cited = sentence.get("supported_by") or []
    v = Verdict(sid, text, "supported")

    # Tier a: citations exist and point at real turns.
    if not cited:
        v.reasons.append("no citation")
    missing = [t for t in cited if t not in turns]
    if missing:
        v.reasons.append(f"cites missing turn(s) {missing}")
    if v.reasons:
        v.verdict = "flagged"
        return v
    if "b" not in tiers:
        return v

    # Tier b: compare the sentence with what the cited turns say.
    ev = gather(list(cited), turns, use_gloss)
    words, ev_words = tokens(text), ev.words
    unknown = []

    for n in sorted(numbers_in(words) - numbers_in(ev_words)):
        (unknown if ev.incomplete else v.reasons).append(f"number {n} not in cited turns")

    ev_stems = {stem(w) for w in ev_words}
    for d in sorted({w for w in words if w in drugs}):
        if stem(d) not in ev_stems:
            (unknown if ev.incomplete else v.reasons).append(f"drug '{d}' not in cited turns")

    for c in clauses(text):
        if c.conditional or c.question:
            continue
        for i, w in enumerate(c.words):
            for s in content_stems([w]):
                said_neg, said_pos, negative = s in ev.negative, s in ev.positive, i in c.negated
                if negative and said_pos and not said_neg:
                    v.reasons.append(f"'{w}' is negative here but positive in cited turns")
                elif not negative and said_neg and not said_pos:
                    v.reasons.append(f"'{w}' is positive here but negative in cited turns")

    sent_stems = content_stems(words)
    if sent_stems:
        v.coverage = round(len(sent_stems & ev_stems) / len(sent_stems), 3)
        if v.coverage < min_coverage:
            msg = f"only {v.coverage:.0%} of content words in cited turns"
            (unknown if ev.incomplete else v.reasons).append(msg)

    if v.reasons:
        v.verdict = "flagged"
    elif unknown or ev.hidden_turns:
        v.verdict = "unverifiable"
        twi = sorted(ev.hidden_turns + ev.partial_turns)
        v.reasons = [f"Twi turn(s) {twi} not readable" + (": " + "; ".join(unknown) if unknown else "")]
    return v


def check_note(note: list[dict], turns: list[dict], **kwargs) -> list[Verdict]:
    """Check every sentence of a note. turns = the transcript, each {turn_id, speaker, language, text}."""
    by_id = {t["turn_id"]: t for t in turns}
    return [check_sentence(s, by_id, **kwargs) for s in note]
