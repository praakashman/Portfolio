"""seed_data command: counts, idempotency, and CV-role assignment."""
from ..models import Era, Essay, Node, SiteMeta
from .base import SeededSiteTest
from django.core.management import call_command


class SeedCommandTests(SeededSiteTest):
    def test_seed_counts(self):
        self.assertEqual(Node.objects.count(), 16)
        self.assertEqual(Era.objects.count(), 5)
        self.assertEqual(Essay.objects.count(), 4)
        self.assertTrue(SiteMeta.objects.exists())

    def test_seed_is_idempotent(self):
        call_command("seed_data", verbosity=0)
        self.assertEqual(Node.objects.count(), 16)
        self.assertEqual(Era.objects.count(), 5)

    def test_seed_never_deletes_admin_edits(self):
        n = Node.objects.get(slug="proj-sql-workbook")
        n.title = "Admin override title"
        n.save()
        call_command("seed_data", verbosity=0)
        n.refresh_from_db()
        self.assertEqual(n.title, "Admin override title")  # upsert would have reset it

    def test_seed_assigns_cv_roles(self):
        self.assertEqual(Node.objects.filter(cv_role="education").count(), 1)
        self.assertEqual(Node.objects.filter(cv_role="experience").count(), 2)
        self.assertEqual(Node.objects.filter(cv_role="practice").count(), 8)
        self.assertEqual(Node.objects.filter(cv_role="").count(), 5)  # basecamp + 4 ports

    def test_seed_links_routes_second_pass(self):
        tu = Node.objects.get(slug="tu-bsc-csit")
        self.assertEqual(tu.route_to.slug, "dursikshya-internship")
