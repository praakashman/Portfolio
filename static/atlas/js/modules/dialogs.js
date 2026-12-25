/* dialogs.js — Layer 3: the info dialog (About / Index / Contact tabs), the
   elsewhere & globe popovers, plate style + view presets, and style restore.
   Selecting a node from the Index goes through setNodeOpener (the app
   controller owns selection). */
"use strict";
import { DATA, S, elsPop, globePop, infoDlg } from "./state.js";
import { CATS, esc, fmtRange, glyphSvg, nodesIn } from "./helpers.js";
import { fitView } from "./camera.js";
import { copyText, toast } from "./feedback.js";
import { syncURL } from "./url.js";
import { openCv } from "./cv.js";

let onNodeOpener = null;
export function setNodeOpener(fn) { onNodeOpener = fn; }

/* ---------- info dialog ---------- */
export function openInfo(tab) { showTab(tab || "about"); if (!infoDlg.open) infoDlg.showModal(); document.getElementById("infoBtn").setAttribute("aria-expanded", "true"); }
export function showTab(name) {
  ["about", "index", "contact"].forEach(function (t) {
    document.getElementById("tab-" + t).hidden = t !== name;
    document.getElementById("tabBtn-" + t).setAttribute("aria-selected", String(t === name));
  });
  if (name === "index") buildIndex();
}
document.querySelectorAll("#info .tabs button").forEach(function (b) {
  b.addEventListener("click", function () { showTab(b.id.replace("tabBtn-", "")); });
});
document.getElementById("infoClose").addEventListener("click", function () { infoDlg.close(); });
infoDlg.addEventListener("click", function (e) { if (e.target === infoDlg) infoDlg.close(); });
infoDlg.addEventListener("close", function () { document.getElementById("infoBtn").setAttribute("aria-expanded", "false"); });
document.getElementById("infoBtn").addEventListener("click", function () { infoDlg.open ? infoDlg.close() : openInfo("about"); });
document.getElementById("jumpIndex").addEventListener("click", function () { showTab("index"); });
document.getElementById("openCv").addEventListener("click", function () { infoDlg.close(); openCv(); });

function buildIndex() {
  const el = document.getElementById("tab-index");
  let h = '<h2 class="sr-only">Full index of nodes</h2>';
  h += '<p style="font-size:.82rem;color:var(--ink-soft);margin-top:0">Every entry on the plate, for keyboard and screen-reader travel. Enter opens its record on the map.</p>';
  CATS.forEach(function (c) {
    h += '<div class="idx-group"><h3 style="color:' + c.color + '">' + glyphSvg(c.id) + c.label + "</h3>";
    nodesIn(c.id).forEach(function (n) {
      h += '<button type="button" class="idx-row" data-node="' + n.id + '">' + esc(n.title) + '<span class="ix-d">' + esc(fmtRange(n)) + "</span></button>";
    });
    h += "</div>";
  });
  el.innerHTML = h;
  el.querySelectorAll("[data-node]").forEach(function (b) {
    b.addEventListener("click", function () {
      infoDlg.close();
      if (onNodeOpener) onNodeOpener(b.dataset.node, { focus: true });
    });
  });
}

/* ---------- popovers: elsewhere + globe (§4.5) ---------- */
function togglePop(pop, btn, on) {
  const willOpen = on !== undefined ? on : !pop.classList.contains("open");
  pop.classList.toggle("open", willOpen);
  btn.setAttribute("aria-expanded", String(willOpen));
  if (willOpen) { pop.querySelector("a,button").focus(); }
}
document.getElementById("elsBtn").addEventListener("click", function () { togglePop(elsPop, document.getElementById("elsBtn")); togglePop(globePop, document.getElementById("globeBtn"), false); });
document.getElementById("globeBtn").addEventListener("click", function () { togglePop(globePop, document.getElementById("globeBtn")); togglePop(elsPop, document.getElementById("elsBtn"), false); });
export function closePops() { togglePop(elsPop, document.getElementById("elsBtn"), false); togglePop(globePop, document.getElementById("globeBtn"), false); }
document.addEventListener("click", function (e) {
  if (!e.target.closest("#elsPop") && !e.target.closest("#elsBtn")) togglePop(elsPop, document.getElementById("elsBtn"), false);
  if (!e.target.closest("#globePop") && !e.target.closest("#globeBtn")) togglePop(globePop, document.getElementById("globeBtn"), false);
});
document.getElementById("copyEmail").addEventListener("click", function () { copyText(DATA.email, "Email copied: " + DATA.email); closePops(); });

globePop.querySelectorAll("[data-style]").forEach(function (b) {
  b.addEventListener("click", function () {
    S.style = b.dataset.style;
    document.body.classList.toggle("style-contrast", S.style === "contrast");
    try { localStorage.setItem("pf.style", S.style); } catch (e) {}
    globePop.querySelectorAll("[data-style]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
    toast("Plate style: " + (S.style === "contrast" ? "high-contrast" : "archival"));
  });
});
globePop.querySelectorAll("[data-view]").forEach(function (b) {
  b.addEventListener("click", function () {
    S.view = b.dataset.view;
    globePop.querySelectorAll("[data-view]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
    closePops(); fitView(false); syncURL();
    toast("View: " + (S.view === "global" ? "global — full plate" : "Nepal — valley focus"));
  });
});
/* re-sync view buttons with S.view (after parseURL applies a ?view= param) */
export function syncViewButtons() {
  globePop.querySelectorAll("[data-view]").forEach(function (x) { x.setAttribute("aria-pressed", String(x.dataset.view === S.view)); });
}
/* restore the saved plate style before first paint of interactions */
export function restoreStyle() {
  try {
    const saved = localStorage.getItem("pf.style");
    if (saved === "contrast") {
      S.style = "contrast";
      document.body.classList.add("style-contrast");
      globePop.querySelector("[data-style=contrast]").setAttribute("aria-pressed", "true");
      globePop.querySelector("[data-style=archival]").setAttribute("aria-pressed", "false");
    }
  } catch (e) {}
}
