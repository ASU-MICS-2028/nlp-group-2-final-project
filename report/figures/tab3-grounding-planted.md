# Table 3. Grounding check on 47 notes with one planted error each (stress setting, tiers a+b, all 10 scripts), with an LLM-as-judge baseline

| Stress setting, tiers a+b (all 10 scripts) | Precision | Recall |
|---|---|---|
| No gloss, unverifiable = pass | 0.973 | 0.766 (36/47) |
| Twi glossed by Gemini first | 0.896 | 0.915 (43/47) |
| Twi hand gloss (oracle) | 0.896 | 0.915 (43/47) |
| Baseline: Gemini as judge | 0.922 | 1.000 (47/47) |

Sources: evidence/v4-grounding-planted.md (rows 1 and 3), evidence/v4-llm-grounding.md (rows 2-4; gemini-4-hydrogen, temperature 0). "Unverifiable = flag" (precision 0.620, recall 0.936) stays in evidence/v4-grounding-planted.md. Used in §3.5.
