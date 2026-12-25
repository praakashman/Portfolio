"""Unit tests for the contact services — IP extraction, sliding-window rate
limiting and persistence."""
from django.core.cache import cache
from django.test import RequestFactory, TestCase

from ..models import ContactMessage
from ..services import client_ip, is_rate_limited, record_contact, rate_stamps, stamp

VALID = {
    "name": "A. Recruiter",
    "email": "recruiter@example.com",
    "topic": "Collaboration",
    "message": "Hello, I would like to discuss a Python internship opportunity with you.",
}


class ClientIpTests(TestCase):
    def setUp(self):
        self.rf = RequestFactory()

    def test_forwarded_for_first_hop(self):
        r = self.rf.post("/", HTTP_X_FORWARDED_FOR="203.0.113.9, 10.0.0.1")
        self.assertEqual(client_ip(r), "203.0.113.9")

    def test_remote_addr_fallback(self):
        r = self.rf.post("/", REMOTE_ADDR="198.51.100.2")
        self.assertEqual(client_ip(r), "198.51.100.2")

    def test_unknown_ip_is_none(self):
        self.assertIsNone(client_ip(self.rf.post("/", REMOTE_ADDR="")))


class RateLimitTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_limit_reached_after_window_max(self):
        for _ in range(3):
            self.assertFalse(is_rate_limited("1.2.3.4"))
            stamp("1.2.3.4")
        self.assertTrue(is_rate_limited("1.2.3.4"))
        self.assertEqual(len(rate_stamps("1.2.3.4")), 3)

    def test_limit_is_per_ip(self):
        stamp("1.2.3.4")
        stamp("1.2.3.4")
        self.assertFalse(is_rate_limited("5.6.7.8"))


class RecordContactTests(TestCase):
    def test_persists_message_with_metadata(self):
        msg = record_contact(VALID, ip="203.0.113.9", user_agent="pytest/1.0")
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(msg.ip_address, "203.0.113.9")
        self.assertEqual(msg.user_agent, "pytest/1.0")
