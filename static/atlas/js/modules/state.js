/* state.js — Layer 0: bootstrap payload, derived timeline state, shared UI
   state and DOM references. Everything else imports from here; state.js
   imports nothing, so there are no cycles in the module graph. */
"use strict";

/* CONTENT LAYER — served by Django.
   Nodes, eras, essays and site meta live in the database (editable in the
   admin) and reach this engine as bootstrap JSON rendered into the page by
   the home view ({{ bootstrap_json|json_script }}). Nothing here is hardcoded. */
export const BOOTSTRAP = JSON.parse(document.getElementById("bootstrap-data").textContent);
export const DATA = BOOTSTRAP.data;
export const ESSAYS = BOOTSTRAP.essays;

/* Timeline range derives from the database (DATA.timeline computed from Era
   rows server-side) — year ticks, month math and the cursor all follow. */
const TS0 = parseYm(DATA.timeline.start), TE0 = parseYm(DATA.timeline.end);
export const T_START = { y: TS0.y, m: TS0.m };
export const N_MONTHS = (TE0.y - TS0.y) * 12 + (TE0.m - TS0.m) + 1;

export const RM = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

/* category vocabulary lives here because S.cats is derived from it;
   helpers.js re-exports it for the rest of the graph */
export const CATS = [
  { id: "experience", label: "experience", color: "var(--exp)" },
  { id: "projects",   label: "projects",   color: "var(--prj)" },
  { id: "writing",    label: "writing",    color: "var(--wri)" },
  { id: "interests",  label: "interests",  color: "var(--int)" }
];

export const S = {
  cats: {},            // category -> bool
  nodeId: null,
  idx: N_MONTHS - 1,   // timeline cursor (last month = now)
  view: "nepal",       // camera preset
  style: "archival",
  playing: false
};
CATS.forEach(function (c) { S.cats[c.id] = true; });

export const byId = {};
DATA.nodes.forEach(function (n) { byId[n.id] = n; });

export function setIdxSilent(i) { S.idx = Math.max(0, Math.min(N_MONTHS - 1, i)); }

export function parseYm(s) { const p = s.split("-"); return { y: +p[0], m: +p[1] - 1 }; }

/* ---------- DOM refs ---------- */
export function $(id) { return document.getElementById(id); }
export const stage = $("stage"), mapLayer = $("mapLayer"), markersEl = $("markers"), routesEl = $("routes"),
    tip = $("tip"), track = $("track"), fill = $("fill"), knob = $("knob"), ticksEl = $("ticks"),
    spansEl = $("spans"), dateRead = $("dateRead"), eraRead = $("eraRead"), eraBadge = $("eraBadge"),
    playBtn = $("playBtn"), drawer = $("drawer"), drawerBody = $("drawerBody"), infoDlg = $("info"),
    elsPop = $("elsPop"), globePop = $("globePop"), toastEl = $("toast");
