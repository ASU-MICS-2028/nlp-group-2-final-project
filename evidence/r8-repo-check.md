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
