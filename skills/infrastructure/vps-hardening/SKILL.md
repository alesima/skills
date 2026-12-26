---
name: vps-hardening
description: Audit and harden your VPS (Ubuntu + nginx). Covers SSH key-only, UFW, fail2ban, auto-updates, nginx/TLS headers, sysctl. Use for security audits, hardening, or secure-server requests.
---

# VPS Harden

Target: `ubuntu@<your-vps-ip>`. Connect with `ssh -i ~/.ssh/deploy-key -o StrictHostKeyChecking=no`. Key-only auth — no passwords exist.

## Baseline (already applied, verify before changing)

- SSH: `PermitRootLogin no`, `PasswordAuthentication no`, `AllowUsers ubuntu`, `MaxAuthTries 3`, no X11/forwarding/tunnel. Key in `~/.ssh/authorized_keys`.
- UFW active: `Nginx Full` ALLOW, `OpenSSH` LIMIT (rate-limited).
- fail2ban: jails `sshd`, `nginx-http-auth`, `nginx-limit-req`, `nginx-botsearch`.
- unattended-upgrades enabled (`/etc/apt/apt.conf.d/20auto-upgrades`).
- nginx: `server_tokens off`, `ssl_protocols TLSv1.2 TLSv1.3`, `ssl_prefer_server_ciphers on`, HSTS + security headers on 443 blocks, `limit_req` zones in `/etc/nginx/conf.d/hardening.conf`.
- sysctl: `/etc/sysctl.d/99-hardening.conf` (rp_filter, no redirects/source-route, syncookies, kptr/dmesg restrict, protected hardlinks/symlinks).
- Only ports listening: 22, 80, 443 (+ local DNS 53). Port 19999 (Netdata) binds 127.0.0.1 ONLY — never expose it.

## Observability (Netdata, localhost-only)

- Dashboard: `ssh -L 19999:localhost:19999 -i ~/.ssh/deploy-key ubuntu@<your-vps-ip>`, then open `http://localhost:19999`. Public access to :19999 must stay blocked (UFW default-deny, no rule).
- Collectors in `/etc/netdata/go.d/`: `nginx.conf` (via `http://127.0.0.1:8080/stub_status` from `/etc/nginx/conf.d/stub_status.conf`), `httpcheck.conf` (site uptime per domain), `x509check.conf` (cert expiry per domain). When adding a site, add matching httpcheck/x509 jobs and `sudo systemctl restart netdata`.
- Verify: `curl -s "http://127.0.0.1:19999/api/v1/charts" | grep -o "<name>_<job>"` and CSV spot-checks, e.g. `api/v1/data?chart=httpcheck_<job>.request_status&format=csv&after=-300&points=5`.

## IRON RULES (lockout prevention)

1. **Backup before editing**: `sudo cp <file> <file>.bak-$(date +%F)`.
2. **Validate before reload**: `sudo sshd -T` for SSH, `sudo nginx -t` for nginx. Never reload on syntax error.
3. **SSH auth**: `~/.ssh/authorized_keys` must be non-empty AND a key login tested (`ssh -o BatchMode=yes ... "echo OK"`) BEFORE setting `PasswordAuthentication no`.
4. **sshd precedence trap**: OpenSSH takes the FIRST value; files in `/etc/ssh/sshd_config.d/` win over `sshd_config` in lexical order. `50-cloud-init.conf` once forced `PasswordAuthentication yes` — always confirm with `sudo sshd -T | grep -Ei "passwordauth"`, not by reading files.
5. **UFW**: never remove the active SSH rule without a LIMIT replacement in the same session. `ufw limit OpenSSH` keeps access + rate limiting.
6. Keep Cloudflare in front with SSL **Full (strict)**; origin has valid Let's Encrypt certs with auto-renew (`certbot.timer`).

## Audit commands

- `sudo sshd -T | grep -Ei "permitroot|passwordauth|permit_empty|allowusers|maxauthtries|x11forward"`
- `sudo ufw status verbose` · `sudo fail2ban-client status` (+ `status sshd`)
- `sudo ss -tlnp` (expect only 22/80/443)
- `systemctl is-enabled unattended-upgrades certbot.timer fail2ban`
- `curl -sk -H "Host: <dom>" -D - https://localhost/ -o /dev/null | grep -Ei "^(server:|strict-)"` (expect `Server: nginx`, HSTS present)
- `sudo journalctl -u ssh --since "24h ago" | grep -iE "failed|invalid" | tail` (bot noise baseline)

## What NOT to do

- Don't re-enable password auth, root login, or `server_tokens` without explicit user order.
- Don't disable `certbot.timer` or block `/.well-known/acme-challenge/` (breaks renewal).
- Don't put HSTS `preload` without confirmation (hard to undo).
- Don't print keys, tokens, or cert private material in output.
