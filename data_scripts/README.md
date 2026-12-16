# Data scripts

Scripts that download or rebuild datasets from their source, with a fixed seed. Nothing here contains audio.
`consultations/` holds our fictional consultation scripts, reference notes and key-fact lists (task N3).

## Consultation scripts (N3): how to write one

Sprint target: 20 scripts, minimum 10 (PLAN.md, N3). The report states the real count.
Copy `consultations/c01.json`, rename it to the next free ID (`c02.json`, `c03.json`, ...), and change everything.

**Rules**
- **Fictional only.** No real patients, real names, real phone numbers or real health stories. Invented doctor names
  are fine.
- The doctor speaks English (`"language": "en"`). The patient speaks Twi (`"tw"`) or mixes Twi and English
  (`"mixed"`, e.g. an English drug name inside a Twi sentence). Every Twi or mixed turn also gets a `gloss_en`
  (plain English meaning) so teammates and graders can follow it.
- About 8–14 turns. Cover a range of common conditions (malaria, hypertension, diabetes follow-up, cough, antenatal,
  diarrhoea in a child brought by a parent, ...). Two scripts with the same condition are fine if the details differ.
- Use the drug name **and** the dose in at least one turn per script. Wrong drugs and doses are what we care about most.
- Add at least one **trap** per script: something a note generator might wrongly write (a question the patient never
  answers, a drug that is mentioned but not prescribed, a number said twice). Traps feed V4 (does the flag catch it?).

**Fields** (follows docs/architecture.md, interface 4)

| Field | What goes in it |
|---|---|
| `consultation_id` | same as the file name, e.g. `c02` |
| `fictional` | always `true` |
| `written_by`, `twi_checked_by`, `facts_checked_by` | names. `facts_checked_by` is Opei (or backup) once they have checked the key facts |
| `turns` | list of `{turn_id (1, 2, 3, ...), speaker (doctor\|patient), language (en\|tw\|mixed), text, gloss_en}` |
| `reference_note` | the correct SOAP note, one sentence per item: `{id, section (subjective\|objective\|assessment\|plan), text, supported_by: [turn_ids]}` |
| `key_facts` | `{fact_id, type, value, turn_id}`. Types: `symptom`, `history`, `finding`, `diagnosis`, `drug`, `dose`, `plan` |
| `traps` | plain-English list of the traps you planted |

SOAP in one line each: **S**ubjective = what the patient reports; **O**bjective = what the doctor measures or tests;
**A**ssessment = the diagnosis; **P**lan = treatment, advice and follow-up.

**Check before you push.** Every `supported_by` and `turn_id` must point to a turn that exists. Until there is a
validator script, run:

```
python -c "import json,sys; d=json.load(open(sys.argv[1],encoding='utf-8')); ids={t['turn_id'] for t in d['turns']}; print([s['id'] for s in d['reference_note'] if not set(s['supported_by'])<=ids]+[f['fact_id'] for f in d['key_facts'] if f['turn_id'] not in ids] or 'ok')" data_scripts/consultations/c02.json
```

It prints `ok`, or the IDs of sentences and facts that point to a missing turn.
