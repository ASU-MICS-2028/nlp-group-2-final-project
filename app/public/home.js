// Home page: a real checked sentence from our test notes, and a ledger of results. Every number is read from
// data/results.json or data/examples.json, both built from evidence files (src/demo/site_data.py); nothing is typed.
"use strict";

async function specimen() {
  const ex = await loadJSON("data/examples.json");
  const item = ex.notes.find((n) => n.id === "c02-negation_flip");
  const ref = ex.notes.find((n) => n.id === "c02-reference");
  if (!item || !ref) throw new Error("example c02 not found");
  const planted = item.note.find((s) => s.planted);
  const correct = ref.note.find((s) => s.id === planted.id);
  const script = ex.scripts[item.consultation_id];
  const cited = new Set(planted.supported_by);
  const asked = Math.min(...planted.supported_by) - 1;   // the doctor's question just before the answer
  document.getElementById("spec-turns").replaceChildren(
    ...script.turns.filter((t) => t.turn_id === asked || cited.has(t.turn_id)).map((t) => turnItem(t, true)));
  const note = document.getElementById("spec-note");
  note.replaceChildren();
  if (correct) note.append(sentenceItem(correct, { note: "As the patient said it." }));
  note.append(sentenceItem(planted, { note: "One word changed: the “no” is gone." }));
  document.getElementById("spec-caption").replaceChildren(
    "Consultation c02, a hypertension follow-up we wrote. ",
    el("a", { href: `explore.html#${item.id}` }, "Open it in full"), ".");
}

function row(value, what, src) {
  const tr = el("tr");
  tr.append(el("td", { class: "value" }, value), el("td", { class: "what" }, what));
  const s = el("td", { class: "src" });
  s.append(el("code", {}, src));
  tr.append(s);
  return tr;
}

function message(text) {
  const tr = el("tr");
  tr.append(el("td", { colspan: "3", class: "small" }, text));
  document.querySelector("#ledger tbody").replaceChildren(tr);
}

async function ledger() {
  const res = await loadJSON("data/results.json");
  document.querySelectorAll("[data-built]").forEach((n) => { n.textContent = res.built; });
  const rows = [];
  const g = (res.grounding || []).find((r) => r.setting === "stress a+b" && r.unverifiable_as === "pass");
  if (g) rows.push(row(pct(g.recall), `of planted mistakes caught (${g.tp} of ${g.tp + g.fn}), even when each invented ` +
    `sentence cites a real turn, as a language model's would. ${g.fp} false alarm${g.fp === 1 ? "" : "s"} on ` +
    `${g.fp + g.tn} correct sentences. Most misses rest on Twi turns the check cannot read.`, res.sources.grounding));
  if (res.fairness) {
    const zs = Object.fromEntries(res.fairness["zero-shot"].map((r) => [r.group, r]));
    if (zs.ghana && zs["held-out"]) rows.push(row(`${pct(zs.ghana.wer)} / ${pct(zs["held-out"].wer)}`,
      `of words misheard by Whisper-small, as released, for ${zs.ghana.speakers} Ghanaian speakers and for ` +
      `${zs["held-out"].speakers} speakers of 36 accents it has no training data for. Our fine-tuning helped the ` +
      `Ghanaian speakers but not the others.`, res.sources.fairness));
  }
  const s = res.survival || [];
  const at = s.length ? s[s.length - 1] : null;
  if (at) rows.push(row(pct(at.survival), `of a consultation's facts are still readable in the transcript when ` +
    `${pct(at.wer)} of the words are wrong, the error rate Whisper-small reached on our test clips ` +
    `(95% CI ${pct(at.ci_low)} to ${pct(at.ci_high)}). A note cannot report a fact that is no longer there.`, res.sources.survival));
  if (res.test_set) {
    const clips = res.test_set.groups.reduce((n, r) => n + Number(r.clips), 0);
    const mins = res.test_set.groups.reduce((n, r) => n + Number(r.minutes), 0);
    rows.push(row(String(clips), `accented test clips (${Math.round(mins)} minutes of audio from the AfriSpeech-200 ` +
      `test split), including every Ghanaian clip and 36 accents never heard in training.`, res.sources.test_set));
  }
  if (rows.length) document.querySelector("#ledger tbody").replaceChildren(...rows);
  else message("Not measured yet.");
}

specimen().catch((err) => {
  document.getElementById("spec-turns").replaceChildren(el("li", { class: "empty" }, `Could not load the example (${err.message}).`));
});
ledger().catch((err) => message(`Could not load the results (${err.message}).`));
