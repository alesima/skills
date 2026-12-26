---
name: vps-static-deploy
description: Deploy static websites to your VPS (nginx, rsync, Let's Encrypt, Cloudflare). Use when publishing, updating, republishing a site, or adding a new domain/site.
---

# VPS Static Deploy

Deploy static sites to `ubuntu@<your-vps-ip>` (Ubuntu 26.04, nginx 1.28, certbot).

## Connection (always)

- Key-only auth. NEVER use passwords or `sshpass` (password auth is disabled server-side).
- Key: `~/.ssh/deploy-key` → `ubuntu@<your-vps-ip>`
- Base commands:
  - `ssh -i ~/.ssh/deploy-key -o StrictHostKeyChecking=no ubuntu@<your-vps-ip> "<cmd>"`
  - rsync: `rsync -avz --delete -e "ssh -i ~/.ssh/deploy-key -o StrictHostKeyChecking=no" <src/> ubuntu@<your-vps-ip>:/var/www/<site>/`
- Rapid sequential SSH sessions get throttled. Symptom ladder:
  `kex_exchange_identification: read: Connection reset by peer` (sshd's
  `MaxStartups` dropped you) → then `Connection refused` (nothing listening)
  while ping and the site keep returning 200. It is not a dead server, not a
  fail2ban ban (a ban drops packets, it does not refuse) and not a broken key.
  Wait 60 s, probe with `nc -z -w 5 <your-vps-ip> 22`, then retry once.
  Retrying in a loop extends the throttle.
- The usual cause is the deploy script itself: `chown` + `rsync` + `chown` +
  `curl` = four SSH handshakes in a row. Use ONE multiplexed connection:
  `-o ControlMaster=auto -o ControlPath=/tmp/opencode/cm-%r@%h:%p -o ControlPersist=15m`
  on every `ssh`/`rsync -e "ssh ..."` call of the same run. Second and later
  calls then reuse the socket (milliseconds, no handshake).
- After a throttle, run the deploy with `--skip-build` instead of rebuilding:
  the build is local and unaffected, only the upload needs to be retried.

## Conventions

- One dir per site: `/var/www/<site>` (e.g. `/var/www/example-site`), owned by `www-data:www-data`, mode 755.
- nginx: config in `/etc/nginx/sites-available/<site>`, symlink in `sites-enabled`. ALWAYS `sudo nginx -t` before `reload`.
- HTTPS: `sudo certbot --nginx -d <dom> -d www.<dom> --non-interactive --agree-tos -m admin@<dom> --redirect`
- DNS is on Cloudflare: `A @` and `A www` → `<your-vps-ip>`, proxy ON, SSL mode **Full (strict)**.

## Upload permission dance (required)

`ubuntu` cannot write to `www-data` dirs directly. Before rsync:

1. `sudo chown -R ubuntu:ubuntu /var/www/<site>`
2. rsync
3. `sudo chown -R www-data:www-data /var/www/<site> && sudo chmod -R 755 /var/www/<site>`

`Permission denied` on rsync = you skipped step 1.

## New site (HTTP vhost template)

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name <dom> www.<dom>;
    root /var/www/<site>;
    index index.html;
    location /.well-known/acme-challenge/ { allow all; root /var/www/<site>; }
    location / { try_files $uri $uri/ $uri.html $uri/index.html =404; }
    location /_next/static/ { expires 1y; add_header Cache-Control "public, immutable"; access_log off; }
    access_log /var/log/nginx/<site>-access.log;
    error_log /var/log/nginx/<site>-error.log;
}
```

Then: symlink → `nginx -t` → `reload` → certbot (above) → verify.

## Next.js static sites

- `next.config.mjs` needs `output: 'export'` (+ `trailingSlash: true`, `images.unoptimized: true`).
- `middleware.ts` BREAKS `output: export` builds: `mv middleware.ts middleware.ts.bak`, `pnpm build`, then restore. Replicate redirect logic in nginx (e.g. `location = / { return 302 /pt-BR/; }`).
- Build output is `out/` → rsync `out/` contents to `/var/www/<site>/`.
- `error_page 404 /404.html;` — without it nginx serves its own default page
  for unknown URLs; the exported `404.html` only shows up with that directive,
  and the status stays 404 (check with `curl -sI <url>/nao-existe/`).
- `www` → apex: keep ONE canonical host. Drop `www` from the apex
  `server_name` and add its own 443 block with
  `return 301 https://<apex>$request_uri;` (the cert covers both names).
- The upload dance fails with `rsync` exit 23 when the target is already owned
  by `www-data` — `chown ubuntu` FIRST, always, even for a repeat deploy.

## Cloudflare API (zone-scoped token)

When the user wants a rule changed without the dashboard, a token with
`Zone → Cache Rules → Edit`, `Zone → Cache Purge → Purge` and
`Zone → Zone Settings → Edit` scoped to ONE zone is enough (a global token
would expose every domain on the account).

Keep it out of the shell history and out of the chat: the user writes a
header file with `600` perms and you read it from there.

    install -m 600 /dev/null /tmp/opencode/cf.hdr
    printf 'Authorization: Bearer <token>\n' > /tmp/opencode/cf.hdr
    curl -s -H @/tmp/opencode/cf.hdr https://api.cloudflare.com/client/v4/zones?name=<domain>

- Pass the token via `-H @file`; never inline it in a command (it lands in the
  process table and in the transcript). `shred -u` the file when finished and
  tell the user to revoke the token if it was pasted in chat.
- `action_parameters.cache` is a **boolean** — an object returns
  `invalid JSON: 'cache' cannot be a object`. Full rule body and the
  `email_obfuscation` / `browser_cache_ttl` / `purge_cache` calls are in the
  `static-perf` skill §Cloudflare API.
- Verify the result from outside: 1st request `cf-cache-status: MISS`, 2nd
  `HIT` with `age`; TTFB ~330 ms → ~80 ms.

## Verify (origin AND edge)

- Origin (bypasses DNS): `curl -H "Host: <dom>" http://localhost/` and `curl -sk -H "Host: <dom>" https://localhost/<path>/` on the server.
- Edge: `curl -s https://<dom>/<path>/` locally.
- Edge cache state: `curl -sI https://<dom>/ | grep -i "cf-cache-status\|age"` —
  `DYNAMIC` means no Cache Rule (HTML not cached at the edge), `MISS` then
  `HIT` with a rising `age` means it works.
- **Origin correct ≠ edge correct.** After a text/copy deploy the origin serves
  the new HTML immediately but the edge keeps the old copy until its TTL
  expires (10 min with `edge_ttl: respect_origin` + nginx `max-age=600`).
  Always verify the *content*, not just the status code:
  `curl -s https://<dom>/ | grep -c "<string that was just changed>"` → must be
  ≥ 1, and `grep -c "<old string>"` → 0. Seeing the old text at the edge is a
  cache issue, never a failed deploy; do not redeploy in response.
- Resolve it with a purge (`POST /zones/{id}/purge_cache` with the changed
  URLs, needs a token) or by waiting for `age` to pass the TTL. Re-check with
  `age` back near 0.
- Status codes that must NOT change: `www` → 301, unknown path → 404 (a cache
  rule must not turn a 404 into a 200).

## Troubleshooting

- `TLS handshake failure` / `SSL_ERROR_NO_CYPHER_OVERLAP` in browser but origin OK → Cloudflare SSL mode is not **Full (strict)**. Fix in Cloudflare dashboard.
- Domain resolves to Cloudflare IPs (104.x/172.x) and HTTPS fails → DNS/proxy not yet pointing at origin or propagating. HTTP via `Host:` header test proves origin is fine; wait + re-verify.
- certbot fails → check `/.well-known` is reachable and DNS `A` points to `<your-vps-ip>`.
## Self-hosted services (Umami example)

- Pattern: Docker Compose in `/opt/<service>` (`docker.io` + standalone compose binary at `/usr/local/lib/docker/cli-plugins/` — Ubuntu repos lack the plugin). Containers bind `127.0.0.1:<port>` ONLY; public access via nginx `proxy_pass` vhost + certbot.
- Postgres: `postgres:16-alpine` with named volume; secrets in `/opt/<service>/.env` (600). Compose interpolation reads `.env` — put FULL literal values there (`DATABASE_URL=postgresql://...`), never `$$` (passes through literally and breaks auth).
- Port conflicts: check `sudo ss -tlnp` first — never grab a port without looking; Umami here uses `127.0.0.1:3100` because 3000 was taken.
- Live services: Umami analytics at `analytics.example.com` → `127.0.0.1:3100` (compose project `/opt/umami`, vhost `/etc/nginx/sites-available/analytics`). Change the default admin password immediately.
- Next.js static sites: tracker via `components/umami.tsx` (`next/script`, `afterInteractive`) + `NEXT_PUBLIC_UMAMI_URL` / `NEXT_PUBLIC_UMAMI_ID` in `.env.local` (baked at build time). Removed `@vercel/analytics` (dead outside Vercel).
- Custom events: `lib/analytics.ts` helper `trackEvent(name, data)` → `window.umami?.track` (noop-safe). Convention: kebab-case names (`cta-book-demo`, `plan-cta` + `{plan}`, `simulator-cta` + `{devices,ticket,plan,profit}`, `lead-submit-success/error`, `whatsapp-click`, `language-change`). NEVER send PII in event data. Validate via `/api/send` + DB (`website_event`, `event_type=2`) — note: test sends need a REAL browser User-Agent, fake UAs get 200 but are dropped.
- Netdata: add `httpcheck` job per service in `/etc/netdata/go.d/httpcheck.conf`, restart netdata, verify chart id exists.
- Backups: `/etc/cron.weekly/umami-backup` dumps postgres to `/var/backups/umami`, keeps 4 latest.
- Never print private keys or passwords in output. The old ubuntu password is dead (key-only now).
