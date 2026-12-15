# How we work together

This is how our team worked in Prosit 3, written down so we can repeat it on purpose. It comes from our Prosit 3
commit history, PLAN.md, decisions log and journey. If we change a rule, we change it here in a PR.

## The one-line version

**One plan, one owner per task, one branch per task, one PR per branch, reviewed by a teammate, with the evidence,
the learnings note and the PLAN row updated in the same PR.**

---

## 1. Roles: owner, backup, cover

- Every area has an **owner** and a **backup** (PLAN.md, Roles). The owner does the work; the backup can take over at
  any time because they read every PR in that area.
- **Cover notes.** When someone can't work (in Prosit 3, Nana's laptop broke), the backup covers, and we write it down:
  - in PLAN.md: a dated cover note, with the absent person's name kept in brackets so the work can be handed back
  - in the commit or PR title: `D1: 20-clip evaluation subset (Perfect covering Elise)`
  - in the journey heading: `Perfect (Models, covering Data for Elise)`
- **Rotation rule.** Everyone runs the whole pipeline once and writes one report paragraph about a stage they don't
  own, so nobody is lost in the viva or the presentation.
- **Integrator.** One person (Nana) checks every report claim against a source or an evidence file. Someone else
  (Elise) checks the integrator's own sections.

## 2. Planning: PLAN.md is the only source of status

- Status lives **only** in PLAN.md: `todo | doing | blocked | done`. Not in chat, not in the README, not in slides.
- Every task has an ID (e.g. `E3`, `N2`), an owner, a blocker and a "done when". IDs never change once created, so
  links elsewhere keep working.
- Tasks are tiered **Must / Should / Could**, and we cut from the bottom first.
- To change scope (move a task between tiers), open a PR that edits PLAN.md and says *why* in a short "Why X moved"
  note. The team agrees on that PR. (Prosit 3: Opei proposed moving S1 to Must; the team agreed on the PR.)
- **Fallback inputs.** No one waits for anyone. Every task names a fake or fallback input (a fake CSV, a stub model,
  a hand-written transcript) to build against until the real input exists.

## 3. Decisions: a short spike, then ADRs

- At the start we hold a **decision spike** (2 hours max) and write the big choices as short ADRs in
  `docs/decisions.md`: what we chose, why, what we gave up, options with cost and risk.
- An ADR starts as `proposed`. When the team agrees, we record the date: *"team agreed to this proposal on
  2026-12-01"*. Accepted ADRs are never edited, only **superseded** by a new ADR.
- Facts in an ADR come from the official source (model card, dataset card, paper), with the date we read it.
  Anything not yet checked is marked *(check)* or "unverified".

## 4. Git and GitHub: branch, PR, review, merge

1. **Branch per task, named after its PLAN ID**: `e3-whisper-lora`, `t2-twi-baselines`, `n3-scripts`,
   `r1-problem-section`. An AI-assisted session may get its own branch (Prosit 3 used `claude/...` branches).
2. **Commit messages start with the task ID**: `E3: LoRA fine-tune on clinical train (WER 0.xx)`.
3. **Open one PR per branch** using the PR template: what changed, how I tested it, what I could not test, what I
   learned, and the AI-use line. No stacked PRs.
4. **A teammate reviews and merges**, never the author alone. The reviewer is usually the area's backup.
5. **Independent checks for important results.** The reviewer reproduces the number, or writes an independent script
   from the written rule. (Prosit 3: Elise's independent script picked the same 20 clips as Perfect's D1 script.)
6. **Merge conflicts in shared files** (PLAN.md, reading list, AI-usage log, journey) are solved by **keeping both
   rows**, never by deleting someone else's.
7. Before opening the PR, merge `main` into your branch so the PR is up to date.
8. Never commit secrets, `.env`, audio, datasets, checkpoints or personal data (see CONTRIBUTING.md and .gitignore).

## 5. "Done" means five things in one PR

Code **+** test **+** evidence file **+** learnings note **+** PLAN row. If one is missing, the task is `doing`, not
`done`. Viva practice does not block "done".

## 6. Evidence and honesty

- Every number in the report has a file in `evidence/` or a row in `experiments/log.md` (with model, data, settings,
  seed, hardware, minutes, who ran it).
- Fair comparisons: same data, same split, same metric. Note hardware and seeds. Report negative results. (Prosit 3:
  our RNN scored WER 1.02 and we reported it.)
- Say what was **not** tested, in the PR and in the learnings note.
- Limit every claim to what we measured ("on 20 clinical Setswana clips", never "on African accents").

## 7. Working with AI assistants

Rules for the assistant are in `AGENTS.md` (Claude reads it through `CLAUDE.md`). In short:
- The assistant explains in plain words before doing, works in small steps, and waits for "ok" before creating files.
- It **never** commits, pushes or opens a PR unless the person says so in that same message.
- Every technical answer ends with a **teaching block**: one sentence, why it matters here, up to 3 real sources, one
  self-check question.
- Each session ends with: what changed, how to check, what was not tested, a paste-ready PR description, a short
  message for teammates, and a journey entry.
- Log every meaningful AI-assisted task in `docs/ai-tools-usage.md`, with what we checked ourselves.
- AI drafts are labelled "AI draft, checked by: nobody yet" until a person reads and confirms them.

## 8. Learning, so everyone can explain everything

- Each area has a **learnings note** (`learnings/<area>.md`): what was done, how to check it, a glossary, sources,
  and what is not tested.
- **Viva practice** is optional and offered after each task: 5 questions with answers in the learnings note, marked
  "checked by: <name>" once a person confirms them.
- `learnings/lessons.md` collects the big ideas in plain words, dated, for the whole team to study.

## 9. Telling the story as we go

- **`docs/journey.md`**: after every session with real progress, the person (or their AI) appends a short entry:
  `### YYYY-MM-DD · <Name> (<Role>) · <short title>` and a few plain sentences: what we did, what went wrong, what we
  did about it, what we learned. Append only; never rewrite someone else's entry.
- The journey is where the report's "each member's contribution" section and the presentation story come from.

## 10. Report: skeleton on day 1, integrator checks throughout

- On day 1 we create `report/outline.md` and one file per section in `report/sections/` with owners, page budgets
  and **TBD slots**. Results are dropped in as they arrive; a TBD is never filled with a guess.
- The integrator logs every issue in `report/integrator-checks.md` with a severity (blocks final, honesty, missing
  citation, check claim, minor, viva risk). The section owner fixes it and ticks the row.
- Final checks before submission: GitHub link on page 1, page limit, every claim traced, repo check signed off by two
  people.

## 11. Communication

- Chat is for quick coordination. Anything that decides something goes into a PR, an ADR or PLAN.md, so it is not
  lost in the group chat.
- Each AI session ends with a short teammate message the person can paste into the group chat.
- If a task is blocked, mark it `blocked` in PLAN.md with the reason, and tell the backup.

## Lessons from Prosit 2 and Prosit 3 that shaped these rules

| What went wrong before | Rule now |
|---|---|
| Status kept in three places (Prosit 2) | Status only in PLAN.md |
| Report written last (Prosit 2) | Skeleton with TBD slots on day 1 |
| Stale claims on deadline day (Prosit 2) | Integrator checks every claim against evidence |
| A general prompt template assumed things the brief didn't say (Prosit 3) | The brief (`knowledge/brief.md`) is the only source of requirements |
| First push failed: wrong GitHub account saved on a laptop (Prosit 3) | Check `git config user.name` and your SSH key before the first push |
| The official dataset needed an access application, which took time (Prosit 3) | Request data access in Phase 0, with a fallback source ready |
| A laptop broke mid-project (Prosit 3) | Owner + backup for every area, cover notes, work runs on Colab |
| Our test set had only one accent, so per-accent claims were impossible (Prosit 3) | Design the test set for the claims we want to make, before running anything |
