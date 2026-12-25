/* camera.js — Layer 2: viewport camera (pan / pinch / zoom / presets) with
   pointer and wheel wiring. Emits "atlas:cam" after every transform so
   downstream overlays (tooltip) can reposition without a direct dependency. */
"use strict";
import { RM, S, mapLayer, markersEl, stage } from "./state.js";

export const LAYER_W = 2400, LAYER_H = 1600, Z_MIN = 0.75, Z_MAX = 3.0;
export const cam = { x: 0, y: 0, z: 1 };
const VIEW_BOUNDS = { nepal: [930, 535, 1610, 945], global: [420, 280, 1980, 1300] };

function clampZ(z) { return Math.min(Z_MAX, Math.max(Z_MIN, z)); }
export function clampCam() {
  const vw = innerWidth, vh = innerHeight;
  const minX = vw - cam.z * LAYER_W, maxX = 0;
  const minY = vh - cam.z * LAYER_H, maxY = 0;
  if (minX > maxX) cam.x = (minX + maxX) / 2; else cam.x = Math.min(maxX, Math.max(minX, cam.x));
  if (minY > maxY) cam.y = (minY + maxY) / 2; else cam.y = Math.min(maxY, Math.max(minY, cam.y));
}
export function applyCam() {
  mapLayer.style.transform = "translate(" + cam.x + "px," + cam.y + "px) scale(" + cam.z + ")";
  markersEl.style.setProperty("--inv", (1 / cam.z).toFixed(4));
  markersEl.classList.toggle("z-out", cam.z < 0.95);
  window.dispatchEvent(new CustomEvent("atlas:cam"));
}
function fitBounds(b, instant) {
  const vw = innerWidth, vh = innerHeight;
  const w = b[2] - b[0], h = b[3] - b[1], pad = 1.28;
  cam.z = clampZ(Math.min(vw / (w * pad), vh / (h * pad)));
  const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
  cam.x = vw / 2 - cam.z * cx;
  cam.y = vh / 2 - cam.z * cy;
  clampCam();
  if (instant || RM) applyCam(); else animCam();
}
let camAnim = null;
function animCam(tx, ty, tz, ms) {
  cancelAnimationFrame(camAnim);
  const sx = cam.x, sy = cam.y, sz = cam.z, t0 = performance.now(), dur = ms || 520;
  if (tx === undefined) { tx = cam.x; ty = cam.y; tz = cam.z; }
  function step(now) {
    const p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 3);
    cam.x = sx + (tx - sx) * e; cam.y = sy + (ty - sy) * e; cam.z = sz + (tz - sz) * e;
    clampCam(); applyCam();
    if (p < 1) camAnim = requestAnimationFrame(step);
  }
  camAnim = requestAnimationFrame(step);
}
export function fitView(instant) { userMoved = false; fitBounds(VIEW_BOUNDS[S.view] || VIEW_BOUNDS.nepal, instant); }
export function focusNode(n, ms) {
  userMoved = true;
  const vw = innerWidth, vh = innerHeight;
  const tz = clampZ(Math.max(cam.z, 1.7));
  const tx = vw / 2 - tz * n.coordinates[0], ty = vh / 2 - tz * n.coordinates[1];
  const c = clampTarget(tx, ty, tz);
  if (RM) { cam.x = c[0]; cam.y = c[1]; cam.z = tz; applyCam(); }
  else animCam(c[0], c[1], tz, ms || 520);
}
function clampTarget(tx, ty, tz) {
  const vw = innerWidth, vh = innerHeight;
  tx = Math.min(0, Math.max(vw - tz * LAYER_W, tx));
  ty = Math.min(0, Math.max(vh - tz * LAYER_H, ty));
  return [tx, ty];
}
export function zoomAt(sx, sy, f, animate) {
  const px = (sx - cam.x) / cam.z, py = (sy - cam.y) / cam.z;
  const nz = clampZ(cam.z * f);
  const tx = sx - px * nz, ty = sy - py * nz;
  const c = clampTarget(tx, ty, nz);
  if (animate && !RM) animCam(c[0], c[1], nz, 260);
  else { cam.x = c[0]; cam.y = c[1]; cam.z = nz; applyCam(); }
}
export function screenOfNode(n) {
  return { x: cam.x + cam.z * n.coordinates[0], y: cam.y + cam.z * n.coordinates[1] };
}

/* pointer pan + pinch */
let userMoved = false;
const pointers = new Map();
let panStart = null, pinchStart = null;
stage.addEventListener("pointerdown", function (e) {
  if (e.target.closest(".marker") || e.target.closest("button") || e.target.closest("a")) return;
  stage.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pointers.size === 1) { panStart = { x: e.clientX, y: e.clientY, cx: cam.x, cy: cam.y }; stage.classList.add("dragging"); }
  else if (pointers.size === 2) {
    const pts = Array.from(pointers.values());
    pinchStart = { d: Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y), z: cam.z,
      mx: (pts[0].x + pts[1].x) / 2, my: (pts[0].y + pts[1].y) / 2, cx: cam.x, cy: cam.y };
    panStart = null;
  }
});
stage.addEventListener("pointermove", function (e) {
  if (!pointers.has(e.pointerId)) return;
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pointers.size === 2 && pinchStart) {
    userMoved = true;
    const pts = Array.from(pointers.values());
    const d = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
    const nz = clampZ(pinchStart.z * (d / pinchStart.d));
    const mx = (pts[0].x + pts[1].x) / 2, my = (pts[0].y + pts[1].y) / 2;
    const px = (pinchStart.mx - pinchStart.cx) / pinchStart.z, py = (pinchStart.my - pinchStart.cy) / pinchStart.z;
    cam.z = nz; cam.x = mx - px * nz; cam.y = my - py * nz; clampCam(); applyCam();
  } else if (panStart) {
    userMoved = true;
    cam.x = panStart.cx + (e.clientX - panStart.x);
    cam.y = panStart.cy + (e.clientY - panStart.y);
    clampCam(); applyCam();
  }
});
function endPointer(e) {
  pointers.delete(e.pointerId);
  if (pointers.size === 0) { panStart = null; pinchStart = null; stage.classList.remove("dragging"); }
  else if (pointers.size === 1) { pinchStart = null; const p = Array.from(pointers.values())[0]; panStart = { x: p.x, y: p.y, cx: cam.x, cy: cam.y }; }
}
stage.addEventListener("pointerup", endPointer);
stage.addEventListener("pointercancel", endPointer);
stage.addEventListener("wheel", function (e) {
  e.preventDefault();
  userMoved = true;
  zoomAt(e.clientX, e.clientY, e.deltaY < 0 ? 1.13 : 1 / 1.13, false);
}, { passive: false });
stage.addEventListener("dblclick", function (e) {
  if (e.target.closest(".marker") || e.target.closest("button") || e.target.closest("a") || e.target.closest("dialog")) return;
  e.preventDefault();
  zoomAt(e.clientX, e.clientY, 1.6, true);
});
addEventListener("resize", function () { clampCam(); applyCam(); if (!userMoved) fitView(true); });
