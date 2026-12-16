# Security Policy

## Supported versions

The catalog is a static data project; only the latest `main` is maintained. Older tags
are kept for reference and do not receive fixes.

| Version | Supported |
|---|---|
| `main` / latest release | ✅ |
| Older releases | ❌ |

## What is in scope

The project ships Python build scripts and a static HTML/CSS/JS site with no server,
no accounts, and no third-party dependencies. Reports are most useful for:

- Cross-site scripting or injection in the generated pages or search/filter logic
- A build script that follows untrusted data paths (for example a crafted data row
  writing outside `out/` or `site/`)
- A leaked credential or token committed to the repository or its history

## Reporting a vulnerability

Please **do not** open a public issue for security reports. Use GitHub's private
vulnerability reporting:

**https://github.com/kiranopatil/Multi-Cloud-Catalog/security/advisories/new**

Include the affected commit, steps to reproduce, and impact. Expect an initial reply
within a few days; fixes are released as a normal catalog version and noted in
[CHANGELOG.md](CHANGELOG.md).

## Data accuracy

Wrong or outdated service data is not a security issue. Open an issue with the
[data correction template](https://github.com/kiranopatil/Multi-Cloud-Catalog/issues/new?template=data_correction.yml)
instead.
