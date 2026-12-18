# Table 5. How recognition errors reach the note: facts readable in the damaged transcript, facts in the LLM note, and grounding flags, by injected WER

| WER | facts still readable in the transcript | facts in the LLM note | note sentences flagged by grounding |
|---|---|---|---|
| 0 (clean) | 1.000 | 0.758 [0.667, 0.843] | 2.7% |
| 0.10 | 0.811 [0.763, 0.856] | 0.704 [0.659, 0.749] | 3.2% |
| 0.43 (zero-shot WER) | 0.463 [0.409, 0.525] | 0.632 [0.584, 0.679] | 10.1% |
| 0.45 (LoRA WER, its own mix) | 0.493 [0.433, 0.558] | 0.616 [0.555, 0.677] | 7.0% |

Source: evidence/x3-fact-survival-measured-mix.txt, evidence/n1-llm-notes-scored.txt. Used in §3.6 (RQ3).
