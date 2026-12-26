---
name: vps-observability
description: Monitor your VPS with localhost-only Netdata (system, nginx, sites, certs, services). Use when adding monitors, checking health, setting up alerts, or exposing the dashboard.
---

# VPS Observability

Netdata v2 (stable) on `ubuntu@<your-vps-ip>` (key `~/.ssh/deploy-key`). Binds `127.0.0.1:19999` ONLY (`/etc/netdata/netdata.conf` → `[web] bind to = 127.0.0.1`) — public `:19999` must stay blocked (UFW default-deny, no rule; verified with `curl` timeout).

## Access

- Tunnel (works because sshd has `AllowTcpForwarding local` + `PermitOpen localhost:19999` — full forwarding stays OFF): `ssh -L 19999:localhost:19999 -i ~/.ssh/deploy-key ubuntu@<your-vps-ip>`, then `http://localhost:19999`.
- API (on-server): `http://127.0.0.1:19999/api/v1/info`, `/api/v1/charts`, `/api/v1/data?chart=<id>&format=csv&after=-300&points=5`, `/api/v1/alarms?all`.

## Collectors (`/etc/netdata/go.d/`, restart netdata after edits)

- `nginx.conf` → `http://127.0.0.1:8080/stub_status` (vhost `/etc/nginx/conf.d/stub_status.conf`, localhost-only). Chart prefix `nginx_local`.
- `httpcheck.conf` — one job per site/service: `site-a` (`https://example.com/pt-BR/`, 200), `umami` (`http://127.0.0.1:3100/login`, 200). Charts `httpcheck_<job>.*` (e.g. `request_status` CSV: `success=1` = up).
- `web_log.conf` — one job per nginx access log: `nginx_access`, `site-a`, `site-b`, `site-c`, `analytics` (each maps `name:` → `path: /var/log/nginx/...`). Charts `web_log_<job>.*` (e.g. `web_log_site-c.responses_by_status_code_class`, dimensions `2xx/4xx/5xx`). This is what the spike alerts read.
- `x509check.conf` — one job per domain (`source: https://<dom>:443`). Chart `x509check_<job>.cert_depth0_time_until_expiration` (seconds; native expiry alarms included).
- Verify: `curl -s .../api/v1/charts | grep -o "<prefix>_<job>"` + CSV spot-check. Collectors need ~1-2 min after restart before first points appear.

## Custom alerts (`/etc/netdata/health.d/site-a.conf`, `netdatacli reload-health` after edits — no restart needed)

Templates (apply to every `web_log`/`httpcheck` job): `site_5xx_spike` (`sum -5m 5xx`, warn >5, crit >20), `site_4xx_spike` (`sum -5m 4xx`, warn >30, crit >100), `site_no_traffic` (`sum -30m == 0`), `site_http_slow` (avg response >2s/5s). Anti-flap with `delay: up 2m down 5m`.

- **Notifications go via Netdata Cloud** (email from `no-reply@netdata.cloud`, node `<your-node-id>`). There is NO local `health_alarm_notify.conf` on Netdata v2 — don't go looking for it; `to: webmaster` maps to the Cloud notification config.
- **Template pitfall**: `${label:job_name}` does NOT resolve on `web_log` charts (no such label) and arrives literally in emails. Use `${chart}` (e.g. `web_log_site-c.responses_by_status_code_class`) in `summary:`/`info:`. Note: `/api/v1/alarms?all` shows the raw template — substitution happens at notify time.
- Verify: `curl -s .../api/v1/alarms?all | python3` → all `*site_5xx_spike` / `*site_4xx_spike` should be `CLEAR` with single-digit `value`.

## Spike-alert runbook (5xx/4xx flood)

1. Identify job: chart `web_log_<job>.*` → log path from `web_log.conf`. Check alarm value/timing in `/api/v1/alarms?all`.
2. Access log (needs `sudo -n`, www-data/adm owned): `grep -h " 5[0-9][0-9] " <log> | tail`, top endpoints: `awk '$9~/^5/{print $9,$7}' | sort | uniq -c | sort -rn`. Same for `4xx`.
3. Correlate: `sudo -n tail <app>-error.log` (nginx `connect() failed (111: Connection refused)` = backend down/restarting) + `journalctl -u <app>.service` around the alert window (`Completed 500` + exception + `app/controllers/...` line pinpoints the bug).
4. Distinguish restarts from crashes: `systemctl show <app>.service -p ActiveEnterTimestamp` + journal `Stopped/Started` lines. httpcheck polls `/` every 5s, so EVERY Puma restart logs 1–2 `502`s — expected, not a crash; only chase 502s that occur without a restart.
5. 4xx floods are usually scanner background radiation (Cloudflare IPs hitting `/.env`, `/wp-*`, `/phpinfo.php`, plus edge `429`s) — fix app-owned 404s you control (`/sitemap.xml`, stale hashed vite assets after deploys), tune thresholds rather than chasing scanners.

## SSH note

Rapid sequential SSH sessions get intermittent `Connection refused` (egress/UFW throttling, not an outage — fail2ban/sshd stay clean). For multi-step work use ONE multiplexed connection (`ssh -M -S /tmp/opencode/cm -fN -o ControlPersist=15m` once, then `ssh -S ...`).

## When adding a site/service

Add matching `httpcheck` (+`x509check` if new domain, +`web_log` job if it gets its own access log) jobs, restart netdata, verify chart ids. Native alarms cover load, disk, RAM, cert expiry; the `site_*` templates auto-apply to new `web_log`/`httpcheck` jobs.
