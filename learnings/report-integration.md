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

## How to check it
```
pytest tests/test_site_data.py
cd src && python -m demo.site_data --v4 ../evidence/v4-grounding-planted.md --x3 ../evidence/x3-fact-survival.txt --e1 ../evidence/e1-test-set-counts.md --example ../site/data/example.json --out ../site/data/results.json
cd ../site && python -m http.server 8000   # then open http://localhost:8000
```

## Glossary (every technical term in one line)
- term: meaning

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
