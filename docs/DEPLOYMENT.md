# Deployment

The site is static: six HTML files, one stylesheet, one script. Anything that can serve
files can serve it.

- [What is actually static](#what-is-actually-static)
- [Option 1 — open the file](#option-1--open-the-file)
- [Option 2 — local server](#option-2--local-server)
- [Option 3 — GitHub Pages](#option-3--github-pages)
- [Option 4 — any other host](#option-4--any-other-host)
- [The single-file build](#the-single-file-build)
- [Caching and stale pages](#caching-and-stale-pages)

## What is actually static

| Path | Needed at runtime | Notes |
|---|---|---|
| `site/*.html` | yes | Relative links only (`aws.html`, `assets/style.css`) |
| `site/assets/style.css` | yes | ~11 KB, no web fonts, no imports |
| `site/assets/app.js` | yes | ~4 KB of vanilla JS |
| `site/standalone/index.html` | optional | 450 KB duplicate of `multicloud.html` |
| `site/.nojekyll` | GitHub Pages | Stops Jekyll from ignoring files |
| `out/` | no | Source material for spreadsheets/scripts |
| `data/`, `build*.py` | no | Only needed to rebuild |

No server-side code, no environment variables, no build step on the host.

## Option 1 — open the file

```
file:///home/admin/multicloud-catalog/site/index.html
```

Works fully: filtering, theming, hash navigation. The only difference from HTTP is that
the browser may treat each `file://` page as its own origin, so the theme preference does
not carry between pages. Fine for a quick look.

## Option 2 — local server

`serve.sh` wraps `python3 -m http.server` so you do not have to remember the flags:

```bash
./serve.sh start      # binds 0.0.0.0:8080, prints local + LAN URLs
./serve.sh status
./serve.sh stop
./serve.sh restart
PORT=9000 ./serve.sh start
```

It writes `.serve.pid` and `serve.log` in the project root (both git-ignored) and refuses
to start if the port is already taken. Started with `setsid nohup`, so it survives the
shell that launched it — but not a reboot. For a permanent local service you would install
a systemd unit; none is set up here.

Equivalent one-liner without the script:

```bash
cd site && python3 -m http.server 8080 --bind 0.0.0.0
```

**Expect the machine to be behind NAT.** A bridged interface (e.g. `192.168.0.7`) is
reachable from the LAN; a VirtualBox NAT interface (`10.0.2.15`) is not. Reaching it from
outside the network needs a port forward on the router, which is out of scope for a
read-only reference site.

## Option 3 — GitHub Pages

The live site is published from the **`gh-pages` branch**, whose root is a snapshot of
`site/`: <https://kiranopatil.github.io/Multi-Cloud-Catalog/>. It is configured as
*Settings → Pages → Build and deployment → Source: Deploy from a branch* → `gh-pages` /
`/`. GitHub only accepts `/` or `/docs` as the folder for a branch source, which is why
the snapshot branch exists — the committed `site/` directory cannot be selected directly.

After rebuilding, refresh the branch:

```bash
python3 build.py && python3 build_site.py && python3 build_single.py
git add -A && git commit -m "rebuild site" && git push
git subtree push --prefix site origin gh-pages
```

**Automatic rebuilds (optional).** The repository also carries
[`docs/pages-workflow.yml`](pages-workflow.yml), a ready-to-use GitHub Actions workflow
that rebuilds from `data/` on every push to `main` and publishes `site/`. To enable it,
create `.github/workflows/pages.yml` with that content through the GitHub web UI (pushing
a workflow file with a git client requires the `workflow` OAuth scope), then switch
*Settings → Pages → Source* to **GitHub Actions**. The workflow needs no secrets;
`actions/configure-pages`, `upload-pages-artifact` and `deploy-pages` use the
short-lived `GITHUB_TOKEN`.

Because the site lives under a subpath (`/Multi-Cloud-Catalog/`), both methods rely on
the relative links already in the HTML. No `<base>` tag is needed.

Every generated page carries Open Graph and Twitter card metadata, using
`site/assets/social-preview.png` (copied from `.github/social-preview.png` at build time)
for link previews. The **repository** social preview is separate and has no API: upload
the same image once via **Settings → Social preview → Edit → Upload an image**.

## Option 4 — any other host

Copy the contents of `site/` to any static host — S3 + CloudFront, Netlify, Cloudflare
Pages, nginx, an SMB share:

```bash
tar -C site -czf site.tar.gz .
# or, to include nothing but the single file:
cp site/multicloud.html /var/www/html/catalog.html
```

Nothing under `site/` needs a rewrite or redirect: `index.html` is the entry point and
every link is relative.

## The single-file build

`site/multicloud.html` contains all six pages as tabs, with CSS and JS inlined and every
link rewritten to a hash. It is the right artifact when you cannot host a directory:

- email it, or drop it in a chat,
- open it from a USB stick,
- attach it as a report appendix,
- serve it as a single route (`/catalog`) on an existing site.

`site/standalone/index.html` is byte-identical, named so that a host which looks for
`index.html` finds it. Regenerate both with `python3 build_single.py`.

## Caching and stale pages

The server sends no cache headers, but browsers still cache. If a page looks old:

- hard-reload: `Ctrl+Shift+R` / `Cmd+Shift+R`,
- check the footer stamp: `Generated 15 Dec 2026, 09:31 UTC` — it is baked in at build
  time, so a mismatch means you are looking at a cached copy,
- confirm what the server has: `curl -s http://127.0.0.1:8080/index.html | grep Generated`.

There is no service worker, no CDN cache and no server-side rendering, so a normal reload
after a rebuild is always sufficient.
