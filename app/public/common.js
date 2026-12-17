// Project website (PLAN I4): shared helpers for every page. No framework, no build step.
"use strict";

const LABELS = {
  "a": "Citations only (finds uncited ones only)",
  "a+b": "Citations + content check",
  "a+b gloss": "…with a perfect Twi translation",
  "stress a+b": "Stress test (headline): fakes cite a turn",
  "stress gloss": "Stress test + perfect translation",
};
const VERDICT = { supported: "✓ supported", flagged: "⚠ flagged", unverifiable: "? needs a Twi reader" };
const LANG = { en: "English", tw: "Twi", mixed: "Twi and English" };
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


// ---- shared page furniture: active nav link, mobile menu ----
function pending(id, text) {
  const node = document.getElementById(id);
  const box = node.closest(".result");
  if (box) box.classList.add("pending");
  node.replaceChildren(el("p", {}, text));
}
async function loadJSON(path) {
  const r = await fetch(path);
  if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`);
  return r.json();
}
// Call the backend (app/main.py). Returns {ok, status, data}; never throws, so every page can fall back calmly.
async function api(path, body) {
  const base = (window.SITE_CONFIG || {}).apiBase || "";
  try {
    const r = await fetch(base + path, body === undefined ? {} : {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    });
    let data = null;
    try { data = await r.json(); } catch (e) { data = null; }
    return { ok: r.ok, status: r.status, data };
  } catch (err) {
    return { ok: false, status: 0, data: null };
  }
}
function apiError(res) {
  if (!res.status) return "The live backend could not be reached.";
  const d = res.data && res.data.detail;
  return typeof d === "string" ? d : `The live backend answered HTTP ${res.status}.`;
}
document.addEventListener("DOMContentLoaded", () => {
  const here = location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".site-nav a").forEach((a) => {
    if (a.getAttribute("href") === here) a.setAttribute("aria-current", "page");
  });
  const toggle = document.querySelector(".nav-toggle"), nav = document.querySelector(".site-nav");
  if (toggle && nav) toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open"); toggle.setAttribute("aria-expanded", String(open));
  });
});
