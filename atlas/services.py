"""Service layer — business logic composing model rows into the content
structures the views (and only the views) render.

Both the home page and the JSON API are thin wrappers over `build_bootstrap`,
which guarantees the first paint and the API can never drift apart.
"""
from datetime import date

from .models import Era, Essay, Node, SiteMeta
from .serializers import essay_payload, fmt_range, node_payload

# Fallback range when no Era rows exist yet (fresh database).
DEFAULT_TIMELINE_START = date(2023, 1, 1)
DEFAULT_TIMELINE_END = date(2026, 12, 1)


def timeline_bounds():
    """Timeline range derived from the Era rows: 'YYYY-MM' strings.

    Keeping the range in the database (not in JS constants) means adding an
    era stretches the scrubber automatically — ticks, month math and the
    cursor position all follow.
    """
    eras = list(Era.objects.all())
    start = min((e.from_ym for e in eras), default=DEFAULT_TIMELINE_START)
    end = max((e.to_ym for e in eras), default=DEFAULT_TIMELINE_END)
    return f"{start.year}-{start.month:02d}", f"{end.year}-{end.month:02d}"


def about_html(meta):
    """SiteMeta.about_html with the {updated} placeholder substituted by the
    data-currency date, so the prose and the date share one source of truth."""
    return (meta.about_html or "").replace("{updated}", meta.updated)


def timeline_spans(tl_end):
    """One rail per non-port experience node, clamped to the timeline end.

    Rails follow the DB instead of hardcoded slugs: tagging a node
    'experience' in the admin adds its rail; open-ended nodes run to tl_end.
    """
    return [
        {"category": n.category, "start": n.date_start_str, "end": n.date_end_str or tl_end}
        for n in Node.objects.filter(category="experience", is_port=False)
    ]


def build_bootstrap():
    """The whole content set as one JSON-safe dict: site meta, timeline,
    eras, nodes and essays. Embedded in the home template via json_script so
    the map paints with zero extra requests, and served unchanged by the API."""
    meta = SiteMeta.load()
    tl_start, tl_end = timeline_bounds()
    data = {
        "name": meta.name,
        "tagline": meta.tagline,
        "location": meta.location,
        "email": meta.email,
        "updated": meta.updated,
        "links": meta.links,
        "aboutHtml": about_html(meta),
        "summaryHtml": meta.summary_html,
        "skillsLine": meta.skills_line,
        "interestsLine": meta.interests_line,
        "timeline": {"start": tl_start, "end": tl_end, "spans": timeline_spans(tl_end)},
        "eras": [{"from": e.from_str, "to": e.to_str, "label": e.label} for e in Era.objects.all()],
        "nodes": [node_payload(n) for n in Node.objects.select_related("route_to")],
    }
    essays = {e.node.slug: essay_payload(e) for e in Essay.objects.select_related("node")}
    return {"data": data, "essays": essays}


def cv_sections():
    """CV grouped by each node's cv_role, ordered by start date — no hardcoded
    slug lists. Tag a node in the admin and it appears in the right section."""
    nodes = sorted(
        Node.objects.exclude(is_port=True).exclude(cv_role=""),
        key=lambda n: (n.date_start, n.pk),
    )

    def group(role):
        return [{"n": n, "range": fmt_range(n),
                 "org": n.subtitle.split("·")[0].strip() if n.subtitle else ""}
                for n in nodes if n.cv_role == role]

    return {"experience": group("experience"), "education": group("education"), "practice": group("practice")}
