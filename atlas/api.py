"""JSON API — read-only HTTP layer over the same serializers/services the
page uses. Exists for integrations, verification and deep-linking; the site
itself renders from the embedded bootstrap payload.
"""
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from .models import Essay, Node
from .serializers import essay_payload, node_payload


@require_GET
def api_nodes(request):
    """GET /atlas/api/nodes/?category=writing — list of node payloads."""
    qs = Node.objects.select_related("route_to")
    cat = request.GET.get("category")
    if cat:
        qs = qs.filter(category=cat)
    nodes = [node_payload(n) for n in qs]
    return JsonResponse({"count": len(nodes), "nodes": nodes})


@require_GET
def api_node(request, slug):
    """GET /atlas/api/nodes/<slug>/ — one node payload (+ essay when present)."""
    n = get_object_or_404(Node.objects.select_related("route_to"), slug=slug)
    payload = node_payload(n)
    if hasattr(n, "essay"):
        payload["essay"] = essay_payload(n.essay)
    return JsonResponse(payload)


@require_GET
def api_essay(request, slug):
    """GET /atlas/api/essays/<slug>/ — full essay body for a writing node."""
    e = get_object_or_404(Essay.objects.select_related("node"), node__slug=slug)
    return JsonResponse({"slug": slug, **essay_payload(e)})
