"""Database models for every section of the site.

Each section of the portfolio is backed by a real model and is editable in
the Django admin, so the owner can update the map, the timeline eras, the
writing notes and the site meta without touching code.
"""
from django.db import models

CATEGORY_CHOICES = [
    ("experience", "Experience"),
    ("projects", "Projects"),
    ("writing", "Writing"),
    ("interests", "Interests"),
]

LABEL_DIRS = [("n", "north"), ("s", "south"), ("e", "east"), ("w", "west"), ("ne", "northeast"), ("nw", "northwest")]


class SiteMeta(models.Model):
    """Single-row model holding the identity block (header card, contact email,
    data-currency date and the Elsewhere links). Editable in the admin."""

    name = models.CharField(max_length=120, default="Prakashman Singh Thakuri")
    tagline = models.CharField(max_length=160, default="Python, Data & CS @ TU Kathmandu")
    location = models.CharField(max_length=160, default="Kalanki, Kathmandu, Nepal")
    email = models.EmailField(default="prakashman@example.com",
                              help_text="Shown by the 'copy email' action and used as the form recipient.")
    updated = models.CharField(max_length=40, default="December 2025",
                               help_text="Data-currency date shown in the About dialog and CV.")
    links = models.JSONField(default=list, blank=True,
                             help_text='List of {"label","handle","url"} — the Elsewhere menu.')
    about_html = models.TextField(
        blank=True,
        help_text="About dialog paragraph (HTML). Use {updated} — it is replaced by the data-currency date above.")
    summary_html = models.TextField(blank=True, help_text="CV 'Summary' section (HTML).")
    skills_line = models.TextField(blank=True, help_text="CV 'Skills' section (HTML).")
    interests_line = models.TextField(blank=True, help_text="CV 'Interests' section (HTML).")

    class Meta:
        verbose_name = verbose_name_plural = "site meta"

    def save(self, *args, **kwargs):
        self.pk = 1  # enforce singleton
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj = cls.objects.first()
        if obj is None:
            obj = cls()
            obj.save()
        return obj

    def __str__(self):
        return f"Site meta — {self.name}"


class Era(models.Model):
    """A band on the timeline scrubber readout (e.g. 'BSc CSIT · Tribhuvan University')."""

    from_ym = models.DateField(help_text="First month of the era (use day 1 of the month).")
    to_ym = models.DateField(help_text="Last month of the era (use day 1 of the month).")
    label = models.CharField(max_length=160)

    class Meta:
        ordering = ["from_ym"]
        verbose_name = verbose_name_plural = "timeline eras"

    def ym(self, d):
        return f"{d.year}-{d.month:02d}"

    @property
    def from_str(self):
        return self.ym(self.from_ym)

    @property
    def to_str(self):
        return self.ym(self.to_ym)

    def __str__(self):
        return f"{self.label} ({self.from_str}→{self.to_str})"


class Node(models.Model):
    """A marker on the map: experience, project, writing or interests node.

    Date fields use DateField with day=1 to represent calendar months; the
    API layer renders them as 'YYYY-MM' strings for the map engine.
    """

    slug = models.SlugField(max_length=60, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    short = models.CharField(max_length=60, help_text="Short label shown on the map marker.")
    label_dir = models.CharField(max_length=2, choices=LABEL_DIRS, default="n",
                                 help_text="Which side of the pin the label sits on (avoid overlaps).")
    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=200, blank=True)
    x = models.PositiveSmallIntegerField(help_text="Map plate X (plate is 2400×1600).")
    y = models.PositiveSmallIntegerField(help_text="Map plate Y (plate is 2400×1600).")
    date_start = models.DateField(help_text="Start month (day 1).")
    date_end = models.DateField(null=True, blank=True, help_text="End month (day 1); empty = ongoing/present.")
    summary = models.TextField()
    highlights = models.JSONField(default=list, blank=True, help_text="Bullet list for the inspector drawer.")
    stack = models.JSONField(default=list, blank=True, help_text="Tags for 'Terrain & tools'.")
    links = models.JSONField(default=list, blank=True, help_text='List of {"label","url"}.')
    geo = models.CharField(max_length=60, blank=True, help_text="Optional lat/long string shown next to dates.")
    is_port = models.BooleanField(default=False, help_text="Ports render with dashed rings and route to basecamp.")
    route_to = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="inbound")
    CV_ROLES = [
        ("", "Not on the CV"),
        ("experience", "CV — Experience"),
        ("education", "CV — Education"),
        ("practice", "CV — Selected practice & writing"),
    ]
    cv_role = models.CharField(max_length=12, choices=CV_ROLES, blank=True,
                               help_text="Where this node appears on the CV (grouped by role, ordered by start date).")
    is_seed = models.BooleanField(default=True, help_text="Seed content derived from documented skills — replace with CV facts.")

    class Meta:
        ordering = ["pk"]
        verbose_name = verbose_name_plural = "map nodes"

    @property
    def date_start_str(self):
        return f"{self.date_start.year}-{self.date_start.month:02d}"

    @property
    def date_end_str(self):
        return f"{self.date_end.year}-{self.date_end.month:02d}" if self.date_end else None

    def __str__(self):
        return f"{self.short} ({self.category})"


class Essay(models.Model):
    """Full text of a writing node — rendered into the inspector drawer.

    body is HTML (paragraphs + <h3> section headings); the reading time is
    computed from it. related lists node slugs cross-linked on the map.
    """

    node = models.OneToOneField(Node, on_delete=models.CASCADE, related_name="essay", limit_choices_to={"category": "writing"})
    body = models.TextField(help_text="HTML. Use <p> and <h3>; h3 headings become the drawer's mini table of contents.")
    related = models.JSONField(default=list, blank=True, help_text="List of node slugs shown as 'Related on the map'.")

    class Meta:
        verbose_name = verbose_name_plural = "essay bodies (writing nodes)"

    def __str__(self):
        return f"Essay — {self.node.slug}"


# ---- Proxy models: dedicated admin sections for every frontend sector ------
# Using proxy models gives each portfolio sector its own first-class section
# in Django Admin without duplicating tables or changing the API/schema.

class _SectorManager(models.Manager):
    def __init__(self, **filters):
        super().__init__()
        self._filters = filters

    def get_queryset(self):
        return super().get_queryset().filter(**self._filters)


class ExperienceNode(Node):
    """Experience & education entries shown on the map, timeline rails, and CV."""

    objects = _SectorManager(category="experience", is_port=False)

    class Meta:
        proxy = True
        verbose_name = "experience entry"
        verbose_name_plural = "experience"

    def save(self, *args, **kwargs):
        self.category = "experience"
        self.is_port = False
        super().save(*args, **kwargs)


class ProjectNode(Node):
    """Project entries shown on the map and Projects layer."""

    objects = _SectorManager(category="projects", is_port=False)

    class Meta:
        proxy = True
        verbose_name = "project"
        verbose_name_plural = "projects"

    def save(self, *args, **kwargs):
        self.category = "projects"
        self.is_port = False
        super().save(*args, **kwargs)


class WritingNode(Node):
    """Writing / field-note entries with inline full essay body."""

    objects = _SectorManager(category="writing", is_port=False)

    class Meta:
        proxy = True
        verbose_name = "writing entry"
        verbose_name_plural = "writing"

    def save(self, *args, **kwargs):
        self.category = "writing"
        self.is_port = False
        super().save(*args, **kwargs)


class InterestNode(Node):
    """Interests / basecamp entries shown on the map and Interests layer."""

    objects = _SectorManager(category="interests", is_port=False)

    class Meta:
        proxy = True
        verbose_name = "interest"
        verbose_name_plural = "interests"

    def save(self, *args, **kwargs):
        self.category = "interests"
        self.is_port = False
        super().save(*args, **kwargs)


class PortNode(Node):
    """External profile port pins on the map (GitHub, LinkedIn, Medium, X, etc.)."""

    objects = _SectorManager(is_port=True)

    class Meta:
        proxy = True
        verbose_name = "external port"
        verbose_name_plural = "external ports (map pins)"

    def save(self, *args, **kwargs):
        self.is_port = True
        super().save(*args, **kwargs)
