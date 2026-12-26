# New app deploy

## New app deploy (full flow)

All server commands run in `/opt/<app>` unless noted.

1. **Prepare dir**: `sudo mkdir -p /opt/<app> && sudo chown -R ubuntu:ubuntu /opt/<app>`
2. **Rsync code** (local):
   ```
   rsync -avz --delete -e "ssh ..." <repo>/ ubuntu@<your-vps-ip>:/opt/<app>/
     --exclude node_modules --exclude tmp --exclude log --exclude .git
     --exclude .bundle --exclude vendor/bundle --exclude 'db/*.sqlite3'
     --exclude 'storage/*.sqlite3' --exclude .env --exclude .env.production
   ```
   WARNING: `--delete` removes server-only files not in the repo. `.env.production`
   exists ONLY on the server — if it is not excluded, `--delete` wipes it and the
   systemd service fails to start (missing EnvironmentFile + secrets). Losing it also
   invalidates all sessions (new SECRET_KEY_BASE). Always keep `--exclude .env.production`.
   (`.env` exclusion is load-bearing — gotcha #1. Quote globs; unquoted `*` breaks zsh.)
3. **Server deps**: `sudo bundle install --jobs=4` · `npm install`
   (apt npm is old: plain `npm install`, NOT `npm ci`.)
4. **Env file**: copy dev `.env` → `.env.production`, then on the server:
   - generate secret: `SECRET=$(bundle exec rails secret)` → `SECRET_KEY_BASE=$SECRET`
   - `RAILS_HOST=<dom>`, `FRONTEND_URL=https://<dom>`, `RAILS_PORT=3000`
   - append: `RAILS_ENV=production`, `PORT=3000`, `SOLID_QUEUE_IN_PUMA=1`,
     `RAILS_LOG_LEVEL=info`, `RAILS_MAX_THREADS=10` (gotcha #4)
   - DELETE any `DATABASE_URL` line (gotcha #2)
   - `chmod 600 .env.production`, remove `/opt/<app>/.env` if present
5. **Database**: `mkdir -p storage tmp/pids log` with `.env.production` sourced and
   `RAILS_ENV=production`, run `bundle exec rails db:migrate` (NOT `db:prepare`/`db:seed`
   — seeds are dev data and may reference removed enums; gotcha #5).
6. **Assets (TWO pipelines — both required!)**: the layout loads Tailwind CSS from
   `/assets/application.css`, which is built by postcss (`package.json: build:css`),
   NOT by `rails assets:precompile` (that only builds Vite JS into `public/vite`).
   Skipping the CSS build serves a stale stylesheet and silently breaks ALL styling
   (every Tailwind class added since the last CSS build is missing — e.g. `px-6`,
   `grid-cols-4` absent from a Mar-29 build broke the whole UI months later).
   - Local: `npm run build:css` → verifies `grep -c 'px-6' public/assets/application.css` > 0
   - rsync `public/assets/application.css` to `/opt/<app>/public/assets/` (it is git-ignored, never committed)
   - Verify served: `curl -sk -H "Host: <dom>" https://localhost/assets/application.css -o /dev/null -w '%{http_code} %{size_download}'`
   - Layout cache-busts via `?v=<%= Time.now.to_i %>`, so no restart needed for CSS.
7. **systemd unit** `/etc/systemd/system/<app>.service`:
   ```ini
   [Unit]
   Description=<App> (Rails + Puma, SQLite)
   After=network.target
   [Service]
   Type=simple
   User=ubuntu
   WorkingDirectory=/opt/<app>
   EnvironmentFile=/opt/<app>/.env.production
   Environment=RAILS_ENV=production
   Environment=PORT=3000
   Environment=SOLID_QUEUE_IN_PUMA=1
   ExecStart=/usr/local/bin/bundle exec puma -C config/puma.rb
   Restart=always
   RestartSec=5
   [Install]
   WantedBy=multi-user.target
   ```
   Write the file via `rsync /tmp/x.service` + `sudo cp` (heredocs over ssh are unreliable).
   Then `daemon-reload`, `enable`, `start`. Confirm `Active: active (running)` for >10s
   and `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/up` → `200`.
8. **nginx vhost** (reverse proxy, NOT the static `try_files` template):
   ```nginx
   server {
       listen 80; listen [::]:80;
       server_name <dom> www.<dom>;
       location /.well-known/acme-challenge/ { allow all; root /var/www/<site>; }
       server_name <dom> www.<dom>;

       # uploads com imagens (nginx default is 1M -> 413 on multi-photo posts)
       client_max_body_size 50M;

       location / {
           proxy_pass http://127.0.0.1:3000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
           proxy_read_timeout 60s;
       }
       access_log /var/log/nginx/<app>-access.log;
       error_log /var/log/nginx/<app>-error.log;
   }
   ```
   `mkdir -p /var/www/<site>` (www-data:www-data, 755) for ACME. Symlink → `nginx -t` → `reload`.
9. **HTTPS**: certbot command from Conventions. Then verify (origin AND edge).
