# Contributing

The catalog is hand-curated data plus a small deterministic build. Adding a service is a
one-line edit; adding a capability is a one-line edit. This guide covers both, plus the
style rules that keep the tables readable.

- [Before you start](#before-you-start)
- [Add a service](#add-a-service)
- [Add a capability](#add-a-capability)
- [Record a gap](#record-a-gap)
- [Mark a retirement](#mark-a-retirement)
- [Writing style](#writing-style)
- [Rebuild and verify](#rebuild-and-verify)
- [Commit](#commit)

## Before you start

```bash
python3 build.py   # should print: validation: clean   (exit 0)
```

If it does not, fix that first — otherwise you cannot tell your mistake from a
pre-existing one. Nothing needs installing; the scripts use only the standard library.

## Add a service

1. Open the provider's file: `data/aws.py`, `data/gcp.py`, `data/azure.py` or `data/oci.py`.
2. Find the `# ---------------- <Category> ----------------` comment for the right category.
3. Add a 5-tuple **inside that block**, keeping the category label in the first field:

```python
    ("Compute", "EC2",
     "Resizable virtual servers with a choice of OS, CPU, memory, and networking",
     "active", ""),
```

Rules:

- **Name** it exactly as the vendor does, including spacing: `BigQuery`, `Microsoft Entra
  ID`, `OCI Functions`. No marketing suffixes ("now with AI").
- **One sentence, no trailing period**, 30–85 characters, describing the job it does.
- **Status** is `active` unless you can name the retirement or replacement.
- **Note** stays `""` unless there is something a reader would otherwise get wrong.

If the service genuinely belongs to two categories (CloudFront: Networking *and* Media
delivery), add the same tuple twice with different category labels — the build merges
them and keeps one record. See
[the merge rule](DATA-MODEL.md#the-also_in-merge-rule).

## Add a capability

Open `data/equiv.py` and add a 7-tuple in the right category block:

```python
    ("Compute", "Managed Kubernetes",
     "Control plane managed by the provider; you run the worker nodes.",
     "EKS", "GKE", "AKS", "OKE"),
```

The capability name should be vendor-neutral — what a user wants to do, not what one
vendor calls it. Good: `Globally distributed SQL`, `Wide-column / Cassandra`,
`Just-in-time privileged access`. Bad: `Spanner-like`, `AWS X-Ray equivalent`.

Order within a category does not matter; the build sorts alphabetically.

## Record a gap

If a provider has nothing first-party, do **not** leave a dash or invent a stretch:

```python
    ("Analytics & Data", "Managed Airflow",
     "Provider-run Apache Airflow for DAG scheduling.",
     "MWAA", "Cloud Composer",
     "— no managed Airflow; Data Factory or Databricks workflows",
     "— no managed Airflow; Data Integration or Data Flow pipelines"),
```

- Start the cell with an em-dash `—` (U+2014), then a 40–65 character clause: what is
  missing and what teams do instead.
- A cell that starts with a plain hyphen, an en dash, or is empty fails validation,
  because a dash alone tells the reader nothing and the renderer keys on the em-dash.
- The note is styled as a gap in the site and travels into CSV/JSON/markdown unchanged.

## Mark a retirement

Change the status and replace the note with a full sentence including month and year:

```python
    ("Database", "QLDB",
     "Append-only ledger with a cryptographically verifiable change history",
     "retired", "End of support July 2025; pair Aurora or DynamoDB with an audit trail instead"),
```

- Use the real month name, not `Jul`.
- Say what to use instead when a replacement exists; say so plainly when it does not
  (`no direct replacement for simulation`).
- Do not delete retired rows. They are the answer to "whatever happened to X?". The
  generated `out/LIFECYCLE.md` collects them automatically.

## Writing style

| Rule | Why |
|---|---|
| Service descriptions: no trailing period | They sit in table cells; periods add noise |
| Capability explanations: full sentence, trailing period | They are read as a definition, and the markdown column expects prose |
| No "easily", "simply", "powerful", "seamless" | Marketing words, no information |
| Name the mechanism: "columnar", "sidecar", "anycast" | Distinguishes near-identical services |
| Product names keep the vendor's spelling; surrounding prose is mostly American English (`organization`, `optimized`) | Do not churn a line just to change spelling |
| Keep `—` (em-dash) for gaps, `·` for inline separators | The renderer keys on the em-dash |

## Rebuild and verify

```bash
python3 build.py          # data -> out/, prints validation
python3 build_site.py     # -> site/*.html
python3 build_single.py   # -> site/multicloud.html
```

Then check three things:

```bash
python3 -c "import json;c=json.load(open('out/catalog.json'))['services'];print(len(c))"
grep -c '"' out/comparison.csv                    # rows + 1 header
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/aws.html
```

If you are hosting locally with `./serve.sh start`, no restart is needed — the server
reads from disk on every request. Hard-reload the browser (`Ctrl+Shift+R`) if a page
looks stale.

## Refresh README screenshots

The three images under `docs/screenshots/` are captured from `site/` with headless
Chromium. Refresh them after a layout or count change:

```bash
for pair in overview:index provider:aws compare:vs; do
  name=${pair%%:*}; page=${pair##*:}
  chromium --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
    --force-device-scale-factor=1 --window-size=1440,900 \
    --virtual-time-budget=3000 \
    --screenshot="docs/screenshots/$name.png" "file://$PWD/site/$page.html"
done
```

## Commit

Keep the generated artifacts in the commit, so a clone renders without a build:

```bash
git add -A
git commit -m "aws: add Bedrock Guardrails; note QLDB retirement"
```

One logical change per commit. If you rebuilt, the diff will include the timestamp line
in seven `site/*.html` files — that is expected, not a mistake.
