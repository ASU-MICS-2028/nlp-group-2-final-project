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
  if (!state.turns.length) { list.replaceChildren(el("li", { class: "empty" }, "Your consultation appears here, turn by turn.")); return; }
  list.replaceChildren(...state.turns.map((t) => turnItem(t, showGloss)));
}

function highlight(cited) {
  document.querySelectorAll("#turns li").forEach((li) => li.classList.toggle("cited", cited.includes(Number(li.dataset.turn))));
}

function renderNote() {
  const list = $("note");
  list.replaceChildren();
  $("recheck").disabled = !state.note.length;
  if (!state.note.length) {
    list.append(el("li", { class: "empty" }, "The note appears here once the transcript is ready."));
    return;
  }
  let section = "";
  state.note.forEach((s, i) => {
    if (s.section !== section) { section = s.section; list.append(sectionItem(section)); }
    const li = sentenceItem(s, { editable: true, onInput: (text) => { state.note[i].text = text; } });
    const pick = () => {
      list.querySelectorAll(".sent").forEach((x) => x.classList.toggle("active", x === li));
      highlight(s.supported_by);
    };
    li.addEventListener("click", pick);
    li.addEventListener("focusin", pick);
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
// While recording, the bars in the meter move with the microphone's loudness (Web Audio AnalyserNode), the clock
// counts up, and the button turns into Stop. With reduced motion the bars do not scroll; one level bar is redrawn.
const rec = { media: null, chunks: [], timer: null, started: 0, ctx: null, analyser: null, raf: 0, levels: [] };
const still = matchMedia("(prefers-reduced-motion: reduce)");

function clock(sec) { return `${Math.floor(sec / 60)}:${String(Math.floor(sec % 60)).padStart(2, "0")}`; }
function recorderState(name) { $("recorder").dataset.state = name; }

function drawMeter() {
  const canvas = $("meter"), dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (canvas.width !== Math.round(w * dpr)) { canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
  const g = canvas.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  const css = getComputedStyle(document.documentElement);
  const data = new Uint8Array(rec.analyser.fftSize);
  rec.analyser.getByteTimeDomainData(data);
  let sum = 0;
  for (const v of data) { const x = (v - 128) / 128; sum += x * x; }
  const level = Math.min(1, Math.sqrt(sum / data.length) * 4);   // speech sits around 0.2-0.8 after the gain
  g.fillStyle = css.getPropertyValue("--danger").trim() || "#b3122b";
  if (still.matches) {
    g.fillRect(0, h / 2 - 4, Math.max(4, level * w), 8);
  } else {
    rec.levels.push(level);
    const bar = 4, gap = 3, n = Math.floor(w / (bar + gap));
    if (rec.levels.length > n) rec.levels.splice(0, rec.levels.length - n);
    rec.levels.forEach((lv, i) => {
      const bh = Math.max(3, lv * (h - 12));
      const x = w - (rec.levels.length - i) * (bar + gap);
      g.fillRect(x, (h - bh) / 2, bar, bh);
    });
  }
  if (level >= 0.04) rec.heard = Date.now();
  const said = Date.now() - (rec.heard || rec.started) > 2000 ? "recording, but too quiet to hear" : "recording";
  if ($("record-status").textContent !== said) $("record-status").textContent = said;
  rec.raf = requestAnimationFrame(drawMeter);
}

async function startRecording() {
  if (!navigator.mediaDevices || !window.MediaRecorder) { setRecordStatus("This browser cannot record audio. Upload a file instead."); return; }
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
  catch (err) { setRecordStatus("The microphone was blocked. Allow it in the address bar, then try again."); return; }
  rec.chunks = []; rec.levels = []; rec.heard = 0; rec.started = Date.now();
  rec.media = new MediaRecorder(stream);
  rec.media.addEventListener("dataavailable", (e) => { if (e.data.size) rec.chunks.push(e.data); });
  rec.media.addEventListener("stop", () => {
    stream.getTracks().forEach((t) => t.stop());
    transcribe(new Blob(rec.chunks, { type: rec.media.mimeType || "audio/webm" }), "your recording");
  });
  try {
    rec.ctx = new (window.AudioContext || window.webkitAudioContext)();
    rec.analyser = rec.ctx.createAnalyser();
    rec.analyser.fftSize = 1024;
    rec.ctx.createMediaStreamSource(stream).connect(rec.analyser);
    $("meter-idle").hidden = true;
    drawMeter();
  } catch (err) { rec.analyser = null; }   // no meter, but recording still works
  rec.media.start();
  rec.started = Date.now();
  recorderState("recording");
  $("record-label").textContent = "Stop and write the note"; $("record").setAttribute("aria-pressed", "true");
  $("rec-time").textContent = "0:00";
  rec.timer = setInterval(() => {
    const sec = (Date.now() - rec.started) / 1000;
    $("rec-time").textContent = clock(sec);
    if (sec >= MAX_SECONDS) stopRecording();
  }, 250);
}

function stopRecording() {
  clearInterval(rec.timer);
  cancelAnimationFrame(rec.raf);
  if (rec.ctx) { rec.ctx.close(); rec.ctx = null; }
  if (rec.media && rec.media.state !== "inactive") rec.media.stop();
  $("record-label").textContent = "Start recording"; $("record").setAttribute("aria-pressed", "false");
}

async function transcribe(blob, what) {
  if (blob.size > 2_200_000) { say("That file is too big. Keep it under about 2 minutes (2 MB).", "warn"); return; }
  const b64 = await new Promise((resolve) => {
    const r = new FileReader(); r.onload = () => resolve(String(r.result).split(",")[1] || ""); r.readAsDataURL(blob);
  });
  $("record").disabled = true; $("upload-btn").disabled = true; recorderState("working");
  setRecordStatus(`writing out ${what}…`); say(`Writing out ${what}. This takes a few seconds.`);
  const res = await api("/api/transcribe", { audio_b64: b64, mime: blob.type || "audio/webm" });
  $("record").disabled = false; $("upload-btn").disabled = false; recorderState("idle");
  if (!res.ok) { setRecordStatus("not written out"); say(apiError(res), "warn"); return; }
  state.source = "recording"; state.token = res.data.token;
  setTranscript(res.data.turns, `written out by ${res.data.model}`);
  showResult();
  setRecordStatus(`${res.data.turns.length} turns written out`);
  await writeNote();
}

// ---- add-on: sample consultations ----
// Bring the transcript and the checked note into view (below the sticky header), not the top of the page.
function showResult() {
  document.getElementById("result-h").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
}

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
  showResult();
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
    line.className = "status warn";
    ["record", "write-note", "recheck", "load-sample", "saved-note", "pick-wer", "pick-script"].forEach((id) => { $(id).disabled = true; });
    $("upload-btn").disabled = true;
    return;
  }
  state.generator = res.data.note_generator;
  if (state.generator) {
    line.textContent = `Live: speech-to-text, note writing (${res.data.model}) and the grounding check are running.`;
    line.className = "status";
  } else {
    line.textContent = "The grounding check is live, but recording and note writing are switched off on this copy " +
      "(no Gemini key yet). Load a sample below with our hand-written note to see the check work.";
    line.className = "status warn";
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
  const tabs = [...document.querySelectorAll(".mode")];
  const pick_tab = (tab) => tabs.forEach((t) => {
    const on = t === tab;
    t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1;
    document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
  });
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => pick_tab(t));
    t.addEventListener("keydown", (e) => {
      const to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault(); const next = tabs[(to + tabs.length) % tabs.length]; pick_tab(next); next.focus();
    });
  });
  await backendStatus();
  if (!state.generator) pick_tab(document.getElementById("tab-sample"));  // no key: recording is off, so open the sample tab
}

main().catch((err) => say(`Could not load the page data: ${err.message}`, "warn"));
