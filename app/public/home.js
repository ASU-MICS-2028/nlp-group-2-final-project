// Home page: three headline numbers, read from data/results.json (never typed by hand).
"use strict";
async function main() {
  const res = await loadJSON("data/results.json");
  document.querySelectorAll("[data-built]").forEach((n) => { n.textContent = res.built; });
  const set = (id, value, sub) => {
    document.getElementById(id).textContent = value;
    document.getElementById(`${id}-sub`).textContent = sub;
  };
  const stress = (res.grounding || []).find((r) => r.setting === "stress a+b" && r.unverifiable_as === "pass");
  stress ? set("tile-recall", pct(stress.recall), `${stress.tp} of ${stress.tp + stress.fn} planted mistakes; ${stress.fp} false alarm${stress.fp === 1 ? "" : "s"} on ${stress.fp + stress.tn} correct sentences`)
         : set("tile-recall", "–", "not measured yet");
  const s10 = (res.survival || []).find((r) => Math.abs(r.wer - 0.1) < 1e-9);
  s10 ? set("tile-survival", pct(s10.survival), `95% CI ${pct(s10.ci_low)} to ${pct(s10.ci_high)}`)
      : set("tile-survival", "–", "not measured yet");
  if (res.test_set) {
    const groups = res.test_set.groups;
    const clips = groups.reduce((n, g) => n + Number(g.clips), 0);
    const mins = groups.reduce((n, g) => n + Number(g.minutes), 0);
    set("tile-clips", String(clips), `${Math.round(mins)} minutes of audio from the AfriSpeech-200 test split`);
  } else set("tile-clips", "–", "not built yet");
}
main().catch((err) => {
  document.getElementById("tiles").prepend(el("p", { class: "note" }, `Could not load the results data (${err.message}).`));
});
