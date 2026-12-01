# Ryoji Kubo’s academic website

A small academic homepage for <https://ryojikubo.com/>. Plain HTML and CSS,
system fonts, no JavaScript, and no application build step. Static files live
in `site/`; GitHub stores the source and history.

Cloudflare Workers Static Assets now serves `https://ryojikubo.com`. The apex
domain passed HTTPS and asset checks on 2026-12-01. The `www` redirect, HTTP-to-HTTPS
redirect, and GitHub Pages retirement are still pending. Wrangler records the
apex custom domain and keeps the temporary `workers.dev` address available during
the transition, with version URLs disabled.

## Preview locally

From this repository, run:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

Open <http://127.0.0.1:8000>. Refresh after editing; stop the server with `Ctrl+C`.
Use the local server so browsers can load the shared SVG icons. Python is only a
development tool; the published website has no runtime dependencies.

## Edit the site

| Task | File |
| --- | --- |
| Edit your bio, research, papers, news, awards, teaching, service, or profile links | [`site/index.html`](site/index.html) |
| Edit powerlifting, the places map, or other personal notes | [`site/personal.html`](site/personal.html) |
| Adjust typography, colors, or spacing | [`site/styles.css`](site/styles.css) |
| Add a portrait, CV, or paper PDF | `site/assets/` |
| Configure Cloudflare static asset hosting | [`wrangler.jsonc`](wrangler.jsonc) |
| Update search engine URLs when adding a page | Canonical/Open Graph tags in the HTML and [`site/sitemap.xml`](site/sitemap.xml) |

Profile icons appear beneath the name and affiliation. Publications include
short summaries and venue/preprint labels. News, Awards, Teaching, and
Professional service use dated lists. A separate Personal page contains the
powerlifting note, OpenIPF link, and a world map of places lived for six months
or more. Singapore is marked as the current home.

## Check changes

```sh
python3 scripts/check_site.py
git diff --check
```

The offline check catches broken local HTML links, missing assets, duplicate IDs,
basic document omissions, canonical/Open Graph inconsistencies, and sitemap or
robots sitemap-reference errors. It does not validate external URLs or replace a
browser review. Check the page on desktop and mobile, with keyboard navigation,
and at 200% zoom after layout changes.

## Deploy with Cloudflare Workers Builds

After reviewing and committing the preparation, push it to `main` and connect
the existing repository under **Cloudflare → Workers & Pages → Create
application → GitHub**. Choose a Worker, not a Pages project. Authorize the
Cloudflare Workers & Pages GitHub App for this repository.

| Setting | Value |
| --- | --- |
| Worker name | `ryojikubo-website` (must match Wrangler) |
| Production branch | `main` |
| Root directory | Repository root (`/`), not `site/` |
| Build command | `python3 scripts/check_site.py` |
| Deploy command | `npx --yes wrangler@4 deploy` |
| Preview builds | Disabled in **Settings → Build → Branch control** |

The build command validates the existing files; it does not compile anything.
Cloudflare supplies Python and Node in its build environment and handles build
authentication. No package manifest, Worker script, assets binding, or GitHub
API-token secret is needed. Wrangler is a deployment tool fetched by `npx`.
The command follows Wrangler 4 updates; an exact version can be used if needed.

Select **Save and Deploy**, then test the provided address of the form
`https://ryojikubo-website.<account-subdomain>.workers.dev`. Check `/`,
`/index.html`, `/personal.html`, both pages' navigation, the portrait, icons,
map, stylesheet, `/robots.txt`, and `/sitemap.xml`. A missing URL must return
404. Confirm the deployed commit matches `main`. Future pushes to `main`
automatically run the validation and deploy only if it succeeds. Cloudflare's
validation is necessary because its build does not wait for GitHub Actions.

For a Cloudflare-compatible local preview, use a supported Node release
(currently Node 22.12 or later) and run:

```sh
npx --yes wrangler@4 dev --local
```

The Python preview needs no Node or package installation, but does not emulate
Cloudflare routing. `assets.html_handling: "none"` preserves `.html` URLs.
`site/_redirects` internally serves `/index.html` at `/` with status 200.
Unknown paths return 404; there is no single-page-app fallback.

## Complete the domain migration

The apex cutover below has been completed and verified. Retain these instructions
for reference; continue with the redirects and retirement steps.

Do this only after the temporary deployment works and the live cutover is
approved. Save the existing DNS records first and keep GitHub Pages published
during testing. In the Worker, use **Settings → Domains & Routes → Add → Custom
Domain** for `ryojikubo.com`. At cutover, replace the four GitHub Pages apex A
records with Cloudflare's managed Worker record. Do not point the domain at
`workers.dev`. If the dashboard cannot replace the existing records, remove
only those four A records immediately before adding the custom domain.

Check that the domain and certificate are active and both pages load over
HTTPS. Cached DNS may still reach GitHub Pages, so retain its domain setting
and deployment through the old TTL and verify from another network before
retiring it. A brief DNS or certificate transition is still possible.

Configure a **Redirect Rule** for `www.ryojikubo.com` that preserves path and
query string and redirects both HTTP and HTTPS to `https://ryojikubo.com` with
status 301. Replace the old `www` GitHub CNAME with a **proxied** A record
`www → 192.0.2.0`, as documented for Cloudflare originless redirects. Make the
rule ready before changing this record. Enable **SSL/TLS → Edge Certificates
→ Always Use HTTPS** after certificates work.

After the custom domain works, record its route in Wrangler so later deploys
preserve it. When the temporary testing address is no longer needed, use:

```json
"workers_dev": false,
"preview_urls": false,
"routes": [
  { "pattern": "ryojikubo.com", "custom_domain": true }
]
```

These are top-level fields to merge into the existing configuration, retaining
the name, compatibility date, and assets settings. Keep preview builds disabled;
`preview_urls` controls version URLs, not the separate branch Preview feature.
Remove any existing branch Previews if they were created. Verify that old test
URLs no longer serve the site after deployment.

Only after Cloudflare is verified, replace the GitHub Pages workflow with a
validation-only workflow, preserving checks on pushes and pull requests. Then
unpublish Pages in **GitHub → Settings → Pages**, and disable its publishing
source. Unpublishing alone is insufficient while a Pages deploy workflow can
publish again. The old `ryoji-kubo.github.io` site will cease serving the
website; Cloudflare cannot redirect a hostname owned by GitHub.

Repository renaming and private visibility can follow separately. The Worker
name and public domain do not depend on the repository name. After renaming,
update the local Git remote, verify the GitHub App still has repository access,
and confirm a new push triggers a Cloudflare deployment. Reconnect the renamed
repository in the Worker's build settings if necessary; keep the same Worker.

Only `site/` is deployed. All committed files remain visible while the source
repository is public. To undo a content change, revert its commit and push;
avoid reverting deployment configuration to the temporary migration state.

Static asset requests and storage are currently free. Workers Free allows
20,000 assets, 25 MiB per file, and 3,000 build minutes per month. Stay on the
Free plan; this site needs no paid add-ons. Domain renewal remains separate.

References: [Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/),
[custom domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/),
[HTML handling](https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/),
[redirect rules](https://developers.cloudflare.com/rules/url-forwarding/),
[static asset billing](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/),
[asset limits](https://developers.cloudflare.com/workers/platform/limits/), and
[build limits](https://developers.cloudflare.com/workers/ci-cd/builds/limits-and-pricing/).
Checked 2026-12-01.

The root `.gitignore` allows only these website and maintenance paths; other
root files and folders stay local. New assets within `site/` are included
automatically. To intentionally share a new top-level path, add an exception to
`.gitignore` first.

## Icons

The four profile icons are from [Bootstrap Icons](https://icons.getbootstrap.com/),
stored locally as SVG symbols. Their MIT license is included in
[`site/assets/profile-icons-LICENSE.txt`](site/assets/profile-icons-LICENSE.txt).

## Places map

The map is a local SVG in the same colors and fonts as the page. It works without
JavaScript, map services, or API keys. City dots and their numbered labels live in
`site/personal.html`, followed by a text list of the same places. The numbers are
identifiers, not a timeline. The ring and “Current home” label identify Singapore.
Use city and country names, spelling out countries and omitting states or
prefectures. Singapore appears once, with “Current home” beneath it.

The land outline uses [Natural Earth’s public-domain data](https://www.naturalearthdata.com/about/terms-of-use/)
with an Equal Earth projection. To regenerate the outline, download
[`ne_110m_land.geojson`](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson)
and run `python3 scripts/build_map.py /path/to/ne_110m_land.geojson`. This is only
needed when replacing the outline; normal editing and publishing need no build.

For a new city, use `project(longitude, latitude)` from `scripts/build_map.py` to
calculate its position in the map’s `1000 × 500` viewBox. Add a `.map-place` group
and a matching `.places-list` item. Keep dots at their projected positions and
offset only the leader lines and number labels. End each line at the center of
its number circle and draw the opaque circle over it, keeping the connection
intact as the circle grows on mobile. Check nearby markers at mobile widths.
To change the current home, move `.map-place--current`, the ring, and
`.place-current` to the new city and update the surrounding text.
