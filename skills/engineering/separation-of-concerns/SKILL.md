---
name: separation-of-concerns
description: "Apply separation of concerns: one reason to change per module, clean layers (transport, domain, persistence, cross-cutting), and boundaries that keep volatile details out of core logic. Use when designing module boundaries, untangling a god module, splitting a mixed-responsibility file or service, or reviewing how layers leak into each other."
---

# Separation of Concerns

Organize code so each module changes for one reason. Concerns are the
axes along which software changes independently: transport (HTTP/CLI/
queues), domain rules, persistence, and cross-cutting work (auth,
logging, validation). When one file carries several axes, every
change touches everything — that's the smell this skill removes.

## The layering that prevents most tangles

```
transport  (routes, handlers, serializers — knows HTTP/CLI, nothing else)
   ↓
domain     (rules, entities, policies — knows the business, no I/O)
   ↓
persistence (repositories, clients, adapters — knows storage, nothing else)
cross-cutting (auth, logging, metrics — injected, never imported by domain)
```

Dependencies point inward: transport depends on domain, domain
depends on nothing outside itself. Infrastructure details (SQL,
vendor SDKs, file formats) live behind adapters the domain defines
and infrastructure implements.

## Workflow

1. **List the responsibilities** currently tangled in the target
   module, grouped by reason-to-change (who/what makes it change).
2. **Draw the dependency direction.** If handlers contain SQL, or
   domain objects know about HTTP status codes, the arrows point the
   wrong way. Flip them with interfaces at the boundary (adapters),
   not by moving code randomly.
3. **Assign each concern an owner** — this is GRASP at module scale.
   Call the Skill tool with "grasp" for the responsibility-assignment
   vocabulary (Information Expert, Controller, Pure Fabrication).
4. **Move one concern at a time**, behavior pinned by tests at the
   boundary (see the `refactoring` skill). A layering change that
   also changes behavior is two changes; ship them separately.
5. **Check the seams**: can each layer be tested without the ones
   around it? Can transport be replaced (REST → CLI → queue) without
   touching domain rules? If not, a leak remains.

## SRP is not the whole story

Single Responsibility is separation of concerns *per class*: one
reason to change. Separation of concerns is the system-wide version:
layers, dependency direction, and where cross-cutting concerns live.
A codebase can have SRP-clean classes that still tangle layers
(every class has one job, and three of them each mix HTTP + SQL +
rules). Fix the layers first, then the classes.

## Anti-patterns

- **God module**: one file/class that routes, validates, queries,
  renders and emails. Split by reason-to-change, not by line count.
- **Leaky repository**: ORM entities or vendor models escaping into
  API responses/domain logic — storage details change, everything breaks.
- **Handler as junk drawer**: business rules implemented in route
  handlers because "it's faster". The second entry point (CLI, job,
  webhook) re-implements them, divergently.
- **Scattered cross-cutting**: auth/logging checks copy-pasted per
  endpoint. Centralize as middleware/interceptor owned in one place.
- **Layering theater**: interfaces everywhere, one implementation
  each, no variation point — that's speculative generality; see the
  `yagni` skill. Separate only along seams that earn it.

## Couples with

- `grasp` — who owns each responsibility.
- `system-design` — the same boundaries at service scale.
- `dry` — duplicated knowledge usually means a concern was copied
  instead of housed in its layer.
