# Ryoji Kubo’s academic website

A small academic homepage for <https://ryojikubo.com/>. Plain HTML and CSS,
system fonts, no JavaScript, and no application build step. Static files live
in `site/`; GitHub stores the source and history.

Cloudflare Workers Static Assets serves the site. HTTP and `www` redirect to
`https://ryojikubo.com`, preserving paths and query strings. Hosting, HTTPS, and
redirects were verified on 2026-12-01. GitHub Actions validates changes;
Cloudflare Workers Builds deploys pushes to `main`.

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

The existing Worker is connected to the GitHub repository. Review its build
settings under **Cloudflare → Workers & Pages → ryojikubo-website → Settings →
Build**. Keep the Cloudflare Workers & Pages GitHub App authorized for this
repository, including after a rename or visibility change.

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

Run the local checks, review the diff, then commit and push intended changes to
`main`. Cloudflare runs validation and deploys only if it succeeds. GitHub Actions
also runs the check on pushes and pull requests; it does not deploy the website.
Cloudflare's validation is necessary because its build does not wait for GitHub
Actions. Inspect the Workers build result and verify the deployed commit matches
the push, then check <https://ryojikubo.com/> and its Personal page.

For a Cloudflare-compatible local preview, use a supported Node release
(currently Node 22.12 or later) and run:

```sh
npx --yes wrangler@4 dev --local
```

The Python preview needs no Node or package installation, but does not emulate
Cloudflare routing. `assets.html_handling: "none"` preserves `.html` URLs.
`site/_redirects` internally serves `/index.html` at `/` with status 200.
Unknown paths return 404; there is no single-page-app fallback.

## Hosting and redirects

`wrangler.jsonc` records `ryojikubo.com` as the Worker's Custom Domain and serves
only `site/`. Cloudflare manages the apex DNS record and certificate. Preserve
the managed record instead of replacing it with manually entered IP addresses.

The permanent configuration sets `workers_dev: false` and `preview_urls: false`.
These settings disable the temporary production address and version URLs when
this configuration is deployed. Keep **Enable Preview Builds** off under
**Settings → Build → Branch control** as well; branch Previews are separate from
version URLs. The Python and Wrangler local previews remain available.

The following zone settings are managed in the Cloudflare dashboard and are
not stored in Wrangler:

- **Always Use HTTPS** under **SSL/TLS → Edge Certificates**.
- A **Single Redirect** named `www to apex`, with request wildcard
  `http*://www.ryojikubo.com/*`, target `https://ryojikubo.com/${2}`, status 301,
  and **Preserve query string** enabled.
- A proxied A record `www → 192.0.2.0`, TTL Auto. This reserved placeholder
  allows Cloudflare to apply the redirect without a separate origin.

After hosting changes, verify `/`, `/index.html`, `/personal.html`, images,
icons, map, CSS, robots, sitemap, and a real 404 for an unknown path. Test HTTP
apex and both HTTP/HTTPS www redirects with a path and query string. The final
URL must be the corresponding HTTPS apex URL, without a loop or TLS error.

## Remaining migration steps

The custom domain, redirects, and a successful Workers build for a later push
have been verified. The retirement changes in this checkout still need to be
pushed and deployed, and the dashboard steps below remain pending:

1. Deploy this configuration and confirm Cloudflare's build and the GitHub check
   succeed. Confirm `https://ryojikubo.com` works while the former workers.dev
   address no longer serves the site. The source now contains a validation-only
   workflow; wait for any earlier GitHub Pages deployment to finish before
   unpublishing it.
2. In **GitHub repository → Settings → Pages**, select **Unpublish site** from
   the menu next to the live-site message. Under **Build and deployment**, select
   **Deploy from a branch**, branch **None**, and **Save**. Remove any remaining
   custom-domain association. Do not delete the repository or source history.
   Check the old `ryoji-kubo.github.io` address no longer serves the website.
3. In Cloudflare, confirm workers.dev and Version URLs are disabled and Preview
   Builds are off. Inspect the **Previews** list and remove any obsolete test
   Previews if present. The production configuration does not delete existing
   branch Previews.
4. Rename the repository to `ryojikubo-website` when ready, update the local Git
   remote, and verify the GitHub App still has access. Check a subsequent push
   creates a successful Cloudflare build. If needed, reconnect the renamed
   repository in the same Worker's build settings. Keep its name and domain.
   Consider private visibility as a separate change afterward.

Unpublishing GitHub Pages removes its current deployment without deleting
repository content. Cloudflare cannot maintain a redirect on GitHub's hostname.
See [unpublishing Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/unpublishing-a-github-pages-site)
and [disabling the publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/deleting-a-github-pages-site).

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
