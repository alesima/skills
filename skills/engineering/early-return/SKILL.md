---
name: early-return
description: "Code style contract for all development work. Use on every implementation, refactor, or review: guard clauses with early returns, no if/else chains, one concern per function, static imports only."
---

# Early Return

Default shape of every function. Guard clauses first, happy path last,
flat. No `} else {` anywhere — each exclusion is a separate `if` that
returns, throws, or continues before the main flow resumes.

```ts
// Banned: nested branches hide the happy path.
if (ok) {
  if (ready) {
    run();
  } else {
    wait();
  }
} else {
  fail();
}

// Contract: one concern per line of defense, then the work.
if (!ok) return fail();
if (!ready) return wait();
run();
```

## Rules

- **Guard first.** Validate inputs, auth, feature flags, and missing data
  at the top with early `return`/`throw`/`continue`. The reader must reach
  the core logic knowing every precondition holds.
- **No `if/else`, no `else if`.** Split chains into sequential guards, a
  lookup map/dispatch table (webhook event → handler, status → outcome),
  or extracted predicate functions. Ternaries only for value selection,
  never for control flow.
- **One concern per function.** When a function grows a second job
  (spend vs generate, fetch vs map, validate vs act), split it. Name each
  piece after its single job.
- **Static imports only.** No dynamic `await import()` — hoist to the top
  so the dependency graph stays visible and tree-shakable.
- **Flatten ruthlessly.** A nested block is a missing guard or a missing
  function. Two levels is a smell; three is a rewrite.

## Verification

After writing or editing, grep the touched files for `} else` — expect
zero matches outside generated code. Run the typechecker and the test
suite; structure changes must preserve behavior (prove with tests or a
before/after behavior check, not by inspection).
