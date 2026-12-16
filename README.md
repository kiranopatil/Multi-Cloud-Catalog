# Multi-Cloud Catalog

[![Pages build](https://img.shields.io/github/deployments/kiranopatil/Multi-Cloud-Catalog/github-pages?label=pages%20build&logo=github)](https://kiranopatil.github.io/Multi-Cloud-Catalog/)
[![Release](https://img.shields.io/github/v/release/kiranopatil/Multi-Cloud-Catalog?label=release&color=2563eb)](https://github.com/kiranopatil/Multi-Cloud-Catalog/releases)
[![License](https://img.shields.io/github/license/kiranopatil/Multi-Cloud-Catalog?color=059669)](LICENSE)

A categorized catalog of **722 services** across AWS, Google Cloud, Azure and Oracle
Cloud, plus **148 capability-by-capability mappings** that translate between them.

![Multi-Cloud Catalog overview — providers, categories and lifecycle status at a glance](docs/screenshots/overview.png)

| Four-way capability comparison | Browse a provider |
|---|---|
| ![Compare AWS, Google Cloud, Azure and OCI side by side, with gap notes](docs/screenshots/compare.png) | ![AWS services table with search, category chips and status filters](docs/screenshots/provider.png) |

Everything — the website, the JSON, the CSV and the markdown — is generated from four
Python data modules and one comparison table, so no output can drift from another.

| | |
|---|---|
| Providers | AWS 237 · GCP 168 · Azure 184 · OCI 133 |
| Catalogued services | 722 (691 active, 3 legacy, 10 deprecated, 18 retired) |
| Compared capabilities | 148 across 14 categories |
| Build dependencies | Python 3.9+ and nothing else |
| Site runtime | Static HTML/CSS/JS, works from `file://` |

## Quick start

```bash
python3 build.py          # data artifacts  -> out/
python3 build_site.py     # website         -> site/
python3 build_single.py   # one-file build  -> site/multicloud.html

cd site && python3 -m http.server 8080   # http://127.0.0.1:8080
```

No virtualenv, no `pip install`, no Node. The build is plain standard-library Python.

## What you get

| Output | What it is |
|---|---|
| `site/index.html` | Overview: per-provider cards, category totals, lifecycle warnings |
| `site/aws.html` `gcp.html` `azure.html` `oci.html` | One filterable table per provider |
| `site/vs.html` | Four-way capability matrix with a "gaps only" filter |
| `site/multicloud.html` | All six pages in **one self-contained file** (450 KB, no external requests) |
| `out/catalog.json` / `.csv` | Every service as a record |
| `out/comparison.json` / `.csv` | Capability matrix, one row per capability |
| `out/COMPARISON.md` | Side-by-side tables grouped by category |
| `out/LIFECYCLE.md` | Every retired, deprecated and legacy service, with its note |
| `out/README.md` | Generated counts and caveats |

Search (`/` focuses), category chips, status filters, the gap-only toggle and the
light/dark switch all run client-side. No API calls, no fonts, no CDN.

## Documentation

| Document | Covers |
|---|---|
| [docs/DATA-MODEL.md](docs/DATA-MODEL.md) | Tuple formats, categories, statuses, the `also_in` merge rule |
| [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) | Adding a service or capability, writing style, validation |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | How the build pipeline fits together, and why it is generated |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | Local hosting, `file://`, GitHub Pages, other static hosts |
| [out/LIFECYCLE.md](out/LIFECYCLE.md) | The retirement table (generated) |
| [CHANGELOG.md](CHANGELOG.md) | What changed and when |
| [SECURITY.md](SECURITY.md) | Reporting a vulnerability and supported versions |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Contributor Covenant 2.1 |

## Data lives in five files

```
data/aws.py     237 unique services
data/gcp.py     168 unique services
data/azure.py   184 unique services
data/oci.py     133 unique services
data/equiv.py   148 capability mappings
```

A service is a 5-tuple `(category, service, description, status, note)`; a capability is
a 7-tuple `(category, capability, explanation, aws, gcp, azure, oci)`. A service that
genuinely spans two categories is listed twice in its provider file and merged into one
record with an `also_in` list, so the counts above stay unique.

Details and examples: [docs/DATA-MODEL.md](docs/DATA-MODEL.md).

## Gap notes

Where a provider has no first-party equivalent, the cell is not left blank — it says
what people do instead:

| Capability | Azure | OCI |
|---|---|---|
| Managed Airflow | — no managed Airflow; Data Factory or Databricks workflows | — no managed Airflow; Data Integration or Data Flow pipelines |
| Human review loop | — no review-loop service; Azure AI Foundry plus Functions | — no review-loop service; build on OCI Functions |

A cell starting with an em-dash is treated as a gap everywhere: it is styled and counted
as missing, the "Only rows with a gap" filter matches it, and the note is carried into
JSON, CSV and markdown unchanged. A cell that starts with a plain hyphen or en dash is a
validation error — the build keys on the em-dash and cannot tell an intended gap from a
service name otherwise.

## Git repository

This directory is a git repo on branch `main`. To publish it:

```bash
# create an empty repo on your host first (no README, no license file):
git remote add origin git@github.com:<you>/multicloud-catalog.git
git push -u origin main
```

Committed: `data/`, the build scripts, the docs, `out/` and `site/`.
Ignored: `__pycache__/`, `.serve.pid`, `serve.log`, `multicloud-site.zip`.

The commit was authored as `Multi-Cloud Catalog <catalog@localhost>` because no global
git identity existed on the build machine:

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
git commit --amend --reset-author --no-edit
```

### GitHub Pages

The live site is published from the `gh-pages` branch, which holds a snapshot of `site/`:
**https://kiranopatil.github.io/Multi-Cloud-Catalog/**. Refresh it after a rebuild with:

```bash
git subtree push --prefix site origin gh-pages
```

An optional Actions workflow, kept at
[`docs/pages-workflow.yml`](docs/pages-workflow.yml), rebuilds everything from `data/` on
every push and publishes `site/`; copy it to `.github/workflows/pages.yml` through the
GitHub web UI to enable it (pushing a workflow file with git requires the `workflow`
OAuth scope). See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Editing and rebuilding

```bash
$EDITOR data/aws.py                   # add or fix a service
python3 build.py                      # validates, then writes out/
python3 build_site.py && python3 build_single.py
```

`build.py` skips malformed rows, prints one warning per problem, exits non-zero, and
still writes the rest so you can inspect the result. Every build stamps the pages with a
UTC date, so you can tell at a glance whether what you are looking at is current.

One caveat: the timestamp lives in the committed HTML, so a rebuild shows seven modified
`site/*.html` files with only that line changed. Commit or amend after rebuilding.

## Accuracy

The catalog is hand-curated from vendor documentation as of **December 2026**. Service
names and lifecycle dates change constantly; treat `out/LIFECYCLE.md` as the place where
"is this still a thing?" gets answered. Corrections are one-line edits to the relevant
tuple.

Service names and marks belong to their respective owners. This is an independent
reference, not affiliated with Amazon, Google, Microsoft or Oracle.

## License

MIT — see [LICENSE](LICENSE).
