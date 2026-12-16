# Learnings: Report integration

Owner: Nana   Backup: Elise (also checks Nana's own sections)

## What was done
2026-12-16, I4 website (Opei helping Nana). `site/` is plain HTML, CSS and JavaScript (no build step): problem,
pipeline, a worked example (c02 transcript beside the checked note; select a sentence to see the turns it cites;
Twi glosses hidden by default), results charts with table views, limits and team. `src/demo/site_data.py` reads
the evidence files and writes `site/data/results.json`, so no number on the site is typed by hand; a result with
no evidence file shows "not measured yet". `.github/workflows/pages.yml` publishes `site/` on every push to main
that touches it. Checked in Chromium at 1280 px (light and dark) and 390 px; no console errors. Not tested: the
Pages workflow itself (it runs only on main, after an admin sets Settings > Pages > Source to GitHub Actions).
2026-12-16, later: the site became a five-page project site (Kobina asked for a full website on GitHub Pages):
Home (three headline numbers read from results.json: stress-test recall, fact survival at 10% WER, test clips), How
it works, Explore the notes (all 10 scripts and 57 notes, 10 correct + 47 planted, each checked by N2 in advance and
stored in `site/data/examples.json`; pick a script and a version, click a sentence to see its turns), Results, and
Data, ethics & team (first names only). Shared helpers in `common.js`; one small script per page. Checked in
Chromium at 1280 px light and iPhone 13 dark, including the phone menu; no console errors. examples.json was built
with the grounding code from PR #14; it must be rebuilt when real LLM notes exist.
2026-12-16, later still: Kobina asked for a live web app with a backend, so the site moved to `web/public/` and got
a FastAPI backend, `web/app.py` (ADR-11), meant for Vercel's free plan. The new Try it page lets a visitor pick a
script, choose a word error rate (our X3 injector damages the transcript, same seed same errors), have the note
written by Gemini (N1) or take our hand-written note, then edit any sentence and check it again with N2. The backend
runs copies of our src/ code in `web/lib/` (Vercel builds from `web/` only, so the repo's ASR libraries stay out);
`web/sync.py` makes the copies and a test fails if one is stale. What went wrong: changing a dose in a sentence that
cites a mixed Twi/English turn did not flag it, it stayed "needs a Twi reader"; that is the checker being honest
(it cannot read Twi), so the page now says that English-cited sentences are the ones to edit. Not tested: a real
Gemini call (tested with a fake model only; needs the ADR-3 model id and a key) and the Vercel deploy itself.
The GitHub Pages workflow was removed (it needed an org admin).
2026-12-16, design pass: Kobina shared a design kit (the "Unvibe" house rules by Koladele Olaitan: no gradients,
no small-capital labels over headings, no middot chips, no thick coloured side bars, no stray lines, fonts with
character, a cool palette with every text colour checked against WCAG AA, one accent colour). We rebuilt
style.css on those rules. Fonts: Andika for text and Gentium Book Plus for headings, both by SIL and OFL, saved in
`web/public/fonts/`; Andika was chosen because it has the Twi letters ɛ and ɔ (checked in the font files), so Twi
turns no longer fall back to another face. The one highlight idea is the checker's wavy "proofreading" underline
under flagged words. Every colour pair was computed (light and dark; lowest is 6.0:1, the flagged badge). Added a
404 page, favicon, focus rings, 44 px tap targets and reduced-motion support; a test checks the rules a machine can
check. Not checked: real screen readers, and Safari.
2026-12-16, recording: Kobina asked where the recording feature is. The Try it page now has a Record button
(browser microphone, up to 2 minutes). The audio goes to `/api/transcribe`, which asks Gemini to write it out as
turns (speaker, language, text; Twi kept as Twi), then the note and the check run as before. It is Gemini, not our
Whisper, because a speech model does not fit the free host; the page and the About page say so, and warn not to
record real patients. Tested with a faked Gemini answer and Chromium's fake microphone only; a real recording
needs the key. `src/demo/transcribe.py`, 5 tests in tests/test_transcribe.py and 3 in tests/test_web_app.py.
Then Kobina said the main purpose must come first and everything else is an add-on, so the Try it page now leads
with it: record (or upload an audio file), and the transcript, the note and the check follow on their own; the
visitor corrects sentences and checks again. The 10 samples with simulated errors moved to a section below
("No microphone?"). Without a Gemini key the page says recording is off and points to the samples with our
hand-written notes. Browser-tested with a fake microphone and a fake model (record, upload, sample, no-key).
Nana's review on #18 caught that `/api/note` accepted any text, so anyone could spend our free Gemini quota. Now
it writes notes only for a sample sent by id (the server loads it and damages it itself) or for a transcript our
recorder made, proven by an HMAC token (a signature only the server can make); a changed transcript is refused.
A second brake covers all visitors together. Recording itself still accepts any audio: that is the feature.

## How to check it
```
pytest tests/test_site_data.py tests/test_web_app.py
cd src && python -m demo.site_data --v4 ../evidence/v4-grounding-planted.md --x3 ../evidence/x3-fact-survival.txt --e1 ../evidence/e1-test-set-counts.md --example ../web/public/data/examples.json --out ../web/public/data/results.json
cd ../web && uvicorn app:app --reload   # then open http://127.0.0.1:8000/try.html
```

## Glossary (every technical term in one line)
- backend: the program on the server that the page calls; here `web/app.py`.
- FastAPI: a Python library for writing web APIs; it checks every request against a declared shape (pydantic).
- endpoint: one address of the backend, e.g. `/api/check`, that takes JSON in and gives JSON out.
- serverless function: the host starts our backend only when a request comes in; nothing runs in between.
- rate limit: a cap on requests per visitor per minute, here to protect the free Gemini quota.
- fallback: what the page shows when the live part fails (our hand-written notes).

Viva practice: pending

## Viva practice (optional; AI may draft questions and answers; add "checked by: <name>" once a human confirms them)
1. Q:
   A:
2. Q:
   A:
3. Q:
   A:
4. Q:
   A:
5. Q:
   A:

## Sources used
