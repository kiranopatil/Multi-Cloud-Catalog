# Multi-Cloud Service Catalog

Generated from the hand-curated data modules in `data/`. Re-run `python3 build.py` after editing them.

## Files

| File | Contents |
|---|---|
| `out/catalog.json` | Every service as a record (provider, category, status, note) |
| `out/catalog.csv` | Same data, spreadsheet-friendly |
| `out/comparison.json` | Capability matrix: one row per capability, 4 provider columns |
| `out/comparison.csv` | Same matrix as CSV |
| `out/COMPARISON.md` | Readable side-by-side tables by category |
| `out/LIFECYCLE.md` | Every retired, deprecated and legacy service with its note |

## Website

`python3 build_site.py` renders a static site into `site/`:
`index.html`, one page per provider (`aws.html`, `gcp.html`, `azure.html`, `oci.html`),
and `vs.html` for the four-way comparison. It has search, category filters and a light/dark toggle,
and works straight from `file://` or any static host.

## Source layout

| File | Contents |
|---|---|
| `data/aws.py` | AWS services |
| `data/gcp.py` | Google Cloud services |
| `data/azure.py` | Azure services |
| `data/oci.py` | OCI services |
| `data/equiv.py` | Capability equivalence matrix |
| `build.py` | Validates + generates everything in `out/` |

## Totals

- **722** service entries across **4** providers
- **148** compared capabilities

| Provider | Services |
|---|---|
| AWS | 237 |
| GCP | 168 |
| Azure | 184 |
| OCI | 133 |

| Category | Services |
|---|---|
| Compute | 64 |
| Storage | 52 |
| Database | 49 |
| Networking | 81 |
| Security & Identity | 102 |
| Migration | 23 |
| Management & Governance | 80 |
| Serverless & Integration | 41 |
| Analytics & Data | 48 |
| AI & ML | 79 |
| DevOps & Developer | 33 |
| Media & End User | 27 |
| Edge & Hybrid | 12 |
| IoT & Specialized | 31 |

| Status | Count |
|---|---|
| active | 691 |
| legacy | 3 |
| deprecated | 10 |
| retired | 18 |

## Notes

- `status` is `active`, `legacy` (superseded but running), `deprecated` (closed to new customers / no new features), or `retired` (shut down or past end of support as of Dec 2026).
- Retirements worth remembering: AWS QLDB (Jul 2025), S3 Object Lambda (Nov 2025), App Mesh (Sep 2026), WorkDocs (Apr 2025), OpsWorks (May 2024); GCP Cloud IoT Core (Aug 2023); Azure Database for MariaDB (Sep 2025), Media Services (Jun 2024), Blueprints (Jul 2026).
