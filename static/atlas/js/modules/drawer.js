/* drawer.js — Layer 3: the inspector drawer (§4.4) — node record, essay body
   with mini-TOC and cross-links, and its action buttons. Selecting another
   node from inside the drawer goes through setNavigate (dependency inversion:
   selection is owned by the app controller). */
"use strict";
import { ESSAYS, RM, S, byId, drawer, drawerBody } from "./state.js";
import { esc, fmtRange, glyphSvg } from "./helpers.js";
import { focusNode } from "./camera.js";
import { soloCat } from "./map.js";
import { copyText } from "./feedback.js";
import { syncURL } from "./url.js";

let onNavigate = null;
export function setNavigate(fn) { onNavigate = fn; }

export function readingTime(text) {
  const words = text.replace(/<[^>]+>/g, " ").trim().split(/\s+/).length;
  return Math.max(1, Math.round(words / 200));
}
export function renderDrawer(n) {
  let h = "";
  h += '<div class="d-cat cat-' + n.category + '">' + glyphSvg(n.category) + n.category + (n.port ? " · port" : "") + "</div>";
  h += '<h2 id="dTitle">' + esc(n.title) + "</h2>";
  h += '<p class="d-sub">' + esc(n.subtitle) + "</p>";
  h += '<span class="d-dates">' + esc(fmtRange(n)) + (n.geo ? '<span class="geo">' + esc(n.geo) + "</span>" : "") + "</span>";
  h += '<p class="d-sum">' + esc(n.summary) + "</p>";
  const isEssay = !!ESSAYS[n.id];
  if (isEssay) {
    const rt = readingTime(ESSAYS[n.id].body);
    const toc = tocOf(ESSAYS[n.id].body);
    h += '<div class="rtime">Field note · ' + rt + " min read</div>";
    if (toc.length) {
      h += '<div class="toc"><div class="toc-h">In this note</div><ul>' + toc.map(function (t) { return '<li><a href="#' + t.id + '">' + esc(t.text) + "</a></li>"; }).join("") + "</ul></div>";
    }
    h += '<div class="note-body">' + ESSAYS[n.id].body + "</div>";
    if (ESSAYS[n.id].related && ESSAYS[n.id].related.length) {
      h += '<div class="d-h">Related on the map</div><div class="pills">' +
        ESSAYS[n.id].related.map(function (rid) {
          const r = byId[rid];
          return r ? '<button type="button" class="xref" data-node="' + rid + '" style="cursor:pointer">' + esc(r.short) + "</button>" : "";
        }).join(" ") + "</div>";
    }
  }
  if (n.highlights && n.highlights.length) {
    h += '<div class="d-h">Key points</div><ul class="d-hi">' + n.highlights.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>";
  }
  if (n.stack && n.stack.length) h += '<div class="d-h">Terrain &amp; tools</div><div class="pills">' + n.stack.map(function (x) { return "<span>" + esc(x) + "</span>"; }).join("") + "</div>";
  const links = (n.links || []).slice();
  if (isEssay) links.push({ label: "Read on Medium", url: "https://medium.com/@prakashman" });
  if (links.length) h += '<div class="d-h">External links</div><div class="d-links">' + links.map(function (l) { return '<a href="' + esc(l.url) + '" target="_blank" rel="noopener">' + esc(l.label) + "</a>"; }).join("") + "</div>";
  h += '<div class="d-actions">' +
    '<button type="button" data-act="focus">Focus camera</button>' +
    '<button type="button" data-act="solo">Only “' + n.category + '”</button>' +
    '<button type="button" data-act="link">Copy link</button></div>';
  drawerBody.innerHTML = h;
  drawerBody.querySelectorAll("[data-act]").forEach(function (b) {
    b.addEventListener("click", function () {
      const act = b.dataset.act;
      if (act === "focus") focusNode(n);
      else if (act === "solo") { soloCat(n.category); }
      else if (act === "link") { copyText(nodeURL(n.id), "Node link copied to clipboard"); }
    });
  });
  drawerBody.querySelectorAll("[data-node]").forEach(function (b) {
    b.addEventListener("click", function () { if (onNavigate) onNavigate(b.dataset.node, { focus: true }); });
  });
  drawerBody.querySelectorAll("a").forEach(function (a) {
    if (a.getAttribute("href") && a.getAttribute("href").charAt(0) === "#" && a.getAttribute("href").length > 1) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        const t = drawerBody.querySelector(a.getAttribute("href"));
        if (t) t.scrollIntoView({ behavior: RM ? "auto" : "smooth", block: "start" });
      });
    }
  });
}
function tocOf(html) {
  const d = document.createElement("div"); d.innerHTML = html;
  const out = [];
  d.querySelectorAll("h3").forEach(function (h3, i) {
    const id = "sec-" + i;
    h3.id = id; out.push({ id: id, text: h3.textContent });
  });
  return out;
}
export function nodeURL(id) {
  const url = new URL(location.href);
  url.search = "?node=" + encodeURIComponent(id);
  return url.toString();
}
export function closeDrawer() {
  if (!drawer.open) return;
  drawer.close();
  S.nodeId = null;
  renderSelection(); syncURL();
}
/* renderSelection is the map layer's marker-state pass; import late via a
   registered accessor to keep the module graph acyclic */
let renderSelectionFn = null;
export function setSelectionRenderer(fn) { renderSelectionFn = fn; }
function renderSelection() { if (renderSelectionFn) renderSelectionFn(); }

drawer.addEventListener("close", function () {
  if (S.nodeId) { S.nodeId = null; renderSelection(); syncURL(); }
});
drawer.addEventListener("click", function (e) { if (e.target === drawer) closeDrawer(); });
