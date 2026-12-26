---
name: sre-postmortem
description: "Write a blameless postmortem after an incident: timeline, impact, trigger vs root cause, contributing factors, and owned action items with verification. Use after outages over ~30 minutes, customer-visible incidents, near-misses, or when asked for an incident report."
---

# SRE Postmortem

A postmortem's product is not the document — it's the changes that
make the same incident impossible or boring next time. Blameless:
describe decisions and systems as they were knowable at the time,
never hunt a person to blame. People who fear postmortems hide the
next incident's early signals.

## Template

```markdown
# Postmortem: <short title> (<YYYY-MM-DD>)

## Summary
One paragraph: what broke, who felt it, for how long, how it ended.

## Impact
Users/scope affected, duration (start → detected → mitigated →
verified), data loss if any, revenue/support cost if measurable.
Numbers or "unknown" — never adjectives instead of numbers.

## Timeline (UTC, from evidence)
| Time | Event |
|---|---|
| | First symptom (monitoring/user report — say which) |
| | Incident declared |
| | Mitigation applied |
| | Verified fixed from user vantage point |

## Trigger vs root cause
- **Trigger**: the event that started it (deploy, cert expiry, disk full).
- **Root cause**: the system property that turned the trigger into an
  outage (no disk alert, no rollback path, single point of failure).
Fixing only the trigger guarantees the sequel.

## Contributing factors
Latent conditions that made it worse: missing monitor, runbook gap,
untested rollback, change without canary. Each becomes an action item.

## Action items
| # | Action | Owner | Due | Verified by |
|---|---|---|---|---|
| 1 | ... | name | date | how we'll know it's done |

## Lessons
What detection, response or design changes encode this learning
permanently (alert, runbook line, guardrail test)?
```

## Rules

- **Timeline from evidence**, not memory: monitoring graphs, deploy
  logs, chat timestamps. Memory rewrites itself kindly.
- **5 Whys with a brake**: ask why until you reach a system property
  you can change; stop before you reach a person. "Engineer forgot"
  is never a root cause — the system allowed one memory to be a
  single point of failure.
- **Action items need owners and verification**, or they're wishes.
  "Add disk alert" is done when the alert fires in a test, not when
  someone edits a config.
- **Share it where the next responder will look**: link from the
  runbook/alert that fired (see `sre-runbook-authoring`), not just
  a doc graveyard.
- **Near-misses count**: an incident caught by luck with user impact
  zero still earns a short postmortem. Luck is not a control.

## When to skip the full template

Under ~15 minutes, no user impact, cause obvious and fixed: a
5-line note (what, why, fix, one follow-up if any) in the incident
log is enough. Rigor proportional to blast radius.
