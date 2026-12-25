"""Unit tests for ContactForm — the validation contract in one place."""
from django.test import TestCase

from ..forms import ContactForm

VALID = {
    "name": "A. Recruiter",
    "email": "recruiter@example.com",
    "topic": "Collaboration",
    "message": "Hello, I would like to discuss a Python internship opportunity with you.",
}


class ContactFormValidationTests(TestCase):
    def test_valid_data_passes(self):
        form = ContactForm(VALID)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], VALID["name"])

    def test_name_boundaries(self):
        self.assertFalse(ContactForm({**VALID, "name": "A"}).is_valid())
        self.assertTrue(ContactForm({**VALID, "name": "Ab"}).is_valid())
        self.assertFalse(ContactForm({**VALID, "name": "x" * 81}).is_valid())
        self.assertTrue(ContactForm({**VALID, "name": "x" * 80}).is_valid())
        self.assertEqual(ContactForm({**VALID, "name": "A"}).field_errors()["name"],
                         "Please give your name (2–80 characters).")

    def test_email_must_match_client_regex(self):
        for bad in ["not-an-email", "a@b", "a b@c.com", "@example.com"]:
            self.assertFalse(ContactForm({**VALID, "email": bad}).is_valid(), bad)
        self.assertTrue(ContactForm({**VALID, "email": "a.b+c@sub.example.io"}).is_valid())

    def test_topic_must_be_known(self):
        self.assertFalse(ContactForm({**VALID, "topic": "Spam"}).is_valid())
        self.assertEqual(ContactForm({**VALID, "topic": "Spam"}).field_errors()["topic"],
                         "Please choose a topic.")

    def test_message_boundaries(self):
        self.assertFalse(ContactForm({**VALID, "message": "x" * 19}).is_valid())
        self.assertTrue(ContactForm({**VALID, "message": "x" * 20}).is_valid())
        self.assertTrue(ContactForm({**VALID, "message": "x" * 1500}).is_valid())
        self.assertFalse(ContactForm({**VALID, "message": "x" * 1501}).is_valid())

    def test_field_errors_returns_first_message_per_field(self):
        errors = ContactForm({"name": "", "email": "", "topic": "", "message": ""}).field_errors()
        self.assertEqual(set(errors), {"name", "email", "topic", "message"})
