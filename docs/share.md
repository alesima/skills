# Share plan — forums and awesome-lists

Status at writing: both repos created 2026-12-26 with 0 stars.
Several venues gate on traction, so the sequence is community first
(drive first installs/stars), awesome-lists second.

## Venues, ranked

| Venue | Gate / rule | Action |
| --- | --- | --- |
| OpenCode Discord (discord.gg/opencode, ~48k) | Introduce/share in the showcase/projects channel | Post the Discord draft below |
| r/opencode | Self-promotion only with moderator permission (modmail first) | Send modmail draft, then post |
| skills.sh leaderboard | No submission form — listing is automatic via telemetry when users run `npx skills add alesima/skills` | Drive first real installs from the posts above; never fake installs |
| Show HN | Plain, honest, no marketing fluff | Post the HN draft below |
| awesome-opencode (11.4k★) | Hard gate: repo ≥25 stars **and** ≥30 days old, commit in last 90 days, tagline ≤120 chars, YAML in `data/agents/` or `data/projects/` (README is generated — never edit it) | PR with ready YAML below, after ~2027-01-25 + 25★ |
| VoltAgent/awesome-agent-skills | Requires real community usage; brand-new skills are not accepted. Entry description ≤10 words | PR later, entry draft below |
| hesreallyhim/awesome-claude-code (60k★) | Curated; check its contributing rules before submitting | Later, secondary |

Also note: the ai-terminals.nvim r/neovim launch stays on its own
February 2027 schedule (Rule 10) — that constraint is specific to
r/neovim plugin announcements, not to these repos.

## Checklist

- [ ] Join the OpenCode Discord and post the Discord draft
- [ ] Modmail r/opencode moderators (draft below) and wait for approval
- [ ] Post to r/opencode (draft below)
- [ ] Show HN (draft below)
- [ ] First real installs via `npx skills add alesima/skills` (skills.sh listing follows automatically)
- [ ] When each repo hits 25★ and 30 days: open the awesome-opencode PRs (YAML below)
- [ ] When there is real external usage: open the VoltAgent PR (entry below)

## Draft — Discord

Hi all — I just open-sourced the skills and agents I use daily in production:

• **Skills (37):** VPS deploy + hardening, Proxmox, SRE (triage, backups, error budgets, runbooks), Prometheus/Grafana/OpenTelemetry, system design, DRY/GRASP/YAGNI, refactoring, API design…
  Install: `npx skills add alesima/skills`
• **Agents (21):** primaries you pick by hand + read-only-enforced subagents (review, QA, env audit, perf, codebase radar, docs lookup, red/blue team…)
  Install: copy `agents/*.md` to `~/.config/opencode/agents/`

MIT, frontmatter validated in CI. Generalized from a private production config — client-specific stuff stayed private. Feedback welcome, especially gaps you'd want covered.

Repos: https://github.com/alesima/skills · https://github.com/alesima/agents

## Draft — r/opencode modmail

Hi mods — I'd like to share two repos I built and use daily: a public collection of 37 agent skills (VPS/Proxmox/SRE/observability/design) and 21 OpenCode agents (primaries + read-only subagents). Both MIT, no links to paid products, no spam planned — one post max. Is that okay here, or is there a designated thread/title format you'd prefer? Happy to follow your call. Thanks!

## Draft — r/opencode post (after approval)

Title: I open-sourced my production agent skills (37) and OpenCode agents (21)

Body:

I maintain a private OpenCode config for consulting work, and I finally extracted the reusable parts into two public repos:

**Skills** — https://github.com/alesima/skills
Install with `npx skills add alesima/skills` or by copying folders into `~/.config/opencode/skills/`. Categories: infrastructure (VPS deploy/hardening, Proxmox lifecycle/networks, Prometheus/Grafana/OTEL, SRE triage/backups/postmortems/error budgets/runbooks) and engineering (system design, DRY, GRASP, YAGNI, refactoring, API design, security/performance basics).

**Agents** — https://github.com/alesima/agents
21 markdown agents: primaries you pick by hand (audit, fix, scope, release, red/blue) and subagents the orchestrators delegate to (implementer, reviewer, QA, codebase radar, docs lookup, env/performance/copy auditors). Read-only agents deny edit in their permission blocks. Model-agnostic — no model pins, they inherit your session model.

Everything is MIT and frontmatter-validated in CI. Client-specific and infrastructure-specific skills/agents deliberately stayed in my private config — what's public is the generalized version.

Honest disclosure: built with AI assistance, reviewed and maintained by me. Happy to answer questions or take PRs for missing presets/coverage.

## Draft — Show HN

Title: Show HN: 37 production agent skills + 21 OpenCode agents (MIT)

Body:

I extracted the reusable parts of my private OpenCode config into two public repos:

Skills (37): https://github.com/alesima/skills — install with `npx skills add alesima/skills`. Coverage: VPS deploy/hardening, Proxmox guest lifecycle and network isolation, SRE (outage triage, backup verification, postmortems, error budgets, runbooks, change safety), Prometheus/Grafana/OpenTelemetry, plus engineering principles (system design, DRY, GRASP, YAGNI, refactoring, API design).

Agents (21): https://github.com/alesima/agents — copy `agents/*.md` into your OpenCode agents directory. Primaries you pick by hand (audit, fix, scope, release, red/blue team) and subagents orchestrators delegate to (implementer, reviewer, QA, codebase radar, env/perf/copy auditors, docs lookup). Read-only enforced in permissions, no model pins.

Both MIT, CI-validated. Client-specific material stayed private; these are the generalized versions tested in production use. Feedback and PRs welcome — gripes about missing coverage especially.

## Ready YAML — awesome-opencode (submit at 25★ + 30 days)

File `data/agents/alesima-agents.yaml`:

```yaml
name: Agents by Alex Silva
repo: https://github.com/alesima/agents
tagline: 21 OpenCode agents — primaries to pick, subagents to delegate
description: A small universe of OpenCode agents generalized from production use: orchestrator primaries (audit, fix, scope, release) and permission-enforced read-only subagents (review, QA, codebase radar, docs lookup, env and performance auditors). Model-agnostic markdown agents, tested on OpenCode V2. Install by copying agents/*.md into your OpenCode agents directory.
```

File `data/projects/alesima-skills.yaml`:

```yaml
name: Skills by Alex Silva
repo: https://github.com/alesima/skills
tagline: 37 production-tested agent skills (VPS, Proxmox, SRE, design)
description: Agent skills generalized from a private production OpenCode config: VPS deployment and hardening, Proxmox guest lifecycle and network isolation, SRE outage triage, backup verification, postmortems, error budgets, runbooks, Prometheus/Grafana/OpenTelemetry, plus system design, DRY, GRASP and YAGNI. Install with npx skills add alesima/skills or by copying skill folders into your OpenCode skills directory. Tested on OpenCode V2.
```

## Ready entry — VoltAgent awesome-agent-skills (submit after real usage)

Add to the matching subcategory under Community Skills (Development and Testing), PR title `Add skill: alesima/skills`:

```markdown
- **[alesima/skills](https://github.com/alesima/skills)** - Production-tested agent skills: VPS/Proxmox ops, SRE, design
```
