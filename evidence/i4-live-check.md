# I4: live check of the deployed web app (2026-12-17)

URL: https://nlp-group-2-final-project.vercel.app/ (Vercel Hobby, Root Directory `app`, ADR-11 + ADR-13).
Deployed by Nana; checked from Nana's laptop with curl (by Claude, at Nana's request). Code on main at 15af36d.

## Health and pages
```
GET /api/health -> {"ok":true,"note_generator":true,"model":"gemini-4-hydrogen","drug_words":263}
/ 200 · /how-it-works.html 200 · /explore.html 200 · /results.html 200 · /about.html 200 · /try.html 200
/data/results.json 200 · /data/examples.json 200 · /style.css 200 · /api/docs 200 · /nope 404 (all under 1 s)
```

## Grounding check (no model): c01 reference note + one invented sentence
Invented: "Start amoxicillin 500 mg three times daily." (supported_by: [])
```
summary {'supported': 7, 'flagged': 1, 'unverifiable': 3}   flagged: [('bad', 'flagged')]
```
Only the invented sentence was flagged; the 3 unverifiable sentences cite Twi turns.

## Error injector
Input "Take paracetamol 500 mg three times a day for five days please", target WER 0.2, seed 1 ->
"Take paracetanol 500 mg three times a day for five please", measured_wer 0.1667 (2 of 12 words).

## Abuse guard
POST /api/note with pasted turns and a fake token -> 403 "This transcript was not made by our recorder here ..."

## One real note (1 Gemini request): POST /api/note {"consultation_id":"c01","wer":0}
HTTP 200 in 6.8 s; model gemini-4-hydrogen; generator time 6.16 s; problems: none.
```
[unverifiable] subj [2]     Fever for 3 days and headache.
[unverifiable] subj [4]     Vomited yesterday.
[unverifiable] subj [3, 4]  No cough.
[unverifiable] subj [4]     Took paracetamol at home, but the fever returned.
[supported   ] subj [5, 6]  No medicine allergies.
[supported   ] obje [7]     Temperature is 38.9 degrees.
[supported   ] obje [7, 8]  Malaria rapid test is positive.
[supported   ] asse [8]     Uncomplicated malaria.
[supported   ] plan [9]     Artemether-lumefantrine 4 tablets twice a day for 3 days.
[supported   ] plan [10]    Paracetamol 1 g every 8 hours for fever.
[supported   ] plan [11]    Drink plenty of water.
[supported   ] plan [11]    Return immediately if vomiting everything or feeling worse.
```
Summary: 8 supported, 0 flagged, 4 unverifiable (sentences that cite only Twi turns).

## Not tested
- The Record button (`/api/transcribe`): needs a browser and a microphone.
- The per-visitor and global rate limits on the live host.
- Notes at WER > 0 on the live site, and any script other than c01.
- Different browsers and phones.
