"""Service layer: bootstrap payload, timeline derivation, CV grouping and
the About-text placeholder substitution."""
from datetime import date

from ..models import Era, Node, SiteMeta
from ..services import about_html, build_bootstrap, cv_sections, timeline_bounds
from .base import SeededSiteTest


class TimelineBoundsTests(SeededSiteTest):
    def test_bounds_come_from_era_rows(self):
        self.assertEqual(timeline_bounds(), ("2023-01", "2026-12"))

    def test_bounds_follow_new_eras(self):
        Era.objects.create(from_ym=date(2022, 3, 1), to_ym=date(2022, 9, 1),
                           label="Pre-atlas survey")
        self.assertEqual(timeline_bounds(), ("2022-03", "2026-12"))

    def test_fallback_when_no_eras(self):
        Era.objects.all().delete()
        self.assertEqual(timeline_bounds(), ("2023-01", "2026-12"))


class BootstrapTests(SeededSiteTest):
    def test_payload_shape(self):
        p = build_bootstrap()
        self.assertEqual(len(p["data"]["nodes"]), 16)
        self.assertEqual(len(p["data"]["eras"]), 5)
        self.assertIn("w-sql-joins", p["essays"])
        self.assertEqual(p["essays"]["w-sql-joins"]["readingTime"], 1)
        tu = next(n for n in p["data"]["nodes"] if n["id"] == "tu-bsc-csit")
        self.assertEqual(tu["dateRange"]["start"], "2023-06")
        self.assertEqual(tu["routeTo"], "dursikshya-internship")

    def test_timeline_spans_follow_experience_nodes(self):
        spans = build_bootstrap()["data"]["timeline"]["spans"]
        self.assertEqual(len(spans), 3)  # TU + Dursikshya + DataCamp, no ports
        tu = next(s for s in spans if s["start"] == "2023-06")
        self.assertEqual(tu["end"], "2026-12")  # open-ended node clamps to timeline end

    def test_about_html_substitutes_updated_placeholder(self):
        meta = SiteMeta.load()
        meta.updated = "March 2027"
        meta.save()
        html = about_html(meta)
        self.assertIn("March 2027", html)
        self.assertNotIn("{updated}", html)


class CvSectionsTests(SeededSiteTest):
    def test_groups_by_cv_role_ordered_by_start(self):
        sections = cv_sections()
        self.assertEqual([i["n"].slug for i in sections["experience"]],
                         ["dursikshya-internship", "datacamp-fellowship"])
        self.assertEqual([i["n"].slug for i in sections["education"]], ["tu-bsc-csit"])
        self.assertEqual(len(sections["practice"]), 8)
        self.assertEqual(sections["experience"][0]["org"], "Dursikshya Education Network")

    def test_untagged_and_port_nodes_excluded(self):
        slugs = {i["n"].slug for group in cv_sections().values() for i in group}
        self.assertNotIn("port-github", slugs)
        self.assertNotIn("basecamp-kalanki", slugs)

    def test_retaging_moves_the_entry(self):
        Node.objects.filter(slug="proj-sql-workbook").update(cv_role="experience")
        sections = cv_sections()
        self.assertIn("proj-sql-workbook", [i["n"].slug for i in sections["experience"]])
        self.assertNotIn("proj-sql-workbook", [i["n"].slug for i in sections["practice"]])
