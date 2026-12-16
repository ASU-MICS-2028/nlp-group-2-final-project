"""List candidate medical words from the AfriSpeech clinical transcripts.

A word is a candidate if it appears in at least 2 transcripts, has 5 or more letters and is rare in general
English (wordfreq Zipf frequency < 3.3). Text is lower-cased and split the same way as our WER code, minus digits.
Output: one line "N rows, M candidates", then one line of "word:count" pairs, most frequent first.

Run:  pip install wordfreq
      python data_scripts/medical_terms/mine_candidates.py data/afrispeech_clinical.csv > data/candidates.txt
"""
import collections
import csv
import re
import sys
import unicodedata

from wordfreq import zipf_frequency


def norm(text: str) -> list[str]:
    text = unicodedata.normalize("NFC", text).lower()
    text = re.sub(r"[^\w']+", " ", text)
    text = re.sub(r"[_\d]+", " ", text)
    return text.split()


def main(path: str) -> None:
    counts: collections.Counter[str] = collections.Counter()
    rows = 0
    for row in csv.DictReader(open(path, encoding="utf-8")):
        counts.update(set(norm(row["transcript"])))
        rows += 1
    cands = [(w, n) for w, n in counts.items() if len(w) >= 5 and zipf_frequency(w, "en") < 3.3 and n >= 2]
    cands.sort(key=lambda x: (-x[1], x[0]))
    print(rows, len(cands))
    print(" ".join(f"{w}:{n}" for w, n in cands))


if __name__ == "__main__":
    main(sys.argv[1])
