from django.urls import path

from . import api, views

app_name = "atlas"

urlpatterns = [
    path("", views.home, name="home"),
    path("cv/", views.cv, name="cv"),
    path("atlas/api/nodes/", api.api_nodes, name="api-nodes"),
    path("atlas/api/nodes/<slug:slug>/", api.api_node, name="api-node"),
    path("atlas/api/essays/<slug:slug>/", api.api_essay, name="api-essay"),
    path("atlas/nodes/<slug:slug>/", views.node_detail, name="node-detail"),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("robots.txt", views.robots, name="robots"),
]
