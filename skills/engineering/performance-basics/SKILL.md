---
name: performance-basics
description: "Improve performance evidence-first: set a budget, measure before optimizing, fix the biggest measured cost (N+1, payload, chatty calls, missing indexes), cache with an invalidation owner, and verify with the same measurement. Use when something is slow, before a launch, or when PageSpeed/latency regresses. (Frontend-specific playbook: static-perf.)"
---

# Performance Basics

Optimizing without measuring is guessing with extra steps. Every
performance change ships with a before/after number from the *same*
measurement, or it doesn't ship.

## 1. Set a budget first

Numbers before knobs: e.g. p95 API < 300ms, LCP < 2.5s on mid-tier
mobile, payload < 200KB initial. A budget turns "feels slow" into a
decision and stops gold-plating.

## 2. Measure the real path

- Profile at the seam users feel: endpoint latency (server), query
  count/time (DB), render-blocking bytes (frontend).
- Localhost numbers lie about networks; note where you measured.
- One run is an anecdote: median of 3+ runs, same conditions.

## 3. Fix the usual suspects, in order

1. **Chatty calls / N+1**: 1 query/request becomes the batch or
   eager-load. Count queries; the count should not scale with page size.
2. **Missing index**: the slow query explains itself in `EXPLAIN`;
   index the filter/join columns, drop unused indexes (they cost writes).
3. **Payload weight**: compression on, images resized/WebP, pagination
   on lists (never return 10k rows "because the client filters").
4. **Synchronous waste**: work that can be async/queued is off the
   request path, with its failure visible (dead-letter, not silent loss).
5. **Lock contention / pool exhaustion**: connection pools sized to
   the DB, timeouts set, long transactions hunted.

## 4. Cache with an owner

Every cache entry needs: key design, TTL, and **who invalidates it**.
Cache without invalidation is just a future stale-data bug. Prefer
stale-while-revalidate patterns for read-heavy paths; never cache
auth decisions or per-user data in shared keys.

## 5. Verify and guard

- Re-run the exact step-2 measurement; keep the delta in the PR.
- Add the cheap guardrail that fits: a query-count test, a bundle-size
  budget in CI, a latency assertion on the hot endpoint.
- Load tests are for proving headroom before launches — they find
  ceilings (pool, disk, lock) that averages hide.

## Anti-patterns

- Optimizing the code you *enjoy* reading instead of the measured hotspot.
- Micro-optimizing (allocations, string concat) while an N+1 ships
  400 queries per page.
- Adding a cache layer to dodge a missing index.
- "It'll be fast enough at scale" — scale is where slow gets expensive;
  the cheap time to fix the shape is while data is small.
