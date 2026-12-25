"""Serializer layer — pure functions turning model rows into the exact
dictionary shapes the client engine and JSON API consume.

No HTTP and no ORM queries here (callers pass rows in); keeping this module
side-effect-free makes the payload contract unit-testable in isolation.
"""
import re

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt_ym(d):
    """DateField (day 1) -> 'Jun 2023', the display form used on pages/CV."""
    return f"{MONTHS[d.month - 1]} {d.year}"


def fmt_range(node):
    """'Jun 2023 — present' style range string for templates and the API."""
    return f"{fmt_ym(node.date_start)} — {fmt_ym(node.date_end) if node.date_end else 'present'}"


def reading_time(html):
    """Words/200 rounded, minimum 1 — mirrored client-side in the JS engine."""
    words = re.sub(r"<[^>]+>", " ", html or "").split()
    return max(1, round(len(words) / 200))


def node_payload(n):
    """Serialize a Node into the exact shape the map engine expects.

    Optional keys (routeTo/geo/port/cvRole/seed) are only present when true —
    the client treats absence as the falsy default.
    """
    d = {
        "id": n.slug,
        "category": n.category,
        "short": n.short,
        "labelDir": n.label_dir,
        "title": n.title,
        "subtitle": n.subtitle,
        "coordinates": [n.x, n.y],
        "dateRange": {"start": n.date_start_str, "end": n.date_end_str},
        "summary": n.summary,
        "highlights": n.highlights,
        "stack": n.stack,
        "links": n.links,
    }
    if n.route_to_id:
        d["routeTo"] = n.route_to.slug
    if n.geo:
        d["geo"] = n.geo
    if n.is_port:
        d["port"] = True
    if n.cv_role:
        d["cvRole"] = n.cv_role
    if n.is_seed:
        d["seed"] = True
    return d


def essay_payload(essay):
    """Serialize an Essay row (body HTML + cross-links + computed reading time)."""
    return {"body": essay.body, "related": essay.related, "readingTime": reading_time(essay.body)}
