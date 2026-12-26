# Dead ends, nginx, Cloudflare, deploy, baselines

## Dead ends (tested, do NOT repeat)

- **443 `default_server` catch-all on this VPS (nginx 1.28.3 + OpenSSL 3.5.5):
  causes Cloudflare edge 525 on ~half the zones** (tested 22/10/2026: with ANY
  443 default_server present — `ssl_reject_handshake` AND plain self-signed-cert
  + `return 444` variants — site-d/site-c/site-e/site-f/
  site-g went 525 while site-a/site-b/site-h/site-i/site-j stayed
  200; removing the catch-all restored all 10). Packet evidence: CF sends a
  valid TLS 1.2 ClientHello with correct SNI + x25519 key share; the server
  answers HelloRetryRequest selecting unknown group `0x11EC`, then aborts with
  fatal `illegal_parameter` (47) on the client's second flight. Direct
  (non-CF) handshakes to the same vhosts complete fine. Root cause not fully
  isolated — DO NOT add a 443 default_server on this host. Unknown-SNI traffic
  falls through to the first 443 block (analytics/Umami), which is the accepted
  status quo; handle unknown hosts at Cloudflare (WAF/block rule) instead.
- `experimental.inlineCss` + Turbopack: duplicates next/font CSS in flight
  data (2×49KB byte-identical `@font-face` blocks in HTML). Reverted; the
  11KB/160ms render-blocking CSS file (1y immutable) is cheaper.
- `browserslist` modern targets in package.json: ZERO effect on Next 16's
  fixed core-js polyfill chunk (Array flatMap/trimEnd still ship; 13.5KB
  "legacy JS" is the framework floor). Kept as documentation only.
- Cloudflare RUM (`beacon.min.js` + `/cdn-cgi/rum`, ~10KB + critical chain):
  edge-injected, cannot be removed from origin. Toggle in dashboard
  (Speed → Observability) if unused — same for the HTML edge-cache rule.

## nginx (surgical edits ONLY)

- The live vhost has certbot-managed 443 blocks. NEVER overwrite the file
  wholesale (caused a 526 outage on site-a 2026-09-17 — fixed via
  `certbot --nginx` re-run). Patch via base64-piped python or `sed` on
  exact lines, then `nginx -t` + `reload`. Keep a `/tmp/*.bak` copy.
- Required blocks: `location / { ... expires 10m; }` (HTML edge-cacheable,
  10min stale acceptable), `location ~* \.(webp|png|jpg|jpeg|svg|ico)$ {
  expires 30d; ... }`, `_next/static` 1y immutable, `gzip on` (+vary,
  min_length 1024, types css/js/json/svg/xml).
- `deploy/*.nginx.conf` is the repo source of truth — sync it after live
  edits, with the certbot warning comment.
- Biggest remaining lever is **Cloudflare-side**: HTML shows
  `cf-cache-status: DYNAMIC` (origin Cache-Control alone doesn't make CF
  cache HTML). Needs a Cache Rule: `Cache Everything`, edge TTL 10 min, for
  each domain. A zone-scoped API token can do it without the dashboard —
  see the Cloudflare API section below. Expected: LCP −0.5–1s for far
  visitors.
- `www` → apex: keep ONE canonical host. Add a separate 443 server block
  with `return 301 https://<apex>$request_uri;` (same cert covers both
  names) and drop `www` from the apex `server_name` — otherwise both hosts
  serve the page and split the ranking signal.
- Next.js static export: add `error_page 404 /404.html;` so a missing URL
  renders the branded 404 **with** the 404 status (nginx's default page is
  returned otherwise). Confirm with `curl -sI <url>/nao-existe/` → `404`.

## Cloudflare API (zone-scoped token)

A token with `Zone → Cache Rules → Edit`, `Zone → Cache Purge → Purge` and
`Zone → Zone Settings → Edit` on the single zone is enough — a global token
would expose every domain on the account. Keep it in a `600` file, pass it
with `-H @file` (never on the command line) and `shred -u` it when done.

    # zone id
    curl -s -H @cf.hdr "https://api.cloudflare.com/client/v4/zones?name=<domain>"

    # cache rule (create the entrypoint ruleset if absent)
    POST /zones/{zone_id}/rulesets
    {"name":"default","kind":"zone","phase":"http_request_cache_settings",
     "rules":[{"ref":"oc_cache_html","description":"cache everything",
       "enabled":true,"action":"set_cache_settings",
       "action_parameters":{"cache":true,
         "edge_ttl":{"mode":"respect_origin"},
         "browser_ttl":{"mode":"respect_origin"}},
       "expression":"(http.host eq \"<domain>\")"}]}

    # email obfuscation off (GEO) / browser cache ttl
    PATCH /zones/{zone_id}/settings/email_obfuscation   {"value":"off"}
    PATCH /zones/{zone_id}/settings/browser_cache_ttl  {"value":14400}

    # purge after a deploy
    POST /zones/{zone_id}/purge_cache {"files":["https://<domain>/robots.txt"]}

- `action_parameters.cache` is a **boolean**, not an object — sending an
  object returns `invalid JSON: 'cache' cannot be a object`.
- `edge_ttl: respect_origin` gives each file its own TTL from nginx
  (HTML 10 min, images 30d, `_next/static` 1y) instead of one flat value.
- Verify: 1st request `cf-cache-status: MISS`, 2nd `HIT` with a rising
  `age`; TTFB drops from ~330 ms to ~80 ms.
- **After every copy/text deploy, purge.** CI/CD not involved: rsync replaces
  the HTML on origin instantly, but the edge keeps the previous copy for the
  whole TTL (10 min) — which looks exactly like a failed deploy to the client.
  `POST /zones/{id}/purge_cache` with the changed URLs (or `{"purge_everything":true}`)
  and confirm `grep -c "<new string>"` on the public URL. Without a token,
  report the TTL and re-check after `age` > 600 rather than redeploying.
- **`.txt` files get a 1-year browser Cache TTL** from Cloudflare by default,
  so an edited `robots.txt` keeps serving the old copy. Purge it explicitly
  after changing it.
- A cache rule that matches the apex host does not touch `www` (which 301s)
  and does not turn 404s into 200s.

## Deploy + verify

`chown ubuntu` → `rsync --delete out/` → `chown www-data` + `chmod 755` →
targeted vhost edit → `nginx -t` → `reload` → origin check
(`curl -sk -H "Host: <dom>" https://localhost/<lang>/`) → edge check
(status, `og:image`, webp, `llms.txt`) → Lighthouse re-run.

## Baselines (mobile lab, US vantage)

| Site | Perf | A11y | SEO | Notes |
|---|---|---|---|---|
| example-a.com | 0,95 | 1,00 | 1,00 | |
| example-b.com | 0,82–0,96 | 1,00 | 1,00 | variance from gtag |
| example-c.com | 0,84 | 1,00 | 1,00 | |
| example-d.com | 0,97 | 1,00 | 1,00 | +Cache Rule; LCP 2,2 s |

**Google Ads tag = TBT variance**: `gtag.js` costs 60–270 ms of main thread
when it lands inside the TBT window → scores swing 0,85↔0,96 between runs of
the same build. Judge the score on the median of 3 runs, not on one.
