"""JSON API contract tests for POST /contact/submit/ (the site's JS dialect)."""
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


class ContactApiTests(TestCase):
    def setUp(self):
        cache.clear()

    def post_json(self, payload):
        return self.client.post(reverse("contact:contact-submit"), payload,
                                content_type="application/json")

    def test_valid_json_submission_saves_message(self):
        r = self.post_json(VALID)
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["ok"])
        self.assertIn("logged", body["message_html"])
        self.assertEqual(ContactMessage.objects.count(), 1)
        msg = ContactMessage.objects.get()
        self.assertEqual(msg.name, VALID["name"])
        self.assertEqual(msg.topic, VALID["topic"])

    def test_invalid_submission_returns_field_errors(self):
        bad = {"name": "A", "email": "not-an-email", "topic": "", "message": "too short"}
        r = self.post_json(bad)
        self.assertEqual(r.status_code, 400)
        errors = r.json()["errors"]
        self.assertEqual(set(errors), {"name", "email", "topic", "message"})
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_honeypot_pretends_success_without_saving(self):
        r = self.post_json({**VALID, "company_website": "http://spam.example"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])
        self.assertEqual(ContactMessage.objects.count(), 0)  # dropped silently

    def test_rate_limit_429_after_three(self):
        for _ in range(3):
            self.assertEqual(self.post_json(VALID).status_code, 200)
        r = self.post_json(VALID)
        self.assertEqual(r.status_code, 429)
        self.assertIn("Too many attempts", r.json()["detail"])
        self.assertEqual(ContactMessage.objects.count(), 3)

    def test_malformed_json_400(self):
        r = self.client.post(reverse("contact:contact-submit"), b"{not json",
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_get_not_allowed(self):
        r = self.client.get(reverse("contact:contact-submit"))
        self.assertEqual(r.status_code, 405)
