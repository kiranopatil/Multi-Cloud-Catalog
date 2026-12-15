# Changelog

All notable changes to this catalog. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/) applied to the *dataset*: a major bump means
existing rows changed shape or meaning.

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
