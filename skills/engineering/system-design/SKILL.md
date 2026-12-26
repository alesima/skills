---
name: system-design
description: "Design a system before building it: clarify requirements and constraints, sketch components and data flow, name failure modes and trade-offs, decide build vs buy, and record key decisions. Use when starting a service or feature with architectural choices, scaling or integration questions, or when asked to \"design the architecture\"."
---

# System Design

Design on one page before code. The output is a short design note —
problem, constraints, components, data flow, failure modes, trade-offs,
decisions — not a diagram for its own sake.

## 1. Frame the problem

- Who uses it, for what job, at what scale **now** and plausibly next?
- Hard constraints: latency, cost, compliance, team size, deadlines,
  existing stack. Constraints rule more designs out than features do.
- Success metrics you can measure later (p95 latency, error budget,
  cost per request). No metric, no design target.

## 2. Sketch components and boundaries

- List the moving parts and what each owns: state, computation, I/O.
  One owner per piece of state; if two components both "can update"
  the same data, the design isn't finished.
- Draw the data flow: sync vs async per edge, where queues/retries
  live, what blocks the user and what doesn't.
- Name the seams (see the `grasp` skill for assigning responsibilities,
  and `yagni` for what to leave out).

## 3. State, consistency, idempotency

- Source of truth for each record; everything else is a copy with a
  refresh story (replication lag, cache TTL, invalidation owner).
- Every write path that can be retried needs an idempotency story:
  dedupe key, unique constraint, or append-only log.

## 4. Failure modes per boundary

For each edge, answer: timeout? retry with backoff? fallback?
fail closed or open? What does the user see at 2 a.m.?

Cover at minimum: dependency down, slow dependency, partial failure
(message sent, write lost), and the deploy/rollback story.

## 5. Trade-offs, explicitly

Table it: option, what it buys, what it costs, when you'd switch.

| Decision | Option A | Option B | Chosen because |
| --- | --- | --- | --- |
| ... | ... | ... | ... |

Build-vs-buy belongs here too: buy when the problem is undifferentiated
and the vendor's failure modes are acceptable; build when it is your
core or the buy option's limits are the ceiling.

## 6. Record decisions

Every non-obvious choice gets a short ADR: context, decision,
consequences. Future you (and future agents) will thank present you.

## Anti-patterns

- **Distributed monolith**: network calls everywhere, deployable nowhere.
- **Premature microservices**: service boundaries drawn before the
  module boundaries were understood inside one process.
- **Cache without an owner**: TTL chosen by vibes, nobody can say who
  invalidates or what stale costs.
- **Design by diagram**: boxes and arrows, no failure modes, no numbers.
