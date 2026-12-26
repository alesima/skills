---
name: grafana
description: Grafana dashboards and alerting as code — provisioning, variables, panel patterns, datasource stability, and Alertmanager notification routing. Use when building or debugging Grafana dashboards, provisioning, or alert notifications.
---

# Grafana

Dashboards are user interfaces for incidents. Provision them from
repo like every other config, design them around the question
"what is broken right now", and never let UI-only edits be the
only copy of anything.

## Provisioning as code

- Dashboards (JSON), datasources and alert rules live in the repo
  under provisioning dirs; Grafana loads them on start/reload.
  A dashboard edited only in the UI is lost on redeploy — treat
  UI edits as drafts to export back to git immediately.
- Datasource UIDs must be stable in provisioning: exported dashboard
  JSON references datasources by UID, so renaming a datasource in
  the UI orphans every panel that referenced the old UID.
- API-driven edits (import/update via HTTP API) need the same
  review discipline as a PR: diff the JSON before/after.

## Panels by question

| Question | Panel |
| --- | --- |
| Is it up, and since when? | Stat with threshold + last-change annotation |
| Error rate right now? | Time series with 5xx rate overlaid on request rate |
| Latency p95/p99 trend? | Time series from histogram quantiles (Prometheus) |
| Which dimension is bad? | Table/bar gauge grouped by label (job, instance, status class) |
| Did the deploy cause it? | Deploy annotations on every time series |

Rules: every panel title is a question ("5xx rate by service", not
"Panel 3"); units explicit (req/s, ms, %); thresholds on stats modes
match alert thresholds so dashboard and alert never disagree.

## Variables

- Template variables (job, instance, namespace, status code) make one
  dashboard serve every service; multi-value + All where cardinality
  allows, single-select where it doesn't.
- Variable query results are cached — a variable that "never changes"
  is usually a stale cache or a datasource scoping bug, check the
  datasource first.

## Alerting and notifications

- Grafana managed alerts and Prometheus/Alertmanager rules are two
  systems; pick one source of truth per alert. Firing state is
  visible in Grafana → Alerting even before any notification channel
  works — use that to verify rules independently of routing.
- Notification routing (Alertmanager receiver config) is where
  alerts go to die silently: test with a synthetic alert POST, then
  resolve it with `endsAt` so it doesn't repeat forever.
- Templating gotcha: Alertmanager config with `${VAR}` envsubst
  doesn't support `${VAR:-default}` syntax — render defaults in the
  deploy shell first. Rendered secret files: restrictive perms
  (the container user must read them — too-open fails, too-closed
  fails differently; check container logs), and shred temp renders.

## Behind a reverse proxy

- Set the public root URL explicitly (`GF_SERVER_ROOT_URL`) when
  proxied, or links/redirects break behind nginx.
- Inside containers, never bind the app to 127.0.0.1 via env
  (`GF_SERVER_HTTP_ADDR=127.0.0.1` binds container loopback and is
  unreachable through port mapping). Restrict exposure at the
  port-mapping/reverse-proxy layer instead.
- Auth: proxy/header auth or OAuth at the edge; keep the Grafana
  port itself bound to loopback or a private network only.

## Dashboard hygiene

- One dashboard per service/job question-set; a 40-panel mega-board
  is where signals go to hide.
- Link from alert messages to the exact panel (dashboard UID +
  panel ID deep link) — the responder should land on the answer.
- Review dashboards after incidents: the postmortem's missing graph
  is next quarter's missing panel (`sre-postmortem` action items).
