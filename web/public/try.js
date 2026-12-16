// Try it page: the live part of the web app. Talks to the backend (web/app.py):
//   /api/inject  damage the transcript to the chosen word error rate (X3 error injector)
//   /api/note    write the note with Gemini (N1) and check it (N2)
//   /api/check   check a note, e.g. after the visitor edited a sentence (N2; needs no model)
// The consultations and our hand-written notes come from data/examples.json, so the page still shows something
// useful when the model is switched off or the backend cannot be reached.
"use strict";

const state = { data: null, script: null, turns: [], note: [], wer: 0, recorded: false };
const MAX_SECONDS = 120;
const $ = (id) => document.getElementById(id);

function say(text, kind = "") { const s = $("summary"); s.textContent = text; s.className = `summary ${kind}`; }

function renderTurns() {
  const list = $("turns"), showGloss = $("show-gloss").checked;
  list.replaceChildren();
  for (const t of state.turns) {
    const li = el("li", { "data-turn": t.turn_id });
    li.append(el("span", { class: "who" }, `Turn ${t.turn_id}, ${t.speaker}, ${LANG[t.language] || t.language}`), el("br"));
    li.append(el("span", { lang: t.language === "tw" ? "ak" : "en" }, t.text));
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
  if (!state.note.length) { list.append(el("li", { class: "empty" }, "No note yet: use step 2.")); return; }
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
  $("recheck").disabled = false;
}

function summarise(summary, how) {
  const n = state.note.length;
  say(`${how}: ${n} sentences, ${summary.supported} supported, ${summary.flagged} flagged, ` +
      `${summary.unverifiable} need a Twi reader.`, summary.flagged ? "warn" : "");
}

async function loadTranscript() {
  if ($("pick-script").value === "recording") { renderTurns(); return; }
  state.recorded = false; $("saved-note").disabled = false; $("pick-wer").disabled = false;
  state.script = state.data.scripts[$("pick-script").value];
  state.wer = Number($("pick-wer").value);
  state.note = []; renderNote(); $("recheck").disabled = true;
  state.turns = state.script.turns.map((t) => ({ ...t }));
  $("wer-note").textContent = "";
  if (state.wer > 0) {
    say("Adding speech recognition errors…");
    const res = await api("/api/inject", { turns: state.turns, wer: state.wer, seed: 0 });
    if (res.ok) {
      state.turns = res.data.turns;
      $("wer-note").textContent = `(${pct(res.data.measured_wer)} of ${res.data.n_words} words changed)`;
      say("");
    } else {
      $("pick-wer").value = "0"; state.wer = 0;
      say(`${apiError(res)} Showing the perfect transcript instead.`, "warn");
    }
  } else { say(""); }
  renderTurns();
}

function cleanNote() {
  return state.note.map((s) => ({ id: s.id, section: s.section, text: s.text, supported_by: s.supported_by }));
}

async function check(how) {
  const res = await api("/api/check", { turns: state.turns, note: cleanNote(), use_gloss: $("gloss-toggle").checked });
  if (!res.ok) { say(apiError(res), "warn"); return; }
  state.note = res.data.note; renderNote(); summarise(res.data.summary, how);
}

function useSavedNote(reason) {
  const saved = state.data.notes.find((n) => n.id === `${$("pick-script").value}-reference`);
  state.note = saved.note.map((s) => ({ ...s, verdict: undefined, reasons: [] }));
  renderNote();
  const how = reason ? `${reason} Our hand-written note instead` : "Our hand-written note";
  return check(state.wer > 0 ? `${how} (written from the perfect transcript, so flags here come from the recognition errors)` : how);
}

async function writeNote() {
  const btn = $("write-note");
  btn.disabled = true; say("Writing the note… this can take up to a minute on the free tier.");
  const res = await api("/api/note", { turns: state.turns, use_gloss: $("gloss-toggle").checked });
  btn.disabled = false;
  if (!res.ok) { await useSavedNote(apiError(res)); return; }
  state.note = res.data.note; renderNote();
  summarise(res.data.summary, `Written by ${res.data.model} in ${res.data.seconds} s`);
}

// ---- recording: browser microphone -> /api/transcribe -> transcript turns ----
const rec = { media: null, chunks: [], timer: null, started: 0 };

function setRecordStatus(text) { $("record-status").textContent = text; }

async function startRecording() {
  if (!navigator.mediaDevices || !window.MediaRecorder) { setRecordStatus("This browser cannot record audio."); return; }
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
  catch (err) { setRecordStatus("The microphone was not allowed. Allow it in the address bar and try again."); return; }
  rec.chunks = [];
  rec.media = new MediaRecorder(stream);
  rec.media.addEventListener("dataavailable", (e) => { if (e.data.size) rec.chunks.push(e.data); });
  rec.media.addEventListener("stop", () => { stream.getTracks().forEach((t) => t.stop()); sendRecording(); });
  rec.media.start();
  rec.started = Date.now();
  $("record").textContent = "Stop and write it out"; $("record").setAttribute("aria-pressed", "true");
  rec.timer = setInterval(() => {
    const s = Math.round((Date.now() - rec.started) / 1000);
    setRecordStatus(`Recording… ${s} s of ${MAX_SECONDS}`);
    if (s >= MAX_SECONDS) stopRecording();
  }, 500);
}

function stopRecording() {
  clearInterval(rec.timer);
  if (rec.media && rec.media.state !== "inactive") rec.media.stop();
  $("record").textContent = "Record your own consultation"; $("record").setAttribute("aria-pressed", "false");
}

async function sendRecording() {
  const blob = new Blob(rec.chunks, { type: rec.media.mimeType || "audio/webm" });
  const b64 = await new Promise((resolve) => {
    const r = new FileReader(); r.onload = () => resolve(String(r.result).split(",")[1] || ""); r.readAsDataURL(blob);
  });
  $("record").disabled = true; setRecordStatus("Writing out what was said…");
  const res = await api("/api/transcribe", { audio_b64: b64, mime: blob.type });
  $("record").disabled = false;
  if (!res.ok) { setRecordStatus(apiError(res)); return; }
  state.recorded = true;
  state.turns = res.data.turns; state.note = []; renderNote(); $("recheck").disabled = true;
  const pick = $("pick-script");
  if (!pick.querySelector('option[value="recording"]')) pick.prepend(el("option", { value: "recording" }, "Your recording"));
  pick.value = "recording";
  $("pick-wer").value = "0"; $("pick-wer").disabled = true;   // real speech-to-text made its own errors
  $("saved-note").disabled = true;                            // there is no hand-written note for a recording
  $("wer-note").textContent = `(written out by ${res.data.model})`;
  setRecordStatus(`Done: ${state.turns.length} turns. Now write the note.`);
  say("");
  renderTurns();
}

async function backendStatus() {
  const res = await api("/api/health");
  const line = $("backend");
  if (!res.ok) {
    line.textContent = "The live backend is not reachable from this copy of the site, so only our saved notes can be shown. ";
    line.append(el("a", { href: "explore.html" }, "Explore the saved notes"), ".");
    line.classList.add("warn");
    ["write-note", "saved-note", "recheck"].forEach((id) => { $(id).disabled = true; });
    $("record-box").hidden = true;
    $("pick-wer").disabled = true;
    return;
  }
  line.textContent = res.data.note_generator
    ? `Live: the note generator (${res.data.model}) and the grounding check are running.`
    : "Live: the grounding check is running. The note generator is switched off here, so notes come from our hand-written set.";
  if (!res.data.note_generator) { $("write-note").disabled = true; $("record-box").hidden = true; }
}

async function main() {
  state.data = await loadJSON("data/examples.json");
  const pick = $("pick-script");
  for (const [id, s] of Object.entries(state.data.scripts)) pick.append(el("option", { value: id }, `${id}: ${s.title}`));
  const start = location.hash.slice(1);
  if (state.data.scripts[start]) pick.value = start;
  pick.addEventListener("change", () => { history.replaceState(null, "", `#${pick.value}`); loadTranscript(); });
  $("pick-wer").addEventListener("change", loadTranscript);
  $("write-note").addEventListener("click", writeNote);
  $("saved-note").addEventListener("click", () => useSavedNote(""));
  $("recheck").addEventListener("click", () => check("Checked again"));
  $("gloss-toggle").addEventListener("change", () => { if (state.note.length) check("Checked again"); });
  $("show-gloss").addEventListener("change", renderTurns);
  $("record").addEventListener("click", () => (rec.media && rec.media.state === "recording" ? stopRecording() : startRecording()));
  await backendStatus();
  await loadTranscript();
}

main().catch((err) => say(`Could not load the consultations: ${err.message}`, "warn"));
