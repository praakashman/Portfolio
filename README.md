# Cartographic Portfolio — Django Edition

A functional Django implementation of the interactive archival-map portfolio
for **Prakashman Singh Thakuri** (Python, Data & CS @ TU Kathmandu). Every
section of the site is backed by the database and editable in the Django
admin — nothing content-bearing is hardcoded.

## Quickstart

```bash
cd django-portfolio
python -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data            # 15 nodes, 5 eras, 4 essays, site meta
python manage.py createsuperuser      # for /admin/
python manage.py runserver
# → http://127.0.0.1:8000/
```

Demo admin created during development: user `atlas`, password
`atlas-admin-2026` — **change or recreate it before any real deployment**.

## What is functional (section by section)

| Section | Backed by | Notes |
| --- | --- | --- |
| Map nodes (markers, labels, glyphs) | `atlas.Node` | Coordinates, category, label side, ports, routes — all admin-editable |
| Timeline eras (readout bands) | `atlas.Era` | From/to months + label |
| Writing essays (drawer full text, TOC, reading time) | `atlas.Essay` | HTML body; reading time computed server-side |
| Identity header, elsewhere menu, copy-email | `atlas.SiteMeta` | Singleton row incl. contact email, header name/tagline, About dialog text |
| Timeline range, rails & era readout | `atlas.Era` + experience `Node`s | Range, year ticks and rails all derive from DB rows — no constants |
| Contact form | `contact.ContactMessage` | CSRF + server validation + honeypot + per-IP rate limit (429) + DB archive in admin |
| Printable CV | `/cv/` | Server-rendered; sections grouped by each node's `cv_role` tag |
| SEO node pages | `/atlas/nodes/<slug>/` | Server-rendered record per node, cross-linked |
| JSON APIs | `/atlas/api/nodes/`, `/atlas/api/nodes/<slug>/`, `/atlas/api/essays/<slug>/` | Same serializer the page uses |
| SEO plumbing | `/sitemap.xml`, `/robots.txt` | Includes all node pages |

The first paint embeds the whole content set as bootstrap JSON
(`{{ bootstrap_json|json_script }}`), so the map engine renders instantly
with zero extra requests; the APIs exist for integrations and verification.

## Contact API contract (POST /contact/submit/)

- JSON body: `{name, email, topic, message, company_website}`.
- `200 {"ok": true, "message_html": ..., "toast": ...}` — saved to DB.
- `400 {"errors": {field: message}}` — field-level server validation.
- `429 {"detail": ...}` — more than `CONTACT_RATE_LIMIT` (default 3) posts
  per `CONTACT_RATE_WINDOW` (default 600 s) from one IP.
- Honeypot: any non-empty `company_website` pretends success and drops the
  message without saving or counting.
- No-JS fallback: plain form POST redirects to `/contact/thanks/`
  (or renders error/limit notices inline).

## Project layout

One sector per file — see `ARCHITECTURE.md` for the layer diagram and rules.

```
portfolio/
  settings/          base.py + dev.py/prod.py chosen by DJANGO_ENV
  urls.py, wsgi.py
atlas/               content app
  models.py          Node, Era, Essay, SiteMeta
  serializers.py     row → payload shaping
  services.py        bootstrap, timeline bounds/spans, CV grouping
  api.py             JSON endpoints        views.py   HTML pages + SEO
  admin.py           sector-grouped admin  urls.py    route table
  seed_content.py    pure seed data        tests/     suites by sector
  management/commands/seed_data.py        create-if-missing bootstrap
contact/
  models.py          ContactMessage archive
  forms.py           declarative validation   services.py  rate limit + persistence
  views.py           JSON + no-JS dialects    tests/       suites by sector
templates/           base.html, atlas/{home,cv,node_detail}.html, contact/thanks.html
static/atlas/css/    base | map | chrome | panels | cv | adaptive (cascade order)
static/atlas/js/     atlas.js (controller) + modules/ (12 ES modules by sector)
```

## Editing content

All content lives in the admin (`/admin/`) under *Atlas (map content)*:
map nodes, essay bodies, timeline eras, and site meta (name, tagline, email,
elsewhere links, data-currency date, About/CV prose). Nothing content-bearing
is hardcoded in the templates or the JS engine — the engine's timeline range,
year ticks, rails, port routes and CV builder all read the bootstrap payload.
Changes appear on the site immediately; the integration suite
(`atlas/tests/test_admin_edits_flow_through.py`) proves the round-trip: edit a
row → reload → the HTML reflects it, including brand-new nodes (marker + KEY
count + timeline rail appear automatically). Re-running
`python manage.py seed_data` creates only the rows that are missing — it never
overwrites existing rows or your admin edits.

CV grouping: each node's **CV role** field decides where it lands on the CV
(Experience / Education / Selected practice & writing; blank = not listed).
The About dialog text supports a `{updated}` placeholder that is replaced by
the data-currency date.

Nodes flagged **seed** in the admin are content derived from documented
skills rather than CV facts — replace their details with real entries.
The contact email in *Site meta* is a placeholder too.

## Tests

```bash
python manage.py test        # 64 tests across nine suites, split by sector:
                             #   atlas:  seed command, serializers, services,
                             #           page views, JSON API, admin flow-through
                             #   contact: forms, services, JSON contract, no-JS
```

## Deployment notes

- Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`.
- `python manage.py collectstatic` and serve `/static/` via the web server
  or WhiteNoise; run under gunicorn (`portfolio.wsgi`).
- Swap the default LocMemCache for Redis so the contact rate limit works
  across workers.
- The plate is fully self-drawn SVG — no external tiles or requests, so the
  site works offline and nothing third-party is loaded.
