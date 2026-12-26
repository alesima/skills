---
name: gh-env-hygiene
description: Audit and fix GitHub Actions secrets vs variables for a repo (public-by-design values belong in variables, credentials stay in secrets), wire them into the deploy workflow with vars/secrets interpolation, and clean up orphans. Use when the user says secrets/variables are mixed up, envs don't reach production, or after adding/removing an integration.
---

# GitHub env hygiene (secrets vs variables)

Rule of thumb: **if the value is public by design, it is a variable; if it leaks capability, it is a secret.**

Belongs in **variables**: OAuth client IDs (shown in login HTML/redirect), Stripe price IDs, public DSNs (`NEXT_PUBLIC_*`), org/project names, URLs, prices, limits, timeouts, tuning knobs, sender addresses.
Stays in **secrets**: `*_SECRET`, API `*_KEY`, certs/keys (`*_B64`), auth/session keys, cron secrets, tokens, PII allowlists (emails), banking credentials.

## The interpolation pattern (zero-downtime migration)

Workflow lines use the variable with secret fallback, so the deploy works
before, during and after the move:

```yaml
GOOGLE_CLIENT_ID: ${{ vars.GOOGLE_CLIENT_ID || secrets.GOOGLE_CLIENT_ID }}
```

Order of operations per key:
1. Edit the workflow to the fallback form (guard stays green — it only checks key presence in the `env:` block).
2. If the secret holds the real value and the variable is missing/DUMMY: keep the fallback until the real value is in the variable, then delete the secret. Never delete a valued secret before the variable has the real value, or the next deploy ships empty.
3. Empty secrets (created as placeholders) can be deleted outright; do NOT create empty variables (the API rejects empty values) and do NOT use `DUMMY_` placeholders for keys whose code treats any non-empty string as "configured" — a dummy breaks worse than a missing key. `DUMMY_` is only safe where the code explicitly ignores that prefix (check first).
4. Deleting is safe only after proving nothing reads the key: code (`process.env.X` + config-helpers like `num()`/`str()`), workflow `env:` + `q` lines, scripts (`*.sh`/`*.mjs`), and contract files the guard reads.

## Orphan audit (run it, don't eyeball it)

- List GitHub names: `gh secret list -R <owner>/<repo>`, `gh variable list -R <owner>/<repo>`.
- Cross with `grep -n "<KEY>" .github/workflows/*.yml` — a name referenced nowhere is a deletion candidate (confirm empty/dummy before deleting).
- Cross code reads (`process.env.X` plus config-indirection helpers) against the deploy job `env:` block — a code-read key missing from the workflow is a silently-dead feature in production; a workflow-injected key no code reads is dead weight (there is usually a test enforcing the first direction — keep it green).
- Cron/shell scripts are a guard blind spot (most guards only scan TS): grep `*.sh`/`*.mjs`/`ops/*` for env names too.

## After the move

- The deploy writes the rendered file from the `q` lines — every added `env:` key needs its `q KEY` line or it never reaches the server.
- Trigger one deploy (`gh workflow run <wf> --ref main`) and confirm the app reads the value (health endpoint, login button, checkout page — whatever surface proves it).
- Record per-key decisions (moved / kept-secret + why) in the session summary so the next audit doesn't re-litigate them.
