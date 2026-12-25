/* contact.js — Layer 3: the contact workflow client side (§4.6) — inline
   validation mirroring the server rules, a localStorage pre-filter for the
   per-IP rate limit, honeypot, and the JSON transport to Django with CSRF. */
"use strict";
import { DATA } from "./state.js";
import { $ } from "./state.js";

/* client-side mirror of the server's sliding window (CONTACT_RATE_LIMIT /
   CONTACT_RATE_WINDOW) — a courtesy pre-filter; the server is authoritative */
const RATE = { max: 3, windowMs: 10 * 60 * 1000 };
function rateLeft() {
  let log = [];
  try { log = JSON.parse(localStorage.getItem("pf.contactLog") || "[]"); } catch (e) {}
  const now = Date.now();
  log = log.filter(function (t) { return now - t < RATE.windowMs; });
  try { localStorage.setItem("pf.contactLog", JSON.stringify(log)); } catch (e) {}
  return RATE.max - log.length;
}
function rateStamp() {
  let log = [];
  try { log = JSON.parse(localStorage.getItem("pf.contactLog") || "[]"); } catch (e) {}
  log.push(Date.now());
  try { localStorage.setItem("pf.contactLog", JSON.stringify(log)); } catch (e) {}
}
function formMsg(cls, html) {
  const m = $("formMsg");
  m.className = cls; m.innerHTML = html;
}
$("contactForm").addEventListener("submit", function (e) {
  e.preventDefault();
  const f = e.target;
  const name = f.name.value.trim(), email = f.email.value.trim(), topic = f.topic.value, message = f.message.value.trim();
  let ok = true;
  function mark(id, good) { const w = $(id).closest(".field"); w.classList.toggle("bad", !good); if (!good) ok = false; }
  mark("cf-name", name.length >= 2 && name.length <= 80);
  mark("cf-email", /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email));
  mark("cf-topic", !!topic);
  mark("cf-message", message.length >= 20 && message.length <= 1500);
  if (!ok) { formMsg("bad", "Please fix the highlighted fields and try again."); (f.querySelector(".field.bad input, .field.bad textarea, .field.bad select") || f).focus(); return; }
  if (f.company_website.value) { formMsg("ok", "Thank you — your message has been received."); f.reset(); return; } /* honeypot: pretend success, drop silently */
  if (rateLeft() <= 0) { formMsg("bad", "Too many attempts. Please wait a few minutes before sending again."); return; }
  const btn = $("cf-send"); btn.disabled = true; btn.textContent = "Composing…";
  postContact({ name: name, email: email, topic: topic, message: message, company_website: f.company_website.value }, btn, f);
});

/* ---------- transport (Django-backed) ---------- */
function postContact(payload, btn, f) {
  fetch("/contact/submit/", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": getCookie("csrftoken") },
    body: JSON.stringify(payload)
  }).then(function (r) {
    return r.json().then(function (d) { return { status: r.status, data: d }; });
  }).then(function (res) {
    btn.disabled = false; btn.textContent = "Compose draft";
    if (res.status === 200) {
      rateStamp();
      formMsg("ok", res.data.message_html || "Thank you — your message has been logged.");
      f.reset();
      import("./feedback.js").then(function (fb) { fb.toast(res.data.toast || "Message sent"); });
    } else if (res.status === 429) {
      formMsg("bad", res.data.detail || "Too many attempts. Please wait a few minutes before sending again.");
    } else if (res.status === 400) {
      showFieldErrors(res.data.errors || {});
      formMsg("bad", "Please fix the highlighted fields and try again.");
    } else {
      formMsg("bad", "Unexpected server response (" + res.status + "). Please try again later.");
    }
  }).catch(function () {
    btn.disabled = false; btn.textContent = "Compose draft";
    formMsg("bad", "Network problem — please try again, or email " + DATA.email + " directly.");
  });
}
function showFieldErrors(errors) {
  ["name", "email", "topic", "message"].forEach(function (k) {
    const w = $("cf-" + k).closest(".field");
    w.classList.toggle("bad", !!(errors && errors[k]));
  });
}
function getCookie(name) {
  const m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
  return m ? decodeURIComponent(m[1]) : "";
}
