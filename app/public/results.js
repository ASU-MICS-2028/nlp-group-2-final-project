// Results page: charts drawn from data/results.json (built from evidence files by src/demo/site_data.py).
"use strict";

// ---- chart 1: grounding recall and precision, grouped horizontal bars ----
function renderGrounding(rows, src) {
  const data = rows.filter((r) => r.unverifiable_as === "pass");
  const box = document.getElementById("chart-grounding");
  const legend = el("div", { class: "legend" });
  legend.innerHTML = '<span><i style="background:var(--series-1)"></i>Recall: planted mistakes caught</span>' +
    '<span><i style="background:var(--series-2)"></i>Precision: flags that were real mistakes</span>';
  const W = 760, left = 290, right = 60, barH = 12, gap = 2, groupH = 44, top = 8;
  const H = top + data.length * groupH + 24, x = (v) => left + v * (W - left - right);
  const svg = el("svg:svg", { viewBox: `0 0 ${W} ${H}` });
  for (const t of [0, 0.25, 0.5, 0.75, 1]) {
    svg.append(el("svg:line", { x1: x(t), x2: x(t), y1: top, y2: H - 20, stroke: "var(--grid)" }));
    svg.append(el("svg:text", { x: x(t), y: H - 4, "text-anchor": "middle" }, pct(t)));
  }
  data.forEach((r, i) => {
    const y0 = top + i * groupH + 6;
    svg.append(el("svg:text", { x: left - 10, y: y0 + barH + 2, "text-anchor": "end", class: "label" }, LABELS[r.setting] || r.setting));
    [["recall", "var(--series-1)", 0], ["precision", "var(--series-2)", 1]].forEach(([k, color, j]) => {
      const y = y0 + j * (barH + gap), w = Math.max(1, x(r[k]) - left);
      const bar = el("svg:rect", { x: left, y, width: w, height: barH, rx: 3, fill: color });
      const hit = el("svg:rect", { x: left, y: y - 1, width: W - left - right, height: barH + 2, fill: "transparent" });
      const html = `<b>${LABELS[r.setting]}</b><br>${k}: ${pct(r[k])}<br>caught ${r.tp} of ${r.tp + r.fn} planted, ${r.fp} false flags of ${r.fp + r.tn} correct`;
      hit.addEventListener("mousemove", (e) => showTip(e, html)); hit.addEventListener("mouseleave", hideTip);
      svg.append(bar, el("svg:text", { x: left + w + 6, y: y + barH - 2, class: "label" }, pct(r[k])), hit);
    });
  });
  box.replaceChildren(legend, svg);
  table(document.getElementById("table-grounding"),
    ["Setting", "Recall", "Precision", "Caught", "False flags", "Correct sentences needing a Twi reader"],
    data.map((r) => [LABELS[r.setting] || r.setting, pct(r.recall), pct(r.precision), `${r.tp} / ${r.tp + r.fn}`,
      `${r.fp} / ${r.fp + r.tn}`, r.unverifiable.split("/")[0].trim()]), [1, 2, 3, 4, 5]);
  source("source-grounding", src + " (sentences that need a Twi reader count as not flagged)");
}

// ---- chart 2: fact survival vs word error rate, line with confidence band ----
function renderSurvival(rows, src) {
  const box = document.getElementById("chart-survival");
  const W = 760, H = 300, l = 56, r = 24, t = 12, b = 40;
  const maxW = Math.max(...rows.map((d) => d.wer));
  const x = (v) => l + (v / maxW) * (W - l - r), y = (v) => t + (1 - v) * (H - t - b);
  const svg = el("svg:svg", { viewBox: `0 0 ${W} ${H}` });
  for (const v of [0, 0.25, 0.5, 0.75, 1]) {
    svg.append(el("svg:line", { x1: l, x2: W - r, y1: y(v), y2: y(v), stroke: "var(--grid)" }));
    svg.append(el("svg:text", { x: l - 8, y: y(v) + 4, "text-anchor": "end" }, pct(v)));
  }
  rows.forEach((d) => svg.append(el("svg:text", { x: x(d.wer), y: H - b + 18, "text-anchor": "middle" }, pct(d.wer))));
  svg.append(el("svg:text", { x: (l + W - r) / 2, y: H - 4, "text-anchor": "middle" }, "Word error rate injected into the transcript"));
  const band = rows.map((d) => `${x(d.wer)},${y(d.ci_high)}`).concat(rows.slice().reverse().map((d) => `${x(d.wer)},${y(d.ci_low)}`));
  svg.append(el("svg:polygon", { points: band.join(" "), fill: "var(--series-1)", opacity: 0.15 }));
  svg.append(el("svg:polyline", { points: rows.map((d) => `${x(d.wer)},${y(d.survival)}`).join(" "), fill: "none", stroke: "var(--series-1)", "stroke-width": 2 }));
  rows.forEach((d) => {
    svg.append(el("svg:circle", { cx: x(d.wer), cy: y(d.survival), r: 4.5, fill: "var(--series-1)", stroke: "var(--surface)", "stroke-width": 2 }));
    const hit = el("svg:circle", { cx: x(d.wer), cy: y(d.survival), r: 16, fill: "transparent" });
    const html = `<b>${pct(d.wer)} word errors</b><br>${pct(d.survival)} of facts still readable<br>95% CI ${pct(d.ci_low)} to ${pct(d.ci_high)}<br>${d.still_readable} of ${d.facts}`;
    hit.addEventListener("mousemove", (e) => showTip(e, html)); hit.addEventListener("mouseleave", hideTip);
    svg.append(hit);
  });
  const last = rows[rows.length - 1];
  svg.append(el("svg:text", { x: x(last.wer) - 10, y: y(last.survival) + 26, "text-anchor": "end", class: "label" }, `${pct(last.survival)} of facts at ${pct(last.wer)} errors`));
  box.replaceChildren(svg);
  table(document.getElementById("table-survival"), ["Word error rate", "Facts still readable", "95% CI", "Count"],
    rows.map((d) => [pct(d.wer), pct(d.survival), `${pct(d.ci_low)} to ${pct(d.ci_high)}`, `${d.still_readable} / ${d.facts}`]), [0, 1, 3]);
  source("source-survival", src + " (10 scripts × 3 seeds per level; facts that only Twi carries are left out)");
}

// ---- chart 3: WER per speaker group, dot = WER, line = 95% interval (speakers re-drawn) ----
const GROUP_NAME = { ghana: "Ghana (twi, akan, fante)", "held-out": "Held out (36 accents)", ALL: "All 640 clips" };
function renderFairness(f, src) {
  const runs = [["zero-shot", "Whisper-small as released", "var(--series-1)"], ["lora", "After our fine-tune", "var(--series-2)"]];
  const order = f["zero-shot"].map((r) => r.group).sort((a, b) => (a === "ALL") - (b === "ALL") || (a === "held-out") - (b === "held-out") ||
    f["zero-shot"].find((r) => r.group === a).wer - f["zero-shot"].find((r) => r.group === b).wer);
  const get = (run, g) => f[run].find((r) => r.group === g);
  const max = Math.max(...runs.flatMap(([k]) => f[k].map((r) => r.ci_high))) + 0.05;
  const W = 760, left = 200, right = 24, rowH = 34, top = 8, H = top + order.length * rowH + 28;
  const x = (v) => left + (v / max) * (W - left - right);
  const box = document.getElementById("chart-fairness");
  const legend = el("div", { class: "legend" });
  runs.forEach(([, label, c]) => { const sp = el("span"); sp.append(el("i", { style: `background:${c}` }), label); legend.append(sp); });
  const svg = el("svg:svg", { viewBox: `0 0 ${W} ${H}` });
  for (let t = 0; t <= max; t += 0.2) {
    svg.append(el("svg:line", { x1: x(t), x2: x(t), y1: top, y2: H - 22, stroke: "var(--grid)" }));
    svg.append(el("svg:text", { x: x(t), y: H - 6, "text-anchor": "middle" }, pct(t)));
  }
  order.forEach((g, i) => {
    const y0 = top + i * rowH + rowH / 2;
    const name = GROUP_NAME[g] || g.replace("seen:", "").replace(/^./, (c) => c.toUpperCase());
    svg.append(el("svg:text", { x: left - 12, y: y0 + 4, "text-anchor": "end", class: "label" }, `${name}, ${get("zero-shot", g).speakers} speakers`));
    runs.forEach(([k, label, c], j) => {
      const r = get(k, g), y = y0 - 5 + j * 10;
      svg.append(el("svg:line", { x1: x(r.ci_low), x2: x(r.ci_high), y1: y, y2: y, stroke: c, "stroke-width": 2, "stroke-linecap": "round" }));
      svg.append(el("svg:circle", { cx: x(r.wer), cy: y, r: 4.5, fill: c, stroke: "var(--bg)", "stroke-width": 2 }));
      const hit = el("svg:rect", { x: left, y: y - 5, width: W - left - right, height: 10, fill: "transparent" });
      const html = `<b>${name}</b><br>${label}: ${pct(r.wer)} of words wrong<br>95% CI ${pct(r.ci_low)} to ${pct(r.ci_high)}<br>${r.clips} clips, ${r.speakers} speakers`;
      hit.addEventListener("mousemove", (e) => showTip(e, html)); hit.addEventListener("mouseleave", hideTip);
      svg.append(hit);
    });
  });
  box.replaceChildren(legend, svg);
  table(document.getElementById("table-fairness"), ["Group", "Speakers", "Clips", "As released [95% CI]", "Fine-tuned [95% CI]"],
    order.map((g) => { const a = get("zero-shot", g), b = get("lora", g);
      return [GROUP_NAME[g] || g.replace("seen:", ""), a.speakers, a.clips, `${pct(a.wer)} [${pct(a.ci_low)}, ${pct(a.ci_high)}]`,
        `${pct(b.wer)} [${pct(b.ci_low)}, ${pct(b.ci_high)}]`]; }), [1, 2]);
  source("source-fairness", src + " (2,000 resamples of speakers, seed 42)");
}

function renderTestSet(ts, src) {
  table(document.getElementById("table-testset"), ["Group", "Accents", "Domain", "Clips", "Speakers", "Minutes"],
    ts.groups.map((g) => [g.group, g.accents.replace(" (listed below)", " never heard in training"), g.domain, g.clips, g.speakers, g.minutes]), [3, 4, 5]);
  source("source-testset", `${src}, clip-list fingerprint ${ts.fingerprint}`);
}



function renderTwi(tw, src) {
  const order = ["t2-whisper-small", "t2-mms-1b-all-aka", "t3-mms-aka-finetuned"];
  const runs = [...tw.runs].sort((a, b) => order.indexOf(a.run) - order.indexOf(b.run));
  const n = (x) => x.toFixed(3);
  table(document.getElementById("table-twi"),
    ["Model", "Word error rate", "95% CI", "Character error rate", "95% CI", "Swapped / dropped / added words"],
    runs.map((r) => [r.model, n(r.wer), `${n(r.wer_low)} to ${n(r.wer_high)}`, n(r.cer), `${n(r.cer_low)} to ${n(r.cer_high)}`,
      `${r.s.toLocaleString()} / ${r.d.toLocaleString()} / ${r.i.toLocaleString()}`]), [1, 2, 3, 4, 5]);
  const c = tw.finetune_wer_change;
  if (c) document.getElementById("twi-change").textContent =
    `Fine-tuning changed the word error rate by ${c.change.toFixed(3)} (95% CI ${c.low.toFixed(3)} to ${c.high.toFixed(3)}): ` +
    "the interval does not include zero. Intervals re-draw speakers, not clips. Lower is better.";
  source("source-twi", `${src}, ${runs[0].clips} clips, ${runs[0].speakers} speakers, clip-list fingerprint ${tw.fingerprint}`);
}

async function main() {
  const res = await loadJSON("data/results.json");
  document.querySelectorAll("[data-built]").forEach((n) => { n.textContent = res.built; });
  res.grounding ? renderGrounding(res.grounding, res.sources.grounding) : pending("chart-grounding", "Not measured yet.");
  res.survival ? renderSurvival(res.survival, res.sources.survival) : pending("chart-survival", "Not measured yet.");
  res.fairness ? renderFairness(res.fairness, res.sources.fairness) : pending("chart-fairness", "Not on this copy of the site yet: the fairness table is in evidence/v2-fairness.md.");
  res.test_set ? renderTestSet(res.test_set, res.sources.test_set) : pending("table-testset", "Not built yet.");
  res.twi ? renderTwi(res.twi, res.sources.twi) : pending("table-twi", "Not measured yet.");
}
main().catch((err) => {
  document.querySelector("main").prepend(el("p", { class: "note" }, `Could not load the results data (${err.message}).`));
});
