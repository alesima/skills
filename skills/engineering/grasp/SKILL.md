---
name: grasp
description: Apply GRASP responsibility-assignment principles (Information Expert, Creator, Controller, Low Coupling, High Cohesion, Polymorphism, Pure Fabrication, Indirection, Protected Variations) when deciding where behavior belongs. Use when designing a new module or class, refactoring a god object, or reviewing coupling and cohesion.
---

# GRASP — Assigning Responsibilities

GRASP answers one question well: *given this behavior, which class or
module should own it?* Use the principles as questions during design,
and as review smell-detectors afterwards.

## The principles

| Principle | Ask | Smell when violated |
| --- | --- | --- |
| **Information Expert** | Who has the data this behavior needs? | Classes reaching through others' internals to compute |
| **Creator** | Who creates instances of this? (the one that contains, records, or closely uses them) | Factory logic scattered; constructors doing orchestration |
| **Controller** | Who receives the system event (request/command) first? | UI code implementing business rules in handlers |
| **Low Coupling** | How do I keep dependencies few and knowledge shallow? | A change in one module's internals breaks five others |
| **High Cohesion** | Are this module's responsibilities tightly related? | God module: unrelated reasons to change in one file |
| **Polymorphism** | Am I using type switches where the type could vary behavior? | `if (type === X) ... else if (type === Y)` chains |
| **Pure Fabrication** | Is there no natural domain class for this responsibility? | Forcing domain objects to also be persistence/transport adapters |
| **Indirection** | Is a mediator needed to decouple two parties? | Direct references creating circular dependencies |
| **Protected Variations** | What is likely to change? Put a stable seam around it. | Volatile details (vendor API, config format) leaking into core logic |

## Workflow

1. List the responsibilities the design needs (verbs, not nouns).
2. Assign each to the Information Expert first; note where that
   concentrates too much (cohesion check) or spreads data access thin.
3. Add a Controller per entry point (HTTP handler, CLI command, job)
   that delegates — controllers route, they don't compute.
4. Mark the volatile points and protect them: interface + one adapter
   today, more adapters when variation actually arrives (pair with
   the `yagni` skill — a seam with one implementation is justified
   when the variation point is known, not hypothetical).
5. Re-check: could each module be explained in one sentence without
   "and also..."? If not, split.

## Couples with

- `dry`: GRASP tells you where the single copy should live.
- `system-design`: component boundaries are responsibility assignment
  at system scale.
