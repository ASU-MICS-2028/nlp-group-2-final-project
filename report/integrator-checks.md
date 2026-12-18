# Integrator checks (every report claim vs a source we read or a file in evidence/)

Integrator: Nana. Nana's own sections are checked by Elise (PLAN.md, Roles).
How: read every sentence; for each claim ask "which citation or evidence file backs this, and has someone read it?";
recompute every number. Issues go to the section owner; the owner fixes, then ticks the row here.

Severity: blocks final (must fix before the PDF) | honesty (claim says more than we have) | missing citation |
check claim | minor | viva risk (correct, but the owner must be able to explain it).

## Template (copy per section)
## Section N: report/sections/<file>.md, owner <name>
Checked <date> by <name>. Numbers recomputed: <how>. Not checked: <what>.

| # | Line | Issue | Severity | Fixed? |
|---|---|---|---|---|

---

## Pass 1 (2026-12-17, Nana), on main at 64bac16
Sections on main only. Nana's own drafts (00, 2 notes subsection, 3.1, 3.2, 3.5, 06) are in PRs #38-#40 and are
checked by Elise. Empty so far: 3.4 (Twi), 3.6 (results); 05 has only Perfect's line.

## Section 1: report/sections/01-problem.md, owner Elise
Checked 2026-12-17 by Nana. Numbers recomputed: from evidence/e2-whisper-small-zeroshot.summary.txt and
evidence/e2-640-zeroshot.summary.txt. Not checked: Koenecke et al. (2024) beyond the reading-list note.

| # | Line | Issue | Severity | Fixed? |
|---|---|---|---|---|
| 1 | 28-29 | Hausa 0.43 vs Setswana 0.23 is correct for the 205-clip pilot (0.4333 / 0.2295), but every other section uses the 640-clip set, which has no Setswana. Use the 640 numbers, e.g. Hausa 0.4305 vs Ghana/Twi 0.2851 (evidence/e2-640-zeroshot.summary.txt), or say "pilot". | honesty | |
| 2 | 21-22, 52 | Sanni et al. (2025) is now read (abstract, 2026-12-17, reading list): the claim matches ("the impact of ASR errors on downstream medical summaries"). Drop *(check)* and "not yet read" in the source list. | minor | |
| 3 | 31-32 | "Few labelled hours exist" and "real consultations switch language inside a sentence" have no citation. UGSpeechData alone has 104.38 h of transcribed Akan (evidence/f0-feasibility-checks.md), so "few" needs a comparison or softer wording; cite a code-switching source or say it is our scripts' design. | missing citation | |
| 4 | 33 | "the note-writing LLM can produce fluent text that nobody said" has no citation: Maynez et al. (2020), now in §2, supports it. | missing citation | |
| 5 | 43 | "checked by a Twi speaker": the evidence says the Twi and facts were checked by Kobina (Opei); say "checked by a team member" unless his fluency is stated somewhere. | check claim | |
| 6 | 47-48 | "To our knowledge no single published system combines these four (check while writing the literature review)": §2 (PR #40) found none; replace the note with "We found none (§2)". | minor | |
| 7 | 3 | Status says "AI draft"; team agreed draft markers read "Draft N (date), checked by: <name>", with AI use only in docs/ai-tools-usage.md. | minor | |

## Section 2 (Ghanaian-language speech subsection): report/sections/02-literature.md, owner Elise
Checked 2026-12-17 by Nana against evidence/t1-akan-data-card.md, evidence/f0-feasibility-checks.md,
evidence/DATA-LICENCE.md and the reading list.

| # | Line | Issue | Severity | Fixed? |
|---|---|---|---|---|
| 1 | 10-24 | All numbers match: 1,107 languages and "more than halves ... 54 languages" (MMS abstract), 18,787 clips and 694 speakers and male > female (t1 data card), 104.38 h (f0 check, project page Fig. 1), licences CC BY 4.0 vs CC BY-NC-ND 4.0 (DATA-LICENCE). | ok | n/a |
| 2 | 17 | "most clips recorded outside a studio": the data card lists Indoor 9,622, Outdoor 8,333, Other 501, Office 329, In a car 2; nothing says "studio". Say "recorded indoors and outdoors on personal devices" or quote the categories. | check claim | |
| 3 | 9 | Marker "AI draft" (see §1 #7). | minor | |

## Section 3.3: report/sections/03-solution-evaluation.md, owner Perfect
Checked 2026-12-17 by Nana. Numbers recomputed against evidence/e3-640-compare.txt, e3-640-loops.txt,
v2-fairness-640.md, e3-lora-train.log: table, CI [-0.0883, +0.1270] p 0.794, loops 12/8/3 and 371/1,043 words,
loop-free 0.3854/0.3340 and 0.4161/0.4048, 26 of 36 held-out improved, 116 Ghana clips (58+26+32), 135 steps in
3,039 s (about 51 min): all match.

| # | Line | Issue | Severity | Fixed? |
|---|---|---|---|---|
| 1 | 26 | "Individually significant gains are in accents E3 trained on (twi, hausa, yoruba) and in swahili and the akan groups" leaves out significant gains in 8 held-out accents (bajju, brass, ika, ikulu, jukun, khana, kubi, yala mbembe, 5-10 clips each) and one significant LOSS (etche, +0.14, p 0.023). With about 45 groups tested at p < 0.05, two or three "significant" results are expected by chance: say so, or report only the pre-planned groups. | honesty | |
| 2 | 26 | Viva risk: be ready to explain why the overall paired test is not significant although most accent groups improved (a few loop clips dominate the total). | viva risk | |

## Section 3.7 Limitations: same file, owner Perfect

| # | Line | Issue | Severity | Fixed? |
|---|---|---|---|---|
| 1 | 43 | "we could not independently verify the model names" is no longer true: the N1 quick test ran both ADR-12 models and 220 notes were written with gemini-4-hydrogen (evidence/n1-llm-notes-scored.txt). Keep "ADR-12 is still proposed" (Nana to ask the team to accept it) and "a different model could score differently". | honesty | fixed by Opei 2026-12-17: sentence removed, "proposed" kept |
| 2 | 42 | The hand-check sentence is updated in PR #39 (sample drawn where a check fired; reviewed by Nana). | minor | PR #39 |
| 3 | 45 | Twi slot still pending T2. | blocks final | fixed by Opei 2026-12-18 (PR #45): Twi WER 0.449 after fine-tuning and Whisper 6.62, from evidence/t2-t3-twi-asr.txt |

## Section 4: report/sections/04-ethics.md, owner Opei
Checked 2026-12-17 by Nana. Sources: reading list (Koenecke 2020/2024, Goddard 2012, Nekoto 2020 abstracts checked
2026-12-15). Recomputed: 41 of 124 gold facts from Twi or mixed turns (evidence/x3-fact-survival.txt); 46% [41%,
53%] = 0.4627 [0.4093, 0.5251] at WER 0.43 (evidence/x3-fact-survival-measured-mix.txt).

| # | Line | Issue | Severity | Fixed? |
|---|---|---|---|---|
| 1 | 13-14 | Slots can be filled now, but the file name is old: evidence/v2-fairness.md is now evidence/v2-fairness-640.md. Zero-shot best-to-worst gap 2.2623 [0.8709, 5.3965] (igarra vs obolo; driven by loop clips, 5 clips each, leans high); seen 0.3750 [0.3460, 0.4046] vs held-out 0.5154 [0.4183, 0.6500]. Twi slot waits for T2. | blocks final | filled by Opei 2026-12-17 from evidence/v2-fairness.md (speaker-level intervals, kept on purpose: the clip-level file v2-fairness-640.md is too narrow); Twi slot still waits for T2 |
| 2 | 16-18 | X5 slot: 26 of 84 true sentences (31%) unverifiable because the cited turn is Twi; 3 of 3 missed negation flips cite Twi or mixed turns; gloss oracle catches 8 of 8 (evidence/v4-grounding-planted.md). | blocks final | filled 2026-12-17 |
| 3 | 27 | [X3, X4] "how many note sentences nothing supports": per evidence/n1-llm-notes-scored.txt and v3-handcheck.md, the evaluator's "unsupported" rate is not an invented-content rate; write "not measured" and say why, matching §3.5. | honesty | fixed by Opei 2026-12-17: "could not measure" with the reason |
| 4 | 28-29 | X5 stress slot: unverifiable = pass: recall 0.766 (36/47), false flags 1 of 84 true sentences (1.2%); unverifiable = flag: recall 0.936, false flags 27 of 84 (32%) (evidence/v4-grounding-planted.md). | blocks final | filled by Opei 2026-12-17 with the re-run on main after #19: recall 0.766 (36/47), not 0.809; 1 of 84 false flags; flag-mode 0.936, 27 of 84 |
| 5 | 50 | [P0.8] slot: replace with the reason (licence) or cite evidence/DATA-LICENCE.md. | blocks final | fixed by Opei 2026-12-17: cites evidence/DATA-LICENCE.md |
| 6 | 11 | "average WER 0.35 vs 0.19" (Koenecke 2020): matches the reading-list note; full text not read. | ok | n/a |

## Cross-section
| # | Where | Issue | Severity | Fixed? |
|---|---|---|---|---|
| 1 | 3.7, docs/decisions.md | ADR-12 is still "proposed" although every note run used it. Nana: ask the team to accept it and mark ADR-3 superseded. | minor | |
| 2 | 00, 06 | Twi results appear as "TBD (T2)" in the abstract and conclusion (PR #39); fill when T2 lands. | blocks final | yes (PR #45: T2/T3 numbers from evidence/t2-t3-twi-asr.txt; also §3.6 and §4) |
| 3 | §3.3, §6 | "made held-out accents worse" (0.5154 to 0.6263) has no interval. Re-drawing speakers gives a paired change of +0.1109 [-0.1240, +0.3592], p = 0.41, not distinguishable from zero (evidence/v2-fairness.md). Suggest "the point estimate got worse" or cite the interval. Raised by Opei 2026-12-17. | honesty | fixed 2026-12-18 by Opei: §3.3, abstract and conclusion now say the held-out rise is not significant once speakers are re-drawn |
| 3 | §3.3, §6 | "made held-out accents worse" (0.5154 to 0.6263) has no interval. Re-drawing speakers gives a paired change of +0.1109 [-0.1240, +0.3592], p = 0.41, not distinguishable from zero (evidence/v2-fairness.md). Suggest "the point estimate got worse" or cite the interval. Raised by Opei 2026-12-17. | honesty | |

## Nana's own sections (abstract, intro, §2 notes subsection, §3.1, §3.2, §3.5, conclusion), checked by Elise
Checked 2026-12-18 by Elise (with Claude) on the #47 branch (report-length at be7a848), since that is the text going into
the PDF. Numbers recomputed against evidence/e3-640-compare.txt, v2-fairness.md, t2-t3-twi-asr.txt,
n1-llm-notes-scored.txt, v4-grounding-planted.md, v3-handcheck.md and e1-test-set-counts.md; script counts recounted
from data_scripts/consultations/ (115 turns: 76 en, 30 tw, 9 mixed; 124 key facts). All match: 0.434; 0.373 to 0.284;
0.515 to 0.626 with "not significant"; Twi 6.62, 0.587, 0.449 [0.417, 0.486], 500 clips / 82 speakers; 220 notes;
fact recall 0.76 to 0.63 [0.58, 0.68]; N2 flags 2.7% and 10.1%; Table 3; 26 of 84 (31%); 8 of 8; 11 of 11 flags true.
Literature: the Sanni sentence says "affect", which matches the abstract page (aclanthology.org/2025.naacl-long.426).
Van Veen 45% / 36% was not re-opened today.

| # | Where | Issue | Severity | Fixed? |
|---|---|---|---|---|
| 1 | 00 abstract; §3.2 | "360 clips from six accents ... lowers WER on those accents from 0.373 to 0.284" and §3.2 "251 clips from accents we fine-tune on": the six training accents are twi, yoruba, zulu, setswana, igbo, hausa (experiments/log.md E3), but the 251-clip group is ghana (twi 58, akan 26, akan (fante) 32) + yoruba, igbo, hausa (evidence/v2-fairness.md). So 58 of the 251 clips are Akan/Fante, never trained on, and zulu/setswana are not in the test set. Suggest: "lowers WER from 0.373 to 0.284 on 251 test clips from four of the training accents and two related Ghanaian accents (Akan, Fante)". The same label is in §3.3 (Perfect) and the evidence file. | honesty | |
| 2 | 00, §2, §3.1, §3.2, §3.5, 06 | Headers still say "checked by: nobody yet". Change to "checked by: Elise, 2026-12-18" once row 1 is fixed. | minor | |
| 3 | §2 notes, line 23 | "AI scribes are in wide use (Tierney et al., 2024)": the source is one health system's rollout; "in use at scale in at least one large health system" is safer. Optional. | minor | |
