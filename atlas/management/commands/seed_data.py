"""Seed the database from atlas.seed_content — create-if-missing bootstrap.

    python manage.py seed_data

Seeds every row that is missing (nodes by slug, eras by start month, essays
by node, site meta singleton). Rows that already exist are left untouched —
including any edits made in the admin — so the command is safe to re-run at
any time and the admin, not the seed file, owns the database afterwards.
The content itself lives in `atlas/seed_content.py` (pure data).
"""
from django.core.management.base import BaseCommand

from atlas.models import Era, Essay, Node, SiteMeta
from atlas.seed_content import CV_ROLES, ERAS, ESSAYS, META, NODES, ym


class Command(BaseCommand):
    help = ("Seed the database with the portfolio content (nodes, eras, essays, "
            "site meta). Creates missing rows only — never overwrites admin edits.")

    def handle(self, *args, **options):
        created_counts = {"nodes": 0, "eras": 0, "essays": 0}

        _, meta_created = SiteMeta.objects.get_or_create(pk=1, defaults=META)

        for frm, to, label in ERAS:
            _, created = Era.objects.get_or_create(
                from_ym=ym(frm), defaults={"to_ym": ym(to), "label": label})
            created_counts["eras"] += created

        by_slug = {}
        created_slugs = set()
        for d in NODES:
            defaults = dict(
                category=d["category"], short=d["short"], label_dir=d["label_dir"],
                title=d["title"], subtitle=d["subtitle"], x=d["x"], y=d["y"],
                date_start=ym(d["start"]), date_end=ym(d["end"]) if d["end"] else None,
                summary=d["summary"], highlights=d["highlights"], stack=d["stack"],
                links=d["links"], geo=d["geo"], is_port=d["is_port"],
                route_to=None, is_seed=d["is_seed"], cv_role=CV_ROLES.get(d["slug"], ""),
            )
            n, created = Node.objects.get_or_create(slug=d["slug"], defaults=defaults)
            if created:
                created_slugs.add(n.slug)
            by_slug[n.slug] = n

        # second pass: routes for newly created nodes only — admin-owned
        # routes on existing nodes are never touched
        for d in NODES:
            if d["route_to"] and d["slug"] in created_slugs:
                Node.objects.filter(slug=d["slug"]).update(route_to=by_slug[d["route_to"]])

        for slug, e in ESSAYS.items():
            _, created = Essay.objects.get_or_create(
                node=by_slug[slug], defaults={"body": e["body"], "related": e["related"]})
            created_counts["essays"] += created

        skipped = Node.objects.count() - created_counts["nodes"]
        self.stdout.write(self.style.SUCCESS(
            f"Seeded: {created_counts['nodes']} nodes created ({skipped} kept as-is), "
            f"{created_counts['eras']} eras, {created_counts['essays']} essays, "
            f"site meta {'created' if meta_created else 'kept'}."
        ))
