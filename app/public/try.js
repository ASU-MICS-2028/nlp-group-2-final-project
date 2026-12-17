// Try it page: the system end to end. Main flow: record (or upload) a consultation -> /api/transcribe (Gemini
// speech-to-text) -> /api/note (N1 note) -> grounding check (N2) -> the visitor corrects sentences -> /api/check.
// Add-on: our 10 sample consultations from data/examples.json, damaged by /api/inject (X3) to a chosen error rate,
// with our hand-written notes as a fallback that needs no model.
"use strict";

const state = { data: null, turns: [], note: [], source: null, generator: false, token: null, wer: 0 };
const MAX_SECONDS = 120;
const $ = (id) => document.getElementById(id);

function say(text, kind = "") { const s = $("summary"); s.textContent = text; s.className = `summary ${kind}`; }
function setRecordStatus(text) { $("record-status").textContent = text; }

function renderTurns() {
  const list = $("turns"), showGloss = $("show-gloss").checked;
  list.replaceChildren();
  if (!state.turns.length) { list.append(el("li", { class: "small" }, "Nothing yet: record a consultation, or load a sample below.")); return; }
  for (const t of state.turns) {
    const li = el("li", { "data-turn": t.turn_id });
    li.append(el("span", { class: "who" }, `Turn ${t.turn_id}, ${t.speaker}, ${LANG[t.language] || t.language}`), el("br"));
    li.append(el("span", { lang: t.language === "en" ? "en" : "ak" }, t.text));  // tw and mixed turns are mostly Twi (Akan)
    if (t.gloss_en) { const g = el("span", { class: "gloss" }, t.gloss_en); g.hidden = !showGloss; li.append(g); }
    list.append(li);
  }
}

function highlight(cited) {
  document.querySelectorAll("#turns li").forEach((li) => li.classList.toggle("cited", cited.includes(Number(li.dataset.turn))));
}

function renderNote() {
  const list = $("note");
  list.replaceChildren();
  $("recheck").disabled = !state.note.length;
  if (!state.note.length) { list.append(el("li", { class: "empty" }, "No note yet.")); return; }
  let section = "";
  state.note.forEach((s, i) => {
    if (s.section !== section) { section = s.section; list.append(el("li", { class: "section" }, section)); }
    const li = el("li", { class: s.verdict || "" });
    const text = el("span", { class: "edit", contenteditable: "true", spellcheck: "false", role: "textbox",
      "aria-label": `Sentence ${i + 1}` }, s.text);
    text.addEventListener("input", () => { state.note[i].text = text.textContent.trim(); li.classList.add("edited"); });
    text.addEventListener("focus", () => highlight(s.supported_by));
    li.append(text, el("br"));
    li.append(el("span", { class: `badge ${s.verdict || ""}` }, VERDICT[s.verdict] || "not checked"),
      el("span", { class: "small" }, ` cites turn ${s.supported_by.join(", ") || "none"}`));
    if (s.reasons && s.reasons.length) li.append(el("span", { class: "reasons" }, s.reasons.join("; ")));
    li.addEventListener("mouseenter", () => highlight(s.supported_by));
    list.append(li);
  });
}

function summarise(summary, how) {
  say(`${how}: ${state.note.length} sentences, ${summary.supported} supported, ${summary.flagged} flagged, ` +
      `${summary.unverifiable} need a Twi reader.`, summary.flagged ? "warn" : "");
}

function setTranscript(turns, label) {
  state.turns = turns; state.note = [];
  $("wer-note").textContent = label ? `(${label})` : "";
  renderTurns(); renderNote();
  $("write-note").disabled = !(state.generator && turns.length);
}

function cleanNote() {
  return state.note.map((s) => ({ id: s.id, section: s.section, text: s.text, supported_by: s.supported_by }));
}

async function check(how) {
  const res = await api("/api/check", { turns: state.turns, note: cleanNote(), use_gloss: $("gloss-toggle").checked });
  if (!res.ok) { say(apiError(res), "warn"); return; }
  state.note = res.data.note; renderNote(); summarise(res.data.summary, how);
}

async function writeNote() {
  if (!state.turns.length) return;
  const btn = $("write-note");
  btn.disabled = true; say("Writing the note… this can take up to a minute on the free tier.");
  // The server only writes notes for our samples (by id) or for recordings made here (turns + token): review on #18.
  const body = state.source === "recording"
    ? { turns: state.turns, token: state.token, use_gloss: $("gloss-toggle").checked }
    : { consultation_id: state.source, wer: state.wer, seed: 0, use_gloss: $("gloss-toggle").checked };
  const res = await api("/api/note", body);
  btn.disabled = false;
  if (!res.ok) {
    if (state.source && state.source !== "recording") { await useSavedNote(apiError(res)); return; }
    say(`${apiError(res)} Press "Write the note again" to retry.`, "warn"); return;
  }
  state.note = res.data.note; renderNote();
  summarise(res.data.summary, `Written by ${res.data.model} in ${res.data.seconds} s`);
}

// ---- main flow: recording or audio file -> transcript -> note -> check ----
const rec = { media: null, chunks: [], timer: null, started: 0 };

async function startRecording() {
  if (!navigator.mediaDevices || !window.MediaRecorder) { setRecordStatus("This browser cannot record audio; upload a file instead."); return; }
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
  catch (err) { setRecordStatus("The microphone was not allowed. Allow it in the address bar and try again."); return; }
  rec.chunks = [];
  rec.media = new MediaRecorder(stream);
  rec.media.addEventListener("dataavailable", (e) => { if (e.data.size) rec.chunks.push(e.data); });
  rec.media.addEventListener("stop", () => {
    stream.getTracks().forEach((t) => t.stop());
    transcribe(new Blob(rec.chunks, { type: rec.media.mimeType || "audio/webm" }), "your recording");
  });
  rec.media.start();
  rec.started = Date.now();
  $("record").textContent = "Stop and make the note"; $("record").setAttribute("aria-pressed", "true");
  rec.timer = setInterval(() => {
    const s = Math.round((Date.now() - rec.started) / 1000);
    setRecordStatus(`Recording… ${s} s of ${MAX_SECONDS}`);
    if (s >= MAX_SECONDS) stopRecording();
  }, 500);
}

function stopRecording() {
  clearInterval(rec.timer);
  if (rec.media && rec.media.state !== "inactive") rec.media.stop();
  $("record").textContent = "Start recording"; $("record").setAttribute("aria-pressed", "false");
}

async function transcribe(blob, what) {
  if (blob.size > 2_200_000) { setRecordStatus("That file is too big: keep it under about 2 minutes (2 MB)."); return; }
  const b64 = await new Promise((resolve) => {
    const r = new FileReader(); r.onload = () => resolve(String(r.result).split(",")[1] || ""); r.readAsDataURL(blob);
  });
  $("record").disabled = true; $("upload-btn").disabled = true; setRecordStatus(`Writing out ${what}…`); say("");
  const res = await api("/api/transcribe", { audio_b64: b64, mime: blob.type || "audio/webm" });
  $("record").disabled = false; $("upload-btn").disabled = false;
  if (!res.ok) { setRecordStatus(apiError(res)); return; }
  state.source = "recording"; state.token = res.data.token;
  setTranscript(res.data.turns, `written out by ${res.data.model}`);
  setRecordStatus(`Done: ${res.data.turns.length} turns.`);
  await writeNote();
}

// ---- add-on: sample consultations ----
async function loadSample() {
  const id = $("pick-script").value, wer = Number($("pick-wer").value);
  state.source = id; state.wer = wer; state.token = null;
  let turns = state.data.scripts[id].turns.map((t) => ({ ...t })), label = `sample ${id}, perfect transcript`;
  if (wer > 0) {
    say("Adding speech recognition errors…");
    const res = await api("/api/inject", { turns, wer, seed: 0 });
    if (res.ok) { turns = res.data.turns; label = `sample ${id}, ${pct(res.data.measured_wer)} of ${res.data.n_words} words changed`; say(""); }
    else { $("pick-wer").value = "0"; state.wer = 0; say(`${apiError(res)} Showing the perfect transcript instead.`, "warn"); }
  } else say("");
  setTranscript(turns, label);
  document.getElementById("content").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}

async function useSavedNote(reason) {
  const saved = state.data.notes.find((n) => n.id === `${state.source}-reference`);
  if (!saved) return;
  state.note = saved.note.map((s) => ({ ...s, verdict: undefined, reasons: [] }));
  renderNote();
  const how = reason ? `${reason} Our hand-written note instead` : "Our hand-written note";
  const damaged = Number($("pick-wer").value) > 0;
  return check(damaged ? `${how} (written from the perfect transcript, so flags here come from the recognition errors)` : how);
}

async function backendStatus() {
  const res = await api("/api/health");
  const line = $("backend");
  if (!res.ok) {
    line.textContent = "The live system cannot be reached from this copy of the site, so recording and checking are off. ";
    line.append(el("a", { href: "explore.html" }, "Read the 57 checked notes"), " instead.");
    line.classList.add("warn");
    ["record", "write-note", "recheck", "load-sample", "saved-note", "pick-wer", "pick-script"].forEach((id) => { $(id).disabled = true; });
    $("upload-btn").disabled = true;
    return;
  }
  state.generator = res.data.note_generator;
  if (state.generator) {
    line.textContent = `Live: speech-to-text and note writing (${res.data.model}) and the grounding check are running.`;
  } else {
    line.textContent = "The grounding check is live, but recording and note writing are switched off on this copy " +
      "(no Gemini key yet). Load a sample below with our hand-written note to see the check work.";
    line.classList.add("warn");
    $("record").disabled = true; $("upload-btn").disabled = true; $("load-sample").disabled = true;
  }
}

async function main() {
  state.data = await loadJSON("data/examples.json");
  const pick = $("pick-script");
  for (const [id, s] of Object.entries(state.data.scripts)) pick.append(el("option", { value: id }, `${id}: ${s.title}`));
  if (state.data.scripts[location.hash.slice(1)]) pick.value = location.hash.slice(1);
  $("record").addEventListener("click", () => (rec.media && rec.media.state === "recording" ? stopRecording() : startRecording()));
  $("upload-btn").addEventListener("click", () => $("upload").click());
  $("upload").addEventListener("change", (e) => { const f = e.target.files[0]; if (f) transcribe(f, f.name); e.target.value = ""; });
  $("write-note").addEventListener("click", writeNote);
  $("recheck").addEventListener("click", () => check("Checked again"));
  $("gloss-toggle").addEventListener("change", () => { if (state.note.length) check("Checked again"); });
  $("show-gloss").addEventListener("change", renderTurns);
  $("load-sample").addEventListener("click", async () => { await loadSample(); await writeNote(); });
  $("saved-note").addEventListener("click", async () => { await loadSample(); await useSavedNote(""); });
  await backendStatus();
}

main().catch((err) => say(`Could not load the page data: ${err.message}`, "warn"));
