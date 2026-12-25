"""Server-rendered HTML pages: home shell, node records, CV, SEO endpoints."""
from ..models import Node, SiteMeta
from .base import SeededSiteTest
from django.urls import reverse


class HomePageTests(SeededSiteTest):
    def test_home_renders_bootstrap_and_identity(self):
        r = self.client.get(reverse("atlas:home"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'id="bootstrap-data"')
        self.assertContains(r, "Prakashman Singh Thakuri")   # header card from DB
        self.assertContains(r, "December 2025")              # data currency from DB
        self.assertContains(r, "atlas.js")
        self.assertContains(r, "csrfmiddlewaretoken")        # form is CSRF-protected

    def test_home_uses_layered_assets(self):
        """The shell pulls the split CSS sectors and the modular JS entry."""
        html = self.client.get(reverse("atlas:home")).content.decode()
        self.assertIn("css/base.css", html)
        self.assertIn("css/adaptive.css", html)
        self.assertIn('type="module"', html)


class NodeDetailPageTests(SeededSiteTest):
    def test_node_detail_page(self):
        r = self.client.get(reverse("atlas:node-detail", args=["w-sql-joins"]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Joins, Joined Up: A SQL Field Note")
        self.assertContains(r, "Field note · 1 min read")  # reading time computed server-side

    def test_node_detail_includes_related(self):
        r = self.client.get(reverse("atlas:node-detail", args=["w-sql-joins"]))
        self.assertContains(r, "/atlas/nodes/proj-sql-workbook/")

    def test_node_detail_404(self):
        r = self.client.get(reverse("atlas:node-detail", args=["nope"]))
        self.assertEqual(r.status_code, 404)


class CvPageTests(SeededSiteTest):
    def test_cv_page_has_cv_facts(self):
        r = self.client.get(reverse("atlas:cv"))
        self.assertEqual(r.status_code, 200)
        text = r.content.decode()
        for fact in ["Dursikshya Education Network", "Tribhuvan University", "DataCamp",
                     "Python Developer Intern", "CPSS"]:
            self.assertIn(fact, text)

    def test_cv_prose_comes_from_sitemeta(self):
        meta = SiteMeta.load()
        meta.skills_line = "<p>Skill line edited in the admin</p>"
        meta.save()
        self.assertContains(self.client.get(reverse("atlas:cv")), "Skill line edited in the admin")


class SeoEndpointTests(SeededSiteTest):
    def test_sitemap_lists_nodes(self):
        r = self.client.get("/sitemap.xml")
        self.assertEqual(r.status_code, 200)
        self.assertIn("/atlas/nodes/tu-bsc-csit/", r.content.decode())

    def test_robots_disallows_admin(self):
        r = self.client.get("/robots.txt")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Disallow: /admin/", r.content.decode())
