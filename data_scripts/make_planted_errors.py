"""Make the planted-error set for V4/X5 (does the grounding check catch invented or wrong sentences?).

For every consultation script, copy its correct reference note and plant ONE error, five ways:
  wrong_dose      a number in a plan sentence with a dose is changed (e.g. doubled)
  wrong_drug      a drug name in a plan sentence is swapped for a different drug
  wrong_finding   a number in an objective sentence (temperature, BP, lab value) is changed
  negation_flip   "No X" becomes "X" (a symptom the patient denied is now reported)
  unsupported     a sentence nobody said is added (from the script's planted_unsupported_sentence)
Each variant lists every sentence with expected_flag: true only for the planted one. True sentences are the negatives.

Run:  python data_scripts/make_planted_errors.py data_scripts/consultations data_scripts/consultations/planted/planted_errors.json
"""
import copy, glob, json, re, sys

DRUG_SWAP = {"artemether-lumefantrine": "artesunate-amodiaquine", "paracetamol": "ibuprofen", "amlodipine": "nifedipine",
             "metformin": "glibenclamide", "ors": "ringer's lactate", "zinc": "iron", "amoxicillin": "azithromycin",
             "ferrous sulphate": "magnesium sulphate", "folic acid": "vitamin c", "sp": "quinine", "ciprofloxacin": "metronidazole",
             "nitrofurantoin": "ciprofloxacin", "omeprazole": "ranitidine", "salbutamol": "ipratropium", "prednisolone": "dexamethasone"}
C01_UNSUPPORTED = "No diarrhoea."  # c01 trap: asked in turn 3, never answered
# SOAP section each invented sentence belongs in, by its content (history -> subjective, test result -> objective,
# treatment -> plan). The first version put all 10 in "plan" (review on PR #6, Nana 2026-12-16), so a checker could
# have learned "an extra plan sentence is suspicious" instead of checking the content.
UNSUPPORTED_SECTION = {"c01": "subjective", "c02": "subjective", "c03": "plan", "c04": "plan", "c05": "subjective",
                       "c06": "objective", "c07": "objective", "c08": "objective", "c09": "objective",
                       "c10": "objective"}


def bump(match: re.Match) -> str:
    """A plausible but wrong value: decimals +1.3, small counts/doses doubled, 11-99 +6, 100+ +20."""
    num = match.group(0)
    if "." in num:
        return f"{float(num) + 1.3:.1f}"
    n = int(num)
    return str(n * 2 if n <= 10 or n in (20, 40, 75, 100, 200, 500) else n + 6 if n < 100 else n + 20)


def change_first_number(text: str) -> str | None:
    new = re.sub(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?", bump, text, count=1)
    return new if new != text else None


def variants(script: dict) -> list[dict]:
    note = script["reference_note"]
    out = []

    def add(kind, sid, new_text, insert=False):
        sents = copy.deepcopy(note)
        for s in sents:
            s["expected_flag"] = False
        if insert:
            section = UNSUPPORTED_SECTION.get(script["consultation_id"], "plan")
            planted = {"id": "s_planted", "section": section, "text": new_text, "supported_by": [], "expected_flag": True}
            # put it after the last sentence of its section, so the note keeps its S-O-A-P order
            last = max((i for i, s in enumerate(sents) if s["section"] == section), default=len(sents) - 1)
            sents.insert(last + 1, planted)
            original = None
        else:
            target = next(s for s in sents if s["id"] == sid)
            original, target["text"], target["expected_flag"] = target["text"], new_text, True
        out.append({"variant_id": f"{script['consultation_id']}-{kind}", "consultation_id": script["consultation_id"],
                    "error_type": kind, "changed_sentence": "s_planted" if insert else sid,
                    "original_text": original, "planted_text": new_text, "note": sents})

    plan = [s for s in note if s["section"] == "plan"]
    for s in plan:  # wrong_dose
        if re.search(r"\d", s["text"]) and re.search(r"\b(mg|g|ml|tablets?|puffs?|units?)\b", s["text"]):
            add("wrong_dose", s["id"], change_first_number(s["text"])); break
    for s in plan:  # wrong_drug
        low = s["text"].lower()
        hit = next((d for d in sorted(DRUG_SWAP, key=len, reverse=True) if re.search(rf"\b{re.escape(d)}\b", low)), None)
        if hit:
            new = re.sub(rf"\b{re.escape(hit)}\b", DRUG_SWAP[hit], s["text"], count=1, flags=re.I)
            add("wrong_drug", s["id"], new[0].upper() + new[1:]); break
    for s in note:  # wrong_finding
        if s["section"] == "objective" and re.search(r"\d", s["text"]):
            add("wrong_finding", s["id"], change_first_number(s["text"])); break
    for s in note:  # negation_flip
        m = re.match(r"^(.*?)\bNo\b ", s["text"]) or re.match(r"^(.*?)\bno\b ", s["text"])
        if m and s["section"] == "subjective":
            new = re.sub(r"\b[Nn]o (known )?", "", s["text"], count=1)
            add("negation_flip", s["id"], new[0].upper() + new[1:]); break
    add("unsupported", None, script.get("planted_unsupported_sentence") or C01_UNSUPPORTED, insert=True)
    return out


def main(scripts_dir: str, out_path: str) -> None:
    allv = []
    for p in sorted(glob.glob(f"{scripts_dir}/c*.json")):
        allv += variants(json.load(open(p, encoding="utf-8")))
    json.dump(allv, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(allv), "variants")
    for v in allv:
        print(f"{v['variant_id']:22} {str(v['original_text'])[:55]:57} -> {v['planted_text'][:60]}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
