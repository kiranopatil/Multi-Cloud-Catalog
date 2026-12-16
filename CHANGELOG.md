# Changelog

All notable changes to this catalog. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/) applied to the *dataset*: a major bump means
existing rows changed shape or meaning.

## [Unreleased]

### Added

- Repository metadata: description, homepage
  (<https://kiranopatil.github.io/Multi-Cloud-Catalog/>) and topics for discoverability.
- Community health files: issue templates (data correction, bug report, suggestion),
  pull request template, [Code of Conduct](CODE_OF_CONDUCT.md) and
  [Security Policy](SECURITY.md). The wiki was disabled in favour of `docs/`.
- README badges for the Pages deployment, latest release and license, plus screenshots
  of the overview, comparison and provider pages (`docs/screenshots/`).
- A 1280x640 social preview image at `.github/social-preview.png`, copied to
  `site/assets/` at build time and used in Open Graph / Twitter card metadata on every
  generated page.
- Git tags and GitHub releases for the versions recorded below.

## [2.0.1] — 2026-12-16

A correctness pass over the build and four data cells. No rows were added; turning three
cells into proper gap notes moves coverage to AWS 146/148, GCP 129/148, Azure 142/148,
OCI 118/148.

### Fixed

- **Two gap cells used an ASCII hyphen** (`- (retired 2023)`, `- (Media retired)`). The
  renderer keys on the em-dash, so they displayed as product names, were left out of the
  gap counts and did not match the "only rows with a gap" filter. Both now read
  `— <what to use instead>`.
- **AWS "Ledger DB"** pointed at QLDB, which this catalog marks retired (end of support
  July 2025). It is now a gap note, consistent with the rule in the README.
- **`build.py` exits non-zero** when validation reports a problem, while still writing the
  artifacts so they can be inspected. `build_site.py` and `build_single.py` now print the
  same warnings and exit non-zero as well, so a CI run cannot deploy a site built from
  malformed rows.
- **`build.py` enforces the documented rules**: descriptions must be 30–85 characters, a
  comparison cell may not start with a plain hyphen or en dash, and an `also_in` copy must
  repeat its primary row's description, status and note.
- **`Cloud Source Repositories` is `deprecated`**, not `active`: Google closed it to new
  customers in June 2024. Active count 691, deprecated 10.
- **`serve.sh` is executable again**; the repository had recorded it as mode 100644, so
  the documented `./serve.sh start` failed.

### Changed

- Multi-page HTML now carries a `<meta name="description">`.
- `build_site.py` recreates `.nojekyll` on a clean build, and provider catalog links are
  looked up by provider id instead of by position in `ORDER`.
- Removed the stale `multicloud-site.zip` and the dead `.serve.pid` left behind by a
  server that is no longer running.
- **GitHub Pages** is served from a `gh-pages` branch snapshot of `site/`
  (<https://kiranopatil.github.io/Multi-Cloud-Catalog/>). GitHub only accepts `/` or
  `/docs` as the folder for a branch source, so the old "branch `main`, folder `/site`"
  instructions could never have worked; `docs/DEPLOYMENT.md` now documents the snapshot
  branch and the `git subtree push` refresh step.
- The Actions workflow is kept at `docs/pages-workflow.yml` for optional automatic
  rebuilds. Add it as `.github/workflows/pages.yml` through the GitHub web UI: pushing a
  workflow file with a git client requires the `workflow` OAuth scope.

## [2.0.0] — 2026-12-15

The release where every row gained a sentence. Counts went from 706 to 722 services and
141 to 148 capabilities.

### Added

- **16 identity services**, closing the biggest gap in the Security & Identity category:
  AWS IAM Roles Anywhere and Verified Permissions; GCP Workforce Identity Federation,
  Workload Identity Federation, Access Context Manager, Policy Intelligence and
  Privileged Access Manager; Azure RBAC, Entra Domain Services, Entra ID Protection,
  Entra External ID, Entra Workload ID, Entra Connect and Entra PIM; OCI Instance and
  Resource Principals.
- **7 IAM component rows** in the comparison matrix — identity store, keyless workload
  identity, permission policy model, MFA, just-in-time access, least-privilege analysis,
  cross-account sharing — so IAM can be compared piece by piece rather than as one opaque
  product per provider.
- **54 gap notes.** Every cell with no first-party equivalent now reads
  `— <what to use instead>` instead of a bare dash, and the text is carried into JSON,
  CSV and markdown.
- **`out/LIFECYCLE.md`**, generated: all 18 retired, 9 deprecated and 3 legacy services
  with their notes and the rule used to classify them.
- **`docs/`**: data model, contributing guide, architecture notes and deployment guide.
- **Git repository** with `LICENSE`, `CHANGELOG.md`, `.gitattributes` and a GitHub Pages
  workflow that rebuilds from `data/` on every push.
- **Build timestamp** in the footer of every page (`Generated 15 Dec 2026, 09:31 UTC`),
  shared by the multi-page and single-file builds.

### Changed

- **All 706 service descriptions rewritten** from fragments into one-line sentences
  ("Managed Kubernetes" → "Managed Kubernetes control plane wired into AWS networking and
  IAM"). Average length 51 characters, nothing under 30.
- **All 46 status notes rewritten** with full month names and a migration path where one
  exists ("End of support Jul 2025" → "End of support July 2025; pair Aurora or DynamoDB
  with an audit trail instead").
- **All 141 comparison rows gained an explanation**, shown as a muted sub-line in the
  comparison table and as a "What it is" column in `COMPARISON.md`.
- The index page's lifecycle panel now stacks long notes under the service name instead
  of right-aligning them.
- `out/COMPARISON.md` describes gap cells correctly (it still claimed `-` meant "no
  equivalent" after the format changed).

### Fixed

- `azure.html` contained no occurrence of "IAM" because Azure names the product Entra ID
  and the access model Azure RBAC; both are now present and cross-linked from the
  comparison.
- `build.py` now fails on a bare `-` or empty comparison cell, a duplicate capability, a
  duplicate service within one category, and a capability that is a gap for all four
  providers.

## [1.0.0] — 2026-12-15

### Added

- Categorized service lists for AWS (235), Google Cloud (163), Azure (177) and Oracle
  Cloud (131), in 14 categories, as `(category, service, description, status, note)`
  tuples.
- Capability comparison matrix with 141 rows and 6-tuple rows
  `(category, capability, aws, gcp, azure, oci)`.
- `build.py`: JSON, CSV and markdown output, plus validation of categories and statuses.
- Static site: overview, one page per provider, four-way comparison, search, category
  chips, status filter, gap-only toggle, light/dark theme.
- Single-file build, `site/multicloud.html`, with tabbed navigation and per-tab filters.
- `serve.sh` for local hosting, and a `multicloud-site.zip` packaging step.
