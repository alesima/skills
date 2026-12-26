---
name: refactoring
description: "Refactor safely: change structure without changing behavior, in small reversible steps protected by tests. Use when restructuring code, renaming/moving modules, breaking up god objects, or cleaning duplication without shipping behavior changes."
---

# Refactoring

A refactoring changes the structure of code without changing its
observable behavior. If behavior changes, it's a feature or a bugfix —
name it that, slice it separately, test it separately.

## The loop

1. **Pin behavior first.** Characterization tests at the public seam:
   run them today, they must pass unchanged after the refactor. No
   seam coverage? Adding the tests is step one (behavior characterisation
   may itself reveal bugs — file those separately, don't fix them
   inside the refactor).
2. **Small steps, green after each.** Rename → move → extract →
   inline → restructure. Every step compiles and passes tests.
   A step too big to describe in one sentence is two steps.
3. **Version-control hygiene.** Refactor commits contain no behavior
   change; feature commits contain no refactor. Reviewers (and
   `git bisect`) will thank you. Pure moves/renames should show as
   renames in the diff (`git mv`).
4. **Verify equivalence mechanically where possible**: same test
   suite green, same public API surface, same outputs on fixtures.

## High-value moves

- **Extract method/class** when a block has a nameable purpose and
  its own inputs/outputs (see the `dry` rule of three before extracting).
- **Rename** for vocabulary — names aligned with the project glossary
  are the cheapest readability win there is.
- **Move** behavior to the Information Expert (see `grasp`) when a
  class keeps reaching through another's internals.
- **Replace conditionals with polymorphism** when the same type-switch
  appears in 3+ places or grows with every new variant.
- **Collapse speculative generality** (see `yagni`): inline the
  one-implementation interface, delete the unused flag.

## Stop conditions

- No test coverage at the seam and none can be added cheaply: stop,
  write the characterization tests first or don't refactor.
- The refactor needs to "just also fix" three things: split it.
- You're past the second hour without green: commit the last green
  step, branch or revert the rest. Sunk cost is not a strategy.

## Review checklist

- Diff shows structure change only (spot-check: no literal/output
  changes outside tests/fixtures you updated deliberately).
- Public API changes are intentional and called out.
- No new abstraction without a second/third use (rule of three).
