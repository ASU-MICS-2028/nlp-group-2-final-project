// Explore page: every consultation script and every checked note (data/examples.json, computed beforehand by our
// grounding code, src/notes/grounding.py). Nothing here calls a model, so the page always works.
"use strict";

const KIND = {
  none: "Correct note (as written by us)",
  wrong_dose: "Planted mistake: wrong dose",
  wrong_drug: "Planted mistake: wrong drug",
  wrong_finding: "Planted mistake: wrong finding",
  negation_flip: "Planted mistake: a \"no\" removed",
  unsupported: "Planted mistake: a sentence nobody said",
};

function renderNote(script, item) {
  const turns = document.getElementById("turns"), note = document.getElementById("note");
  turns.replaceChildren(); note.replaceChildren();
  const byId = new Map();
  const showGloss = document.getElementById("gloss-toggle").checked;
  for (const t of script.turns) {
    const li = el("li", { "data-turn": t.turn_id });
    li.append(el("span", { class: "who" }, `Turn ${t.turn_id}, ${t.speaker}, ${LANG[t.language] || t.language}`), el("br"));
    li.append(el("span", { lang: t.language === "en" ? "en" : "ak" }, t.text));  // tw and mixed turns are mostly Twi (Akan)
    if (t.gloss_en) {
      const g = el("span", { class: "gloss" }, t.gloss_en);
      g.hidden = !showGloss;
      li.append(g);
    }
    turns.append(li); byId.set(t.turn_id, li);
  }
  const select = (li, s) => {
    note.querySelectorAll("li").forEach((x) => x.classList.toggle("active", x === li));
    byId.forEach((t, id) => t.classList.toggle("cited", s.supported_by.includes(id)));
    const first = s.supported_by.map((id) => byId.get(id)).find(Boolean);
    if (first && window.matchMedia("(max-width: 760px)").matches) first.scrollIntoView({ block: "nearest", behavior: "smooth" });
  };
  for (const s of item.note) {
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
  const summary = document.getElementById("summary");
  if (item.error_type === "none") {
    const flags = item.note.filter((s) => s.verdict === "flagged").length;
    const unv = item.note.filter((s) => s.verdict === "unverifiable").length;
    summary.textContent = `This is the correct note. The check raised ${flags} false alarm${flags === 1 ? "" : "s"}, and ` +
      `${unv} of ${item.note.length} sentences need a Twi reader because the turns they cite are in Twi.`;
  } else {
    const p = item.note.find((s) => s.planted);
    const outcome = p.verdict === "flagged" ? "The check caught it." :
      p.verdict === "unverifiable" ? "The check could not judge it: the cited turn is in Twi, so it asks for a Twi reader." :
      "The check missed it.";
    summary.replaceChildren(
      el("strong", {}, KIND[item.error_type] + ". "),
      document.createTextNode(item.original_text ? `Correct: “${item.original_text}” Planted: “${item.planted_text}” ` :
        `Added: “${item.planted_text}” `),
      el("strong", {}, outcome));
  }
}

async function main() {
  const data = await loadJSON("data/examples.json");
  const scriptSel = document.getElementById("pick-script"), noteSel = document.getElementById("pick-note");
  for (const [cid, s] of Object.entries(data.scripts)) scriptSel.append(el("option", { value: cid }, `${cid}: ${s.title}`));
  const fill = () => {
    noteSel.replaceChildren();
    for (const n of data.notes.filter((n) => n.consultation_id === scriptSel.value)) {
      noteSel.append(el("option", { value: n.id }, KIND[n.error_type] || n.error_type));
    }
  };
  const show = () => {
    const item = data.notes.find((n) => n.id === noteSel.value);
    renderNote(data.scripts[scriptSel.value], item);
    history.replaceState(null, "", `#${item.id}`);
  };
  const start = data.notes.find((n) => n.id === location.hash.slice(1)) || data.notes.find((n) => n.id === "c02-negation_flip") || data.notes[0];
  scriptSel.value = start.consultation_id; fill(); noteSel.value = start.id; show();
  scriptSel.addEventListener("change", () => { fill(); show(); });
  noteSel.addEventListener("change", show);
  document.getElementById("gloss-toggle").addEventListener("change", (e) => {
    document.querySelectorAll("#turns .gloss").forEach((g) => { g.hidden = !e.target.checked; });
  });
  document.getElementById("provenance").textContent = data.generated_by;
}
main().catch((err) => {
  document.querySelector("main").prepend(el("p", { class: "note" }, `Could not load the examples (${err.message}).`));
});
