#!/usr/bin/env python3
"""Build a single self-contained HTML page with all four clouds + the VS matrix.

Output: site/multicloud.html  (one file, no assets, no network calls)

Reuses the section bodies from build_site.py so content stays identical to the
multi-page site. Everything is inlined: CSS, JS, data.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from build import build_catalog, build_comparison, print_problems  # noqa: E402
from build_site import (  # noqa: E402
    CSS,
    META,
    ORDER,
    SITE_URL,
    SOCIAL_ALT,
    SOCIAL_IMAGE,
    build_stamp,
    e,
    index_body,
    provider_body,
    vs_body,
)

SITE = ROOT / "site"
OUTFILE = SITE / "multicloud.html"

PAGE_FOR = {pid: META[pid]["page"] for pid in ORDER}

# multipage hrefs -> in-page hashes
LINK_REWRITE = [
    ('href="index.html"', 'href="#overview"'),
    ('href="vs.html"', 'href="#vs"'),
]
for _pid, _page in PAGE_FOR.items():
    LINK_REWRITE.append((f'href="{_page}"', f'href="#{_pid}"'))


def to_single(body: str) -> str:
    for a, b in LINK_REWRITE:
        body = body.replace(a, b)
    return body


TABS = [("overview", "Overview")] + [(pid, META[pid]["label"]) for pid in ORDER] + [("vs", "Compare")]

SINGLE_EXTRA_CSS = r"""
/* ---- single-page tabs ---- */
.panel-tab{display:none}
.panel-tab.active{display:block}
.nav-link[data-tab]{cursor:pointer}
@media(max-width:760px){
  .brand-txt{display:none}
  .bar{height:auto;padding:10px 0;flex-wrap:wrap;gap:8px}
  .nav{margin-left:0;order:3;width:100%}
  .theme-btn{margin-left:auto}
}
"""

SINGLE_JS = r"""
(function () {
  "use strict";

  var root = document.documentElement;
  var tbtn = document.getElementById("themeBtn");
  if (tbtn) {
    tbtn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
    });
  }

  var panels = Array.prototype.slice.call(document.querySelectorAll("[data-panel]"));
  var tabs = Array.prototype.slice.call(document.querySelectorAll("#tabs .nav-link"));
  var ids = panels.map(function (p) { return p.getAttribute("data-panel"); });

  function currentId() {
    return (location.hash || "#overview").replace(/^#/, "");
  }

  function activate(id) {
    if (ids.indexOf(id) === -1) id = "overview";
    panels.forEach(function (p) {
      p.classList.toggle("active", p.getAttribute("data-panel") === id);
    });
    tabs.forEach(function (t) {
      t.classList.toggle("active", t.getAttribute("data-tab") === id);
    });
  }

  window.addEventListener("hashchange", function () {
    activate(currentId());
    window.scrollTo(0, 0);
  });
  activate(currentId());

  // ---- one independent filter scope per tab ----
  var scopes = {};

  panels.forEach(function (panel) {
    var toolbar = panel.querySelector(".toolbar");
    if (!toolbar) return;

    var isVs = toolbar.getAttribute("data-page") === "vs";
    var search = toolbar.querySelector(".search");
    var statusSel = toolbar.querySelector(".status-sel");
    var gapsOnly = toolbar.querySelector(".gaps-only");
    var counter = toolbar.querySelector(".result-count");
    var chips = Array.prototype.slice.call(panel.querySelectorAll(".chip"));
    var groups = Array.prototype.slice.call(panel.querySelectorAll(".cat-group"));

    var state = { cat: "all", status: "all", q: "", gaps: false };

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
        var n = group.querySelector(".cat-n");
        if (n) {
          n.textContent =
            state.cat === "all" && !state.q && state.status === "all" && !state.gaps
              ? group.dataset.orig
              : visible;
        }
      });
      if (counter) counter.textContent = total + (isVs ? " capabilities" : " services");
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

    apply();
    scopes[panel.getAttribute("data-panel")] = { search: search };
  });

  // "/" focuses the search box of whichever tab is open
  document.addEventListener("keydown", function (ev) {
    var el = document.activeElement;
    var typing = el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" || el.tagName === "SELECT");
    var scope = scopes[currentId()];
    if (ev.key === "/" && !typing && scope && scope.search) {
      ev.preventDefault();
      scope.search.focus();
    }
    if (ev.key === "Escape" && scope && el === scope.search) {
      scope.search.value = "";
      scope.search.dispatchEvent(new Event("input"));
      scope.search.blur();
    }
  });
})();
"""


def main():
    records, p1 = build_catalog()
    comparison, p2 = build_comparison()
    problems = p1 + p2

    tabs_html = "\n".join(
        f'<a class="nav-link" href="#{key}" data-tab="{key}">{label}</a>' for key, label in TABS
    )

    sections = [
        f'<section class="panel-tab active" data-panel="overview">{to_single(index_body(records, comparison))}</section>'
    ]
    for pid in ORDER:
        sections.append(
            f'<section class="panel-tab" data-panel="{pid}">{to_single(provider_body(pid, records))}</section>'
        )
    sections.append(f'<section class="panel-tab" data-panel="vs">{to_single(vs_body(comparison))}</section>')

    html = f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Multi-Cloud Catalog — AWS · GCP · Azure · OCI</title>
<meta name="description" content="Catalog of AWS, Google Cloud, Azure and Oracle Cloud services with a capability-by-capability comparison.">
<link rel="canonical" href="{SITE_URL}/standalone/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Multi-Cloud Catalog">
<meta property="og:title" content="Multi-Cloud Catalog — AWS · GCP · Azure · OCI">
<meta property="og:description" content="Catalog of AWS, Google Cloud, Azure and Oracle Cloud services with a capability-by-capability comparison.">
<meta property="og:url" content="{SITE_URL}/standalone/">
<meta property="og:image" content="{SOCIAL_IMAGE}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="{e(SOCIAL_ALT)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Multi-Cloud Catalog — AWS · GCP · Azure · OCI">
<meta name="twitter:description" content="Catalog of AWS, Google Cloud, Azure and Oracle Cloud services with a capability-by-capability comparison.">
<meta name="twitter:image" content="{SOCIAL_IMAGE}">
<style>
{CSS}
{SINGLE_EXTRA_CSS}
</style>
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
    <a class="brand" href="#overview">
      <span class="dots"><i class="d-aws"></i><i class="d-gcp"></i><i class="d-azure"></i><i class="d-oci"></i></span>
      <span class="brand-txt">Multi-Cloud Catalog</span>
    </a>
    <nav class="nav" id="tabs">{tabs_html}</nav>
    <button class="theme-btn" id="themeBtn" type="button" aria-label="Toggle theme">◐</button>
  </div>
</header>
<main class="wrap">
{''.join(sections)}
</main>
<footer class="wrap foot">
  <p>Single-file build · {len(records)} services · {len(comparison)} capabilities · generated {build_stamp()} from <code>multicloud-catalog/data/*.py</code></p>
</footer>
<script>
{SINGLE_JS}
</script>
</body>
</html>
"""
    OUTFILE.write_text(html, encoding="utf-8")
    print(f"{OUTFILE.relative_to(ROOT)}  {len(html.encode())/1024:.1f} KB")

    # drop-in version: upload this one file as index.html anywhere
    standalone = SITE / "standalone" / "index.html"
    standalone.parent.mkdir(exist_ok=True)
    standalone.write_text(html, encoding="utf-8")
    print(f"{standalone.relative_to(ROOT)}  {len(html.encode())/1024:.1f} KB")

    print_problems(problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
