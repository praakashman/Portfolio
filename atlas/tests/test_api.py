"""JSON API endpoints (same serializers the page uses)."""
from .base import SeededSiteTest
from django.urls import reverse


class ApiTests(SeededSiteTest):
    def test_api_nodes(self):
        r = self.client.get(reverse("atlas:api-nodes"))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["count"], 16)
        self.assertEqual(len(body["nodes"]), 16)

    def test_api_nodes_category_filter(self):
        r = self.client.get(reverse("atlas:api-nodes"), {"category": "writing"})
        self.assertEqual(r.json()["count"], 5)  # 4 essays + port-medium

    def test_api_node_detail_with_essay(self):
        r = self.client.get(reverse("atlas:api-node", args=["w-eda-questions"]))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertIn("essay", body)
        self.assertIn("<h3>", body["essay"]["body"])

    def test_api_node_without_essay(self):
        r = self.client.get(reverse("atlas:api-node", args=["tu-bsc-csit"]))
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("essay", r.json())

    def test_api_node_404(self):
        r = self.client.get(reverse("atlas:api-node", args=["does-not-exist"]))
        self.assertEqual(r.status_code, 404)

    def test_api_essay(self):
        r = self.client.get(reverse("atlas:api-essay", args=["w-api-edges"]))
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["related"], ["proj-django-service", "w-django-lifecycle"])
        self.assertEqual(body["slug"], "w-api-edges")
