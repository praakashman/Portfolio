/* timeline.js — Layer 2: the scrubber — year ticks, experience rails, era
   readout, drag/keyboard scrubbing and playback. Renders by delegating to the
   map layer (markers/routes react to the cursor month). */
"use strict";
import { DATA, N_MONTHS, RM, S, T_START, dateRead, eraBadge, eraRead, fill, knob, playBtn, spansEl, ticksEl, track } from "./state.js";
import { fmtFull, fmtIdx, idxFromYm, parseYm } from "./helpers.js";
import { positionTip, renderMarkers, renderRoutes } from "./map.js";
import { toast } from "./feedback.js";
import { syncURL } from "./url.js";

export function buildTimeline() {
  let html = "";
  for (let y = T_START.y; y <= T_START.y + Math.floor((N_MONTHS - 1) / 12); y++) {
    const i = idxFromYm(y, 0), pct = (i / (N_MONTHS - 1)) * 100;
    html += '<i style="left:' + pct + '%"></i><b style="left:' + pct + '%">' + y + "</b>";
  }
  ticksEl.innerHTML = html;
  track.setAttribute("aria-valuemax", String(N_MONTHS - 1));
  /* Rails from the DB: one span per non-port experience node (computed
     server-side in DATA.timeline.spans). No hardcoded slugs. */
  const spanDefs = DATA.timeline.spans.map(function (s) {
    const a = parseYm(s.start), b = parseYm(s.end || DATA.timeline.end);
    return { cat: s.category, from: idxFromYm(a.y, a.m), to: Math.min(idxFromYm(b.y, b.m), N_MONTHS - 1) };
  });
  spansEl.innerHTML = spanDefs.map(function (s) {
    return '<i style="left:' + (s.from / (N_MONTHS - 1)) * 100 + '%;width:' + ((s.to - s.from + 1) / (N_MONTHS - 1)) * 100 + '%;background:var(--exp)"></i>';
  }).join("");
}
function eraFor(idx) {
  for (let i = 0; i < DATA.eras.length; i++) {
    const e = DATA.eras[i], f = idxFromYm(parseYm(e.from).y, parseYm(e.from).m), t = idxFromYm(parseYm(e.to).y, parseYm(e.to).m);
    if (idx >= f && idx <= t) return e.label;
  }
  return "";
}
export function renderTimeline() {
  const max = N_MONTHS - 1, pct = (S.idx / max) * 100;
  fill.style.width = pct + "%";
  knob.style.left = pct + "%";
  dateRead.textContent = fmtIdx(S.idx);
  const era = eraFor(S.idx);
  eraRead.textContent = era;
  eraBadge.textContent = era.replace(" — ", " · ");
  track.setAttribute("aria-valuenow", String(S.idx));
  track.setAttribute("aria-valuetext", fmtFull(S.idx));
  renderMarkers(); renderRoutes(); positionTip();
}
export function setIdx(i) {
  S.idx = Math.max(0, Math.min(N_MONTHS - 1, i));
  renderTimeline(); syncURL();
}
let playTimer = null;
export function setPlaying(on) {
  S.playing = on;
  playBtn.setAttribute("aria-pressed", String(on));
  document.getElementById("playIcon").style.display = on ? "none" : "";
  document.getElementById("pauseIcon").style.display = on ? "" : "none";
  playBtn.setAttribute("aria-label", on ? "Pause timeline" : "Play timeline");
  if (playTimer) { clearInterval(playTimer); playTimer = null; }
  if (on) {
    if (RM) { toast("Autoplay is disabled by your reduced-motion preference — drag or arrow-key the track instead."); setPlaying(false); return; }
    if (S.idx >= N_MONTHS - 1) setIdx(0);
    playTimer = setInterval(function () {
      if (S.idx >= N_MONTHS - 1) { setPlaying(false); return; }
      setIdx(S.idx + 1);
    }, 420);
  }
}
playBtn.addEventListener("click", function () { setPlaying(!S.playing); });
function trackIdxFromEvent(e) {
  const r = track.getBoundingClientRect();
  return Math.round(((e.clientX - r.left) / r.width) * (N_MONTHS - 1));
}
let scrubbing = false;
track.addEventListener("pointerdown", function (e) {
  scrubbing = true; track.setPointerCapture(e.pointerId);
  setPlaying(false); setIdx(trackIdxFromEvent(e));
});
track.addEventListener("pointermove", function (e) { if (scrubbing) setIdx(trackIdxFromEvent(e)); });
track.addEventListener("pointerup", function () { scrubbing = false; });
track.addEventListener("pointercancel", function () { scrubbing = false; });
track.addEventListener("keydown", function (e) {
  const step = e.shiftKey ? 12 : 1;
  if (e.key === "ArrowRight") { setPlaying(false); setIdx(S.idx + step); e.preventDefault(); }
  else if (e.key === "ArrowLeft") { setPlaying(false); setIdx(S.idx - step); e.preventDefault(); }
  else if (e.key === "Home") { setIdx(0); e.preventDefault(); }
  else if (e.key === "End") { setIdx(N_MONTHS - 1); e.preventDefault(); }
});
