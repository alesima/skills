---
name: dry
description: "Apply Don't Repeat Yourself correctly: detect repeated knowledge (not just repeated code), use the rule of three, and abstract at the right seam. Use when duplication appears in a refactor or review, when adding a copy of existing logic, or when deciding whether to extract a helper."
---

# DRY — Don't Repeat Yourself

The unit of duplication is **knowledge**, not text. Two code fragments
that look identical but encode different rules are not duplication;
two fragments that look different but encode the same rule are.

## The test

Change the underlying rule in your head. How many places must change
together for the system to stay correct? Every place that must change
in lockstep is one piece of knowledge duplicated.

## Rule of three

- **First time**: write it plainly. Duplication isn't known yet.
- **Second time**: notice it, tolerate it, maybe comment the pairing.
- **Third time**: extract. Three occurrences prove the pattern is real
  and show you the right abstraction shape from actual variation.

Extracting on the second occurrence usually guesses the wrong seam.

## What counts as duplication

- **Knowledge**: the same policy/table/threshold implemented twice
  (e.g. validation rules in API and in a worker).
- **Structure**: same control flow around different payloads → extract
  the flow, parameterize the payload.
- **Data**: the same fact stored in two places with no sync story —
  make one the source of truth, derive or replicate explicitly.

## When NOT to abstract

- **Coincidental similarity**: two blocks look alike but change for
  unrelated reasons. Merging them couples unrelated futures — worse
  than the duplication.
- **One-line trivialities**: a shared helper with a cleverer name than
  its body costs more reading time than it saves.
- **Abstraction leaks**: if every caller must pass flags to undo parts
  of the abstraction, you built the wrong seam. Prefer composition
  (small helpers called in sequence) over one mega-helper.

## Applying it

1. Find the repeated knowledge, not just the repeated text.
2. Wait for the third occurrence; note the variation between copies —
   that variation is the parameter list.
3. Extract to the highest-level seam that keeps callers simple.
4. Pin behavior with tests at the new seam before moving callers.
5. Delete the copies in the same change — half-migrated duplication
   is worse than either state.
