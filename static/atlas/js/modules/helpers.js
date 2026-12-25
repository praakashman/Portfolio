/* helpers.js — Layer 1: pure vocabulary of the domain (glyphs, categories,
   date math, formatting). Imports only from state.js. */
"use strict";
import { DATA, T_START, parseYm } from "./state.js";

/* parseYm is defined in state.js (the timeline derivation needs it); it is
   re-exported here so date formatting has a single import surface. */
export { parseYm };

export const GLYPHS = {
  experience: '<circle class="bgc" cx="12" cy="12" r="10.6"/><path class="fg" d="M9,6 h6 M9,18 h6 M10.5,6 h3 v12 h-3 Z"/>',
  projects:   '<circle class="bgc" cx="12" cy="12" r="10.6"/><path class="fg" d="M4.5,18 L12,6 L19.5,18 Z M9.6,18 L12,13 L14.4,18"/>',
  writing:    '<circle class="bgc" cx="12" cy="12" r="10.6"/><path class="fg" d="M7,17 C8.5,11 13,6.5 17.5,5.5 C16,11 11.5,15 7.5,16.2 Z M7,17 L4.5,19.8"/>',
  interests:  '<circle class="bgc" cx="12" cy="12" r="10.6"/><path class="fg" d="M12,3.5 L13.7,10.3 L20.5,12 L13.7,13.7 L12,20.5 L10.3,13.7 L3.5,12 L10.3,10.3 Z"/>'
};
/* CATS is defined in state.js (S.cats derives from it) — re-exported here */
import { CATS as CATS_ } from "./state.js";
export { CATS_ as CATS };
export const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
export const MONTH_FULL = ["January","February","March","April","May","June","July","August","September","October","November","December"];

export function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
export function glyphSvg(cat) { return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + GLYPHS[cat] + "</svg>"; }

export function idxFromYm(y, m) { return (y - T_START.y) * 12 + (m - T_START.m); }
export function nodeStart(n) { const d = parseYm(n.dateRange.start); return idxFromYm(d.y, d.m); }
export function nodeEnd(n) { if (!n.dateRange.end) return Infinity; const d = parseYm(n.dateRange.end); return idxFromYm(d.y, d.m); }
export function fmtIdx(i) { return MONTHS[Math.min(11, i % 12)] + " " + (T_START.y + Math.floor(i / 12)); }
export function fmtYm(s) { const d = parseYm(s); return MONTHS[d.m] + " " + d.y; }
export function fmtRange(n) { return fmtYm(n.dateRange.start) + " — " + (n.dateRange.end ? fmtYm(n.dateRange.end) : "present"); }
export function fmtFull(i) { return MONTH_FULL[i % 12] + " " + (T_START.y + Math.floor(i / 12)); }
export function nodeById(id) { for (let i = 0; i < DATA.nodes.length; i++) if (DATA.nodes[i].id === id) return DATA.nodes[i]; return null; }
export function nodesIn(cat) { return DATA.nodes.filter(function (n) { return n.category === cat; }); }
