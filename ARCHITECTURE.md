# Architecture

The project is a deliberately layered Django application: every module has one
working sector, dependencies point one way only, and nothing content-bearing
is hardcoded anywhere. The map below shows who may import whom.

```
                          ┌────────────────────────────────────────────┐
                          │                HTTP layer                  │
   urls.py ──────────────▶│  atlas/views.py     atlas/api.py           │
                          │  contact/views.py                          │
                          └───────────────┬────────────────────────────┘
                                          │ calls
                          ┌───────────────▼────────────────────────────┐
                          │              service layer                 │
                          │  atlas/services.py                         │
                          │  contact/services.py                       │
                          └───────────────┬────────────────────────────┘
                                          │ reads
                          ┌───────────────▼────────────────────────────┐
                          │               model layer                  │
                          │  atlas/models.py    contact/models.py      │
                          └───────────────▲────────────────────────────┘
                                          │ shapes
                          ┌───────────────┴────────────────────────────┐
                          │             serializer layer               │
                          │  atlas/serializers.py                      │
                          │  contact/forms.py  (validation contract)   │
                          └────────────────────────────────────────────┘
```

## Layer rules

| Layer | May import | Must never |
| --- | --- | --- |
| views / api | services, serializers, models | contain business rules |
| services | models, serializers | touch `request`/`HttpResponse` |
| serializers / forms | models (types only) | run queries, do I/O |
| models | nothing project-specific | know about HTTP |

## Python sectors

| File | Sector |
| --- | --- |
| `atlas/models.py` | Content rows: Node, Era, Essay, SiteMeta (singleton) |
| `atlas/serializers.py` | Row → payload shaping (`node_payload`, `essay_payload`, `reading_time`, date formatting) |
| `atlas/services.py` | Business logic: `build_bootstrap`, `timeline_bounds`, `timeline_spans`, `about_html`, `cv_sections` |
| `atlas/api.py` | JSON endpoints (read-only integration surface) |
| `atlas/views.py` | HTML pages (home, node record, CV) + SEO endpoints |
| `atlas/urls.py` | Route table (thin) |
| `atlas/admin.py` | Admin registration grouped by working sector |
| `atlas/seed_content.py` | Pure data: the seed content set (no ORM) |
| `atlas/management/commands/seed_data.py` | Create-if-missing bootstrap; never overwrites admin edits |
| `atlas/tests/` | Suites by sector: seed, serializers, services, page views, API, integration |
| `contact/forms.py` | Declarative validation mirroring the client rules |
| `contact/services.py` | IP extraction, sliding-window rate limit, persistence |
| `contact/views.py` | JSON + no-JS dialects of one endpoint |
| `portfolio/settings/` | `base.py` + `dev.py` / `prod.py`, chosen by `DJANGO_ENV` |

## Front-end sectors (ES modules, no build step)

Dependency direction: `state → helpers → (camera, url, feedback) →
(map, timeline, drawer, dialogs, contact, cv) → atlas.js` — acyclic; the two
places that would cycle (drawer/index → node selection) use registered
callbacks instead (`setNodeSelect`, `setNodeOpener`, `setSelectionRenderer`,
`setDrawerOpenAccessor`).

| Module | Sector |
| --- | --- |
| `modules/state.js` | Bootstrap payload, derived timeline range, shared UI state, DOM refs, `parseYm` |
| `modules/helpers.js` | Domain vocabulary: glyphs, categories, date math, formatting |
| `modules/feedback.js` | Toast + clipboard |
| `modules/url.js` | Shareable-URL state sync (categories, node, month, view) |
| `modules/camera.js` | Pan/pinch/zoom/presets; emits `atlas:cam` for overlays |
| `modules/map.js` | Markers, tooltip, route trails, KEY legend |
| `modules/timeline.js` | Scrubber: ticks, rails, era readout, playback |
| `modules/drawer.js` | Inspector drawer: record, essay TOC, cross-links, actions |
| `modules/dialogs.js` | Info dialog (About/Index/Contact), popovers, style/view presets |
| `modules/contact.js` | Client validation, rate pre-filter, CSRF transport |
| `modules/cv.js` | In-page CV, grouped by `cvRole` |
| `atlas.js` | Controller: selection, reset, keyboard, boot sequence |

CSS is split the same way, in cascade order:
`base.css` (tokens/reset/a11y) → `map.css` (stage/markers/routes/tip) →
`chrome.css` (header/KEY/timebar/utils/toast) → `panels.css` (dialogs/drawer/
forms) → `cv.css` → `adaptive.css` (responsive, contrast theme, motion/print).

## Data flow (single source of truth)

1. Every content row lives in SQLite, editable in the Django admin.
2. `atlas.services.build_bootstrap()` composes the whole content set once.
3. The home view embeds it via `json_script` — first paint needs zero extra
   requests — and `atlas/api.py` serves the identical shape for integrations.
4. The engine derives everything from that payload: timeline range from Era
   rows, rails from experience nodes, ports from `port` flags, CV sections
   from `cvRole` tags, header/About/CV prose from SiteMeta.

Editing a row and reloading changes the HTML — guaranteed by the integration
suite (`atlas/tests/test_admin_edits_flow_through.py`) and demonstrated live.

## Environment contract

```
DJANGO_ENV=dev|prod            selects portfolio.settings.{dev,prod}
DJANGO_SECRET_KEY              required in prod (refuses the dev key)
DJANGO_ALLOWED_HOSTS           required in prod
DJANGO_DEBUG / DJANGO_CACHE_URL / DJANGO_STATIC_ROOT / DJANGO_SSL_REDIRECT   prod options
CONTACT_RATE_LIMIT / CONTACT_RATE_WINDOW                                   contact throttle
```
