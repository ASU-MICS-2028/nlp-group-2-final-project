"""Copy the project code the web app runs into app/lib/ (PLAN I4, ADR-11, ADR-13).

Why copies: Vercel builds this app from the app/ folder only (Root Directory = app), so that it installs app's small
requirements.txt (FastAPI) and not the repo's ASR stack (librosa, numpy ...). The copies are never edited by hand:
change the file under src/, run this script, commit both. tests/test_web_app.py fails when a copy is out of date.

Run (from the repo root):  python app/sync.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = Path(__file__).resolve().parent / "lib"

# source under the repo -> copy under app/lib
FILES = {
    "src/notes/grounding.py": "notes/grounding.py",
    "src/notes/generate.py": "notes/generate.py",
    "src/evaluation/wer.py": "evaluation/wer.py",
    "src/evaluation/error_injector.py": "evaluation/error_injector.py",
    "src/evaluation/medical_terms.csv": "medical_terms.csv",
    "src/demo/transcribe.py": "demo/transcribe.py",
}


SCRIPT_DIR = "data_scripts/consultations"  # our 10 fictional scripts: /api/note writes notes only for these (or recordings)


def script_files() -> dict[str, str]:
    return {f"{SCRIPT_DIR}/{p.name}": f"consultations/{p.name}" for p in sorted((ROOT / SCRIPT_DIR).glob("c*.json"))}


def main() -> None:
    for src, dst in {**FILES, **script_files()}.items():
        target = LIB / dst
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / src, target)
        print(f"copied {src} -> app/lib/{dst}")
    for package in ("notes", "evaluation", "demo"):
        (LIB / package / "__init__.py").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()
