#!/usr/bin/env python3
"""Build a multi-cloud service catalog from the data/ modules.

Outputs (in ./out):
  catalog.json      - flat list of every service, one record per row
  catalog.csv       - same data as CSV (spreadsheet / flashcard friendly)
  comparison.json   - capability -> provider equivalence matrix
  comparison.csv    - same matrix as CSV
  COMPARISON.md     - readable side-by-side sheet, grouped by category
  README.md         - what's in here + counts
"""

import csv
import json
import sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from data import aws, gcp, azure, oci, equiv  # noqa: E402

OUT = ROOT / "out"

PROVIDERS = [aws, gcp, azure, oci]

CATEGORIES = [
    "Compute",
    "Storage",
    "Database",
    "Networking",
    "Security & Identity",
    "Migration",
    "Management & Governance",
    "Serverless & Integration",
    "Analytics & Data",
    "AI & ML",
    "DevOps & Developer",
    "Media & End User",
    "Edge & Hybrid",
    "IoT & Specialized",
]

STATUSES = {"active", "legacy", "deprecated", "retired"}


def build_catalog():
    merged = OrderedDict()
    problems = []

    for mod in PROVIDERS:
        pid = mod.PROVIDER["id"]
        for row in mod.SERVICES:
            if len(row) != 5:
                problems.append(f"{pid}: expected 5 fields, got {len(row)}: {row}")
                continue
            category, service, desc, status, note = row
            if category not in CATEGORIES:
                problems.append(f"{pid}: unknown category {category!r} ({service})")
            if status not in STATUSES:
                problems.append(f"{pid}: unknown status {status!r} ({service})")
            if not 30 <= len(desc) <= 85:
                problems.append(
                    f"{pid}: description for {service!r} is {len(desc)} characters (want 30-85)"
                )

            key = (pid, service)
            if key in merged:
                previous = merged[key]
                # same service listed under another category: keep first as primary
                if category != previous["category"]:
                    for field, value in (("description", desc), ("status", status), ("note", note)):
                        if previous[field] != value:
                            problems.append(
                                f"{pid}: {service!r} listed again in {category!r} has a "
                                f"different {field} than its primary row"
                            )
                    previous["also_in"].append(category)
                else:
                    problems.append(f"{pid}: duplicate row for {service!r} in {category!r}")
                continue

            merged[key] = {
                "provider_id": pid,
                "provider": mod.PROVIDER["short"],
                "provider_name": mod.PROVIDER["name"],
                "vendor": mod.PROVIDER["vendor"],
                "category": category,
                "also_in": [],
                "service": service,
                "description": desc,
                "status": status,
                "note": note,
                "docs": mod.PROVIDER["docs"],
            }

    records = list(merged.values())

    # stable order: category, then provider, then name
    cat_index = {c: i for i, c in enumerate(CATEGORIES)}
    prov_index = {p.PROVIDER["id"]: i for i, p in enumerate(PROVIDERS)}
    records.sort(
        key=lambda r: (
            cat_index.get(r["category"], 99),
            prov_index[r["provider_id"]],
            r["service"].lower(),
        )
    )
    return records, problems


def build_comparison():
    problems = []
    rows = []
    seen = set()
    for row in equiv.ROWS:
        if len(row) != 7:
            problems.append(f"equiv: expected 7 fields, got {len(row)}: {row}")
            continue
        category, capability, explanation, a, g, z, o = row
        if capability in seen:
            problems.append(f"equiv: duplicate capability {capability!r}")
        seen.add(capability)
        if category not in CATEGORIES:
            problems.append(f"equiv: unknown category {category!r} ({capability})")
        for prov, cell in (("aws", a), ("gcp", g), ("azure", z), ("oci", o)):
            stripped = cell.strip()
            if not stripped:
                problems.append(f"equiv: empty {prov} cell for {capability!r}")
            elif stripped[0] in "-–":
                problems.append(
                    f"equiv: {prov} cell for {capability!r} starts with {stripped[0]!r}; "
                    "use an em-dash (—) and add a workaround note"
                )
        if a.startswith("—") and g.startswith("—") and z.startswith("—") and o.startswith("—"):
            problems.append(f"equiv: all four providers are gaps for {capability!r}")
        rows.append(
            {
                "category": category,
                "capability": capability,
                "explanation": explanation,
                "aws": a,
                "gcp": g,
                "azure": z,
                "oci": o,
            }
        )
    cat_index = {c: i for i, c in enumerate(CATEGORIES)}
    rows.sort(key=lambda r: (cat_index.get(r["category"], 99), r["capability"].lower()))
    return rows, problems


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=fields, quoting=csv.QUOTE_ALL, lineterminator="\n"
        )
        writer.writeheader()
        for r in rows:
            out = {}
            for k in fields:
                v = r.get(k, "")
                if isinstance(v, list):
                    v = "; ".join(v)
                out[k] = v
            writer.writerow(out)


def write_comparison_md(path, rows, records):
    counts = Counter(r["provider"] for r in records)
    present = OrderedDict()
    for r in rows:
        present.setdefault(r["category"], 0)
        present[r["category"]] += 1

    lines = [
        "# Multi-Cloud Service Comparison",
        "",
        f"AWS vs GCP vs Azure vs OCI, grouped by capability. "
        f"{len(rows)} capabilities across {len(present)} categories.",
        "",
        "`-` marks a provider with no direct first-party equivalent; the cell then reads "
        "`— <what to use instead>`.",
        "",
        "## Contents",
        "",
    ]
    for cat, n in present.items():
        anchor = cat.lower().replace(" & ", "--").replace(" ", "-")
        lines.append(f"- [{cat}](#{anchor}) — {n} rows")

    current = None
    for r in rows:
        if r["category"] != current:
            current = r["category"]
            lines += [
                "",
                f"## {current}",
                "",
                "| Capability | What it is | AWS | GCP | Azure | OCI |",
                "|---|---|---|---|---|---|",
            ]
        lines.append(
            f"| {r['capability']} | {r['explanation']} | {r['aws']} | {r['gcp']} | {r['azure']} | {r['oci']} |"
        )
    lines += [
        "",
        "---",
        "",
        "## Service counts by provider",
        "",
        "| Provider | Services |",
        "|---|---|",
    ]
    for mod in PROVIDERS:
        lines.append(f"| {mod.PROVIDER['name']} ({mod.PROVIDER['short']}) | {counts[mod.PROVIDER['short']]} |")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_readme(path, records, comparison):
    by_provider = Counter(r["provider"] for r in records)
    by_category = Counter(r["category"] for r in records)
    status = Counter(r["status"] for r in records)

    lines = [
        "# Multi-Cloud Service Catalog",
        "",
        "Generated from the hand-curated data modules in `data/`. "
        "Re-run `python3 build.py` after editing them.",
        "",
        "## Files",
        "",
        "| File | Contents |",
        "|---|---|",
        "| `out/catalog.json` | Every service as a record (provider, category, status, note) |",
        "| `out/catalog.csv` | Same data, spreadsheet-friendly |",
        "| `out/comparison.json` | Capability matrix: one row per capability, 4 provider columns |",
        "| `out/comparison.csv` | Same matrix as CSV |",
        "| `out/COMPARISON.md` | Readable side-by-side tables by category |",
        "| `out/LIFECYCLE.md` | Every retired, deprecated and legacy service with its note |",
        "",
        "## Website",
        "",
        "`python3 build_site.py` renders a static site into `site/`:",
        "`index.html`, one page per provider (`aws.html`, `gcp.html`, `azure.html`, `oci.html`),",
        "and `vs.html` for the four-way comparison. It has search, category filters and a light/dark toggle,",
        "and works straight from `file://` or any static host.",
        "",
        "## Source layout",
        "",
        "| File | Contents |",
        "|---|---|",
        "| `data/aws.py` | AWS services |",
        "| `data/gcp.py` | Google Cloud services |",
        "| `data/azure.py` | Azure services |",
        "| `data/oci.py` | OCI services |",
        "| `data/equiv.py` | Capability equivalence matrix |",
        "| `build.py` | Validates + generates everything in `out/` |",
        "",
        "## Totals",
        "",
        f"- **{len(records)}** service entries across **{len(PROVIDERS)}** providers",
        f"- **{len(comparison)}** compared capabilities",
        "",
        "| Provider | Services |",
        "|---|---|",
    ]
    for mod in PROVIDERS:
        lines.append(f"| {mod.PROVIDER['short']} | {by_provider[mod.PROVIDER['short']]} |")

    lines += ["", "| Category | Services |", "|---|---|"]
    for cat in CATEGORIES:
        if by_category[cat]:
            lines.append(f"| {cat} | {by_category[cat]} |")

    lines += ["", "| Status | Count |", "|---|---|"]
    for s in ["active", "legacy", "deprecated", "retired"]:
        lines.append(f"| {s} | {status[s]} |")

    lines += [
        "",
        "## Notes",
        "",
        "- `status` is `active`, `legacy` (superseded but running), "
        "`deprecated` (closed to new customers / no new features), "
        "or `retired` (shut down or past end of support as of Dec 2026).",
        "- Retirements worth remembering: AWS QLDB (Jul 2025), S3 Object Lambda (Nov 2025), "
        "App Mesh (Sep 2026), WorkDocs (Apr 2025), OpsWorks (May 2024); "
        "GCP Cloud IoT Core (Aug 2023); "
        "Azure Database for MariaDB (Sep 2025), Media Services (Jun 2024), Blueprints (Jul 2026).",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def write_lifecycle_md(path, records):
    from datetime import datetime, timezone

    stamp = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    groups = [
        ("retired", "Retired", "Shut down, or past end of support."),
        ("deprecated", "Deprecated", "Still running, but closed to new customers or no longer receiving features."),
        ("legacy", "Legacy", "Superseded by a newer service; existing deployments keep working."),
    ]

    lines = [
        "# Service lifecycle notes",
        "",
        f"Generated {stamp} from `data/*.py` by `build.py` — do not edit by hand.",
        "",
        f"Of {len(records)} services in the catalog, "
        f"{sum(1 for r in records if r['status'] != 'active')} are not plain `active`.",
        "",
        "| Status | Count | Meaning |",
        "|---|---|---|",
    ]
    for key, label, meaning in groups:
        lines.append(f"| `{key}` | {sum(1 for r in records if r['status'] == key)} | {meaning} |")
    lines.append(
        f"| `active` | {sum(1 for r in records if r['status'] == 'active')} | Generally available. |"
    )

    for key, label, meaning in groups:
        subset = [r for r in records if r["status"] == key]
        if not subset:
            continue
        lines += ["", f"## {label}", "", meaning, ""]
        lines += ["| Provider | Service | Category | Note |", "|---|---|---|---|"]
        for r in sorted(subset, key=lambda r: (r["provider"], r["service"].lower())):
            note = (r["note"] or "—").replace("|", "\\|")
            lines.append(f"| {r['provider']} | {r['service']} | {r['category']} | {note} |")

    lines += [
        "",
        "## How status is decided",
        "",
        "- `retired` — the service no longer accepts new work, or its published end-of-support",
        "  date has passed as of the date above.",
        "- `deprecated` — new customers cannot sign up, or the provider has announced a",
        "  replacement and stopped adding features.",
        "- `legacy` — still available and supported, but a newer service is the default choice.",
        "- `active` — everything else, including services that were only renamed.",
        "",
        "Renamed services stay `active`; the former name lives in the note.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def print_problems(problems):
    if problems:
        print("\nVALIDATION WARNINGS:")
        for p in problems:
            print("  -", p)
    else:
        print("\nvalidation: clean")


def main():
    OUT.mkdir(exist_ok=True)

    records, p1 = build_catalog()
    comparison, p2 = build_comparison()
    problems = p1 + p2

    (OUT / "catalog.json").write_text(
        json.dumps(
            {
                "generated_by": "multicloud-catalog/build.py",
                "providers": [
                    {
                        "id": m.PROVIDER["id"],
                        "name": m.PROVIDER["name"],
                        "short": m.PROVIDER["short"],
                        "vendor": m.PROVIDER["vendor"],
                        "docs": m.PROVIDER["docs"],
                    }
                    for m in PROVIDERS
                ],
                "categories": CATEGORIES,
                "count": len(records),
                "services": records,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    write_csv(
        OUT / "catalog.csv",
        records,
        [
            "provider_id",
            "provider",
            "provider_name",
            "vendor",
            "category",
            "also_in",
            "service",
            "description",
            "status",
            "note",
        ],
    )

    (OUT / "comparison.json").write_text(
        json.dumps(
            {
                "generated_by": "multicloud-catalog/build.py",
                "columns": ["aws", "gcp", "azure", "oci"],
                "count": len(comparison),
                "capabilities": comparison,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    write_csv(
        OUT / "comparison.csv",
        comparison,
        ["category", "capability", "explanation", "aws", "gcp", "azure", "oci"],
    )

    write_comparison_md(OUT / "COMPARISON.md", comparison, records)
    write_readme(OUT / "README.md", records, comparison)
    write_lifecycle_md(OUT / "LIFECYCLE.md", records)

    print(f"services:    {len(records)}")
    print(f"capabilities:{len(comparison)}")
    for mod in PROVIDERS:
        n = sum(1 for r in records if r["provider_id"] == mod.PROVIDER["id"])
        print(f"  {mod.PROVIDER['short']:<6} {n}")
    print_problems(problems)

    # Write the artifacts even when there are problems so they can be inspected,
    # but fail the run so CI and editors notice.
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
