---
name: sre-runbook-authoring
description: "Write runbooks an operator or agent can execute at 3 a.m. without tribal knowledge: trigger, ordered first checks, decision points, fix and rollback steps, and verify-from-outside. Use when creating runbook docs for alerts or services, or when an incident fix only exists in chat history."
---

# Runbook Authoring

A runbook is executed by a tired human or an agent at the worst
moment. Write for that reader: short, ordered, exact, and honest
about failure branches.

## Template

```markdown
# Runbook: <alert/service> <symptom>

## Trigger
What fires this runbook (alert name, dashboard, user report).

## First checks (2 minutes, in order)
1. <command/check> → <what each outcome means>
2. ...

## Decision points
- If <observation>: go to Fix A.
- If <observation>: go to Fix B / escalate.

## Fix
1. <exact step> (concrete commands with placeholders like <domain>)
2. ...

## Rollback
How to undo the fix if it makes things worse, and the trigger to do so.

## Verify (from outside)
<public URL probe + content check, not only internal status>

## Escalate when
<condition> → <who/channel>. Include what to hand over: timeline,
current layer conclusion, what was already tried.
```

## Rules

- **Ordered first checks.** The first three checks should localize
  the failing layer (see `sre-outage-triage`), not wander.
- **Exact commands, placeholder values.** `curl -sI https://<domain>/`
  beats "check the site". Operators copy-paste; make it safe to do so:
  read-only checks first, mutations clearly marked.
- **Decision points over narratives.** "If X, do A; else check Y"
  executes. Paragraphs about architecture don't, mid-incident.
- **Safety rails inline.** Before any destructive step state the
  precondition (snapshot taken? rollback known?) — the runbook is
  where the `jev-gate`-style pause becomes habit.
- **Verify from the user's vantage point.** Origin OK ≠ fixed;
  every runbook ends with an outside-in check (public URL, real
  content grep, synthetic transaction).
- **Link, don't embed.** Dashboards, sibling runbooks, deploy
  pipeline: pointers survive; pasted screenshots and IPs rot.

## Maintain them like code

- File the runbook **in the fix change** that teaches the lesson —
  postmortem action items that just say "update runbook" rot.
- Test-drill quarterly: have someone (or an agent) execute the
  runbook cold on a staging/gameday symptom. Steps that confuse in
  drill get rewritten then, not during the real incident.
- Delete runbooks for decommissioned services in the same change
  that decommissions them.
