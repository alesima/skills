---
name: umami-analytics
description: Manage self-hosted Umami analytics on your VPS VPS (Docker Compose, nginx, tracker script, custom events). Use when adding events, debugging collection, managing the dashboard, or deploying Umami elsewhere.
---

# Umami Analytics

Stack: Umami + Postgres 16 via Docker Compose at `/opt/umami` on `ubuntu@<your-vps-ip>` (key `~/.ssh/deploy-key`). Public URL `https://analytics.example.com` → `127.0.0.1:3100` via nginx vhost `analytics` + Let's Encrypt. Tracked production site: `example-a.com` (replace with your own).

## Container facts

- Compose project `/opt/umami`: `db` (postgres:16-alpine, internal only) + `app` (`ghcr.io/umami-software/umami:postgresql-latest`, bound `127.0.0.1:3100` — port 3000 belongs to another app, never touch).
- Secrets in `/opt/umami/.env` (600): `POSTGRES_PASSWORD`, `DATABASE_URL` (FULL literal URL), `APP_SECRET`. Compose interpolation reads `.env` — use single `${VAR}`; `$$` passes through literally and breaks DB auth.
- `cd /opt/umami && sudo docker compose {ps,logs,up -d,exec ...}` for ops.

## API (all localhost, `http://127.0.0.1:3100`)

- Login: `POST /api/auth/login` `{"username","password"}` → `{token}`.
- Websites: `POST /api/websites` `{"name","domain"}`. Update user: `POST /api/users/{id}` `{"password":...}`. No `GET /api/users` (405); `GET /api/teams` works.
- Stats: `GET /api/websites/{id}/stats?startAt=0&endAt=...`. Events list: `GET /api/websites/{id}/events?...` returns `{data:[...],count}` (NOT a bare array); pageviews have `eventType:1, eventName:null`, custom events `eventType:2`.
- Test collection: `POST /api/send` `{payload:{website,hostname,language,referrer,screen,title,url,websiteId,name?,data?},type:"event"}`. CRITICAL: use a REAL browser User-Agent — fake UAs return 200 but rows are silently dropped. Verify in DB: `docker compose exec -T db psql -U umami -c "select event_type,event_name,url_path from website_event order by created_at desc limit 5;"`.

## Website tracker

- `components/umami.tsx` (`next/script`, `afterInteractive`) + `NEXT_PUBLIC_UMAMI_URL` / `NEXT_PUBLIC_UMAMI_ID` in `.env.local` (baked at build time).
- Custom events: `lib/analytics.ts` `trackEvent(name, data)` → `window.umami?.track` (noop-safe). Naming: kebab-case. Current events: `cta-book-demo` (+`location`, `lang`), `cta-explore`, `plan-cta` (+`plan`), `simulator-cta` (+`devices,ticket,plan,profit`), `lead-submit-success` (+`profile,devices`) / `lead-submit-error`, `whatsapp-click`, `language-change`. NEVER send PII in event data.

## Maintenance

- Backup: `/etc/cron.weekly/umami-backup` → `/var/backups/umami` (keeps 4). Netdata `httpcheck_umami` monitors `/login`.
- Never print passwords or tokens in output.
