/* map.js — Layer 2: the map layer itself — markers, hover tooltip, route
   trails, and the KEY legend (category toggles). Marker clicks are handed to
   the app controller via setNodeSelect (dependency inversion, no cycle). */
"use strict";
import { DATA, S, byId, markersEl, routesEl, tip } from "./state.js";
import { CATS, esc, fmtRange, glyphSvg, nodesIn, nodeEnd, nodeStart, parseYm } from "./helpers.js";
import { screenOfNode } from "./camera.js";
import { toast } from "./feedback.js";
import { syncURL } from "./url.js";

/* node selection callback — registered by the app controller (atlas.js) */
let onNodeSelect = null;
export function setNodeSelect(fn) { onNodeSelect = fn; }

/* ===================== markers ===================== */
const markerEls = {};
export function buildMarkers() {
  DATA.nodes.forEach(function (n) {
    const b = document.createElement("button");
    b.className = "marker cat-" + n.category + (n.port ? " port" : "");
    b.dataset.id = n.id;
    b.style.left = n.coordinates[0] + "px";
    b.style.top = n.coordinates[1] + "px";
    b.setAttribute("aria-label", n.short + " — " + n.category + " (" + fmtRange(n) + ")");
    b.setAttribute("aria-haspopup", "dialog");
    b.setAttribute("aria-expanded", "false");
    b.innerHTML = '<span class="pin" aria-hidden="true">' + glyphSvg(n.category) + "</span>" +
      '<span class="lbl lbl-' + (n.labelDir || "n") + '" aria-hidden="true">' + esc(n.short) + "</span>";
    b.addEventListener("click", function (ev) { ev.stopPropagation(); if (onNodeSelect) onNodeSelect(n.id, { focus: true, fromMap: true }); });
    b.addEventListener("pointerenter", function () { hotNode(n.id, true); });
    b.addEventListener("pointerleave", function () { hotNode(n.id, false); });
    b.addEventListener("focus", function () { hotNode(n.id, true); });
    b.addEventListener("blur", function () { hotNode(n.id, false); });
    markersEl.appendChild(b);
    markerEls[n.id] = b;
  });
}
let hotId = null;
function hotNode(id, on) {
  hotId = on ? id : (hotId === id ? null : hotId);
  Object.keys(markerEls).forEach(function (k) { markerEls[k].classList.toggle("hot", k === hotId && k !== S.nodeId); });
  if (hotId) showTip(byId[hotId]); else hideTip();
}
function showTip(n) {
  tip.innerHTML = '<span class="t-title">' + esc(n.title) + "</span>" +
    '<span class="t-meta">' + esc(n.category) + " · " + esc(fmtRange(n)) + "</span>";
  tip.classList.add("on"); positionTip();
}
function hideTip() { tip.classList.remove("on"); }
export function positionTip() {
  if (!tip.classList.contains("on")) return;
  const n = byId[hotId || S.nodeId]; if (!n) return;
  const p = screenOfNode(n), m = 8;
  tip.style.left = Math.max(m, Math.min(innerWidth - m, p.x)) + "px";
  tip.style.top = Math.max(48, p.y) + "px";
}
/* the camera moves constantly — reposition through the cam event */
addEventListener("atlas:cam", positionTip);

function nodeState(n) {
  const s = nodeStart(n), e = nodeEnd(n);
  if (S.idx < s) return "future";
  if (S.idx > e) return "past";
  return "active";
}
export function renderMarkers() {
  DATA.nodes.forEach(function (n) {
    const el = markerEls[n.id];
    el.classList.toggle("off", !S.cats[n.category]);
    el.classList.toggle("future", nodeState(n) === "future");
    el.classList.toggle("past", nodeState(n) === "past");
  });
}
export function renderSelection() {
  DATA.nodes.forEach(function (n) {
    const el = markerEls[n.id];
    el.classList.toggle("sel", n.id === S.nodeId);
    el.setAttribute("aria-expanded", String(n.id === S.nodeId && drawerOpen()));
  });
}
/* drawer open-state is owned by drawer.js; read it through the registered
   accessor instead of importing the drawer module (avoids a cycle) */
let drawerOpen = function () { return false; };
export function setDrawerOpenAccessor(fn) { drawerOpen = fn; }

/* ===================== routes ===================== */
function routePath(a, b) {
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
  const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, k = d * 0.16;
  return "M" + a[0] + "," + a[1] + " Q" + (mx - dy / d * k).toFixed(1) + "," + (my + dx / d * k).toFixed(1) + " " + b[0] + "," + b[1];
}
const routeEls = [];
export function buildRoutes() {
  DATA.nodes.forEach(function (n) {
    if (!n.routeTo) return;
    const t = byId[n.routeTo]; if (!t) return;
    const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
    p.setAttribute("d", routePath(n.coordinates, t.coordinates));
    p.dataset.from = n.id; p.dataset.to = t.id;
    routesEl.appendChild(p); routeEls.push(p);
  });
  /* Ports from the DB (any node flagged port), routed to the basecamp node
     (the first non-port interests node) — no hardcoded ids. */
  const basecamp = DATA.nodes.filter(function (n) { return n.category === "interests" && !n.port; })[0];
  DATA.nodes.filter(function (n) { return n.port; }).forEach(function (p) {
    if (!basecamp) return;
    const el = document.createElementNS("http://www.w3.org/2000/svg", "path");
    el.setAttribute("d", routePath(p.coordinates, basecamp.coordinates));
    el.dataset.from = p.id; el.dataset.to = basecamp.id; el.dataset.port = "1";
    routesEl.appendChild(el); routeEls.push(el);
  });
}
export function renderRoutes() {
  routeEls.forEach(function (p) {
    const f = byId[p.dataset.from], t = byId[p.dataset.to];
    const vis = S.cats[f.category] && S.cats[t.category];
    const lit = vis && (f.id === S.nodeId || t.id === S.nodeId || nodeState(t) === "active" && nodeState(f) !== "future");
    p.style.opacity = vis ? "" : "0";
    p.style.pointerEvents = "none";
    p.classList.toggle("on", !!lit);
  });
}

/* ===================== KEY legend ===================== */
export function buildKey(keyEl) {
  let html = '<div class="key-title">KEY</div>';
  CATS.forEach(function (c) {
    html += '<button class="keyrow cat-' + c.id + '" data-cat="' + c.id + '" aria-pressed="true">' + glyphSvg(c.id) +
      "<span>" + c.label + "</span>" + '<span class="k-count">' + nodesIn(c.id).length + "</span></button>";
  });
  html += '<div class="key-hint">shift+click: solo · 1–4 toggle</div>';
  keyEl.innerHTML = html;
  keyEl.addEventListener("click", function (e) {
    const b = e.target.closest(".keyrow"); if (!b) return;
    const cat = b.dataset.cat;
    if (e.shiftKey) { soloCat(cat); } else { toggleCat(cat); }
  });
}
export function toggleCat(cat) { S.cats[cat] = !S.cats[cat]; renderKey(); renderMarkers(); renderRoutes(); syncURL(); }
export function soloCat(cat) {
  CATS.forEach(function (c) { S.cats[c.id] = c.id === cat; });
  renderKey(); renderMarkers(); renderRoutes(); syncURL();
  toast("Soloing “" + cat + "” — shift-click again to restore all.");
}
export function renderKey() {
  document.querySelectorAll("#key .keyrow").forEach(function (b) {
    b.setAttribute("aria-pressed", String(!!S.cats[b.dataset.cat]));
  });
}
