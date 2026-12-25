/* url.js — Layer 1: shareable-URL state sync (§5.1). Reads/writes only the
   shared state object; the callers re-render after applying changes. */
"use strict";
import { N_MONTHS, S, T_START, setIdxSilent } from "./state.js";
import { CATS, MONTHS, idxFromYm } from "./helpers.js";

let urlTimer = null;
export function syncURL() {
  if (urlTimer) clearTimeout(urlTimer);
  urlTimer = setTimeout(function () {
    const q = new URLSearchParams();
    const on = CATS.filter(function (c) { return S.cats[c.id]; }).map(function (c) { return c.id; });
    if (on.length && on.length < 4) q.set("category", on.join(","));
    if (S.nodeId) q.set("node", S.nodeId);
    if (S.idx !== N_MONTHS - 1) {
      const yy = T_START.y + Math.floor(S.idx / 12), mm = S.idx % 12 + 1;
      q.set("t", yy + "-" + (mm < 10 ? "0" + mm : mm));
    }
    if (S.view !== "nepal") q.set("view", S.view);
    const s = q.toString();
    history.replaceState(null, "", s ? "?" + s : location.pathname);
  }, 160);
}

export function parseURL() {
  const q = new URLSearchParams(location.search);
  const c = q.get("category");
  if (c !== null) {
    CATS.forEach(function (x) { S.cats[x.id] = false; });
    c.split(",").forEach(function (x) { if (S.cats.hasOwnProperty(x)) S.cats[x] = true; });
    if (!CATS.some(function (x) { return S.cats[x.id]; })) CATS.forEach(function (x) { S.cats[x.id] = true; });
  }
  const v = q.get("view");
  if (v === "nepal" || v === "global") S.view = v;
  const t = q.get("t");
  if (t) {
    const m = /^(\d{4})-([a-z]{3})$/i.exec(t.trim());
    if (m) {
      const mi = MONTHS.findIndex(function (x) { return x.toLowerCase() === m[2].toLowerCase(); });
      if (mi >= 0) setIdxSilent(idxFromYm(+m[1], mi));
    } else {
      const m2 = /^(\d{4})-(\d{1,2})$/.exec(t.trim());
      if (m2) setIdxSilent(idxFromYm(+m2[1], +m2[2] - 1));
    }
  }
}
