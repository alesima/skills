---
name: yagni
description: "Apply YAGNI (You Aren't Gonna Need It): build only for today's requirements, prefer simple code now over speculative generality, and make future change cheap with tests and seams instead of pre-built options. Use when adding config, flags or abstractions \"for later\", over-engineering a design, or reviewing speculative generality."
---

# YAGNI — You Aren't Gonna Need It

Build for the requirement you have, in the simplest shape that stays
correct. The future change is cheaper than the speculative code —
**if** you left seams and tests, not features.

## Tells of speculative generality

- Flags/config for behavior nobody asked for ("in case we need tenants")
- Interfaces with exactly one implementation and no identified
  variation point
- Generic frameworks inside a feature ("a mini rule engine")
- Dead branches, unused parameters, `future` TODOs with no ticket
- Refactors "while we're here" that touch unrelated modules

## The discipline

1. **Name the current requirement in one sentence.** If the code
   doesn't serve it, it doesn't ship in this change.
2. **Prefer the boring version**: function over framework, concrete
   type over interface, constant over config — until variation shows up.
3. **Keep seams cheap**: put behavior behind a public interface with
   tests at that seam (today's implementation can be naive). When the
   second requirement arrives, the seam is where it lands — that's
   the `dry` rule of three doing its job.
4. **Delete speculative code on sight** during review, including your
   own from last sprint. Dead generality is a liability with interest:
   it must be maintained, tested and understood forever.

## YAGNI is not "no design"

YAGNI forbids building *features* early; it requires designing
*boundaries* well. A clean seam plus tests is exactly what makes
"we'll do it when we need it" safe instead of naive. When a seam is
in question, that's a design conversation (`system-design` /
`grasp`), not a license to pre-build the variants.

## Review language

When you spot it, say what's speculative, what it costs to keep, and
what the simple version looks like: "This `Strategy` has one impl and
no second variant on the roadmap — inline it; we'll extract when the
second variant lands (rule of three)."
