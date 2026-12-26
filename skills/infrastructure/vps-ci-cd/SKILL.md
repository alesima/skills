---
name: vps-ci-cd
description: CI/CD with GitHub Actions for apps on your VPS. Pipeline pattern (test job gates deploy job), static-export variant, dedicated CI SSH key, required secrets, lockfile sync gotchas, reading run logs, manual redeploy fallback. Use for "configure ci/cd", "setup deploy action", pipeline failures, or automating VPS deploys.
---

# VPS CI/CD (GitHub Actions → your VPS)

Automate test + deploy for apps on `ubuntu@<your-vps-ip>` (see `vps-rails-deploy`
for the manual deploy steps this pipeline mirrors). Proven on `a production Rails app`.

## Pipeline shape (`.github/workflows/pipeline.yml`)

```yaml
on: { push: { branches: [main] }, pull_request: { branches: [main] }, workflow_dispatch: null }
concurrency: { group: "${{ github.workflow }}-${{ github.ref }}", cancel-in-progress: true }

jobs:
  test:    # Ruby 3.3 + Node 22 — must pass before anything deploys
  deploy:  # needs: test, if: main + push/dispatch — does the vps-rails-deploy flow + healthcheck
```

Test job (keep in this order — each step depends on the previous):

1. `actions/checkout@v4`
2. `ruby/setup-ruby@v1` (`ruby-version: "3.3"`, `bundler-cache: true`)
3. `actions/setup-node@v4` (`node-version: 22`, `cache: npm`)
4. `npm ci` (STRICT — lock must match package.json, see gotchas)
5. `npm run build` (Vite build; also produces the manifest static controller tests need)
6. `bundle exec rails zeitwerk:check` (RAILS_ENV=development)
7. `bundle exec rails db:create db:migrate` (RAILS_ENV=test — NEVER seed: seeds are heavy/dev-only and may abort)
8. `bundle exec rails test`
9. `npx tsc --noEmit`

Test env: `RAILS_ENV: test`, `SECRET_KEY_BASE: ci-test-secret-key-base` (job-level env).
dotenv without `.env` is a no-op (fine). Test env uses `:null_store` cache and skips
Redis (rack-attack initializer no-ops when `REDIS_URL` is unset outside production).

Deploy job (mirrors `vps-rails-deploy`, same order):

1. Write `$VPS_SSH_KEY` to `~/.ssh/ci-deploy` (600) + `ssh-keyscan -H $VPS_HOST >> known_hosts`.
2. rsync `--delete` with ALL excludes (critical: `--exclude .env.production` —
   it exists ONLY on the server; `--delete` without the exclude wipes secrets and kills the service).
3. `sudo bundle install --jobs=4` · `npm install` (plain install, NOT `npm ci` — server npm is old).
4. `RAILS_ENV=production bundle exec rails db:migrate` (NEVER `db:prepare`/`db:seed` in prod).
5. `npm run build:css` + verify (`grep -c 'px-6' public/assets/application.css`) — postcss/Tailwind
   is a SEPARATE pipeline from `assets:precompile`; skipping it serves stale CSS (learned 2026-09-10:
   Mar-29 stylesheet broke the whole UI).
6. `rm -rf public/vite` + `RAILS_ENV=production bundle exec rails assets:precompile` +
   `sudo systemctl restart <app>` + `is-active`.
7. Healthcheck origin AND edge (`/up` → 200 both). On failure: `journalctl -u <app> -n 50`.

## Static site variant (Next.js export) — proven on `a production Next.js static-export site`

Same two-job shape, much simpler deploy: build once, ship the `out/` artifact,
never rebuild on the server.

- `build`: checkout → setup-node 22 (cache npm) → `npm ci` → `npx tsc --noEmit`
  → project copy rule (fail on em/en dashes) → `npm run build` → assert
  `out/index.html`, `out/404.html`, `out/sitemap.xml`, `out/llms.txt` exist →
  `actions/upload-artifact` (skipped on PR).
- `deploy`: `needs: build`, `if: github.ref == 'refs/heads/main' && event != pull_request`,
  `environment: production` → download artifact to `out/` → SSH key →
  chown/rsync/chown **over one ControlMaster connection** → Cloudflare purge →
  healthcheck origin **and** edge.
- `paths-ignore: ["**.md", "LICENSE"]` so a README edit does not redeploy.
- Use the current action majors (checkout/setup-node v7, upload-artifact v7,
  download-artifact v8). v4 targets Node 20 and now emits deprecation warnings
  on every run.

Edge freshness check (catches the "deployed but the site still shows the old
text" support ticket):

```yaml
local_hash=$(md5sum out/index.html | cut -d' ' -f1)
# identity encoding: without gzip/brotli the edge bytes must equal out/
edge_hash=$(curl -sk -H 'Accept-Encoding: identity' "https://$DOMAIN/" | md5sum | cut -d' ' -f1)
```

Retry ~6×10 s after the purge (propagation is not instant) and finish with a
`::warning::` instead of a hard fail when no `CF_API_TOKEN` is configured: the
origin is correct and the HTML expires in 10 min anyway.

Secrets: `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY`, and optionally
`CF_API_TOKEN` + `CF_ZONE_ID` (purge). `environment: production` is created
implicitly by the first run — no protection rules needed.

## SSH key for CI (dedicated, never reuse personal keys)

- Generate: `ssh-keygen -t ed25519 -f /tmp/<app>-ci-deploy -N '' -C 'github-actions-<repo>'`
- Server: append `.pub` to `~ubuntu/.ssh/authorized_keys` (check first to avoid dupes),
  then verify `ssh -i <key> ubuntu@<your-vps-ip> "echo OK; sudo -n true"` (needs NOPASSWD sudo).
- GitHub secrets (`gh secret set -R <owner>/<repo>`): `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY` (private).
- Destroy the local private key after (`shred -u`).

## Lockfile sync (CI fails fast here — fix in repo, not in CI)

- `Gemfile.lock` must resolve on **Ruby 3.3** (server + CI), even if dev uses newer Ruby.
  Symptom: `bundle install` exit 34, `revealed dependencies not in the API or the lockfile
  (net-protocol)`. Fix: `bundle lock --update=<gem>` on Ruby 3.3 (do it in a server-side
  sandbox copy, e.g. `/tmp/bundlefix`, then bring the lock back and commit).
- `package-lock.json` must match `package.json` (`npm ci` is strict).
  Symptom: `npm error Missing: <pkg> from lock file`. Fix: `npm install` locally, commit lock.
  Do NOT let `yarn.lock` drift — Docker still uses yarn; revert unrelated yarn.lock churn.

## Debugging runs (`gh` is authed)

- `gh run list -R <owner>/<repo> --limit 3` · `gh run watch <id> -R ... --exit-status`
- Step conclusions: `gh api repos/<owner>/<repo>/actions/runs/<id>/jobs -q '.jobs[].steps[] | ...'`
- Full failing-job log: `gh api repos/<owner>/<repo>/actions/jobs/<job-id>/logs --allow-escape-sequences > /tmp/log.txt`
  (plain text, NOT a zip despite the endpoint name).
- `gh run view <id> --log` truncates — always pull the job log file for real debugging.

## Manual fallback

If Actions is down: follow `vps-rails-deploy` redeploy section (same step order as the deploy job).
After any manual deploy, confirm the next push still goes green (manual changes must also be committed).
