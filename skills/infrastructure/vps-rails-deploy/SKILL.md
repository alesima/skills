---
name: vps-rails-deploy
description: Deploy Rails apps to your VPS (Ubuntu + nginx) as systemd services with SQLite + Puma + nginx reverse proxy + HTTPS. Use for Rails deploys, "deploy rails", "system service", or updating an app deployed this way.
---

# VPS Deploy Rails

Rails 8.1 + SQLite + Puma 7 + Vite on `ubuntu@<your-vps-ip>` (Ubuntu 26.04,
nginx 1.28, certbot) as systemd services. Proven on `example.com`.

## When to use

- First deploy of a Rails app to your VPS, or updating one.
- Wiring systemd units, nginx reverse proxy, HTTPS, SQLite production config.
- Diagnosing boot loops, 502s, asset or SQLite/Postgres issues.

## Workflow

1. **Connect + conventions.** Key-only SSH (`~/.ssh/deploy-key`),
   one dir per app under `/opt/<app>`, runtime user `ubuntu`, `sudo bundle`
   for system gems, `.env.production` (mode 600), nginx vhost + certbot,
   Cloudflare A records proxy ON + SSL Full (strict).
   See [references/connection.md](references/connection.md).
2. **Repo prerequisites.** Global `sqlite3` gem, `database.yml` production
   sqlite paths, storage service with credentials present, `zeitwerk:check`
   green locally, `config.hosts` includes apex + www.
   See [references/prerequisites.md](references/prerequisites.md).
3. **New app deploy:** prepare dir, rsync (never ship `.env.production`),
   server deps, env file, `db:migrate` (never `db:seed` in prod), build BOTH
   pipelines (postcss CSS + Vite JS), systemd unit, nginx vhost, HTTPS.
   See [references/new-deploy.md](references/new-deploy.md).
4. **Redeploy:** prefer CI (`main` pipeline tests, then deploys). Hotfix
   manually only for diagnosis — CI `--delete` rsync wipes server edits.
   Verify origin AND edge. See [references/redeploy.md](references/redeploy.md).
5. **Gotchas first when broken:** stray dev `.env`, `DATABASE_URL` shadowing,
   Zeitwerk prod-only errors, Solid Queue pool headroom, seeds as dev data,
   `sudo` bundle perms, rsync `-e` quoting, DB-agnostic SQL.
   See [references/gotchas.md](references/gotchas.md).

## Rules

- NEVER leave a dev `.env` on the server; NEVER put `DATABASE_URL` in `.env.production`.
- `npm run build:css` is REQUIRED — `assets:precompile` alone ships stale styling.
- Never print secrets in output; filter with `grep -v -E 'SECRET|KEY|PASSWORD'`.
