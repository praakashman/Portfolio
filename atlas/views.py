"""HTML page views — the thin HTTP layer. Everything content-bearing is
composed by the service layer and serialized by the serializer layer; views
only bind those results to templates (plus the SEO endpoints).
"""
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from . import services
from .models import Node, SiteMeta
from .serializers import fmt_range, reading_time


@require_GET
def home(request):
    """The atlas map. Renders the full bootstrap payload into the page so the
    engine paints instantly, plus the small bits the shell template needs."""
    meta = SiteMeta.load()
    tl_start, tl_end = services.timeline_bounds()
    return render(request, "atlas/home.html", {
        # pass the dict; json_script in the template serializes it safely
        "bootstrap_json": services.build_bootstrap(),
        "meta": meta,
        "about_html": services.about_html(meta),
        "updated": meta.updated,
        "timeline_label": f"Timeline scrubber, {tl_start} to {tl_end}",
    })


@require_GET
def node_detail(request, slug):
    """Server-rendered record per node (SEO + no-JS path), cross-linked to
    the nodes the essay / route points at."""
    n = get_object_or_404(Node.objects.select_related("route_to"), slug=slug)
    essay = getattr(n, "essay", None)
    related = []
    if essay:
        related = list(Node.objects.filter(slug__in=essay.related))
    elif n.route_to_id:
        related = [n.route_to]
    return render(request, "atlas/node_detail.html", {
        "node": n, "essay": essay, "related": related,
        "range": fmt_range(n), "rt": reading_time(essay.body) if essay else None,
    })


@require_GET
def cv(request):
    """Server-rendered printable CV — same cv_role grouping as the in-page CV
    view, straight from the DB."""
    return render(request, "atlas/cv.html", {
        "meta": SiteMeta.load(),
        **services.cv_sections(),
    })


@require_GET
def sitemap(request):
    urls = [
        ("", "1.0", "weekly"),
        ("/cv/", "0.8", "monthly"),
    ]
    for n in Node.objects.all():
        urls.append((f"/atlas/nodes/{n.slug}/", "0.7", "monthly"))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, pri, freq in urls:
        xml.append(f"<url><loc>http{'s' if request.is_secure() else ''}://{request.get_host()}{loc}</loc>"
                   f"<changefreq>{freq}</changefreq><priority>{pri}</priority></url>")
    xml.append("</urlset>")
    return HttpResponse("\n".join(xml), content_type="application/xml")


@require_GET
def robots(request):
    lines = ["User-agent: *", "Disallow: /admin/", "Allow: /", "", "Sitemap: "
             f"http{'s' if request.is_secure() else ''}://{request.get_host()}/sitemap.xml"]
    return HttpResponse("\n".join(lines), content_type="text/plain")
