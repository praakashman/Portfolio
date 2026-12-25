/* cv.js — Layer 3: the printable CV view (§4.5 FR-UTIL-01 / §6 SEO).
   Sections are grouped by each node's cvRole (tagged in the Django admin)
   and ordered by start date; the summary/skills/interests blocks come from
   SiteMeta. No hardcoded slug lists. */
"use strict";
import { DATA } from "./state.js";
import { esc, fmtRange, nodeStart } from "./helpers.js";
import { $ } from "./state.js";

function cvNodes(role) {
  return DATA.nodes.filter(function (n) { return n.cvRole === role && !n.port; })
    .sort(function (a, b) { return nodeStart(a) - nodeStart(b); });
}
function cvItem(n, org) {
  return '<div class="cv-item"><h3>' + esc(n.title) + (org ? " — " + esc(org) : "") +
    '</h3><div class="cv-dates">' + esc(fmtRange(n)) + "</div><ul>" +
    n.highlights.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul></div>";
}
export function buildCv() {
  let h = "";
  h += "<h1>" + esc(DATA.name) + "</h1>";
  h += '<div class="cv-sub">' + esc(DATA.tagline) + " · " + esc(DATA.location) + "</div>";
  h += '<div class="cv-links">' + DATA.links.map(function (l) { return '<a href="' + esc(l.url) + '" target="_blank" rel="noopener">' + esc(l.label) + " — " + esc(l.handle) + "</a>"; }).join("") + "</div>";
  h += '<div class="cv-meta">Compiled from the owner’s CV · current to ' + esc(DATA.updated) + "</div>";
  h += "<h2>Summary</h2>" + DATA.summaryHtml;
  h += "<h2>Experience</h2>";
  cvNodes("experience").forEach(function (n) { h += cvItem(n, n.subtitle.split("·")[0].trim()); });
  h += "<h2>Education</h2>" + cvNodes("education").map(function (n) { return cvItem(n, ""); }).join("");
  h += "<h2>Skills</h2>" + DATA.skillsLine;
  h += "<h2>Selected practice &amp; writing</h2><ul>" + cvNodes("practice").map(function (n) {
    return "<li><strong>" + esc(n.title) + "</strong> — " + esc(fmtRange(n)) + ". " + esc(n.summary) + "</li>";
  }).join("") + "</ul><h2>Interests</h2>" + DATA.interestsLine;
  $("cvArticle").innerHTML = h;
}
export function openCv() { document.body.classList.add("cv-open"); $("cvView").scrollTop = 0; }
$("cvClose").addEventListener("click", function () { document.body.classList.remove("cv-open"); });
document.addEventListener("keydown", function (e) {
  if (e.key === "Escape" && document.body.classList.contains("cv-open")) document.body.classList.remove("cv-open");
});
