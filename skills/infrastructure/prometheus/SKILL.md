---
name: prometheus
description: Prometheus done right — scrape jobs, PromQL essentials and gotchas, recording and alerting rules, retention sizing, and cardinality discipline. Use when setting up or debugging Prometheus, writing PromQL, or sizing retention.
---

# Prometheus

Prometheus scrapes time-series from exporters on an interval and
answers PromQL. Most pain comes from three places: judging what to
scrape, label cardinality, and PromQL semantics people misread.

## Scrape model

- One job per concern: node/host metrics, blackbox probes (HTTP/TCP/
  ICMP from outside), app instrumentation, per-service exporters.
- Inside containers, `127.0.0.1` is the container itself. Scrape
  sibling containers by service name, host services via
  `host.docker.internal` (+ `host-gateway`) or the bridge IP.
- Scrape interval is your resolution floor: 15s catches spikes a
  5m interval averages away. Match interval to the alert in §Alerts.

## PromQL essentials

- `rate(counter[5m])` for per-second averages; `increase()` for totals
  in a window. Rate windows should span ≥2 scrape intervals or the
  math gets sparse and noisy.
- **Comparison without `bool` is a filter returning the original
  value.** `probe_success == 0` yields `0`, so a `> 0` threshold on it
  NEVER fires. Use the raw metric with `lt 1`, or `== bool 0` when you
  genuinely need 0/1.
- `histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))`
  for latency — never average per-instance quantiles.
- Counter resets (process restarts) inflate `rate()` windows briefly.
  After any agent/app rollout, ignore rate spikes for ~15 minutes.

## Cardinality discipline

Every label value multiplies series count. Rules of thumb:

- Never label by user ID, request ID, raw URL path, email, or any
  unbounded input. Path templates (`/orders/{id}`) are labels;
  concrete paths are cardinality bombs.
- Aggregate at the source (exporter relabeling, recording rules)
  before series count surprises your retention math.
- Symptom of trouble: TSDB memory/head series count climbing week
  over week with no deploy. Find the label that exploded:
  `topk(5, count by (__name__) ({__name__=~".+"}))` per job.

## Recording and alerting rules

- Recording rules precompute the expensive/queried-often expressions;
  alert rules evaluate PromQL on a schedule — both live in files in
  repo, reloaded with `SIGHUP` (config-only change, no restart).
- Alert on the symptom (probe down, error ratio, cert expiry days),
  with `for:` durations as anti-flap (see the `alert-design` skill).
- Verify loaded rules after every edit via the API
  (`/api/v1/rules`), not by trusting the deploy exited 0.

## Retention and sizing

- Size storage from rate × series × retention, then add headroom:
  bytes/sec ≈ samples/sec × ~1–2 bytes (compressed) — measure your
  own with `prometheus_tsdb_head_series` growth over a week.
- Retention is time- and size-bounded (`--storage.tsdb.retention.time`
  and `.size`); long retention on the hot TSDB is expensive storage
  pretending to be an archive. Downsample/archive if you need years.
- Remote-write or long-term backends exist for that; Prometheus local
  TSDB is the operational hot path, keep it lean.

## Exporter traps

- Multi-worker apps (gunicorn-style) scrape a *random worker's*
  counters per scrape unless the exporter aggregates multiprocess
  metrics — rates then explode into fiction. Verify the exporter's
  aggregation mode under your worker model, or trust log-derived
  counts instead.
- Textfile collectors: failing silently if the directory isn't
  enabled/allowed (firewall, permissions) shows up as a permanently
  down job — check target health after adding any collector.
