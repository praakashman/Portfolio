/* atlas.js — application entry / controller (Layer 4).
   Owns the cross-cutting actions (node selection, view reset, global
   keyboard) and the boot sequence; the modules own their sectors.
   Load with <script type="module"> — served by Django, no build step. */
"use strict";
import { RM, S, byId, drawer, infoDlg } from "./modules/state.js";
import { CATS } from "./modules/helpers.js";
import { toast } from "./modules/feedback.js";
import { applyCam, cam, clampCam, fitView, focusNode, zoomAt } from "./modules/camera.js";
import { buildKey, buildMarkers, buildRoutes, renderKey, renderRoutes, renderSelection, setDrawerOpenAccessor, setNodeSelect, toggleCat } from "./modules/map.js";
import { buildTimeline, renderTimeline, setPlaying } from "./modules/timeline.js";
import { closeDrawer, renderDrawer, setSelectionRenderer } from "./modules/drawer.js";
import { closePops, openInfo, restoreStyle, setNodeOpener, syncViewButtons } from "./modules/dialogs.js";
import { parseURL, syncURL } from "./modules/url.js";
import { buildCv } from "./modules/cv.js";
import "./modules/contact.js";

/* ---------- app-level actions ---------- */
function selectNode(id, opts) {
  opts = opts || {};
  const n = byId[id]; if (!n) return;
  S.nodeId = id;
  renderDrawer(n);
  if (!drawer.open) drawer.showModal();
  renderSelection();
  if (opts.focus) focusNode(n);
  syncURL();
}
function resetView() {
  S.nodeId = null; renderSelection();
  if (drawer.open) closeDrawer();
  fitView(false); syncURL();
}

/* ---------- dependency registrations (no import cycles) ---------- */
setNodeSelect(selectNode);          // markers & solo actions open the drawer
setNodeOpener(selectNode);          // the Index tab opens nodes
setSelectionRenderer(renderSelection);  // drawer close re-renders selection
setDrawerOpenAccessor(function () { return drawer.open; });

/* ---------- global keyboard (§4.1/4.2) ---------- */
document.addEventListener("keydown", function (e) {
  const t = e.target;
  const typing = t && t.matches && (t.matches("input, textarea, select") || t.isContentEditable);
  if (e.key === "Escape" && !typing) { closePops(); }
  if (typing || infoDlg.open || drawer.open || document.body.classList.contains("cv-open")) return;
  const k = e.key;
  if (k === "r" || k === "R") { resetView(); }
  else if (k === "t" || k === "T") { setPlaying(!S.playing); }
  else if (k === "i" || k === "I") { openInfo("about"); }
  else if (k >= "1" && k <= "4") { toggleCat(CATS[+k - 1].id); }
  else if (k === "+" || k === "=") { zoomAt(innerWidth / 2, innerHeight / 2, 1.3, true); }
  else if (k === "-" || k === "_") { zoomAt(innerWidth / 2, innerHeight / 2, 1 / 1.3, true); }
  else if (k.startsWith("Arrow")) {
    const d = 90;
    if (k === "ArrowLeft") cam.x += d; else if (k === "ArrowRight") cam.x -= d;
    else if (k === "ArrowUp") cam.y += d; else if (k === "ArrowDown") cam.y -= d;
    clampCam(); applyCam(); e.preventDefault();
  }
});
document.getElementById("identBtn").addEventListener("click", resetView);

/* ---------- boot ---------- */
function boot() {
  restoreStyle();
  parseURL();
  syncViewButtons();
  buildMarkers(); buildRoutes(); buildKey(document.getElementById("key")); buildTimeline(); buildCv();
  renderKey(); renderTimeline(); renderRoutes();
  fitView(true);
  applyCam();
  const nid = new URLSearchParams(location.search).get("node");
  if (nid && byId[nid]) { selectNode(nid, { focus: !RM }); }
  if (RM) toast("Reduced motion respected: camera moves are instant and autoplay is off.");
}
boot();
