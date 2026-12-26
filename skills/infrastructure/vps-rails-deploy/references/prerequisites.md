# App prerequisites

## App prerequisites (repo must satisfy these BEFORE first deploy)

1. **SQLite in production**: `sqlite3` gem must be global (NOT only in `:development, :test`
   group). Remove `pg` from `:production` unless you also `apt install libpq-dev`.
2. **`config/database.yml` production → sqlite files**:
   ```yaml
   production:
     primary: { <<: *default, database: storage/production.sqlite3 }
     queue:   { <<: *default, database: storage/production_queue.sqlite3, migrations_paths: db/queue_migrate }
     cache:   { <<: *default, database: storage/production_cache.sqlite3, migrations_paths: db/cache_migrate }
     cable:   { <<: *default, database: storage/production_cable.sqlite3, migrations_paths: db/cable_migrate }
   ```
3. **Storage**: `config/environments/production.rb` must use a service with credentials
   present. No S3 creds → `config.active_storage.service = :local`.
4. **Zeitwerk**: `rails zeitwerk:check` must pass LOCALLY. Dev never eager-loads, so a bad
   namespace only explodes in production (see gotcha #3).
5. **Hosts**: `config.hosts` must include `<dom>` and `www.<dom>` (plus
   `config.host_authorization` exclusion for `/up` if used).
