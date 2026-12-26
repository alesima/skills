# Redeploy, CI, verify

## Redeploy (code update)

**Prefer CI**: pushing to `main` runs `.github/workflows/pipeline.yml` (tests, then full
deploy + healthcheck automatically). Use manual steps below only for hotfixes.

**Hotfixes on `/opt/<app>` do NOT survive**: CI rsyncs with `--delete` on every push
to `main` and restarts the service, wiping any manual server edit (seen 2026-09-14:
a live fix to `ad.rb` was reverted by the next pipeline run). Manual server edits are
for DIAGNOSIS only — the durable fix is always commit + push. Each restart also logs
1–2 `502`s from Netdata httpcheck (expected, below alert thresholds).

1. Local: fix + `rails zeitwerk:check`, run tests.
2. rsync (same excludes as step 2 above).
3. Server: `sudo bundle install` · `npm install` · `RAILS_ENV=production bundle exec rails db:migrate` ·
   `npm run build:css` (REQUIRED — see Assets gotcha) ·
   `RAILS_ENV=production bundle exec rails assets:precompile` · `sudo systemctl restart <app>`.
4. Verify origin AND edge.

CI details: repo `a production Rails app`, job `test` (Ruby 3.3 + Node 22: zeitwerk,
db migrate, `rails test`, `tsc`, vite build) gates job `deploy` (main only).
Deploy uses a dedicated CI key (`github-actions-another app` in ubuntu's
`authorized_keys`; private half in `VPS_SSH_KEY` secret, plus `VPS_HOST`/`VPS_USER`).
Lockfiles must stay in sync or CI fails fast: `Gemfile.lock` must resolve on Ruby 3.3
(regenerate with `bundle lock` on 3.3 if `net-pop`-style skew appears) and
`package-lock.json` must match `package.json` (`npm ci` is strict).

## Verify (origin AND edge)

- App direct: `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/up` → `200`
- Origin via nginx: `curl -H "Host: <dom>" http://localhost/` and
  `curl -sk -H "Host: <dom>" https://localhost/up` on the server → `200`
- Edge: `curl -s https://<dom>/` and `curl -s https://www.<dom>/` locally → `200`
