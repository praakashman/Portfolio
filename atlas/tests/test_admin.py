"""Tests for the sector-organized Django admin editing surface."""
from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse

from ..models import (
    Essay,
    ExperienceNode,
    InterestNode,
    Node,
    PortNode,
    ProjectNode,
    SiteMeta,
    WritingNode,
)
from .base import SeededSiteTest


class AdminSectorsTests(SeededSiteTest):
    def setUp(self):
        super().setUp()
        User = get_user_model()
        self.admin_user = User.objects.create_superuser(
            username="admin", email="admin@example.com", password="pw",
        )
        self.client.force_login(self.admin_user)

    def test_admin_index_lists_every_frontend_sector(self):
        res = self.client.get(reverse("admin:index"))
        self.assertEqual(res.status_code, 200)
        html = res.content.decode()
        for label in (
            "Experience",
            "Projects",
            "Writing",
            "Interests",
            "External ports (map pins)",
            "Essay bodies (writing nodes)",
            "Timeline eras",
            "Site meta",
            "Map nodes",
            "Contact messages",
        ):
            self.assertIn(label, html)

    def test_each_sector_changelist_and_add_page_load(self):
        models = (
            "experiencenode",
            "projectnode",
            "writingnode",
            "interestnode",
            "portnode",
            "essay",
            "era",
            "node",
        )
        for name in models:
            with self.subTest(model=name):
                self.assertEqual(self.client.get(reverse(f"admin:atlas_{name}_changelist")).status_code, 200)
                self.assertEqual(self.client.get(reverse(f"admin:atlas_{name}_add")).status_code, 200)
        meta = SiteMeta.load()
        self.assertEqual(self.client.get(reverse("admin:atlas_sitemeta_change", args=[meta.pk])).status_code, 200)

    def test_sector_managers_filter_correctly(self):
        self.assertTrue(ExperienceNode.objects.exists())
        self.assertTrue(all(n.category == "experience" and not n.is_port for n in ExperienceNode.objects.all()))
        self.assertTrue(ProjectNode.objects.exists())
        self.assertTrue(all(n.category == "projects" and not n.is_port for n in ProjectNode.objects.all()))
        self.assertTrue(WritingNode.objects.exists())
        self.assertTrue(all(n.category == "writing" and not n.is_port for n in WritingNode.objects.all()))
        self.assertTrue(InterestNode.objects.exists())
        self.assertTrue(all(n.category == "interests" and not n.is_port for n in InterestNode.objects.all()))
        self.assertTrue(PortNode.objects.exists())
        self.assertTrue(all(n.is_port for n in PortNode.objects.all()))

    def test_add_project_via_admin_flows_to_site_and_api(self):
        res = self.client.post(reverse("admin:atlas_projectnode_add"), {
            "slug": "admin-new-project",
            "short": "New Proj",
            "label_dir": "n",
            "title": "Admin Created Project",
            "subtitle": "Built via Django Admin",
            "x": "1300",
            "y": "700",
            "date_start": "2026-06-15",  # should normalize to day=1
            "date_end": "",
            "geo": "",
            "summary": "A project added from the dedicated Projects admin sector.",
            "highlights": '["First point"]',
            "stack": '["Python", "Django"]',
            "links": '[{"label": "Repo", "url": "https://github.com/praakashman/demo"}]',
            "cv_role": "practice",
            "is_seed": "",
        })
        self.assertEqual(res.status_code, 302)
        node = Node.objects.get(slug="admin-new-project")
        self.assertEqual(node.category, "projects")
        self.assertFalse(node.is_port)
        self.assertEqual(node.date_start, date(2026, 6, 1))
        api = self.client.get(reverse("atlas:api-node", args=["admin-new-project"])).json()
        self.assertEqual(api["title"], "Admin Created Project")
        self.assertIn("Admin Created Project", self.client.get(reverse("atlas:home")).content.decode())

    def test_add_writing_with_inline_essay_via_admin(self):
        res = self.client.post(reverse("admin:atlas_writingnode_add"), {
            "slug": "admin-new-essay",
            "short": "New Note",
            "label_dir": "e",
            "title": "Admin Field Note",
            "subtitle": "Essay added inline",
            "x": "1100",
            "y": "740",
            "date_start": "2026-07-01",
            "date_end": "",
            "geo": "",
            "summary": "Testing inline essay creation.",
            "highlights": "[]",
            "stack": '["Django"]',
            "links": "[]",
            "cv_role": "practice",
            "is_seed": "",
            # inline essay management form
            "essay-TOTAL_FORMS": "1",
            "essay-INITIAL_FORMS": "0",
            "essay-MIN_NUM_FORMS": "0",
            "essay-MAX_NUM_FORMS": "1",
            "essay-0-body": "<p>Hello from admin.</p><h3>Heading</h3><p>Body text.</p>",
            "essay-0-related": '["proj-sql-workbook"]',
        })
        self.assertEqual(res.status_code, 302)
        node = Node.objects.get(slug="admin-new-essay")
        self.assertEqual(node.category, "writing")
        self.assertTrue(Essay.objects.filter(node=node).exists())
        essay_api = self.client.get(reverse("atlas:api-essay", args=["admin-new-essay"])).json()
        self.assertIn("Hello from admin.", essay_api["body"])

    def test_add_experience_interest_and_port_via_admin(self):
        exp = self.client.post(reverse("admin:atlas_experiencenode_add"), {
            "slug": "admin-exp", "short": "Exp", "label_dir": "n", "title": "Admin Experience",
            "subtitle": "Org · Role", "x": "1200", "y": "760", "date_start": "2026-05-01",
            "summary": "Added in Experience sector.", "highlights": "[]", "stack": "[]", "links": "[]",
            "cv_role": "experience",
        })
        self.assertEqual(exp.status_code, 302)
        self.assertEqual(Node.objects.get(slug="admin-exp").category, "experience")
        self.assertIn("Admin Experience", self.client.get(reverse("atlas:cv")).content.decode())

        interest = self.client.post(reverse("admin:atlas_interestnode_add"), {
            "slug": "admin-interest", "short": "Int", "label_dir": "s", "title": "Admin Interest",
            "subtitle": "Curiosity", "x": "1210", "y": "760", "date_start": "2026-05-01",
            "summary": "Added in Interests sector.", "highlights": "[]", "stack": "[]", "links": "[]",
            "cv_role": "",
        })
        self.assertEqual(interest.status_code, 302)
        self.assertEqual(Node.objects.get(slug="admin-interest").category, "interests")

        port = self.client.post(reverse("admin:atlas_portnode_add"), {
            "slug": "admin-port", "category": "projects", "short": "GitLab", "label_dir": "w",
            "title": "Port — GitLab", "subtitle": "@praakashman", "x": "580", "y": "820",
            "date_start": "2026-05-01", "summary": "Mirror port.", "highlights": "[]", "links": "[]",
        })
        self.assertEqual(port.status_code, 302)
        port_node = Node.objects.get(slug="admin-port")
        self.assertTrue(port_node.is_port)
        self.assertIsNone(port_node.route_to)

    def test_admin_form_validation_rejects_bad_inputs(self):
        res = self.client.post(reverse("admin:atlas_projectnode_add"), {
            "slug": "bad-project",
            "short": "Bad",
            "label_dir": "n",
            "title": "Bad Project",
            "x": "9999",
            "y": "760",
            "date_start": "2026-06-01",
            "date_end": "2025-01-01",
            "summary": "Invalid bounds and JSON.",
            "highlights": '{"not": "a list"}',
            "stack": "[]",
            "links": '[{"label": "Missing URL"}]',
            "cv_role": "",
        })
        self.assertEqual(res.status_code, 200)
        html = res.content.decode()
        self.assertIn("Map plate X must be between 0 and 2400", html)
        self.assertIn("End month must be the same as or after start month", html)
        self.assertIn("Highlights must be a JSON list of strings", html)
        self.assertIn("must include non-empty", html)

    def test_sitemeta_links_flow_into_elsewhere_popover(self):
        meta = SiteMeta.load()
        meta.links = [{"label": "Codeberg", "handle": "@praakashman", "url": "https://codeberg.org/praakashman"}]
        meta.save()
        html = self.client.get(reverse("atlas:home")).content.decode()
        self.assertIn("https://codeberg.org/praakashman", html)
        self.assertIn("Codeberg — @praakashman", html)
