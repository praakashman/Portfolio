"""Seed content — the single source of truth for the portfolio's starting content.

Pure data: no ORM access and no command logic. Facts fixed by the CV (name,
location, TU BSc CSIT, Dursikshya internship, DataCamp fellowship, core skills,
four profiles) match the CV exactly. Nodes flagged `is_seed` are owner-editable
seed content derived from those documented skills — replace their details with
real CV entries as they become known. The `seed_data` command creates any of
these rows that are missing; existing rows (and admin edits) are never touched.
"""
from datetime import date


def ym(s):
    y, m = s.split("-")
    return date(int(y), int(m), 1)


META = {
    "name": "Prakashman Singh Thakuri",
    "tagline": "Python, Data & CS @ TU Kathmandu",
    "location": "Kalanki, Kathmandu, Nepal",
    "email": "prakashman@example.com",  # PLACEHOLDER — set the real address from the CV
    "updated": "December 2025",
    "links": [
        {"label": "GitHub", "handle": "@praakashman", "url": "https://github.com/praakashman"},
        {"label": "LinkedIn", "handle": "in/prakashman", "url": "https://linkedin.com/in/prakashman"},
        {"label": "Medium", "handle": "@prakashman", "url": "https://medium.com/@prakashman"},
        {"label": "X", "handle": "@praakashman", "url": "https://x.com/praakashman"},
    ],
    "about_html": (
        "<p><strong>Data currency.</strong> Content is compiled from the owner’s CV and is current to "
        "<span id=\"dataCurrency\">{updated}</span>. Education and experience facts (Tribhuvan University BSc CSIT, "
        "Dursikshya Education Network internship, DataCamp fellowship, Python/Django/EDA/SQL practice) match the CV "
        "exactly; the remaining practice and writing entries are owner-editable seed content — every section of this "
        "site is stored in the database and maintained through the Django admin.</p>"
    ),
    "summary_html": (
        "<p style=\"font-size:.92rem;line-height:1.65\">Software engineer rooted in Python, Django and data practice. "
        "Currently reading for a BSc CSIT at Tribhuvan University while building applied skills through a Dursikshya "
        "Education Network internship and a year-long DataCamp fellowship — exploratory data analysis, SQL and Django "
        "field notes documented as a running atlas of practice.</p>"
    ),
    "skills_line": "<p style=\"font-size:.9rem\">Python · Django · Data Science · Exploratory Data Analysis · SQL · APIs</p>",
    "interests_line": "<p style=\"font-size:.9rem\">Data science · education technology · open source · the Nepali Python &amp; Django community.</p>",
}

ERAS = [
    ("2023-01", "2023-05", "Foundation year — before TU"),
    ("2023-06", "2024-10", "BSc CSIT · Tribhuvan University"),
    ("2024-11", "2025-02", "Python Developer Intern · Dursikshya"),
    ("2025-03", "2025-12", "DataCamp Fellowship · data studies"),
    ("2026-01", "2026-12", "BSc CSIT ongoing — building & writing"),
]

# Where each node appears on the CV ("" = not listed). The CV builders —
# server-rendered /cv/ and the in-page CV view — group by this role, so new
# nodes show up automatically once tagged.
CV_ROLES = {
    "tu-bsc-csit": "education",
    "dursikshya-internship": "experience",
    "datacamp-fellowship": "experience",
    "proj-eda-notebooks": "practice",
    "proj-sql-workbook": "practice",
    "proj-django-service": "practice",
    "proj-nyayak": "practice",
    "w-django-lifecycle": "practice",
    "w-eda-questions": "practice",
    "w-sql-joins": "practice",
    "w-api-edges": "practice",
}

NODES = [
    dict(slug="tu-bsc-csit", category="experience", short="BSc CSIT · TU", label_dir="s",
         title="BSc CSIT — Tribhuvan University",
         subtitle="Institute of Science & Technology · Kirtipur, Kathmandu",
         x=1215, y=755, start="2023-06", end=None,
         summary=("Undergraduate degree in Computer Science & Information Technology at Tribhuvan University "
                  "(Kirtipur campus). The program spans programming fundamentals, data structures, DBMS, "
                  "statistics and numerical methods — the terrain this whole atlas is mapped from."),
         highlights=["Core coursework terrain: C, Java, SQL, data structures & DBMS",
                     "Computer Science & Information Technology — coursework across C, Java, SQL, data structures and DBMS",
                     "CPSS — as listed on the source CV",
                     "Campus base at Kirtipur, Kathmandu",
                     "Ongoing — degree in progress"],
         stack=["C", "Java", "SQL", "Web Technologies"], links=[], route_to="dursikshya-internship",
         geo="27.68°N · 85.26°E", is_port=False, is_seed=True),
    dict(slug="dursikshya-internship", category="experience", short="Dursikshya intern", label_dir="ne",
         title="Python Developer Intern",
         subtitle="Dursikshya Education Network · Kathmandu",
         x=1285, y=735, start="2024-11", end="2025-02",
         summary=("Python Developer Intern at Dursikshya Education Network, an education-focused organization "
                  "in Kathmandu. Three months of turning coursework habits into professional ones: writing "
                  "production-minded Python, reading other people’s code, and shipping small tools inside a "
                  "real team’s workflow."),
         highlights=["Applied Python fundamentals to practical build tasks",
                     "Worked inside a professional development workflow",
                     "Bridged BSc CSIT coursework with industry practice"],
         stack=["Python", "Git"], links=[], route_to="datacamp-fellowship", geo="", is_port=False, is_seed=True),
    dict(slug="datacamp-fellowship", category="experience", short="DataCamp fellowship", label_dir="e",
         title="DataCamp Fellowship",
         subtitle="Remote · cohort 2025",
         x=1500, y=745, start="2025-01", end="2025-12",
         summary=("A year-long DataCamp fellowship — structured study across Python, SQL and data-science "
                  "fundamentals. It set the practice cadence for 2025: courses by week, notebooks by weekend, "
                  "and every new skill routed straight into the EDA field studies mapped nearby."),
         highlights=["Structured track across Python, SQL & statistics",
                     "A full year of steady practice cadence",
                     "Skills routed into the EDA field-studies notebooks"],
         stack=["Python", "SQL", "Statistics"],
         links=[{"label": "DataCamp", "url": "https://www.datacamp.com"}],
         route_to=None, geo="", is_port=False, is_seed=True),
    dict(slug="proj-eda-notebooks", category="projects", short="EDA field studies", label_dir="s",
         title="EDA Field Studies",
         subtitle="Exploratory data analysis, notebook by notebook",
         x=1105, y=880, start="2024-03", end="2024-10",
         summary=("A running series of exploratory data analysis notebooks: profile a dataset end to end, map "
                  "its missingness, test its distributions, and finish every study with a short write-up that "
                  "turns the charts into decisions."),
         highlights=["Profiling workflow: shape → missingness → distributions → correlations",
                     "Every study ends in a written decision, not just plots",
                     "Feeds directly from the DataCamp fellowship practice"],
         stack=["Python", "pandas", "NumPy", "Matplotlib"], links=[],
         route_to="proj-sql-workbook", geo="", is_port=False, is_seed=True),
    dict(slug="proj-sql-workbook", category="projects", short="SQL workbook", label_dir="w",
         title="SQL Query Workbook",
         subtitle="Worked exercises, rewritten for clarity",
         x=1030, y=745, start="2024-01", end="2024-06",
         summary=("Worked exercises in SQL — from plain SELECTs through joins, aggregates and window "
                  "functions. Each query is rewritten at least twice: once for correctness, once so the next "
                  "reader can follow the reasoning."),
         highlights=["Join patterns and the fan-out trap, worked by hand",
                     "Aggregates and window functions, exercised weekly",
                     "Queries kept in a versioned workbook"],
         stack=["SQL", "PostgreSQL"], links=[], route_to=None, geo="", is_port=False, is_seed=True),
    dict(slug="proj-django-service", category="projects", short="Django service", label_dir="s",
         title="Django Practice Service",
         subtitle="One small service, the whole request lifecycle",
         x=1340, y=865, start="2025-03", end="2025-08",
         summary=("A small Django practice service built to internalize the framework’s request lifecycle end "
                  "to end: models and migrations, views and templates, forms and validation, and the admin as "
                  "a free back office."),
         highlights=["Models, migrations and the ORM’s query habits",
                     "Views, templates, forms and validation in one loop",
                     "Exercised with real requests against a local stack"],
         stack=["Python", "Django", "SQLite"], links=[], route_to=None, geo="", is_port=False, is_seed=True),
    dict(slug="proj-nyayak", category="projects", short="Nyayak", label_dir="e",
         title="Nyayak",
         subtitle="Digital legal navigation platform for Nepal",
         x=1375, y=795, start="2025-12", end=None,
         summary=("Nyayak is a digital legal navigation platform built for Nepal. It combines AI-powered legal "
                  "guidance, lawyer discovery, and legal resource exploration into a single experience for "
                  "citizens and legal professionals."),
         highlights=["AI-powered legal guidance tailored to Nepal",
                     "Lawyer discovery for citizens seeking legal help",
                     "Legal resource exploration in one unified experience"],
         stack=["AI", "Legal Tech", "Web App"],
         links=[{"label": "nyayak.vercel.app", "url": "https://nyayak.vercel.app"}],
         route_to=None, geo="", is_port=False, is_seed=False),
    dict(slug="w-django-lifecycle", category="writing", short="Django request", label_dir="ne",
         title="The Django Request, Drawn by Hand",
         subtitle="Field note · frameworks",
         x=1425, y=695, start="2025-04", end=None,
         summary=("Tracing one request from browser to rendered template — the whole framework reduced to a "
                  "corridor, a switchboard and a bill the ORM sends to the database."),
         highlights=["Middleware, URLconf and views, in walking order",
                     "Where the ORM does (and doesn’t) save you",
                     "Reading time and map cross-links included"],
         stack=["Python", "Django"], links=[], route_to=None, geo="", is_port=False, is_seed=True),
    dict(slug="w-eda-questions", category="writing", short="EDA questions", label_dir="n",
         title="EDA: Asking Better Questions of a Dataset",
         subtitle="Field note · data science",
         x=1130, y=640, start="2025-07", end=None,
         summary=("Good exploratory analysis is less about plotting everything and more about interrogating a "
                  "few things well: profile first, treat missingness as a message, and end at a decision."),
         highlights=["Profile before you plot",
                     "Missingness is a message, not noise",
                     "From chart to decision"],
         stack=["Python", "pandas", "EDA"], links=[], route_to=None, geo="", is_port=False, is_seed=True),
    dict(slug="w-sql-joins", category="writing", short="SQL joins", label_dir="n",
         title="Joins, Joined Up: A SQL Field Note",
         subtitle="Field note · databases",
         x=1200, y=560, start="2024-09", end=None,
         summary=("Inner, left, and the rows that quietly vanish; aggregates after joins and the fan-out trap; "
                  "rewriting queries until the next reader can walk them alone."),
         highlights=["Which rows survive each join, drawn as trails",
                     "The fan-out trap behind every post-join COUNT",
                     "A rewrite checklist that reads like a route"],
         stack=["SQL", "PostgreSQL"], links=[], route_to=None, geo="", is_port=False, is_seed=True),
    dict(slug="w-api-edges", category="writing", short="API edges", label_dir="ne",
         title="APIs: Designing the Edges",
         subtitle="Field note · web engineering",
         x=1355, y=580, start="2025-10", end=None,
         summary=("An API is a border post: resources before verbs, errors as part of the contract, and "
                  "versioning as a promise you make to every client you will never meet."),
         highlights=["Resources before verbs",
                     "Errors are part of the contract",
                     "Versioning is a promise"],
         stack=["HTTP", "REST", "Django"], links=[], route_to=None, geo="", is_port=False, is_seed=True),
    dict(slug="basecamp-kalanki", category="interests", short="Basecamp · Kalanki", label_dir="e",
         title="Basecamp — Kalanki, Kathmandu",
         subtitle="Home ground & the interests that grow here",
         x=1252, y=722, start="2023-06", end=None,
         summary=("Home ground in west Kathmandu — where the day starts before it fans out across the valley: "
                  "lectures at Tribhuvan University, notebooks of data, late-night Django reads. This node is "
                  "the atlas’ fixed point; everything else is measured from here."),
         highlights=["Curious about: data science, education technology, open source",
                     "Grounded in: Python & BSc CSIT coursework at TU",
                     "Watched closely: the Nepali Python & Django community"],
         stack=["Python", "Data Science", "Open Source"],
         links=[{"label": "Kalanki, Kathmandu",
                 "url": "https://www.openstreetmap.org/search?query=Kalanki%2C%20Kathmandu"}],
         route_to=None, geo="27.69°N · 85.28°E", is_port=False, is_seed=True),
    dict(slug="port-github", category="projects", short="GitHub", label_dir="s",
         title="Port — GitHub",
         subtitle="@praakashman · code, practice repos, notebooks",
         x=640, y=980, start="2024-01", end=None,
         summary=("The code harbor: practice repositories, EDA notebooks and Django builds land here first. "
                  "Every project node on this plate keeps its cargo at this port."),
         highlights=["Practice repos and notebook archives",
                     "Commit history as a sailing log"],
         stack=[],
         links=[{"label": "github.com/praakashman", "url": "https://github.com/praakashman"}],
         route_to=None, geo="", is_port=True, is_seed=True),
    dict(slug="port-linkedin", category="experience", short="LinkedIn", label_dir="n",
         title="Port — LinkedIn",
         subtitle="in/prakashman · the professional log",
         x=1740, y=600, start="2024-01", end=None,
         summary=("The formal logbook: the same experience and education mapped on this plate, recorded in "
                  "the register recruiters read."),
         highlights=["Experience & education record",
                     "Open to opportunities"],
         stack=[],
         links=[{"label": "linkedin.com/in/prakashman", "url": "https://linkedin.com/in/prakashman"}],
         route_to=None, geo="", is_port=True, is_seed=True),
    dict(slug="port-medium", category="writing", short="Medium", label_dir="s",
         title="Port — Medium",
         subtitle="@prakashman · essays & field notes",
         x=1620, y=1050, start="2024-01", end=None,
         summary=("The writing pier: longer versions of the field notes on this plate — Django, EDA, SQL, "
                  "APIs — shipped when they are worth reading."),
         highlights=["Essays on Python, Django, data practice"],
         stack=[],
         links=[{"label": "medium.com/@prakashman", "url": "https://medium.com/@prakashman"}],
         route_to=None, geo="", is_port=True, is_seed=True),
    dict(slug="port-x", category="interests", short="X", label_dir="e",
         title="Port — X",
         subtitle="@praakashman · signal & chatter",
         x=700, y=520, start="2024-01", end=None,
         summary=("The signal station: short transmissions — what is being learned, broken, rebuilt — plus "
                  "the interests that don’t fit anywhere else yet."),
         highlights=["Short notes from the workbench"],
         stack=[],
         links=[{"label": "x.com/praakashman", "url": "https://x.com/praakashman"}],
         route_to=None, geo="", is_port=True, is_seed=True),
]

ESSAYS = {
    "w-django-lifecycle": {
        "related": ["proj-django-service", "w-api-edges"],
        "body": (
            "<p>A request lands. Before any of “your” code runs, it walks a corridor of middleware — security "
            "checks, sessions, CSRF — each one a checkpoint that can wave it through, turn it back, or stamp it "
            "short. Draw the corridor on paper once and Django stops feeling like magic.</p>"
            "<h3>Middleware is a hallway</h3>"
            "<p>Middleware runs top-down on the way in and bottom-up on the way out. The order in "
            "<code>MIDDLEWARE</code> is not decoration: a response object must exist by the time a later "
            "middleware tries to decorate it, and a short-circuit at the top of the hallway means the view never "
            "sees daylight. When something weird happens — a redirect you did not write, a session that vanishes "
            "— walk the hallway again.</p>"
            "<h3>The URLconf as a switchboard</h3>"
            "<p>The resolver reads the path and matches it against your <code>urls.py</code> patterns, "
            "most-specific first. A good switchboard is boring: flat, ordered, with names on every wire "
            "(<code>name=</code>), so <code>reverse()</code> can find its way home. If a project needs clever "
            "path logic, that logic wants to be a view problem, not a routing problem.</p>"
            "<h3>What the ORM is really asking</h3>"
            "<p>A view returns a response; the ORM pays for it. Every template loop over a queryset is a bill "
            "sent to the database, and lazy querysets are credit — comfortable until the statement lands. "
            "<code>select_related</code> for foreign keys, <code>prefetch_related</code> for many-to-many, and "
            "print <code>str(queryset.query)</code> once a week to keep the bill honest.</p>"
            "<p>The whole loop — corridor, switchboard, bill, template — fits on one sheet of paper. Draw it "
            "once; debug faster forever.</p>"
        ),
    },
    "w-eda-questions": {
        "related": ["proj-eda-notebooks", "w-sql-joins"],
        "body": (
            "<p>Exploratory data analysis fails politely: you get charts, and the charts get ignored. The fix "
            "is not more plots — it is better questions, asked in the right order.</p>"
            "<h3>Profile before you plot</h3>"
            "<p>Shape first: rows, columns, dtypes, duplicates. Then a per-column profile — counts, uniques, "
            "ranges — before a single histogram. Profiling is cheap and it frames every later chart: a “sale "
            "amount” that includes negatives and a 10-digit outlier is not a visualization problem.</p>"
            "<h3>Missingness is a message</h3>"
            "<p>Gaps in data are rarely random. A blank salary column might mean “not disclosed” for senior "
            "roles only; empty survey rows might be a broken form section. Map <em>where</em> values are "
            "missing, not just <em>how many</em> — a missingness matrix clustered by row tells you which "
            "subsystem failed, and whether dropping rows would silently delete a population.</p>"
            "<h3>From chart to decision</h3>"
            "<p>Every study ends with a written paragraph: what was asked, what was seen, what will be done. "
            "“The distribution is bimodal” is an observation; “we should log-transform and re-run the model” is "
            "a decision. If a notebook cannot end in a decision, it was a tour, not a study — which is fine, as "
            "long as you label it honestly.</p>"
            "<p>EDA, done this way, is cartography: you survey the terrain, mark the swamps, and hand the next "
            "traveler a map instead of a photo album.</p>"
        ),
    },
    "w-sql-joins": {
        "related": ["proj-sql-workbook", "w-eda-questions"],
        "body": (
            "<p>Joins are the first place SQL stops feeling like algebra and starts feeling like geography: "
            "which rows survive, and where do they disappear?</p>"
            "<h3>Inner, left, and the missing rows</h3>"
            "<p>An <code>INNER JOIN</code> keeps only the pairs that meet in the middle — customers with orders, "
            "orders with shipments. A <code>LEFT JOIN</code> keeps every row on the left and lets the right "
            "side be empty; the unshipped orders live exactly there, in the NULLs. The classic reporting bug is "
            "writing an inner join when the question needed the left side intact, then wondering where a region "
            "went.</p>"
            "<h3>Aggregates after joins: the fan-out trap</h3>"
            "<p>Join a customers table to orders and count — the customer with ten orders is counted ten times. "
            "Any aggregate after a join inherits the join’s grain. Count <code>DISTINCT</code> keys, aggregate "
            "the many-side first in a subquery, or keep the fan-out and let it be meaningful. Writing "
            "<code>COUNT(*)</code> against a joined table without asking “counted at what grain?” is how "
            "dashboards quietly lie.</p>"
            "<h3>Rewrite until it reads</h3>"
            "<p>A query that works is a draft. Rewrite it so the intent is on the surface: CTEs named like "
            "paragraphs, one logical step per line of thought, comments only where the join is genuinely "
            "surprising. The workbook rule: the next reader should walk the query alone, without a guide.</p>"
        ),
    },
    "w-api-edges": {
        "related": ["proj-django-service", "w-django-lifecycle"],
        "body": (
            "<p>An API is a border post between two codebases that will never share a deploy. Everything "
            "annoying about APIs — versioning, errors, breaking changes — comes from that single fact: you are "
            "designing for people you will never meet.</p>"
            "<h3>Resources before verbs</h3>"
            "<p>Design the nouns first. <code>GET /students/42/progress</code> reads like a sentence about a "
            "thing; <code>getStudentProgressData</code> reads like a function call wearing a URL costume. When "
            "an endpoint starts accenting with <code>do</code> or <code>perform</code>, the real resource is "
            "hiding underneath — find it.</p>"
            "<h3>Errors are part of the contract</h3>"
            "<p>A 500 with a stack trace is not an error response; it is an accident report. Clients need "
            "machine-readable codes (<code>invalid_email</code>, <code>rate_limited</code>), a human message, "
            "and the right status: 400 when they sent nonsense, 401 when credentials are missing, 429 when they "
            "must slow down, 200 only when the thing they asked for actually happened. An API that lies in its "
            "status codes teaches every client to distrust it.</p>"
            "<h3>Versioning is a promise</h3>"
            "<p>Removing a field is a wall built across a road other people drive on. Version from day one — "
            "URL or header, pick one — and deprecate loudly: responses that announce their own sunset, "
            "changelogs that say what changed and when. The polite border post publishes its rules before it "
            "closes a lane.</p>"
        ),
    },
}
