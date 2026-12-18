# R8 / final repo check, pass 1 (2026-12-17)

Checked by Elise with AI on `main` at commit dbeed94, before the last PRs of the sprint merge. **Must be re-run after the
final merge** (the commands below), and signed off by a second person.

| Check | Command (run from the repo root) | Result |
|---|---|---|
| Tests pass | `python -m pytest -q` (venv from requirements*.txt) | 294 passed, 7 skipped (tests/test_audio_checks.py needs ffmpeg, not installed) |
| No secrets in files | `git grep -nIE "AIza[0-9A-Za-z_-]{20,}\|hf_[A-Za-z0-9]{20,}\|sk-[A-Za-z0-9]{20,}\|ghp_[A-Za-z0-9]{20,}"` | none. Only `.env.example` (empty values) and a fake key `test-not-a-key` in a test |
| No secrets in history | `git log -p --all -G "<same pattern>"` | none |
| No audio, datasets, checkpoints | `git ls-files \| grep -iE "\.(mp3\|wav\|flac\|m4a\|ogg\|parquet\|safetensors\|bin\|pt\|zip)$"`, also over history | none, now or ever |
| No big files | files over 1 MB in `git ls-files` | none |
| No personal data | e-mail pattern and 10-digit ID pattern over `git grep` | none |
| Keys only from the environment | `grep -n os.environ web/app.py` | GEMINI_API_KEY / GEMINI_MODEL read from env; `.env` is git-ignored |
| README current | folders in `git ls-tree -d HEAD` vs the README map | fixed in this PR: added `web/` and `tests/`; intro and pipeline picture now say turns (ADR-8) and no recordings (ADR-9) |

## Not done / for the team
- **Branch protection on `main` is off** (GitHub API: "Branch not protected"), so P0.1 is not met.
- `src/pipeline/` holds only `__init__.py` (I1 not built yet); `slides/` and `notebooks/` are empty.
- Did not check the deployed website (not deployed yet, I4) or whether `web/lib` matches `src/` beyond the tests.
- Second-person sign-off: **nobody yet**.

# R8 / final repo check, pass 2 (2026-12-18)

Checked by Elise with AI on `main` at commit 7a771e0 (after #45), on the morning of submission. **#46, #47, #49 and #50
were still open**, so this is not the final merge: re-run the commands after they merge. macOS arm64, Python 3.14.6,
fresh venv from requirements.txt (outside the repo).

| Check | Result |
|---|---|
| Tests pass | Fresh install of requirements.txt: 315 passed, 10 skipped. One skip was the whole T1 manifest file (8 tests), because `openpyxl` was missing from requirements.txt. **Fixed in this PR** (openpyxl==3.1.5). After the fix: **323 passed, 9 skipped** (`python -m pytest -q -rs`). The 9 skips: 7 need ffmpeg (not installed), 1 needs torch and 1 needs gradio (both in requirements-model.txt, not installed) |
| No secrets in files | none (same pattern as pass 1, plus `github_pat_`). Only `.env.example`, with empty values |
| No secrets in history | none (`git log -p --all -G`) |
| No audio, datasets, checkpoints | none now or in history (pass-1 extensions plus opus, arrow, pth, ckpt, onnx, tar, gz, 7z) |
| No big files | none over 1 MB |
| No personal data | no e-mail addresses and no 8-10 digit IDs in tracked files. One local path containing a username is in evidence/p0.5-pytest.txt (Elise's own machine); it was left as it is because evidence files are raw output |
| Keys only from the environment | `GEMINI_API_KEY` and `GEMINI_MODEL` are read from env in app/main.py and src/notes/generate.py (and its copy in app/lib); `.env` is git-ignored |
| README current | **Fixed in this PR:** added `notebooks/` and `.github/` to the map; `src/pipeline/` now says it holds only `__init__.py` (I1 not built) |
| Live site | https://nlp-group-2-final-project.vercel.app/ answers HTTP 200 (status code only; pages not checked by eye) |

## Not done / for the team
- Branch protection on `main` is still off (GitHub API: "Branch not protected"), so P0.1 is still not met.
- `slides/` is empty (R7). `src/pipeline/` is empty (I1 todo).
- The ffmpeg, torch and gradio tests were not run on this machine.
- Second-person sign-off: **nobody yet**.
