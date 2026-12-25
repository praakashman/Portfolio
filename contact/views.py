"""Contact HTTP layer — one submit endpoint speaking two dialects (JSON for
the site's JS, form-encoded for the no-JS fallback) and the thanks page.

Flow: honeypot -> rate limit -> validation -> persist. Honeypot hits pretend
success and are dropped without saving or counting.
"""
import json

from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from . import services
from .forms import ContactForm

OK_MESSAGE = ("Thank you — your message has been logged and is waiting in the "
              "site owner’s inbox. Expect a reply within a few days.")
RATE_MESSAGE = "Too many attempts. Please wait a few minutes before sending again."


def _accepted_response(use_json):
    if use_json:
        return JsonResponse({"ok": True, "message_html": OK_MESSAGE, "toast": "Message sent"})
    return redirect("contact:contact-thanks")


@require_http_methods(["POST"])
def contact_submit(request):
    """POST /contact/submit/ — contract (JSON):
      200 {"ok": true,  "message_html": ..., "toast": ...}
      400 {"errors": {field: message}}
      429 {"detail": "..."}
    """
    use_json = "application/json" in (request.content_type or "")
    if use_json:
        try:
            data = json.loads(request.body or b"{}")
        except json.JSONDecodeError:
            return JsonResponse({"detail": "Malformed JSON body."}, status=400)
    else:
        data = request.POST.dict()

    # 1. honeypot: bots fill the hidden 'company_website' field
    if (data.get("company_website") or "").strip():
        return _accepted_response(use_json)

    # 2. per-IP sliding-window rate limit (cache-backed)
    ip = services.client_ip(request)
    if services.is_rate_limited(ip):
        if use_json:
            return JsonResponse({"detail": RATE_MESSAGE}, status=429)
        return render(request, "contact/thanks.html", {"limited": True, "detail": RATE_MESSAGE}, status=429)

    # 3. declarative validation
    form = ContactForm(data)
    if not form.is_valid():
        if use_json:
            return JsonResponse({"errors": form.field_errors()}, status=400)
        return render(request, "contact/thanks.html", {"errors": form.field_errors(), "data": data}, status=400)

    # 4. persist + rate-stamp
    services.record_contact(form.cleaned_data, ip, request.META.get("HTTP_USER_AGENT", ""))
    services.stamp(ip)
    return _accepted_response(use_json)


def contact_thanks(request):
    return render(request, "contact/thanks.html")
