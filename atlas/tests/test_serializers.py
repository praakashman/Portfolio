"""Serializer layer: node/essay payload shapes and display formatting."""
from ..models import Node
from ..serializers import fmt_range, node_payload, reading_time
from .base import SeededSiteTest


class NodePayloadTests(SeededSiteTest):
    def test_base_keys_always_present(self):
        tu = Node.objects.get(slug="tu-bsc-csit")
        p = node_payload(tu)
        for key in ["id", "category", "short", "labelDir", "title", "subtitle",
                    "coordinates", "dateRange", "summary", "highlights", "stack", "links"]:
            self.assertIn(key, p)
        self.assertEqual(p["id"], "tu-bsc-csit")
        self.assertEqual(p["coordinates"], [1215, 755])
        self.assertEqual(p["dateRange"], {"start": "2023-06", "end": None})

    def test_optional_keys_only_when_true(self):
        tu = node_payload(Node.objects.get(slug="tu-bsc-csit"))
        self.assertEqual(tu["routeTo"], "dursikshya-internship")
        self.assertEqual(tu["cvRole"], "education")
        self.assertNotIn("port", tu)

        port = node_payload(Node.objects.get(slug="port-github"))
        self.assertIn("port", port)
        self.assertNotIn("cvRole", port)       # ports are never on the CV
        self.assertNotIn("routeTo", port)

        plain = node_payload(Node.objects.get(slug="proj-sql-workbook"))
        self.assertNotIn("routeTo", plain)
        self.assertNotIn("port", plain)


class ReadingTimeTests(SeededSiteTest):
    def test_words_over_200_rounded_min_one(self):
        self.assertEqual(reading_time(""), 1)
        self.assertEqual(reading_time("word " * 150), 1)
        self.assertEqual(reading_time("word " * 1000), 5)
        self.assertEqual(reading_time("<p>word </p>" * 200), 1)  # tags stripped

    def test_fmt_range(self):
        tu = Node.objects.get(slug="tu-bsc-csit")
        self.assertEqual(fmt_range(tu), "Jun 2023 — present")
        intern = Node.objects.get(slug="dursikshya-internship")
        self.assertEqual(fmt_range(intern), "Nov 2024 — Feb 2025")
