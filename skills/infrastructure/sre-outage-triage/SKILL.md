---
name: sre-outage-triage
description: Triage a production outage layer by layer (edge/DNS → origin → reverse proxy → app service → workers → data) with evidence before hypotheses. Use when a site or app is down, slow, or returning 5xx and the failing layer is unknown.
---

# SRE Outage Triage

Find the failing layer with evidence, then fix that layer. Never
restart things at random hoping the error goes away — every restart
destroys the evidence you needed.

## 0. Stabilize first

- If the outage correlates with a deploy or config change, **roll back
  first**, investigate second. A known-good state beats a clever fix.
- Note the time symptoms started. Correlate everything against it:
  deploys, cert renewals, cron jobs, traffic spikes.

## 1. User vantage point

```sh
curl -sI https://<domain>/        # status, cf-cache-status, server headers
curl -s https://<domain>/ | head  # is it the origin's HTML or an edge error page?
```

Read the status class literally: 502 = proxy reached, backend didn't
answer. 503 = backend refusing. 504 = backend too slow. 525/526 =
TLS handshake with origin. 404/403 = routing/auth, not availability.

## 2. Edge and DNS

- Does the name resolve to the CDN edge or straight to origin?
- TLS: cert valid for this host? SSL mode Full (strict) with an
  origin cert that actually matches?
- Edge error page (CDN-branded) vs origin error page tells you which
  side of the edge you are debugging. Don't fix origin for an edge
  problem or vice versa.

## 3. Origin reachability (bypass DNS/proxy)

```sh
curl -sk -H "Host: <dom>" https://localhost/<path>/   # on the server
nc -z -w 3 <origin-ip> 22                              # host alive at all?
ping -c2 <origin-ip>
```

If origin-local requests fail, the problem is on the box. If they
succeed, the problem is between the user and the box (DNS, edge, TLS).

## 4. Reverse proxy

- `sudo nginx -t` — config valid?
- Error log around the incident: `connect() failed (111: Connection
  refused)` = backend down/restarting, not a proxy bug.
- Check `ss -tlnp`: is the app port actually listening?

## 5. App service

```sh
systemctl status <app>
journalctl -u <app> --since "<incident-start>" | tail -100
```

Distinguish restarts from crashes: every restart causes a brief 502
window (expected). Only chase 502s that occur **without** a restart.
Look for the first exception after the incident start, not the loudest.

## 6. Workers and queues

- Are jobs processing or piling up? Queue depth trend, oldest job age.
- A wedged worker often presents as "site loads, nothing happens".

## 7. Data and the boring killers

Check these before exotic theories:

- **Disk full** (`df -h`) — the #1 silent killer; breaks DB writes,
  log writes, deploys, cert renewals.
- Memory pressure / OOM kills (`journalctl -k | grep -i oom`).
- DB connections exhausted, DB down, replication lag.
- Expired TLS cert (check the date, not the dashboard).

## Verify the fix from outside

Origin OK ≠ user fixed. Re-run step 1 from a normal network and
confirm the *content* changed (grep for the new string), not just
the status code. Purge edge cache if the fix is content-shaped.

## Communicate

One line every update: current layer, what you ruled out, next check.
Example: "Edge and DNS clean. Origin reachable, proxy healthy. App
service down since 14:02 deploy — rolling back now."

## After

If it paged a human or lasted >30 min: write the timeline (start,
detected, layer, fix, verified) while it's fresh. Recurring layer =
missing monitor or runbook, file the follow-up immediately.
