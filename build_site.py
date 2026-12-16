#!/usr/bin/env python3
"""Generate a static website from the catalog data.

Outputs to ./site:
  index.html                    - overview + provider cards
  aws.html gcp.html azure.html oci.html
  vs.html                       - side-by-side comparison
  assets/style.css
  assets/app.js
"""

import html
import shutil
import sys
from collections import Counter, OrderedDict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from build import (  # noqa: E402
    build_catalog,
    build_comparison,
    CATEGORIES,
    PROVIDERS,
    print_problems,
)

SITE = ROOT / "site"
ASSETS = SITE / "assets"

META = {
    "aws": {"label": "AWS", "name": "Amazon Web Services", "color": "#ff9900", "page": "aws.html"},
    "gcp": {"label": "GCP", "name": "Google Cloud", "color": "#4285f4", "page": "gcp.html"},
    "azure": {"label": "Azure", "name": "Microsoft Azure", "color": "#0078d4", "page": "azure.html"},
    "oci": {"label": "OCI", "name": "Oracle Cloud", "color": "#c74634", "page": "oci.html"},
}
ORDER = ["aws", "gcp", "azure", "oci"]

SITE_URL = "https://kiranopatil.github.io/Multi-Cloud-Catalog"
SOCIAL_IMAGE = f"{SITE_URL}/assets/social-preview.png"
PAGE_FILE = {"overview": "", "vs": "vs.html"}
SOCIAL_ALT = (
    "Multi-Cloud Catalog — 722 services across AWS, Google Cloud, Azure and Oracle Cloud"
)

# provider id -> official product catalog URL (kept independent of ORDER)
DOCS = {m.PROVIDER["id"]: m.PROVIDER["docs"] for m in PROVIDERS}

e = html.escape


def nav(active: str) -> str:
    items = [("index.html", "Overview", "overview")]
    for pid in ORDER:
        items.append((META[pid]["page"], META[pid]["label"], pid))
    items.append(("vs.html", "Compare", "vs"))
    out = []
    for href, label, key in items:
        cls = "nav-link active" if key == active else "nav-link"
        out.append(f'<a class="{cls}" href="{href}">{label}</a>')
    return "\n".join(out)


BUILT = datetime.now(timezone.utc)


def build_stamp() -> str:
    return BUILT.strftime("%d %b %Y, %H:%M UTC")


def page(title: str, active: str, body: str, description: str = "", subtitle: str = "") -> str:
    sub = f'<p class="page-sub">{e(subtitle)}</p>' if subtitle else ""
    page_file = PAGE_FILE[active] if active in PAGE_FILE else META.get(active, {}).get("page", "index.html")
    url = f"{SITE_URL}/{page_file}"
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Multi-Cloud Catalog">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SOCIAL_IMAGE}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="{e(SOCIAL_ALT)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{SOCIAL_IMAGE}">
<title>{e(title)}</title>
<link rel="stylesheet" href="assets/style.css">
<script>
try {{
  var t = localStorage.getItem("theme");
  if (!t) t = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", t);
}} catch (err) {{}}
</script>
</head>
<body>
<header class="topbar">
  <div class="wrap bar">
    <a class="brand" href="index.html">
      <span class="dots"><i class="d-aws"></i><i class="d-gcp"></i><i class="d-azure"></i><i class="d-oci"></i></span>
      <span class="brand-txt">Multi-Cloud Catalog</span>
    </a>
    <nav class="nav">{nav(active)}</nav>
    <button class="theme-btn" id="themeBtn" type="button" aria-label="Toggle theme">◐</button>
  </div>
</header>
<main class="wrap">
{subtitle and f'<div class="page-head"><h1>{e(title)}</h1>{sub}</div>' or ''}
{body}
</main>
<footer class="wrap foot">
  <p>Generated {build_stamp()} from <code>multicloud-catalog/data/*.py</code> — edit the data, run <code>python3 build_site.py</code>.</p>
</footer>
<script src="assets/app.js"></script>
</body>
</html>
"""


def status_badge(status: str) -> str:
    return f'<span class="badge b-{status}">{e(status)}</span>'


def provider_body(pid: str, records: list) -> str:
    meta = META[pid]
    rows = [r for r in records if r["provider_id"] == pid]
    cats = OrderedDict()
    for cat in CATEGORIES:
        subset = [r for r in rows if r["category"] == cat]
        if subset:
            cats[cat] = subset

    counts = Counter(r["status"] for r in rows)
    stat_html = " ".join(
        f'<span class="stat-mini"><b>{counts[s]}</b> {s}</span>'
        for s in ("active", "legacy", "deprecated", "retired")
        if counts[s]
    )

    chips = ['<button class="chip on" data-cat="all" type="button">All '
             f'<span class="chip-n">{len(rows)}</span></button>']
    for cat, subset in cats.items():
        chips.append(
            f'<button class="chip" data-cat="{e(cat)}" type="button">{e(cat)} '
            f'<span class="chip-n">{len(subset)}</span></button>'
        )

    sections = []
    for cat, subset in cats.items():
        body_rows = []
        for r in subset:
            also = ""
            if r["also_in"]:
                also = '<span class="also">also in ' + ", ".join(e(x) for x in r["also_in"]) + "</span>"
            search = " ".join([r["service"], r["description"], r["category"], r["note"], " ".join(r["also_in"])]).lower()
            body_rows.append(
                f'<tr class="item" data-status="{e(r["status"])}" data-cat="{e(cat)}" data-text="{e(search)}">'
                f'<td class="c-name"><span class="svc">{e(r["service"])}</span>{also}</td>'
                f'<td class="c-desc">{e(r["description"])}</td>'
                f'<td class="c-status">{status_badge(r["status"])}</td>'
                f'<td class="c-note">{e(r["note"])}</td>'
                "</tr>"
            )
        sections.append(
            f'<section class="cat-group" data-cat="{e(cat)}">'
            f'<h2 class="cat-h">{e(cat)} <span class="cat-n">{len(subset)}</span></h2>'
            '<div class="table-wrap"><table class="tbl">'
            "<thead><tr><th>Service</th><th>What it does</th><th>Status</th><th>Note</th></tr></thead>"
            f"<tbody>{''.join(body_rows)}</tbody></table></div></section>"
        )

    controls = f"""
<div class="toolbar" data-page="provider">
  <input class="search" type="search" placeholder="Search {e(meta['label'])} services…  (press /)" aria-label="Search services">
  <select class="status-sel" aria-label="Filter by status">
    <option value="all">All statuses</option>
    <option value="active">Active only</option>
    <option value="deprecated">Deprecated</option>
    <option value="retired">Retired</option>
    <option value="legacy">Legacy</option>
  </select>
  <span class="result-count" aria-live="polite"></span>
</div>
<div class="chips">{''.join(chips)}</div>
"""

    head = f"""
<div class="provider-hero" style="--pc:{meta['color']}">
  <div>
    <h1><span class="pdot"></span>{e(meta['name'])}</h1>
    <p class="page-sub">{len(rows)} services across {len(cats)} categories. {stat_html}</p>
  </div>
  <a class="ext" href="{e(DOCS[pid])}" target="_blank" rel="noopener">Official catalog ↗</a>
</div>
"""
    return head + controls + "".join(sections)


def provider_page(pid: str, records: list) -> str:
    meta = META[pid]
    rows = [r for r in records if r["provider_id"] == pid]
    cats = {r["category"] for r in rows}
    title = f"{meta['label']} services — Multi-Cloud Catalog"
    description = (
        f"{len(rows)} {meta['label']} services across {len(cats)} categories, "
        "with lifecycle notes and client-side search."
    )
    return page(title, pid, provider_body(pid, records), description=description)


def vs_body(comparison: list) -> str:
    groups = OrderedDict()
    for r in comparison:
        groups.setdefault(r["category"], []).append(r)

    chips = ['<button class="chip on" data-cat="all" type="button">All '
             f'<span class="chip-n">{len(comparison)}</span></button>']
    for cat, subset in groups.items():
        chips.append(
            f'<button class="chip" data-cat="{e(cat)}" type="button">{e(cat)} '
            f'<span class="chip-n">{len(subset)}</span></button>'
        )

    sections = []
    for cat, subset in groups.items():
        body_rows = []
        for r in subset:
            gaps = sum(1 for p in ORDER if r[p].startswith("—"))
            cells = []
            for p in ORDER:
                v = r[p]
                if v.startswith("—"):
                    note = v.lstrip("— ").strip()
                    cells.append(
                        f'<td class="c-v missing" data-p="{p}">'
                        f'<span class="gap">—</span>'
                        f'<span class="gap-note">{e(note)}</span></td>'
                    )
                else:
                    cells.append(f'<td class="c-v" data-p="{p}">{e(v)}</td>')
            search = " ".join(
                [r["capability"], r["explanation"], r["category"]] + [r[p] for p in ORDER]
            ).lower()
            body_rows.append(
                f'<tr class="item" data-cat="{e(cat)}" data-gaps="{gaps}" data-text="{e(search)}">'
                f'<td class="c-cap"><span class="cap-name">{e(r["capability"])}</span>'
                f'<span class="cap-note">{e(r["explanation"])}</span></td>'
                f'{"".join(cells)}</tr>'
            )
        sections.append(
            f'<section class="cat-group" data-cat="{e(cat)}">'
            f'<h2 class="cat-h">{e(cat)} <span class="cat-n">{len(subset)}</span></h2>'
            '<div class="table-wrap"><table class="tbl vs">'
            '<thead><tr><th>Capability</th><th>AWS</th><th>GCP</th><th>Azure</th><th>OCI</th></tr></thead>'
            f"<tbody>{''.join(body_rows)}</tbody></table></div></section>"
        )

    gaps = {p: sum(1 for r in comparison if r[p].startswith("—")) for p in ORDER}
    coverage = " ".join(
        f'<span class="stat-mini"><span class="dot" style="background:{META[p]["color"]}"></span>'
        f'<b>{len(comparison) - gaps[p]}</b>/{len(comparison)}</span>'
        for p in ORDER
    )

    head = f"""
<div class="page-head">
  <h1>AWS vs GCP vs Azure vs OCI</h1>
  <p class="page-sub">{len(comparison)} capabilities mapped across the four clouds. Coverage: {coverage}</p>
</div>
<div class="toolbar" data-page="vs">
  <input class="search" type="search" placeholder="Search capabilities or service names…  (press /)" aria-label="Search capabilities">
  <label class="switch"><input type="checkbox" class="gaps-only"> Only rows with a gap</label>
  <span class="result-count" aria-live="polite"></span>
</div>
<div class="chips">{''.join(chips)}</div>
"""
    return head + "".join(sections)


def vs_page(comparison: list) -> str:
    description = (
        f"Capability-by-capability comparison of AWS, GCP, Azure and OCI across "
        f"{len(comparison)} capabilities, including gap workarounds."
    )
    return page("Compare clouds — Multi-Cloud Catalog", "vs", vs_body(comparison), description=description)


def index_body(records: list, comparison: list) -> str:
    by_prov = Counter(r["provider_id"] for r in records)
    cats = Counter(r["category"] for r in records)
    status = Counter(r["status"] for r in records)
    max_cat = max(cats.values())

    cards = []
    for pid in ORDER:
        m = META[pid]
        n = by_prov[pid]
        top_cat, top_n = Counter(
            r["category"] for r in records if r["provider_id"] == pid
        ).most_common(1)[0]
        live = sum(1 for r in records if r["provider_id"] == pid and r["status"] == "active")
        cards.append(
            f'<a class="card" href="{m["page"]}" style="--pc:{m["color"]}">'
            f'<div class="card-top"><span class="pdot"></span><h2>{e(m["label"])}</h2></div>'
            f'<p class="card-name">{e(m["name"])}</p>'
            f'<p class="card-n">{n}<span>services</span></p>'
            f'<p class="card-top3"><b>{e(top_cat)}</b> is the biggest area with {top_n} services · {live} active</p>'
            f'<span class="card-go">Browse →</span></a>'
        )

    bars = []
    for cat in CATEGORIES:
        n = cats[cat]
        pct = round(100 * n / max_cat)
        bars.append(
            f'<div class="bar-row"><span class="bar-lbl">{e(cat)}</span>'
            f'<span class="bar-track"><span class="bar-fill" style="width:{pct}%"></span></span>'
            f'<span class="bar-n">{n}</span></div>'
        )

    retired = [r for r in records if r["status"] in ("retired", "deprecated")]
    retired.sort(key=lambda r: (ORDER.index(r["provider_id"]), r["service"].lower()))
    dead = "".join(
        f'<li><span class="dead-top"><span class="badge b-{r["status"]}">{e(r["status"])}</span>'
        f'<span class="dead-svc">{e(r["service"])}</span>'
        f'<span class="dead-prov">{e(META[r["provider_id"]]["label"])}</span></span>'
        f'<span class="dead-note">{e(r["note"])}</span></li>'
        for r in retired
    )

    body = f"""
<section class="hero">
  <h1>A field guide to <span class="grad">every cloud service</span> that matters.</h1>
  <p class="hero-sub">{len(records)} services across AWS, Google Cloud, Azure and Oracle Cloud —
  grouped into {len(CATEGORIES)} categories, with {len(comparison)} capability mappings so you can translate between them.</p>
  <div class="hero-actions">
    <a class="btn primary" href="vs.html">Compare all four →</a>
    <a class="btn" href="aws.html">Start with AWS</a>
  </div>
</section>

<section class="grid cards">{''.join(cards)}</section>

<section class="split">
  <div class="panel">
    <h2>Services by category</h2>
    <div class="bars">{''.join(bars)}</div>
  </div>
  <div class="panel">
    <h2>Status right now</h2>
    <div class="status-grid">
      <div><b>{status['active']}</b><span>active</span></div>
      <div><b>{status['legacy']}</b><span>legacy</span></div>
      <div><b>{status['deprecated']}</b><span>deprecated</span></div>
      <div><b>{status['retired']}</b><span>retired</span></div>
    </div>
    <h2 class="mt">Watch out for</h2>
    <ul class="dead-list">{dead}</ul>
  </div>
</section>
"""
    return body


def index_page(records: list, comparison: list) -> str:
    description = (
        f"A categorized catalog of {len(records)} services across AWS, Google Cloud, "
        f"Azure and Oracle Cloud, with {len(comparison)} capability mappings."
    )
    return page(
        "Multi-Cloud Catalog", "overview", index_body(records, comparison), description=description
    )


CSS = r"""
:root{
  --bg:#f7f8fa; --panel:#ffffff; --ink:#111827; --ink-2:#4b5563; --ink-3:#9ca3af;
  --line:#e5e7eb; --line-2:#eef0f3; --accent:#2563eb;
  --aws:#ff9900; --gcp:#4285f4; --azure:#0078d4; --oci:#c74634;
  --ok:#059669; --ok-bg:#ecfdf5; --warn:#b45309; --warn-bg:#fffbeb;
  --bad:#b91c1c; --bad-bg:#fef2f2; --info:#1d4ed8; --info-bg:#eff6ff;
  --radius:14px;
}
html[data-theme="dark"]{
  --bg:#0b0e14; --panel:#12161f; --ink:#e8eaed; --ink-2:#a0a8b8; --ink-3:#6b7280;
  --line:#232a36; --line-2:#1a202b; --accent:#60a5fa;
  --ok:#34d399; --ok-bg:#062e26; --warn:#fbbf24; --warn-bg:#332708;
  --bad:#f87171; --bad-bg:#3a1213; --info:#93c5fd; --info-bg:#0d2137;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;
  -webkit-font-smoothing:antialiased;
}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px}
a{color:var(--accent);text-decoration:none}
code{font:13px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--line-2);
  padding:.12em .4em;border-radius:5px}

/* ---------- topbar ---------- */
.topbar{position:sticky;top:0;z-index:50;background:var(--bg);
  background:color-mix(in srgb,var(--bg) 88%,transparent);
  backdrop-filter:saturate(180%) blur(12px);border-bottom:1px solid var(--line)}
.bar{display:flex;align-items:center;gap:22px;height:60px}
.brand{display:flex;align-items:center;gap:10px;color:var(--ink);font-weight:650;font-size:14px;letter-spacing:-.01em}
.dots{display:flex;gap:3px}
.dots i{width:7px;height:7px;border-radius:50%}
.d-aws{background:var(--aws)}.d-gcp{background:var(--gcp)}
.d-azure{background:var(--azure)}.d-oci{background:var(--oci)}
.nav{display:flex;gap:2px;margin-left:auto;overflow-x:auto;scrollbar-width:none}
.nav::-webkit-scrollbar{display:none}
.nav-link{padding:7px 12px;border-radius:9px;color:var(--ink-2);font-size:13.5px;font-weight:550;white-space:nowrap}
.nav-link:hover{background:var(--line-2);color:var(--ink)}
.nav-link.active{background:var(--ink);color:var(--bg)}
html[data-theme="dark"] .nav-link.active{background:#e8eaed;color:#0b0e14}
.theme-btn{background:transparent;border:1px solid var(--line);color:var(--ink-2);
  width:32px;height:32px;border-radius:9px;cursor:pointer;font-size:15px;line-height:1}
.theme-btn:hover{background:var(--line-2);color:var(--ink)}

/* ---------- shared ---------- */
main{padding:34px 0 60px}
h1{font-size:30px;line-height:1.2;letter-spacing:-.025em;margin:0 0 8px;font-weight:700}
h2{font-size:15px;letter-spacing:-.01em;margin:0 0 14px;font-weight:650}
.page-head{margin-bottom:26px}
.page-sub{color:var(--ink-2);margin:0;font-size:14.5px;max-width:75ch}
.foot{border-top:1px solid var(--line);margin-top:20px;padding-top:18px;padding-bottom:40px}
.foot p{color:var(--ink-3);font-size:12.5px;margin:0}

/* ---------- hero ---------- */
.hero{padding:26px 0 34px;border-bottom:1px solid var(--line);margin-bottom:30px}
.hero h1{font-size:clamp(28px,4.4vw,44px);max-width:19ch}
.grad{background:linear-gradient(92deg,var(--aws),var(--gcp) 38%,var(--azure) 68%,var(--oci));
  -webkit-background-clip:text;background-clip:text;color:transparent}
.hero-sub{color:var(--ink-2);font-size:16px;max-width:62ch;margin:14px 0 24px}
.hero-actions{display:flex;gap:10px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;padding:10px 18px;border-radius:10px;
  border:1px solid var(--line);color:var(--ink);font-size:14px;font-weight:600;background:var(--panel)}
.btn:hover{border-color:var(--ink-3)}
.btn.primary{background:var(--ink);color:var(--bg);border-color:var(--ink)}
html[data-theme="dark"] .btn.primary{background:#e8eaed;color:#0b0e14}

/* ---------- cards ---------- */
.grid.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin-bottom:34px}
.card{position:relative;display:block;background:var(--panel);border:1px solid var(--line);
  border-radius:var(--radius);padding:18px;color:var(--ink);overflow:hidden;transition:.16s}
.card::before{content:"";position:absolute;inset:0 0 auto;height:3px;background:var(--pc)}
.card:hover{transform:translateY(-2px);border-color:var(--pc);box-shadow:0 8px 24px rgba(0,0,0,.07)}
.card-top{display:flex;align-items:center;gap:8px}
.card-top h2{margin:0;font-size:15px}
.pdot{width:9px;height:9px;border-radius:50%;background:var(--pc);display:inline-block;flex:0 0 auto}
.card-name{margin:2px 0 12px;color:var(--ink-3);font-size:12.5px}
.card-n{font-size:32px;font-weight:700;letter-spacing:-.03em;margin:0;line-height:1}
.card-n span{font-size:12px;font-weight:500;color:var(--ink-3);margin-left:6px;letter-spacing:0}
.card-top3{color:var(--ink-2);font-size:12px;margin:10px 0 0;min-height:34px}
.card-go{color:var(--pc);font-size:12.5px;font-weight:600}

/* ---------- panels ---------- */
.split{display:grid;grid-template-columns:1.15fr .85fr;gap:14px}
@media(max-width:860px){.split{grid-template-columns:1fr}}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:20px}
.panel h2.mt{margin-top:24px;padding-top:18px;border-top:1px solid var(--line-2)}
.bars{display:flex;flex-direction:column;gap:9px}
.bar-row{display:grid;grid-template-columns:160px 1fr 40px;align-items:center;gap:10px;font-size:12.5px}
.bar-lbl{color:var(--ink-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar-track{background:var(--line-2);height:8px;border-radius:99px;overflow:hidden}
.bar-fill{display:block;height:100%;border-radius:99px;
  background:linear-gradient(90deg,var(--accent),color-mix(in srgb,var(--accent) 55%,#a78bfa))}
.bar-n{color:var(--ink-3);text-align:right;font-variant-numeric:tabular-nums}
.status-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.status-grid div{background:var(--line-2);border-radius:10px;padding:12px}
.status-grid b{display:block;font-size:22px;letter-spacing:-.02em}
.status-grid span{color:var(--ink-3);font-size:12px}
.dead-list{list-style:none;margin:0;padding:0;max-height:300px;overflow:auto}
.dead-list li{display:block;padding:7px 0;border-bottom:1px solid var(--line-2);font-size:12.5px}
.dead-top{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.dead-svc{font-weight:560}
.dead-prov{color:var(--ink-3);font-size:11.5px}
.dead-note{display:block;color:var(--ink-3);font-size:11.5px;line-height:1.45;margin-top:2px}

/* ---------- provider hero ---------- */
.provider-hero{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;
  padding-bottom:20px;margin-bottom:22px;border-bottom:1px solid var(--line);flex-wrap:wrap}
.provider-hero h1{display:flex;align-items:center;gap:10px;font-size:27px}
.provider-hero .pdot{width:13px;height:13px}
.ext{font-size:12.5px;font-weight:600;color:var(--ink-2);border:1px solid var(--line);
  padding:7px 12px;border-radius:9px;background:var(--panel);white-space:nowrap}
.ext:hover{border-color:var(--ink-3);color:var(--ink)}
.stat-mini{color:var(--ink-3);font-size:12.5px;margin-right:10px;white-space:nowrap}
.stat-mini b{color:var(--ink);font-variant-numeric:tabular-nums}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px;vertical-align:baseline}

/* ---------- toolbar ---------- */
.toolbar{display:flex;gap:10px;align-items:center;margin-bottom:14px;flex-wrap:wrap}
.search{flex:1;min-width:220px;padding:9px 13px;border-radius:10px;border:1px solid var(--line);
  background:var(--panel);color:var(--ink);font-size:14px;font-family:inherit}
.search:focus{outline:2px solid color-mix(in srgb,var(--accent) 45%,transparent);outline-offset:1px;border-color:var(--accent)}
.status-sel{padding:9px 12px;border-radius:10px;border:1px solid var(--line);
  background:var(--panel);color:var(--ink);font-size:13.5px;font-family:inherit}
.result-count{color:var(--ink-3);font-size:12.5px;font-variant-numeric:tabular-nums;white-space:nowrap}
.switch{display:flex;align-items:center;gap:7px;font-size:13px;color:var(--ink-2);white-space:nowrap;cursor:pointer}
.switch input{accent-color:var(--accent)}

/* ---------- chips ---------- */
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:26px}
.chip{display:inline-flex;align-items:center;gap:6px;padding:6px 11px;border-radius:99px;
  border:1px solid var(--line);background:var(--panel);color:var(--ink-2);
  font-size:12.5px;font-family:inherit;cursor:pointer;transition:.12s;white-space:nowrap}
.chip:hover{border-color:var(--ink-3);color:var(--ink)}
.chip.on{background:var(--ink);color:var(--bg);border-color:var(--ink)}
html[data-theme="dark"] .chip.on{background:#e8eaed;color:#0b0e14;border-color:#e8eaed}
.chip-n{opacity:.55;font-size:11px;font-variant-numeric:tabular-nums}

/* ---------- tables ---------- */
.cat-group{margin-bottom:30px}
.cat-h{display:flex;align-items:baseline;gap:8px;font-size:14px;margin:0 0 10px;
  color:var(--ink);letter-spacing:-.01em}
.cat-n{color:var(--ink-3);font-size:11.5px;font-weight:500}
.table-wrap{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);overflow-x:auto}
.tbl{width:100%;border-collapse:collapse;font-size:13.5px}
.tbl th{text-align:left;font-weight:600;font-size:11px;letter-spacing:.05em;text-transform:uppercase;
  color:var(--ink-3);padding:10px 14px;border-bottom:1px solid var(--line);white-space:nowrap;background:var(--panel)}
.tbl td{padding:10px 14px;border-bottom:1px solid var(--line-2);vertical-align:top}
.tbl tr:last-child td{border-bottom:none}
.tbl tbody tr:hover{background:color-mix(in srgb,var(--accent) 5%,transparent)}
.c-name{white-space:nowrap;font-weight:560}
.svc{color:var(--ink)}
.also{display:block;font-size:11px;color:var(--ink-3);font-weight:400;margin-top:2px;max-width:230px}
.c-desc{color:var(--ink-2);min-width:260px}
.c-status{white-space:nowrap}
.c-note{color:var(--ink-3);font-size:12px;min-width:130px}
.tbl.vs .c-cap{font-weight:560;white-space:normal;min-width:210px}
.cap-name{display:block}
.cap-note{display:block;font-weight:400;font-size:11.5px;line-height:1.45;color:var(--ink-3);margin-top:3px;max-width:34ch}
.tbl.vs .c-v{color:var(--ink-2);min-width:150px}
.tbl.vs .c-v.missing{color:var(--ink-3);text-align:left;min-width:150px;max-width:200px}
.tbl.vs .c-v.missing .gap{display:inline-block;margin-right:5px;opacity:.6}
.tbl.vs .c-v.missing .gap-note{font-size:11px;line-height:1.4;color:var(--ink-3);opacity:.9}
.tbl.vs .c-v[data-p="aws"]{border-left:3px solid color-mix(in srgb,var(--aws) 40%,transparent)}
.tbl.vs .c-v[data-p="gcp"]{border-left:3px solid color-mix(in srgb,var(--gcp) 40%,transparent)}
.tbl.vs .c-v[data-p="azure"]{border-left:3px solid color-mix(in srgb,var(--azure) 40%,transparent)}
.tbl.vs .c-v[data-p="oci"]{border-left:3px solid color-mix(in srgb,var(--oci) 40%,transparent)}

/* ---------- badges ---------- */
.badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:11px;font-weight:600;
  letter-spacing:.01em;border:1px solid transparent}
.b-active{color:var(--ok);background:var(--ok-bg);border-color:color-mix(in srgb,var(--ok) 22%,transparent)}
.b-legacy{color:var(--info);background:var(--info-bg);border-color:color-mix(in srgb,var(--info) 22%,transparent)}
.b-deprecated{color:var(--warn);background:var(--warn-bg);border-color:color-mix(in srgb,var(--warn) 26%,transparent)}
.b-retired{color:var(--bad);background:var(--bad-bg);border-color:color-mix(in srgb,var(--bad) 24%,transparent)}

.hidden{display:none !important}
@media(max-width:640px){
  .wrap{padding:0 16px}
  .bar{gap:12px}
  .brand-txt{display:none}
  .bar-row{grid-template-columns:110px 1fr 32px}
  h1{font-size:24px}
}
@media print{
  .topbar,.toolbar,.chips,.hero-actions,.theme-btn{display:none !important}
  .table-wrap{border:none}
}
"""

JS = r"""
(function () {
  "use strict";

  // ---- theme ----
  var root = document.documentElement;
  var btn = document.getElementById("themeBtn");
  if (btn) {
    btn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
    });
  }

  // ---- filtering ----
  var toolbar = document.querySelector(".toolbar");
  if (!toolbar) return;

  var isVs = toolbar.getAttribute("data-page") === "vs";
  var search = toolbar.querySelector(".search");
  var statusSel = toolbar.querySelector(".status-sel");
  var gapsOnly = toolbar.querySelector(".gaps-only");
  var counter = toolbar.querySelector(".result-count");
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip"));
  var groups = Array.prototype.slice.call(document.querySelectorAll(".cat-group"));

  var state = { cat: "all", status: "all", q: "", gaps: false };

  // remember the counts printed in each heading so we can restore them
  groups.forEach(function (group) {
    var n = group.querySelector(".cat-n");
    group.dataset.orig = n ? n.textContent : "";
  });

  function matches(row) {
    if (state.cat !== "all" && row.getAttribute("data-cat") !== state.cat) return false;
    if (!isVs && state.status !== "all" && row.getAttribute("data-status") !== state.status) return false;
    if (isVs && state.gaps && row.getAttribute("data-gaps") === "0") return false;
    if (state.q) {
      var text = row.getAttribute("data-text") || "";
      if (text.indexOf(state.q) === -1) return false;
    }
    return true;
  }

  function apply() {
    var total = 0;
    groups.forEach(function (group) {
      var rows = group.querySelectorAll("tr.item");
      var visible = 0;
      Array.prototype.forEach.call(rows, function (row) {
        var ok = matches(row);
        row.classList.toggle("hidden", !ok);
        if (ok) visible++;
      });
      group.classList.toggle("hidden", visible === 0);
      total += visible;

      // heading count reflects what is currently visible in that category
      var n = group.querySelector(".cat-n");
      if (n) {
        n.textContent =
          state.cat === "all" && !state.q && state.status === "all" && !state.gaps
            ? group.dataset.orig
            : visible;
      }
    });
    if (counter) {
      counter.textContent = total + (isVs ? " capabilities" : " services");
    }
  }

  if (search) {
    search.addEventListener("input", function () {
      state.q = search.value.trim().toLowerCase();
      apply();
    });
  }
  if (statusSel) {
    statusSel.addEventListener("change", function () {
      state.status = statusSel.value;
      apply();
    });
  }
  if (gapsOnly) {
    gapsOnly.addEventListener("change", function () {
      state.gaps = gapsOnly.checked;
      apply();
    });
  }
  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      chips.forEach(function (c) { c.classList.remove("on"); });
      chip.classList.add("on");
      state.cat = chip.getAttribute("data-cat");
      apply();
    });
  });

  // "/" focuses search (unless already typing somewhere)
  document.addEventListener("keydown", function (ev) {
    var el = document.activeElement;
    var typing = el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" || el.tagName === "SELECT");
    if (ev.key === "/" && !typing) {
      ev.preventDefault();
      if (search) search.focus();
    }
    if (ev.key === "Escape" && el === search) {
      search.value = "";
      state.q = "";
      apply();
      search.blur();
    }
  });

  apply();
})();
"""


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    records, p1 = build_catalog()
    comparison, p2 = build_comparison()
    problems = p1 + p2

    (ASSETS / "style.css").write_text(CSS, encoding="utf-8")
    (ASSETS / "app.js").write_text(JS, encoding="utf-8")

    # Open Graph / Twitter card image, shared by every generated page.
    social = ROOT / ".github" / "social-preview.png"
    if social.exists():
        shutil.copyfile(social, ASSETS / "social-preview.png")

    # GitHub Pages needs this when the output is served from a branch or artifact.
    (SITE / ".nojekyll").write_text("", encoding="utf-8")

    (SITE / "index.html").write_text(index_page(records, comparison), encoding="utf-8")
    for pid in ORDER:
        (SITE / META[pid]["page"]).write_text(provider_page(pid, records), encoding="utf-8")
    (SITE / "vs.html").write_text(vs_page(comparison), encoding="utf-8")

    for f in sorted(SITE.rglob("*")):
        if f.is_file():
            print(f"{f.relative_to(SITE)!s:<22} {f.stat().st_size/1024:8.1f} KB")
    print_problems(problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
