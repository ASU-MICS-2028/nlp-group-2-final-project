# Understanding the Ask, the Plan and the Mental Model

Read this before approving anything. If a section doesn't make sense, say so. That is a bug in this file, not in you.
Nothing here is a result. Claims about what will work are marked **hypothesis** until we measure them.

---

## 1. The ask in plain words

**The brief** (knowledge/brief.md): build any technically compelling NLP project, relevant to Africa, and evaluate it
properly. We chose to extend Prosit 3 (Ayamra dictation).

**Our story.** In a Ghanaian clinic the doctor speaks English with an African accent; the patient often speaks Twi, or
mixes Twi and English. The record must be in English. We build a system that listens to the consultation and drafts
an English clinical note, and we check three things: is it accurate, is it fair, and is it safe?

| # | Question | What a good answer looks like |
|---|---|---|
| RQ1 | Accuracy: does fine-tuning help for English and Twi clinical speech? | Error rates before and after, overall and on medical terms |
| RQ2 | Fairness: who does it work worse for? | Per-accent and English-vs-Twi gaps, including accents never seen in training |
| RQ3 | Safety: do speech errors turn into wrong notes, and can we catch invented sentences? | Notes from perfect vs ASR transcripts; how many planted inventions the grounding check catches |

**What we hand in:** code on GitHub, and a 4–7 page report on Canvas with the GitHub link on page 1.

**Grading (what each piece is really testing):**
- Solution and evaluation **50%**: does it work, and did we evaluate it properly? This is the biggest item.
- Literature review 15%, problem identification 10%, ethics 10%, writing 10%, code organisation 5%.

**The hidden point (same as Prosit 3):** read papers, build, measure, explain. An honest small result we fully
understand beats an impressive result we can't explain.

---

## 2. Mental model: from consultation to note

```
 consultation ─► split into turns ─► ASR per turn ─► transcript ─► note generator ─► draft note ─► grounding check ─► doctor
 audio            (who, which        (English model   (+ word        (LLM + SOAP        (S, O,       (every sentence
                   language, when)    or Twi model)    timestamps)    template)          A, P)        → its audio)
```

1. **Turns.** We know who speaks when and in which language, because our test consultations are scripted.
2. **ASR (from Prosit 3).** Sound → spectrogram → encoder → text. English uses Whisper-small (fine-tuned); Twi uses
   a model fine-tuned on Ghanaian speech.
3. **Word timestamps.** The ASR also says *when* each word was spoken. That is how a note sentence can point back to
   the audio.
4. **Note generator.** An LLM turns the transcript into a SOAP note: **S**ubjective (what the patient says),
   **O**bjective (what the doctor finds), **A**ssessment (diagnosis), **P**lan (treatment).
5. **Grounding check.** For each note sentence: which turns support it? If none, flag it.
6. **Doctor.** Always reviews and signs. The system drafts; it never decides.

### Tiny worked example A: WER and CER (from Prosit 3)
WER = (S + D + I) / N words. Reference `the patient has fever` (N = 4), hypothesis `the patient had a fever`:
1 substitution + 1 insertion → WER = 2/4 = **0.50**.
CER is the same formula on **characters**. It is fairer for Twi, where one word can carry several meaning parts and a
small spelling slip should not cost a whole word.

### Tiny worked example B: fact recall in a note
Reference facts for script c01: fever, 3 days, paracetamol, 1 g, malaria test (5 facts).
The generated note mentions fever, 3 days, paracetamol, 500 mg, malaria test → 4 correct facts.
Fact recall = 4/5 = **0.80**. "500 mg" is a **wrong dose**: we count wrong drugs and doses separately, because
clinically they are worse than a missing fact.

### Tiny worked example C: grounding
Note sentence: "Patient reports chest pain." The transcript never mentions chest pain → no supporting turn →
**flagged**. To test the check, we plant 10 invented sentences in notes on purpose: if it flags 8, its recall on
inventions is 8/10 = **0.80**. We also count true sentences it wrongly flags.

---

## 3. Hypotheses we will test

- **H1:** Fine-tuning lowers WER for English clinical speech (Prosit 3 zero-shot was 0.3065 on 20 clips, one accent).
- **H2:** Twi error rates start much higher than English, and fine-tuning closes part of the gap, but not all.
- **H3:** Accents unseen in training have higher error than seen ones.
- **H4:** Notes from ASR transcripts lose facts and gain invented sentences compared with notes from perfect transcripts.
- **H5:** The grounding check catches most planted inventions, but also flags some true sentences.

If any hypothesis is wrong, we report that. Negative results count.

---

## 4. How we achieve the deliverables

| Deliverable | How we get it | Proof (a file anyone can open) |
|---|---|---|
| Problem identification | Brief + literature + our Prosit 3 measurements | report section 1 |
| Literature review | 2 papers per person in Phase 0, extended by area | knowledge/reading-list.md "read by" column |
| Solution | Phases 1–4 in PLAN.md | code + tests + demo |
| Evaluation | Phase 5 tables | experiments/log.md + evidence/ |
| Ethics | Our own fairness and safety numbers + NLP ethics papers | report section 4 |
| Member contributions | PLAN owners + journey entries | report section 5 |
| Code organisation | Team workflow rules, tests, README | final repo check row in PLAN.md |

**Scope ladder (cut from the bottom first):**
- **MUST:** fine-tuned English ASR with per-accent results; a working Twi ASR; note generator with grounding check;
  the 20 fictional scripts; error-propagation and fairness tables.
- **SHOULD:** accent-balanced training; Twi translate-first vs direct route; demo with flags.
- **COULD:** automatic language detection per turn.

**How we avoid stalling:** every area has an owner, a backup and a fallback input (Phase 3 starts on hand-typed
transcripts of the scripts before any ASR works). See docs/team-workflow.md.
