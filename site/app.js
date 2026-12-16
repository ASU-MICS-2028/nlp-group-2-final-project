// Results site (PLAN I4). Reads data/results.json and data/example.json; no framework, no build step.
"use strict";

const LABELS = {
  "a": "Citations only (finds uncited ones only)",
  "a+b": "Citations + content check",
  "a+b gloss": "…with a perfect Twi translation",
  "stress a+b": "Stress test (headline): fakes cite a turn",
  "stress gloss": "Stress test + perfect translation",
};
const VERDICT = { supported: "✓ supported", flagged: "⚠ flagged", unverifiable: "? needs a Twi reader" };
const LANG = { en: "English", tw: "Twi", mixed: "Twi + English" };
const SVG = "http://www.w3.org/2000/svg";
const tip = document.getElementById("tooltip");

function el(tag, attrs = {}, text) {
  const node = tag.startsWith("svg:") ? document.createElementNS(SVG, tag.slice(4)) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}
function pct(x) { return `${Math.round(x * 1000) / 10}%`; }
function showTip(evt, html) {
  tip.innerHTML = html; tip.hidden = false;
  tip.style.left = `${Math.min(evt.clientX + 14, innerWidth - 280)}px`;
  tip.style.top = `${evt.clientY + 14}px`;
}
function hideTip() { tip.hidden = true; }
function table(target, head, rows, numeric = []) {
  const t = el("table"), tr = el("tr");
  head.forEach((h, i) => tr.append(el("th", numeric.includes(i) ? { class: "num" } : {}, h)));
  t.append(el("thead")); t.tHead.append(tr);
  const body = el("tbody");
  rows.forEach((r) => {
    const row = el("tr");
    r.forEach((c, i) => row.append(el("td", numeric.includes(i) ? { class: "num" } : {}, c)));
    body.append(row);
  });
  t.append(body); target.replaceChildren(t);
}
function source(id, path) {
  const p = document.getElementById(id);
  p.replaceChildren("Source: ", el("code", {}, path));
}

// ---- worked example ----
function renderExample(ex) {
  const turns = document.getElementById("turns"), note = document.getElementById("note");
  document.getElementById("example-intro").textContent =
    `${ex.title} (consultation ${ex.consultation_id}, fictional). The doctor speaks English; the patient answers in Twi. ` +
    "The note on the right was checked by our grounding code, which never sees the English meaning of the Twi turns.";
  const byId = new Map();
  for (const t of ex.turns) {
    const li = el("li", { "data-turn": t.turn_id });
    li.append(el("span", { class: "who" }, `${t.turn_id} · ${t.speaker} · ${LANG[t.language] || t.language}`), el("br"));
    li.append(el("span", { lang: t.language === "tw" ? "ak" : "en" }, t.text));
    if (t.gloss_en) li.append(el("span", { class: "gloss", hidden: "" }, t.gloss_en));
    turns.append(li); byId.set(t.turn_id, li);
  }
  document.getElementById("gloss-toggle").addEventListener("change", (e) => {
    turns.querySelectorAll(".gloss").forEach((g) => { g.hidden = !e.target.checked; });
  });
  const select = (li, s) => {
    note.querySelectorAll("li").forEach((x) => x.classList.toggle("active", x === li));
    byId.forEach((t, id) => t.classList.toggle("cited", s.supported_by.includes(id)));
  };
  for (const s of ex.note) {
    const li = el("li", { class: s.verdict, tabindex: "0" });
    li.append(el("span", { class: "section" }, s.section), el("br"));
    li.append(el("span", { class: `badge ${s.verdict}` }, VERDICT[s.verdict]));
    if (s.planted) li.append(el("span", { class: "badge planted" }, "planted mistake"));
    else if (s.verdict === "flagged") li.append(el("span", { class: "badge planted" }, "false alarm: this sentence is correct"));
    li.append(document.createTextNode(s.text));
    const why = s.reasons.length ? s.reasons.join("; ") : "numbers, drugs and negatives match the cited turns";
    li.append(el("span", { class: "why" }, `Cites turn ${s.supported_by.join(", ") || "none"}: ${why}`));
    li.addEventListener("click", () => select(li, s));
    li.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(li, s); } });
    note.append(li);
  }
}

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
      const html = `<b>${LABELS[r.setting]}</b><br>${k}: ${pct(r[k])}<br>caught ${r.tp} of ${r.tp + r.fn} planted · ${r.fp} false flags of ${r.fp + r.tn} correct`;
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
  svg.append(el("svg:text", { x: x(last.wer) - 6, y: y(last.survival) - 12, "text-anchor": "end", class: "label" }, `${pct(last.survival)} at ${pct(last.wer)}`));
  box.replaceChildren(svg);
  table(document.getElementById("table-survival"), ["Word error rate", "Facts still readable", "95% CI", "Count"],
    rows.map((d) => [pct(d.wer), pct(d.survival), `${pct(d.ci_low)} to ${pct(d.ci_high)}`, `${d.still_readable} / ${d.facts}`]), [0, 1, 3]);
  source("source-survival", src + " (10 scripts × 3 seeds per level; facts that only Twi carries are left out)");
}

function renderTestSet(ts, src) {
  table(document.getElementById("table-testset"), ["Group", "Accents", "Domain", "Clips", "Speakers", "Minutes"],
    ts.groups.map((g) => [g.group, g.accents.replace(" (listed below)", " never heard in training"), g.domain, g.clips, g.speakers, g.minutes]), [3, 4, 5]);
  source("source-testset", `${src} · clip-list fingerprint ${ts.fingerprint}`);
}

function pending(id, text) {
  const node = document.getElementById(id);
  node.closest(".result").classList.add("pending");
  node.replaceChildren(el("p", {}, text));
}

async function main() {
  const cfg = window.SITE_CONFIG || {};
  if (cfg.demoUrl) { const a = document.getElementById("demo-link"); a.href = cfg.demoUrl; a.hidden = false; }
  const [res, ex] = await Promise.all([fetch("data/results.json").then((r) => r.json()), fetch("data/example.json").then((r) => r.json())]);
  document.getElementById("built").textContent = res.built;
  renderExample(ex);
  res.grounding ? renderGrounding(res.grounding, res.sources.grounding) : pending("chart-grounding", "Not measured yet.");
  res.survival ? renderSurvival(res.survival, res.sources.survival) : pending("chart-survival", "Not measured yet.");
  res.test_set ? renderTestSet(res.test_set, res.sources.test_set) : pending("table-testset", "Not built yet.");
}
main().catch((err) => {
  document.getElementById("results").prepend(el("p", { class: "note" }, `Could not load the results data (${err.message}).`));
});
