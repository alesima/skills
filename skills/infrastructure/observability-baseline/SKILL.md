---
name: observability-baseline
description: "Establish the minimum viable observability baseline for a VPS or service: uptime and latency probes, error signals, cert-expiry and disk alerts, and a dashboard a human can read at 3 a.m. Use when setting up monitoring for a new host/site, after an outage you couldn't see, or when alerts exist but nobody trusts them."
---

# Observability Baseline

You cannot debug what you cannot see, and you cannot act on alerts
nobody trusts. Baseline first: four signals, one dashboard, alerts
that mean something.

## The minimum four

1. **Is it up?** HTTP probe per public URL (the real user-facing path,
   not localhost) expecting the right status. 30–60s interval.
2. **Is it fast?** Probe latency trend, not just up/down. A site
   answering in 8s is down for users.
3. **Is it erroring?** 5xx rate from access logs and/or app logs,
   with a spike alert (see the `alert-design` skill).
4. **Is it about to fail?** Disk usage, memory pressure, TLS cert
   days-to-expiry. These predict outages you can still prevent.

Localhost-only dashboards are fine (bind the monitoring UI to
127.0.0.1, reach it over an SSH tunnel) — public monitoring UIs are
an attack surface unless authenticated and rate-limited.

## Tooling shape (any stack)

- **Host agent** (Netdata, node_exporter+Prometheus, bespoken
  cron scripts — pick one and actually look at it): CPU, RAM, disk,
  network, per-service checks.
- **Blackbox probes**: HTTP/TLS checks from outside the host, so a
  dead host or broken edge is visible.
- **Log-derived signals**: nginx/access-log status-code classes and
  the app error log are often the earliest 5xx signal available.
- **One dashboard URL** pinned in the runbook. If finding the data
  takes >30 seconds during an incident, the baseline failed.

## Alert hygiene

- Every alert links to a runbook section or ends in "check X then Y".
  An alert without a next action is noise with a push notification.
- Alert on symptoms users feel (probe failures, 5xx spikes,
  cert <14d), not only causes (CPU 90% alone pages nobody).
- Anti-flap: `for`/delay on both firing and resolving
  (e.g. up 2m / down 5m) — see `alert-design` for thresholds.

## Verify the baseline itself

- Charts actually receiving points (collectors need 1–2 min after a
  restart before first data — empty graph ≠ healthy).
- Probe the probe: stop a test service or block a path briefly and
  watch the alert fire. Monitoring you never tested is decoration.
- Cert-expiry and disk alerts tested by pointing them at a threshold
  you cross on purpose.

## Extend later, in this order

Logs aggregation → traces → SLOs/error budgets → synthetics from
multiple regions. Each layer only after the previous one is trusted
in a real incident.
