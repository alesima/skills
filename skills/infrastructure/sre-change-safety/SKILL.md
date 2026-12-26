---
name: sre-change-safety
description: "Make production changes safely: small batches, reversible steps, pre-agreed rollback triggers, schema expand-contract, and verification from the user vantage point. Use when planning risky deploys, migrations, config or infrastructure changes, or reviewing a release plan."
---

# Change Safety

Most outages are changes. Not malice, not bad luck — somebody
changed something at the wrong blast radius with no rehearsed way
back. Treat every production change as a small experiment with a
rollback already decided.

## Before the change

1. **Blast radius**: what breaks if this is wrong? One host, one
   service, all users, data loss? Write it down before proceeding.
2. **Reversibility**: can it be undone in minutes without data loss?
   If not (destructive migration, cert/DNS cutover), it needs a
   stronger gate: backup verified (call the Skill tool with
   "sre-backup-verification" for the restore check), rehearsed
   rollback, and a human awake who can execute it.
3. **Rollback triggers, pre-agreed**: which metric/user signal means
   "roll back now, investigate later"? Deciding mid-incident costs
   the minutes you don't have.
4. **One change at a time** in the hot path. Bundled changes make
   causality undebuggable: when it breaks, which of the five was it?

## During the change

- Small batches: deploy half the fleet, one feature flag cohort,
  one batch of backfill — measure, then continue.
- Watch the user-facing signal during rollout, not just the deploy
  job's green check: error rate, latency, the actual user journey.
- Migrations go **expand → migrate → contract**: additive schema
  first (compatible with old code), backfill, switch reads/writes,
  remove old shape only after the new one is proven. Contracting
  in the same release as expanding is how you lose the rollback.

## Config and infra changes are changes

- nginx/firewall/DNS/cert changes unplug users exactly like code
  deploys. Same rules: backup the file, validate syntax, keep a
  second session open, verify from outside. (Host-specific detail:
  see `vps-hardening` lockout rules.)
- DNS changes: TTL is your rollback speed — lower TTLs before
  cutover day, raise after stability.

## Verify like a user

Origin 200 is necessary, not sufficient. Verify from outside:
public URL content changed as intended, edge caches purged where
needed, background jobs processing, no new error-log signatures.
"The deploy succeeded but users see the old thing" is a cache/TTL
story, not a redeploy reason — check before re-shipping.

## After

- Keep the rollback path warm until the soak window passes
  (old artifact deployable, snapshot retained, flag flippable).
- Note what surprised you in the runbook/postmortem trail — the
  next change inherits today's lessons or repeats them.
