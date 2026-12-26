---
name: alert-design
description: "Design alerts that are actionable: symptom-based thresholds, anti-flap delays, severity routing, and runbook links. Use when creating or tuning monitors/alerts, when an alert fires constantly and gets ignored, or when an incident had no alert at all."
---

# Alert Design

An alert is a promise: *a human should look at this now*. Break it
often enough and the team learns to ignore all of them — alert fatigue
is worse than no alert, because it also silences the real one.

## Rules

1. **Alert on symptoms, ticket on causes.** Pages: user-visible
   failure (probe down, 5xx spike, latency SLO breach). Tickets:
   resource pressure (disk >80%, memory creep, cert <30d). CPU at
   90% with healthy probes is a ticket; probes failing is a page.
2. **Every alert has a next action.** The message names the check to
   run first. "5xx spike on <service>: check the error log window
   and recent deploys" beats "threshold crossed".
3. **Anti-flap always.** Fire after a sustained window (e.g. condition
   true for 2m), resolve after sustained recovery (5m). A restart
   blip that self-heals in 20s must not page.
4. **Thresholds from baseline, not vibes.** Look at a normal week
   first: pick warn/crit above the observed noise band (e.g. 5xx:
   warn >5/5min arrivals, crit >20 — tune to your traffic).
5. **One alert per failure mode.** Ten alerts for the same root cause
   at three layers = one page, plus context lines, not three pages.
6. **Every alert gets an owner and a review date.** Unowned alerts
   rot; quarterly, delete or fix anything that fired without action
   ten times in a row.

## Patterns that work

- **Spike alerts** on log-derived counts: sum of 5xx in 5m,
  sum of 4xx spikes (tune high — scanner background radiation is 4xx;
  you want app-owned floods, not the internet).
- **Zero-traffic alert**: no requests at all for 30m on a service
  that should have traffic — catches dead vhosts and DNS mistakes
  that uptime probes on `/` sometimes miss.
- **Slow alert**: average response time over threshold for 5m
  (warn ~2s, crit ~5s, tune to your baseline).
- **Expiry alerts**: TLS cert <14d (page), disk >90% (page),
  backup artifact older than cadence ×2 (ticket → page if DB).

## Routing

- Page: customer-impacting, needs a human now, 24/7 if the business
  needs it — be honest about whether it truly does.
- Ticket/chat: degradation with headroom, fix in business hours.
- Log only: known-benign noise (scanner 4xx, deploys' restart 502s).
  Filter at the source (thresholds), not by ignoring the channel.

## Tuning loop

After each real incident ask: did an alert fire, in time, with the
right next action? After each false page ask: which rule above was
violated — threshold, flap delay, or symptom-vs-cause? Fix the alert
in the same change that fixes the incident, or file it as a ticket
before closing the incident. Alert tuning deferred is alert tuning
never done.
