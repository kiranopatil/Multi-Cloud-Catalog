# Architecture

Five data modules go in one end, four output formats come out the other. There is no
framework, no dependency graph, no cache — just functions that take lists and return
strings.

- [Why generated](#why-generated)
- [Pipeline](#pipeline)
- [Module map](#module-map)
- [Build order](#build-order)
- [How the single-file build works](#how-the-single-file-build-works)
- [Invariants](#invariants)
- [Adding a fifth provider](#adding-a-fifth-provider)
- [Known trade-offs](#known-trade-offs)

## Why generated

The first version of this catalog was hand-written markdown. It had three copies of the
same facts (a spreadsheet, a page per provider, a comparison table) and they disagreed
within a week. The fix is the usual one: one source of truth per fact, and a build that
fails when a fact is malformed.

The source of truth is a Python list. That was chosen over YAML/JSON/CSV because:

- no parser or schema dependency,
- comments survive next to the rows they explain,
- a typo produces a syntax error or a validation warning, not a silently empty column,
- `git diff` is one line per change.

## Pipeline

```
data/aws.py ─┐
data/gcp.py ─┤
data/azure.py┼─► build.build_catalog() ──► records[] ─┬─► out/catalog.json
data/oci.py ─┘                          │             ├─► out/catalog.csv
                                        │             └─► out/README.md
                                        │             └─► out/LIFECYCLE.md
data/equiv.py ─► build.build_comparison() ─► rows[] ──┬─► out/comparison.json
                                                      ├─► out/comparison.csv
                                                      └─► out/COMPARISON.md

records[] + rows[] ─► build_site.index_body()   ─┐
                   ─► build_site.provider_body() ├─► site/*.html
                   ─► build_site.vs_body()      ─┘

site/*.html bodies ─► build_single.py ─► site/multicloud.html
```

`build_site.py` and `build_single.py` both import the same body-rendering functions, so
the multi-page site and the single-file build cannot diverge in markup. The only
difference is that the single-file build rewrites `href="aws.html"` into `href="#aws"`
and wraps each body in a tab panel.

## Module map

| Module | Responsibility | Notable functions |
|---|---|---|
| `data/*.py` | Facts only: names, categories, statuses, notes | — |
| `build.py` | Validate facts, merge duplicates, emit data artifacts | `build_catalog`, `build_comparison`, `write_csv`, `write_comparison_md`, `write_lifecycle_md` |
| `build_site.py` | HTML, CSS and client JS for the multi-page site | `page`, `index_body`, `provider_body`, `vs_body`, `build_stamp` |
| `build_single.py` | Inline the pages into one file with tabs | `to_single`, `TABS`, `SINGLE_JS` |
| `serve.sh` | Start/stop/status a local `http.server` | — |

`build.py` has no HTML in it; `build_site.py` has no data in it. That split is what makes
it safe to add an output format: write a new writer that takes `records`/`rows`.

## Build order

The three scripts are independent, but the suffix build reads what the site build writes:

```bash
python3 build.py          # writes out/      — needs data/ only
python3 build_site.py     # writes site/     — needs data/ only
python3 build_single.py   # writes site/multicloud.html — imports build_site
```

In practice `build_single.py` only needs `build_site.py` importable, not `site/` to exist.
Running all three takes well under a second.

## How the single-file build works

1. Each page body is produced by the same function used for the multi-page site.
2. `to_single()` rewrites relative links to in-page hashes.
3. Bodies are wrapped as `<section data-panel="aws">` and only the active one is shown.
4. `SINGLE_JS` handles hash routing (`#aws`, `#vs`), the theme toggle, and **one
   independent filter scope per tab** — searching on the OCI tab does not filter AWS.
5. CSS and JS are inlined; the result references no external URL, so it works from
   `file://`, inside an email attachment, or from a USB stick.

Output is about 450 KB uncompressed.

## Invariants

These are the things that must stay true, and where they are enforced:

| Invariant | Enforced by |
|---|---|
| Service tuple has 5 fields | `build_catalog` |
| Comparison tuple has 7 fields | `build_comparison` |
| Category is known | `build_catalog` / `build_comparison` |
| Status is one of four | `build_catalog` |
| Description is 30–85 characters | `build_catalog` |
| No duplicate service in a category | `build_catalog` |
| `also_in` copies repeat the same description, status and note | `build_catalog` |
| No duplicate capability | `build_comparison` |
| Gap cells start with an em-dash and are not empty | `build_comparison` |
| Provider counts are unique, not row counts | `also_in` merge |
| Every page carries a build stamp | `build_stamp()` shared by both builds |

Counts to keep an eye on after a data change: 722 services, 148 capabilities, 870 table
rows in the single page (722 + 148).

## Adding a fifth provider

The provider list is explicit, not discovered. To add, say, Alibaba Cloud:

1. `data/alibaba.py` with `PROVIDER` and `SERVICES`, following the 5-tuple format.
2. `build.py`: import it and append to `PROVIDERS`.
3. `build_site.py`: add an entry to `META` (label, accent colour, output filename) and
   to `ORDER`.
4. `build_single.py`: nothing — it derives tabs from `META`.
5. Add the provider to `data/equiv.py` rows only if you also widen the 7-tuple format;
   otherwise leave the comparison at four columns.

Step 5 is the honest limitation: the comparison matrix is hard-coded to four providers.
Widening it means changing the tuple shape, the CSV header, the table header and the
`ORDER` loop — roughly a 30-line change, but it touches every consumer of `rows`.

## Known trade-offs

- **Committed build output.** `out/` and `site/` are in git so a clone opens a working
  site. The cost is diff noise: every rebuild changes the timestamp in seven HTML files.
- **Timestamp, not content hash.** The footer answers "is this current?" but cannot prove
  which data revision produced the page.
- **No automated lifecycle checks.** Retirement dates are prose in notes, not a field.
  There is no test that fails when a `retired` service is still marked `active` — it
  depends on review.
- **No search index.** Filtering is a substring match over a `data-text` attribute built at
  build time. Fine for 870 rows; would need replacing beyond a few thousand.
- **Four-provider matrix.** Adding a provider is cheap until you reach the comparison
  table, which is where the fixed tuple width shows up.
