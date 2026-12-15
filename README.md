# Multi-Cloud Catalog

A categorized catalog of AWS, Google Cloud, Azure and Oracle Cloud services, plus a
capability-by-capability comparison across all four.

Everything is generated from hand-curated Python data modules, so the JSON, the CSV and
the website can never drift apart.

## Layout

```
data/
  aws.py     237 unique services
  gcp.py     168 unique services
  azure.py   184 unique services
  oci.py     133 unique services
  equiv.py   148 capability mappings
build.py       -> out/   (JSON, CSV, markdown)
build_site.py  -> site/  (static website)
```

Each service is a 5-tuple: `(category, service, description, status, note)`.
Each comparison row is a 7-tuple: `(category, capability, explanation, aws, gcp, azure, oci)`.
Services that legitimately span two categories are listed twice in the data and merged
into one record with an `also_in` list.

`status` is `active`, `legacy`, `deprecated` (closed to new customers) or `retired`
(past end of support). As of Dec 2026 there are 18 retired and 9 deprecated entries.

## Build

```bash
python3 build.py        # data artifacts  -> out/
python3 build_site.py   # website         -> site/
python3 build_single.py # one-file build  -> site/multicloud.html + site/standalone/index.html
```

`build.py` validates categories and statuses and prints warnings for anything malformed.

## Outputs

| Path | What |
|---|---|
| `out/catalog.json` / `.csv` | Every service as a record |
| `out/comparison.json` / `.csv` | Capability matrix, one row per capability |
| `out/COMPARISON.md` | Readable side-by-side tables |
| `out/README.md` | Counts and notes |
| `site/index.html` | Overview, per-provider cards, retirements |
| `site/aws.html` … `oci.html` | Per-provider service lists |
| `site/vs.html` | Four-way comparison with gap filter |
| `site/multicloud.html` | Everything above in **one self-contained file** |
| `site/standalone/index.html` | Same file, named for drop-in hosting |

## Viewing the site

The pages are fully static — open `site/index.html` directly, or serve it:

```bash
cd site && python3 -m http.server 8080
# http://127.0.0.1:8080
```

Search (`/` to focus), category chips, status filter, gap-only toggle and a light/dark
switch all run client-side. No build step, no dependencies, no network calls.

## Git repository

This directory is already a git repo on branch `main` with one commit. To publish it:

```bash
# create an empty repo on your host first, then:
git remote add origin git@github.com:<you>/multicloud-catalog.git
git push -u origin main
```

Committed: `data/`, the three build scripts, `out/` and `site/`. Ignored: `__pycache__`,
the local server's `.serve.pid` / `serve.log`, and `multicloud-site.zip`.

The commit was authored as `Multi-Cloud Catalog <catalog@localhost>` because no global
git identity was configured. To use your own:

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
git commit --amend --reset-author --no-edit
```

### Automatic GitHub Pages deploy

`.github/workflows/pages.yml` rebuilds everything from `data/` on every push to `main`
and publishes `site/`. Enable it once in the repository settings:

**Settings → Pages → Build and deployment → Source: GitHub Actions**

The site is then served at `https://<you>.github.io/multicloud-catalog/`. Delete the
workflow file if you would rather publish `site/` by hand.

## Gap notes

Cells with no first-party equivalent are not left blank. They read `— <what to do
instead>`, e.g.:

| Capability | Azure |
|---|---|
| Managed Airflow | — no managed Airflow; Data Factory or Databricks workflows |

The same text is carried through `comparison.json`, `comparison.csv` and
`COMPARISON.md`, so a spreadsheet reader sees the workaround too. To change one, edit
the cell in `data/equiv.py` — it must start with an em-dash to be styled and counted
as a gap.
