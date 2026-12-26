---
name: sre-error-budget
description: "Define SLOs and error budgets and use them to balance reliability against delivery speed: pick user-facing indicators, set targets from user tolerance, alert on burn rate, and gate releases when the budget is exhausted. Use when introducing SLOs, asked how reliable is enough, or when reliability and feature pressure conflict."
---

# SLOs and Error Budgets

100% reliability is the wrong target: it's expensive, fragile to
operate, and users can't tell 99.99% from 99.9% the way they can
tell both from 99%. The error budget makes the trade-off explicit
and negotiable with data instead of opinion.

## Pick the indicator users feel (SLI)

Good SLIs measure from the user's seat:

- **Availability**: successful requests / total requests (5xx and
  timeouts count against you; 4xx client errors usually don't).
- **Latency**: % of requests faster than X ms (p95 alone hides the tail).
- **Freshness** (for data pipelines): % of items processed within Y.

Not CPU, not uptime of the process. A responding process serving
errors is a failing SLI; a down process hidden by a cache may not be.

## Set the target from tolerance, not aspiration

Work backwards from what users forgive: e.g. 99.9% monthly allows
~43 minutes of failure (or error equivalent). If the business can't
articulate tolerance, start at 99.9% for user-facing paths and
99% for internal; tighten only with evidence users notice.

Target math: `budget = (1 − target) × total events in window`.
100k requests at 99.9% = 100 bad ones allowed. Say the number out loud.

## Alert on burn rate, not on the budget itself

Budget exhaustion is the lagging indicator; burn rate is the early
warning:

- **Fast burn** (e.g. 14.4× over 1h): page. Error budget for the
  window is draining in days, act now.
- **Slow burn** (e.g. 6× over 6h, 3× over 3d): ticket. Something is
  chronically wrong; fix this sprint.
- Multi-window alerts (fast+slow confirmation) cut false pages.

This is `alert-design` applied to reliability — pair them.

## Spend the budget deliberately

- **Budget left**: ship faster, experiment, accept risk. Reliability
  work beyond target has diminishing user value.
- **Budget exhausted**: freeze non-essential changes, reliability
  work becomes the roadmap, resume shipping when the window refills.
  Decide this policy *before* the first exhaustion, in writing,
  agreed by product and engineering — mid-incident is the worst
  time to negotiate.
- **Budget is per user journey**, not per service: checkout matters
  more than the blog. Tier SLOs by journey criticality.

## Anti-gaming rules

- Don't redefine the SLI after a bad month to make the number pass.
  Changing an SLO is a product decision with a changelog, like any API.
- Don't exclude the failures users actually felt ("planned
  maintenance" that users experienced counts).
- Rolling 30-day windows over calendar months: calendar resets hide
  chronic burn behind a fresh month.
