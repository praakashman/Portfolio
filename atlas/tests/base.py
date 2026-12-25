"""Shared test fixture: every suite runs against the seeded content set."""
from django.core.management import call_command
from django.test import TestCase


class SeededSiteTest(TestCase):
    """Base class — seeds the database once per test class."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_data", verbosity=0)
