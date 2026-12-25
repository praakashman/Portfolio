"""Admin registration — the owner's editing surface for every frontend sector.

Every sector visible on the site gets its own dedicated section in the Django
admin (Experience, Projects, Writing with inline Essay body, Interests,
External Ports, Timeline Eras, Site Meta / Elsewhere / About / CV, plus the
combined All Map Nodes view). Forms normalize month dates to day 1 and
validate JSON fields so edits flow cleanly to the map, API, and CV.
"""
from datetime import date

from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.utils.html import format_html

from .models import (
    Era,
    Essay,
    ExperienceNode,
    InterestNode,
    Node,
    PortNode,
    ProjectNode,
    SiteMeta,
    WritingNode,
)
from .serializers import reading_time

admin.site.site_header = "Cartographic Portfolio Admin"
admin.site.site_title = "Portfolio Admin"
admin.site.index_title = "Portfolio Sectors & Content"


def _month_start(d):
    return date(d.year, d.month, 1) if d else d


def _validate_string_list(value, field_label):
    if value in (None, ""):
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValidationError(f'{field_label} must be a JSON list of strings, e.g. ["Item 1", "Item 2"].')
    return value


def _validate_link_list(value, require_handle=False):
    if value in (None, ""):
        return []
    if not isinstance(value, list):
        example = (
            '[{"label": "GitHub", "handle": "@user", "url": "https://github.com/user"}]'
            if require_handle
            else '[{"label": "GitHub", "url": "https://github.com/user"}]'
        )
        raise ValidationError(f"Links must be a JSON list of objects, e.g. {example}.")
    for idx, item in enumerate(value, start=1):
        if not isinstance(item, dict):
            raise ValidationError(f"Link #{idx} must be an object with 'label' and 'url'.")
        if not str(item.get("label", "")).strip() or not str(item.get("url", "")).strip():
            raise ValidationError(f"Link #{idx} must include non-empty 'label' and 'url' fields.")
    return value


# ---- Forms -----------------------------------------------------------------

class SiteMetaAdminForm(forms.ModelForm):
    class Meta:
        model = SiteMeta
        fields = "__all__"

    def clean_links(self):
        return _validate_link_list(self.cleaned_data.get("links"), require_handle=True)


class EraAdminForm(forms.ModelForm):
    class Meta:
        model = Era
        fields = "__all__"

    def clean_from_ym(self):
        return _month_start(self.cleaned_data.get("from_ym"))

    def clean_to_ym(self):
        return _month_start(self.cleaned_data.get("to_ym"))

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("from_ym")
        end = cleaned.get("to_ym")
        if start and end and end < start:
            self.add_error("to_ym", "End month must be the same as or after start month.")
        return cleaned


class NodeAdminForm(forms.ModelForm):
    class Meta:
        model = Node
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            today = date.today()
            self.fields["x"].initial = self.fields["x"].initial or 1200
            self.fields["y"].initial = self.fields["y"].initial or 760
            self.fields["date_start"].initial = self.fields["date_start"].initial or date(today.year, today.month, 1)

    def clean_x(self):
        x = self.cleaned_data.get("x")
        if x is not None and x > 2400:
            raise ValidationError("Map plate X must be between 0 and 2400 (visible plate: 424–1976).")
        return x

    def clean_y(self):
        y = self.cleaned_data.get("y")
        if y is not None and y > 1600:
            raise ValidationError("Map plate Y must be between 0 and 1600 (visible plate: 324–1276).")
        return y

    def clean_date_start(self):
        return _month_start(self.cleaned_data.get("date_start"))

    def clean_date_end(self):
        return _month_start(self.cleaned_data.get("date_end"))

    def clean_highlights(self):
        return _validate_string_list(self.cleaned_data.get("highlights"), "Highlights")

    def clean_stack(self):
        return _validate_string_list(self.cleaned_data.get("stack"), "Stack")

    def clean_links(self):
        return _validate_link_list(self.cleaned_data.get("links"), require_handle=False)

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("date_start")
        end = cleaned.get("date_end")
        if start and end and end < start:
            self.add_error("date_end", "End month must be the same as or after start month.")
        return cleaned


class ExperienceNodeForm(NodeAdminForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["cv_role"].initial = "experience"


class ProjectNodeForm(NodeAdminForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["cv_role"].initial = "practice"


class WritingNodeForm(NodeAdminForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["cv_role"].initial = "practice"


# ---- Inlines & shared helpers ----------------------------------------------

class EssayInline(admin.StackedInline):
    """Essay body edited on the same page as its writing node."""
    model = Essay
    extra = 1
    max_num = 1
    can_delete = True


class _BaseNodeAdmin(admin.ModelAdmin):
    form = NodeAdminForm
    search_fields = ["slug", "title", "short", "summary", "subtitle"]
    prepopulated_fields = {"slug": ("title",)}
    list_per_page = 30

    def view_on_site(self, obj):
        return f"/atlas/nodes/{obj.slug}/"

    @admin.display(description="page")
    def view_on_site_link(self, obj):
        return format_html(
            '<a href="/?node={0}" target="_blank" rel="noopener">Map</a> · '
            '<a href="/atlas/nodes/{0}/" target="_blank" rel="noopener">Page</a>',
            obj.slug,
        )


# ---- Site identity, timeline & essays --------------------------------------

@admin.register(SiteMeta)
class SiteMetaAdmin(admin.ModelAdmin):
    form = SiteMetaAdminForm
    fieldsets = [
        ("Identity (header card & CV header)", {"fields": ["name", "tagline", "location"]}),
        ("Contact & data currency", {
            "fields": ["email", "updated"],
            "description": "Email powers the copy-email action and the form recipient; "
                           "the date is substituted into About/CV prose via {updated}.",
        }),
        ("Elsewhere menu", {
            "fields": ["links"],
            "description": 'Powers the Elsewhere popover, footer links, and CV links. '
                           'Format: [{"label": "GitHub", "handle": "@user", "url": "https://..."}]',
        }),
        ("About dialog", {"fields": ["about_html"]}),
        ("CV prose", {"fields": ["summary_html", "skills_line", "interests_line"]}),
    ]

    def view_on_site(self, obj):
        return "/"

    def has_add_permission(self, request):
        return not SiteMeta.objects.exists()  # singleton

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Era)
class EraAdmin(admin.ModelAdmin):
    form = EraAdminForm
    list_display = ["label", "from_ym", "to_ym"]
    list_editable = ["from_ym", "to_ym"]
    search_fields = ["label"]


@admin.register(Essay)
class EssayAdmin(admin.ModelAdmin):
    list_display = ["node", "reading_time_display", "related_count", "view_on_site_link"]
    search_fields = ["node__slug", "node__title", "body"]

    def view_on_site(self, obj):
        return f"/atlas/nodes/{obj.node.slug}/"

    @admin.display(description="reading time")
    def reading_time_display(self, obj):
        return f"{reading_time(obj.body)} min"

    @admin.display(description="related")
    def related_count(self, obj):
        return len(obj.related or [])

    @admin.display(description="page")
    def view_on_site_link(self, obj):
        return format_html(
            '<a href="/?node={0}" target="_blank" rel="noopener">Map</a> · '
            '<a href="/atlas/nodes/{0}/" target="_blank" rel="noopener">Page</a>',
            obj.node.slug,
        )


# ---- Sector admins (one dedicated section per frontend sector) -------------

@admin.register(ExperienceNode)
class ExperienceNodeAdmin(_BaseNodeAdmin):
    form = ExperienceNodeForm
    list_display = ["short", "title", "date_start_str", "date_end_str", "cv_role", "is_seed", "view_on_site_link"]
    list_editable = ["cv_role", "is_seed"]
    list_filter = ["cv_role", "is_seed", "label_dir"]
    fieldsets = [
        ("Identity", {"fields": ["slug", "short", "label_dir", "title", "subtitle"]}),
        ("Position on the plate", {"fields": ["x", "y", "route_to"]}),
        ("Dates & location", {"fields": ["date_start", "date_end", "geo"]}),
        ("Content", {"fields": ["summary", "highlights", "stack", "links"]}),
        ("CV placement", {
            "fields": ["cv_role"],
            "description": "Tag as CV — Experience or CV — Education to place it on /cv/.",
        }),
        ("Provenance", {"fields": ["is_seed"]}),
    ]

    def save_model(self, request, obj, form, change):
        obj.category = "experience"
        obj.is_port = False
        super().save_model(request, obj, form, change)


@admin.register(ProjectNode)
class ProjectNodeAdmin(_BaseNodeAdmin):
    form = ProjectNodeForm
    list_display = ["short", "title", "date_start_str", "date_end_str", "cv_role", "is_seed", "view_on_site_link"]
    list_editable = ["cv_role", "is_seed"]
    list_filter = ["cv_role", "is_seed", "label_dir"]
    fieldsets = [
        ("Identity", {"fields": ["slug", "short", "label_dir", "title", "subtitle"]}),
        ("Position on the plate", {"fields": ["x", "y", "route_to"]}),
        ("Dates", {"fields": ["date_start", "date_end", "geo"]}),
        ("Project details", {"fields": ["summary", "highlights", "stack", "links"]}),
        ("CV placement", {"fields": ["cv_role"]}),
        ("Provenance", {"fields": ["is_seed"]}),
    ]

    def save_model(self, request, obj, form, change):
        obj.category = "projects"
        obj.is_port = False
        super().save_model(request, obj, form, change)


@admin.register(WritingNode)
class WritingNodeAdmin(_BaseNodeAdmin):
    form = WritingNodeForm
    inlines = [EssayInline]
    list_display = ["short", "title", "date_start_str", "reading_time_display", "has_essay", "cv_role", "is_seed", "view_on_site_link"]
    list_editable = ["cv_role", "is_seed"]
    list_filter = ["cv_role", "is_seed", "label_dir"]
    fieldsets = [
        ("Identity", {"fields": ["slug", "short", "label_dir", "title", "subtitle"]}),
        ("Position on the plate", {"fields": ["x", "y", "route_to"]}),
        ("Dates", {"fields": ["date_start", "date_end", "geo"]}),
        ("Summary & metadata", {"fields": ["summary", "highlights", "stack", "links"]}),
        ("CV placement", {"fields": ["cv_role"]}),
        ("Provenance", {"fields": ["is_seed"]}),
    ]

    @admin.display(boolean=True, description="essay?")
    def has_essay(self, obj):
        return hasattr(obj, "essay")

    @admin.display(description="read time")
    def reading_time_display(self, obj):
        essay = getattr(obj, "essay", None)
        return f"{reading_time(essay.body)} min" if essay else "—"

    def save_model(self, request, obj, form, change):
        obj.category = "writing"
        obj.is_port = False
        super().save_model(request, obj, form, change)


@admin.register(InterestNode)
class InterestNodeAdmin(_BaseNodeAdmin):
    list_display = ["short", "title", "date_start_str", "date_end_str", "cv_role", "is_seed", "view_on_site_link"]
    list_editable = ["cv_role", "is_seed"]
    list_filter = ["cv_role", "is_seed", "label_dir"]
    fieldsets = [
        ("Identity", {"fields": ["slug", "short", "label_dir", "title", "subtitle"]}),
        ("Position on the plate", {"fields": ["x", "y", "route_to"]}),
        ("Dates & location", {"fields": ["date_start", "date_end", "geo"]}),
        ("Content", {"fields": ["summary", "highlights", "stack", "links"]}),
        ("CV placement", {"fields": ["cv_role"]}),
        ("Provenance", {"fields": ["is_seed"]}),
    ]

    def save_model(self, request, obj, form, change):
        obj.category = "interests"
        obj.is_port = False
        super().save_model(request, obj, form, change)


@admin.register(PortNode)
class PortNodeAdmin(_BaseNodeAdmin):
    list_display = ["short", "category", "subtitle", "primary_url", "is_seed", "view_on_site_link"]
    list_editable = ["category", "is_seed"]
    list_filter = ["category", "is_seed", "label_dir"]
    fieldsets = [
        ("Identity", {"fields": ["slug", "category", "short", "label_dir", "title", "subtitle"]}),
        ("Position on the plate", {
            "fields": ["x", "y"],
            "description": "Ports render with dashed rings and automatically route to the basecamp node.",
        }),
        ("Dates", {"fields": ["date_start", "date_end"]}),
        ("Content & URL", {"fields": ["summary", "highlights", "links"]}),
        ("Provenance", {"fields": ["is_seed"]}),
    ]

    @admin.display(description="url")
    def primary_url(self, obj):
        if obj.links and isinstance(obj.links, list) and isinstance(obj.links[0], dict):
            url = obj.links[0].get("url", "")
            label = obj.links[0].get("label", url)
            if url:
                return format_html('<a href="{}" target="_blank" rel="noopener">{}</a>', url, label)
        return "—"

    def save_model(self, request, obj, form, change):
        obj.is_port = True
        obj.route_to = None
        super().save_model(request, obj, form, change)


# ---- Combined view of all map nodes ----------------------------------------

@admin.register(Node)
class NodeAdmin(_BaseNodeAdmin):
    list_display = ["short", "category", "title", "date_start_str", "date_end_str",
                    "is_port", "is_seed", "cv_role", "view_on_site_link"]
    list_filter = ["category", "is_port", "is_seed", "cv_role", "label_dir"]
    inlines = [EssayInline]
    fieldsets = [
        ("Identity", {"fields": ["slug", "category", "short", "label_dir", "title", "subtitle"]}),
        ("Position on the plate", {"fields": ["x", "y", "is_port", "route_to"]}),
        ("Dates", {"fields": ["date_start", "date_end", "geo"]}),
        ("Content", {"fields": ["summary", "highlights", "stack", "links"]}),
        ("CV placement", {
            "fields": ["cv_role"],
            "description": "Where this node appears on the CV; sections are built from "
                           "this tag and ordered by start date (blank = not listed).",
        }),
        ("Provenance", {"fields": ["is_seed"]}),
    ]
