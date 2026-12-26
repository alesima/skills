# Gotchas and troubleshooting

## Gotchas (learned the hard way — check FIRST when something breaks)

1. **Stray `.env` on server**: `config/boot.rb` does `require "dotenv/load"`, which loads
   dev `.env` and its `DATABASE_URL=sqlite3:db/development.sqlite3`, silently pointing
   production at the dev DB. Symptom: `configs_for("production").primary.database`
   → `db/development.sqlite3` despite a correct `database.yml`. Fix: delete `/opt/<app>/.env`,
   exclude it from rsync forever.
2. **`DATABASE_URL` beats `database.yml`**: Rails merges `DATABASE_URL` over file config.
   With fixed sqlite paths in `database.yml`, any `DATABASE_URL` in the env file breaks the
   primary. Delete the line from `.env.production`.
3. **Zeitwerk only bites in production**: `expected file ... to define constant ...`
   (classic: `app/providers/...` defining `Providers::...` instead of stripping the
   autoload-root prefix). Always run `rails zeitwerk:check` locally before deploying.
4. **Solid Queue needs pool headroom**: with `SOLID_QUEUE_IN_PUMA=1`, Puma boot-loops
   (`Solid Queue ... database connection po...`, `Detected Solid Queue has gone away`).
   Fix: `RAILS_MAX_THREADS=10` (pool comes from `ENV.fetch("RAILS_MAX_THREADS")`).
   Alternative: drop `SOLID_QUEUE_IN_PUMA=1` (web works, background jobs don't).
5. **Seeds are dev data**: `db:prepare`/`db:seed` in prod can abort on stale seed content
   (e.g. removed enum values) AFTER creating tables. Prefer `db:migrate`; seed prod
   deliberately or not at all.
6. **`bundle install` permission**: ubuntu can't write `/var/lib/gems` → use `sudo`.
   Check with `bundle check` (as ubuntu) afterwards.
7. **rsync `-e` quoting**: the `-e` value must be plain `ssh ...`; wrapper noise on the
    remote-shell channel corrupts the rsync protocol (code 12).
8. **DB-agnostic SQL (VPS is SQLite, Docker/Railway is Postgres)**: NEVER use
    Postgres-only operators (`::jsonb`, `@>`, `jsonb_array_length`) in models/scopes —
    they crash SQLite with `unrecognized token: ":"` (2026-09-14: every
    `GET /api/ads?city_id=` 500'd and tripped the Netdata 5xx alerts). Filter JSON
    columns in Ruby, or branch on `connection.adapter_name` (`/postgres/i` → `@>`,
    else SQLite `json_each`). Cover with a regression test that hits the endpoint
    with real query params.

## Troubleshooting

- Service `activating (auto-restart)`, Puma exits 0 → read `journalctl -u <app>`; usually
  Solid Queue pool (gotcha #4) or a boot error (Zeitwerk, missing env).
- `bigdecimal`/`sqlite3` native build fails → missing `build-essential`/`libsqlite3-dev`
  (see runtime list) or forgot `sudo`.
- `TLS handshake failure` in browser but origin OK → Cloudflare SSL mode is not
  **Full (strict)**. Fix in Cloudflare dashboard.
- Domain resolves to Cloudflare IPs (104.x/172.x) and edge HTTPS fails → DNS/proxy still
  propagating. `Host:`-header origin test proving 200 means: wait + re-verify.
- certbot fails → `/.well-known` must be reachable and `A` records → `<your-vps-ip>`.
- Never print secrets (`SECRET_KEY_BASE`, API keys, SMTP creds) in output. Filter with
  `grep -v -E 'SECRET|KEY|PASSWORD'` when displaying env files.
