"""No-JS fallback: plain form-encoded POSTs to the same endpoint."""
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from ..models import ContactMessage

VALID = {
    "name": "A. Recruiter",
    "email": "recruiter@example.com",
    "topic": "Collaboration",
    "message": "Hello, I would like to discuss a Python internship opportunity with you.",
}


class ContactNoJsFallbackTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_form_post_redirects_to_thanks(self):
        r = self.client.post(reverse("contact:contact-submit"), VALID)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r["Location"], reverse("contact:contact-thanks"))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_form_post_with_honeypot_redirects_to_thanks(self):
        r = self.client.post(reverse("contact:contact-submit"), {**VALID, "company_website": "x"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_thanks_page_renders(self):
        r = self.client.get(reverse("contact:contact-thanks"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Message received")

    def test_form_post_invalid_shows_errors(self):
        r = self.client.post(reverse("contact:contact-submit"), {"name": "", "email": "", "topic": "", "message": ""})
        self.assertEqual(r.status_code, 400)
        self.assertContains(r, "Please check the form", status_code=400)

    def test_rate_limited_form_post_renders_notice(self):
        for _ in range(3):
            self.client.post(reverse("contact:contact-submit"), VALID)
        r = self.client.post(reverse("contact:contact-submit"), VALID)
        self.assertEqual(r.status_code, 429)
        self.assertContains(r, "Slow down a little", status_code=429)
