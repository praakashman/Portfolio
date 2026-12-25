"""Integration suite — the round-trip proof.

Edit a row in the database and every surface that shows it (header card,
About dialog, bootstrap JSON, map, timeline, API, CV) reflects the change.
This is the guarantee that nothing content-bearing is hardcoded.
"""
from datetime import date

from ..models import Era, Node, SiteMeta
from ..services import build_bootstrap
from .base import SeededSiteTest
from django.urls import reverse


class AdminEditsFlowThroughTests(SeededSiteTest):
    def test_node_title_edit_reflects_on_home_and_api(self):
        n = Node.objects.get(slug="proj-sql-workbook")
        n.title = "SQL Query Workbook (edited in admin)"
        n.save()
        home = self.client.get(reverse("atlas:home")).content.decode()
        self.assertIn("SQL Query Workbook (edited in admin)", home)
        api = self.client.get(reverse("atlas:api-node", args=["proj-sql-workbook"])).json()
        self.assertEqual(api["title"], "SQL Query Workbook (edited in admin)")

    def test_email_edit_reflects_on_home_bootstrap(self):
        meta = SiteMeta.load()
        meta.email = "real@example.com"
        meta.save()
        home = self.client.get(reverse("atlas:home")).content.decode()
        self.assertIn("real@example.com", home)

    def test_header_card_is_db_driven(self):
        meta = SiteMeta.load()
        meta.tagline = "Integration proof — header edited via DB"
        meta.save()
        home = self.client.get(reverse("atlas:home")).content.decode()
        self.assertIn('<span class="sub">Integration proof — header edited via DB</span>', home)

    def test_about_dialog_is_db_driven_with_updated_placeholder(self):
        meta = SiteMeta.load()
        meta.updated = "March 2027"
        meta.save()  # {updated} placeholder must be substituted in the rendered page
        home = self.client.get(reverse("atlas:home")).content.decode()
        self.assertIn("current to <span id=\"dataCurrency\">March 2027</span>", home)
        self.assertNotIn("{updated}", home)

    def test_timeline_is_derived_from_eras(self):
        Era.objects.create(from_ym=date(2022, 3, 1), to_ym=date(2022, 9, 1),
                           label="Pre-atlas survey")
        payload = build_bootstrap()
        self.assertEqual(payload["data"]["timeline"]["start"], "2022-03")
        self.assertEqual(payload["data"]["timeline"]["end"], "2026-12")

    def test_new_experience_node_appears_in_timeline_spans_and_cv(self):
        Node.objects.create(
            slug="demo-integration-node", category="experience", short="Demo node",
            title="Integration Demo Node", subtitle="Created via the DB",
            x=1600, y=620, date_start=date(2026, 9, 1), date_end=None,
            summary="Added through the database while the site runs.", cv_role="experience",
        )
        spans = build_bootstrap()["data"]["timeline"]["spans"]
        self.assertEqual(len(spans), 4)  # three seeds + the new node
        cv_text = self.client.get(reverse("atlas:cv")).content.decode()
        self.assertIn("Integration Demo Node", cv_text)

    def test_cv_follows_cv_role_tagging(self):
        # tag a project as experience → it joins the CV Experience section;
        # untag the internship → it disappears from the Experience section.
        Node.objects.filter(slug="proj-sql-workbook").update(cv_role="experience")
        Node.objects.filter(slug="dursikshya-internship").update(cv_role="")
        text = self.client.get(reverse("atlas:cv")).content.decode()
        self.assertIn("<h2>Experience</h2>", text)
        experience_pos = text.index("<h2>Experience</h2>")
        education_pos = text.index("<h2>Education</h2>")
        experience_section = text[experience_pos:education_pos]
        self.assertIn("SQL Query Workbook", experience_section)
        self.assertNotIn("Dursikshya", experience_section)

    def test_node_payload_includes_cv_role(self):
        payload = build_bootstrap()
        tu = next(n for n in payload["data"]["nodes"] if n["id"] == "tu-bsc-csit")
        self.assertEqual(tu["cvRole"], "education")
        port = next(n for n in payload["data"]["nodes"] if n["id"] == "port-github")
        self.assertNotIn("cvRole", port)
