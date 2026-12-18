# report/figures: every figure and table in the report

Rule: every diagram, table or other figure used in `report/sections/` also lives here as its own file, so the PDF
can be put together from one folder. The copy in the section and the file here must be identical:
`tests/test_report_figures.py` fails when a table here no longer matches its section.

| No. | File(s) | Caption | Source | Section | Owner |
|---|---|---|---|---|---|
| Figure 1 | `fig1-pipeline.svg`, `fig1-pipeline.png` (2000 px), `fig1-pipeline.mmd` | The pipeline as built in the sprint. Speech recognition is measured on real speech; the note generator and grounding check run on scripted consultations, with recognition errors injected at the measured WER and error mix. Dashed: evaluation only. | ADR-8, ADR-9; docs/architecture.md | §3.1 | Nana |
| Table 1 | `tab1-english-wer.md` | Word error rate by accent group, Whisper-small zero-shot vs LoRA (640 test clips) | evidence/e3-640-compare.txt | §3.3 | Perfect |
| Table 2 | `tab2-twi-asr.md` | Twi WER and CER: Whisper-small and MMS-1b-all (Akan adapter) zero-shot, and the fine-tuned adapter (500 clips, 82 unseen speakers) | evidence/t2-t3-twi-asr.txt | §3.4 | Elise (Opei covering) |
| Table 3 | `tab3-grounding-planted.md` | Grounding check on 47 notes with one planted error each (stress setting) | evidence/v4-grounding-planted.md | §3.5 | Nana |
| Figure 2 | `fig2-fairness.svg`, `fig2-fairness.png` (1800 px), drawn by `make_fig2_fairness.py` | WER by speaker group, zero-shot vs LoRA, with 95% intervals that re-draw speakers | evidence/v2-fairness.md | §3.6 | Opei |
| Table 4 | `tab4-fairness-groups.md` | WER by speaker group with speaker-level 95% intervals | evidence/v2-fairness.md | §3.6 | Opei |
| Table 5 | `tab5-error-propagation.md` | How recognition errors reach the note, by injected WER | evidence/x3-fact-survival-measured-mix.txt, evidence/n1-llm-notes-scored.txt | §3.6 | Opei |

## Remaking Figure 1
```
python report/figures/make_figures.py          # SVG + Mermaid (standard library only)
python report/figures/make_figures.py --png    # also the PNG, via npx @resvg/resvg-js-cli (needs Node.js)
```
Edit the drawing in `make_figures.py`, not the SVG by hand. Use the SVG in Word or Google Docs; use the PNG where SVG
is not supported (e.g. LaTeX without the svg package).

## Adding a figure or table
1. Put it in its section as usual.
2. Save the same table or image here as `tabN-<name>.md` or `figN-<name>.svg/.png`, with its caption and source.
3. Add a row above, and add the table to `TABLES` in `tests/test_report_figures.py`.

## Remaking Figure 2
```
python report/figures/make_fig2_fairness.py --png    # reads evidence/v2-fairness.md; PNG via npx resvg
```
