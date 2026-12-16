# Data model

Everything in this project derives from five plain-Python modules. There is no database,
no schema file, no ORM — just tuples in `data/*.py`, validated at build time.

- [Service rows](#service-rows)
- [Comparison rows](#comparison-rows)
- [Categories](#categories)
- [Statuses](#statuses)
- [The `also_in` merge rule](#the-also_in-merge-rule)
- [Gap cells](#gap-cells)
- [Provider metadata](#provider-metadata)
- [What the build checks](#what-the-build-checks)

## Service rows

Each provider file holds a `SERVICES` list of 5-tuples:

```python
# (category, service, description, status, note)
SERVICES = [
    ("Compute", "EC2",
     "Resizable virtual servers with a choice of OS, CPU, memory, and networking",
     "active", ""),
    ("Database", "QLDB",
     "Append-only ledger with a cryptographically verifiable change history",
     "retired", "End of support July 2025; pair Aurora or DynamoDB with an audit trail instead"),
]
```

| Field | Rules |
|---|---|
| `category` | Must be one of the [14 categories](#categories). Controls grouping and sort order on every page. |
| `service` | The provider's own product name, e.g. `EC2`, `GKE`, `Microsoft Entra ID`. Unique per provider. |
| `description` | One sentence, no trailing period, 30–85 characters. Says what it *does*, not what it is called. |
| `status` | `active`, `legacy`, `deprecated` or `retired`. See [statuses](#statuses). |
| `note` | Empty string, or a full sentence for renames, retirements and gotchas. Never a fragment like `TBD`. |

Descriptions are deliberately terse enough to sit in a table cell and specific enough to
be useful without a second click — "Managed Kubernetes" is rejected in review,
"Managed Kubernetes control plane wired into AWS networking and IAM" is accepted.

## Comparison rows

`data/equiv.py` holds a `ROWS` list of 7-tuples:

```python
# (category, capability, explanation, aws, gcp, azure, oci)
("Compute", "Managed Kubernetes",
 "Control plane managed by the provider; you run the worker nodes.",
 "EKS", "GKE", "AKS", "OKE"),
```

| Field | Rules |
|---|---|
| `capability` | Vendor-neutral name for the job to be done, e.g. `Wide-column / Cassandra`. Unique. |
| `explanation` | One sentence defining the capability, roughly 40–85 characters. Shown under the name in the matrix and as the "What it is" column in markdown. |
| `aws` `gcp` `azure` `oci` | The provider's service name, or a [gap cell](#gap-cells). Multiple services may be joined with ` + ` or ` / `. |

Capabilities are sorted by category, then alphabetically by capability name, so adding a
row in the middle of the file does not disturb the output order.

## Categories

Fourteen, in this fixed order — the order drives the site navigation, the table sections
and the sort key in `catalog.json`:

```
Compute                  Migration              DevOps & Developer
Storage                  Management & Governance Media & End User
Database                 Serverless & Integration Edge & Hybrid
Networking               Analytics & Data        IoT & Specialized
Security & Identity      AI & ML
```

A new category means editing `CATEGORIES` in `build.py` *and* the `ORDER`/`CSS` handling
in `build_site.py`. Adding a service to an existing category needs no code change.

## Statuses

| Status | Meaning | Count (Dec 2026) |
|---|---|---|
| `active` | Generally available. Includes renamed services — the old name goes in `note`. | 691 |
| `legacy` | Still supported, but a newer service is the default choice. | 3 |
| `deprecated` | Closed to new customers, or no new features; a replacement exists. | 10 |
| `retired` | Shut down, or past its published end-of-support date. | 18 |

`retired` and `deprecated` rows stay in the catalog on purpose: they are the answer to
"whatever happened to X?". The generated [`out/LIFECYCLE.md`](../out/LIFECYCLE.md) lists
all 31 non-active services with their notes.

## The `also_in` merge rule

Some services genuinely belong to two categories — CloudFront is both Networking and
Media delivery, EBS is both Compute and Storage. Rather than pick one and lose
information, list the row twice:

```python
SERVICES = [
    ("Compute", "Lightsail", "Fixed-price VPS bundles with a simple console for small projects", "active", ""),
    # ... many rows later ...
    ("Edge & Hybrid", "Lightsail", "Fixed-price VPS bundles with a simple console for small projects", "active", ""),
]
```

`build_catalog()` keeps the **first** occurrence as the primary record and appends later
categories to its `also_in` list. Consequences:

- provider counts stay **unique** (722 records, not the 770 raw rows),
- a service appears once per provider page, under its primary category,
- `catalog.json` / `.csv` expose the secondary categories in `also_in`,
- check both copies agree: description, status and note must match, or the build warns.

## Gap cells

A provider with no first-party answer is not left blank:

```python
("Analytics & Data", "Managed Airflow",
 "Provider-run Apache Airflow for DAG scheduling.",
 "MWAA", "Cloud Composer",
 "— no managed Airflow; Data Factory or Databricks workflows",
 "— no managed Airflow; Data Integration or Data Flow pipelines"),
```

Rules:

- The cell **must start with an em-dash** (`—`, U+2014). That single character is what
  the renderer, the gap counter and the "gaps only" filter look for.
- After the dash, one short clause: what the provider lacks and what people do instead.
  Aim for 40–65 characters so it wraps to two or three lines in the table.
- Do not invent a "close enough" product. If the fit is arguable, pick the service and
  explain the difference in the capability `explanation` instead.
- The note travels unchanged into `comparison.json`, `comparison.csv` and
  `COMPARISON.md`, so spreadsheet readers get the workaround too.

There are 57 gap cells today. `out/COMPARISON.md` and the site both count coverage per
provider (AWS 146/148, GCP 129/148, Azure 142/148, OCI 118/148).

## Provider metadata

Each module starts with a `PROVIDER` dict:

```python
PROVIDER = {
    "id": "aws",
    "name": "Amazon Web Services",
    "short": "AWS",
    "vendor": "Amazon",
    "docs": "https://aws.amazon.com/products/",
}
```

`id` must match `data/<id>.py`, `short` is what the tables and badges show, and `docs`
becomes the "official docs" link in JSON output. `build_site.py` also has a `META` table
that adds the provider's accent colour and output filename — keep the two in step when
adding a fifth provider.

## What the build checks

`build.py` refuses to write a half-broken artifact. It reports:

- a service tuple that is not exactly 5 fields,
- a comparison tuple that is not exactly 7 fields,
- a category not in `CATEGORIES`,
- a status not in `STATUSES`,
- a description outside 30–85 characters,
- a duplicate service name within one category,
- a service listed under a second category whose description, status or note differs
  from the primary row,
- a comparison cell that is empty or starts with a hyphen or en dash instead of an
  em-dash.

Warnings print after the counts, the build exits non-zero, and the output is still
written so you can inspect the result. `validation: clean` means none of the above fired.
