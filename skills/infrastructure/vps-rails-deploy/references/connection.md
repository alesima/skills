# Connection, conventions, runtime

## Connection (always)

- Key-only auth. NEVER passwords or `sshpass`.
- Key: `~/.ssh/deploy-key` → `ubuntu@<your-vps-ip>`
- SSH: `ssh -i ~/.ssh/deploy-key -o StrictHostKeyChecking=no ubuntu@<your-vps-ip> "<cmd>"`
- rsync code: `rsync -avz --delete -e "ssh -i ~/.ssh/deploy-key -o StrictHostKeyChecking=no" <src/> ubuntu@<your-vps-ip>:/opt/<app>/`
- SSH is rate-limited (UFW `OpenSSH` LIMIT) and fail2ban watches sshd: don't loop
  rapid SSH reconnects; back off if you get `Connection refused` while ping/80/443 stay up.

## Conventions

- One dir per app: `/opt/<app>` (e.g. `/opt/another app`), owned by `ubuntu:ubuntu`.
- Runtime user is `ubuntu` (service `User=ubuntu`). System gems live in `/var/lib/gems`
  (ubuntu can't write there) → install gems with `sudo bundle install`.
- Env file: `/opt/<app>/.env.production`, mode 600, loaded via systemd `EnvironmentFile=`
  AND dotenv-rails. NEVER leave a dev `.env` on the server (see gotcha #1).
- SQLite files: `/opt/<app>/storage/production*.sqlite3` (primary/queue/cache/cable).
- systemd unit: `/etc/systemd/system/<app>.service`, `enable` + `start`.
- nginx: vhost in `/etc/nginx/sites-available/<app>`, symlink in `sites-enabled`.
  ALWAYS `sudo nginx -t` before `reload`.
- HTTPS: `sudo certbot --nginx -d <dom> -d www.<dom> --non-interactive --agree-tos -m admin@<dom> --redirect`
- DNS is on Cloudflare: `A @` and `A www` → `<your-vps-ip>`, proxy ON, SSL mode **Full (strict)**.

## Server runtime (one-time per VPS)

```bash
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  ruby ruby-dev bundler build-essential libyaml-dev libsqlite3-dev sqlite3 \
  nodejs npm libvips curl git
```

Apt versions are fine (ruby 3.3.x, node 22): match `.ruby-version` loosely, don't chase exact patch.
