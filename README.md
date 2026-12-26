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
