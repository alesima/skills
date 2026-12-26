# Skills

Agent skills I use daily for real engineering — the public subset of my
OpenCode config. Client-specific and infrastructure-specific skills stay
in my private config; what's here is generic, tested in production, and
free to adapt.

## Install

Copy any skill folder into your OpenCode skills directory:

```sh
# global (all projects)
cp -R skills/engineering/static-perf ~/.config/opencode/skills/

# or per-project
cp -R skills/engineering/static-perf .opencode/skills/
```

Each folder is self-contained: a `SKILL.md` plus any `references/` it
points to. No build step.

## Engineering

Model-invoked — the agent reaches for these automatically when the
trigger in the description matches.

| Skill | What it does |
| --- | --- |
| [early-return](skills/engineering/early-return/SKILL.md) | Code style contract: guard clauses with early returns, no if/else chains, one concern per function, static imports only |
| [gh-env-hygiene](skills/engineering/gh-env-hygiene/SKILL.md) | Audit GitHub Actions secrets vs variables and wire your deploy workflow correctly |
| [jev-gate](skills/engineering/jev-gate/SKILL.md) | Safety gate before risky or irreversible actions (requires Jev) |
| [nextjs-static-site](skills/engineering/nextjs-static-site/SKILL.md) | Migrate a legacy one-page site to a multi-page Next.js static export with SEO/GEO/AEO |
| [static-perf](skills/engineering/static-perf/SKILL.md) | Performance, SEO and GEO playbook for Next.js static-export sites (Lighthouse, nginx, Cloudflare) |
| [umami-analytics](skills/engineering/umami-analytics/SKILL.md) | Self-hosted Umami analytics: Docker Compose, nginx vhost, tracker script, custom events |
| [system-design](skills/engineering/system-design/SKILL.md) | Design a system on one page: constraints, components, failure modes, trade-offs, ADRs |
| [dry](skills/engineering/dry/SKILL.md) | Don't Repeat Yourself: duplicate knowledge and the rule of three |
| [grasp](skills/engineering/grasp/SKILL.md) | GRASP principles for assigning responsibilities (expert, creator, controller, coupling/cohesion) |
| [yagni](skills/engineering/yagni/SKILL.md) | Build only for today's requirements; seams and tests instead of speculative generality |
| [separation-of-concerns](skills/engineering/separation-of-concerns/SKILL.md) | One reason to change per module: layers (transport/domain/persistence), dependency direction, SRP in context |
| [refactoring](skills/engineering/refactoring/SKILL.md) | Behavior-preserving restructuring in small, reversible, test-protected steps |
| [api-design](skills/engineering/api-design/SKILL.md) | Resource-oriented APIs: status codes, one error shape, pagination, idempotency, versioning |
| [security-basics](skills/engineering/security-basics/SKILL.md) | App-layer security floor: access control, injection, secrets, hashing, dependency hygiene |
| [performance-basics](skills/engineering/performance-basics/SKILL.md) | Evidence-first performance: budgets, measured hotspots, caches with owners |

## Infrastructure

Generalized from production VPS/Proxmox operations (placeholders like
`<your-vps-ip>` and `example.com` are meant to be replaced with your
own values). The three deploy skills are user-invoked — type the name
to start a deploy; the rest are model-invoked.

| Skill | What it does |
| --- | --- |
| [vps-static-deploy](skills/infrastructure/vps-static-deploy/SKILL.md) | Deploy static sites to a VPS: key-only SSH, rsync permission dance, nginx vhost + certbot, origin≠edge verification |
| [vps-rails-deploy](skills/infrastructure/vps-rails-deploy/SKILL.md) | Deploy Rails apps (SQLite + Puma + systemd + nginx) to a VPS, with the prod gotchas that bite |
| [vps-ci-cd](skills/infrastructure/vps-ci-cd/SKILL.md) | GitHub Actions pipelines for VPS apps: test gates deploy, dedicated CI key, lockfile sync, manual fallback |
| [vps-hardening](skills/infrastructure/vps-hardening/SKILL.md) | Harden an Ubuntu + nginx VPS: SSH key-only, UFW, fail2ban, TLS headers, sysctl — with lockout-prevention rules |
| [vps-observability](skills/infrastructure/vps-observability/SKILL.md) | Localhost-only Netdata on a VPS: nginx/httpcheck/x509 collectors, spike alerts, 5xx runbook |
| [proxmox-ve-ops](skills/infrastructure/proxmox-ve-ops/SKILL.md) | Operate a Proxmox VE host: guests, snapshots before changes, backup verification, jump-host access |
| [observability-baseline](skills/infrastructure/observability-baseline/SKILL.md) | The minimum four signals (up, fast, erroring, about-to-fail) and a dashboard usable at 3 a.m. |
| [alert-design](skills/infrastructure/alert-design/SKILL.md) | Actionable alerts: symptoms over causes, anti-flap thresholds, routing, tuning loop |
| [sre-outage-triage](skills/infrastructure/sre-outage-triage/SKILL.md) | Layer-by-layer outage triage from edge to data, evidence before hypotheses, rollback first |
| [sre-backup-verification](skills/infrastructure/sre-backup-verification/SKILL.md) | Prove backups restore: artifact checks, isolated restore drills, measured RPO/RTO |
| [vps-disk-hygiene](skills/infrastructure/vps-disk-hygiene/SKILL.md) | Diagnose disk pressure (logs, journals, caches, Docker) and cap growth before disk-full breaks the host |
| [vps-update-lifecycle](skills/infrastructure/vps-update-lifecycle/SKILL.md) | Patch a VPS safely: unattended security updates, planned kernel/package upgrades, reboot handling, post-update checks |
| [proxmox-guest-lifecycle](skills/infrastructure/proxmox-guest-lifecycle/SKILL.md) | Provision guests from templates, keep an honest inventory, resize disks and decommission cleanly |
| [proxmox-network-isolation](skills/infrastructure/proxmox-network-isolation/SKILL.md) | Segment guest networking: zones, default-deny firewall, jump host, proving the reachability matrix |
| [sre-postmortem](skills/infrastructure/sre-postmortem/SKILL.md) | Blameless postmortems: evidence timeline, trigger vs root cause, owned action items |
| [sre-error-budget](skills/infrastructure/sre-error-budget/SKILL.md) | SLOs and error budgets: user-facing indicators, burn-rate alerts, freeze policy when exhausted |
| [sre-runbook-authoring](skills/infrastructure/sre-runbook-authoring/SKILL.md) | Runbooks executable at 3 a.m.: ordered checks, decision points, rollback, verify-from-outside |
| [sre-change-safety](skills/infrastructure/sre-change-safety/SKILL.md) | Safe production changes: blast radius, reversible steps, rollback triggers, expand-contract migrations |

## Productivity

User-invoked — reachable only when you type the name.

| Skill | What it does |
| --- | --- |
| [landing-prompt](skills/productivity/landing-prompt/SKILL.md) | Direct a distinctive one-page landing experience and emit the build prompt as exactly three paragraphs |

## Development

Every skill must have frontmatter whose `name` matches its folder and a
non-empty `description`. CI enforces it:

```sh
python3 scripts/validate.py
```

## License

MIT — see [LICENSE](LICENSE).

---

By [Alex Silva](https://github.com/alesima) — fractional CTO & SRE
consultant. More at [alexsilvas.com](https://alexsilvas.com/).
