---
name: static-perf
description: Performance, SEO and GEO optimization for Next.js static-export marketing sites. Use when PageSpeed scores drop, LCP is high, or for image/JS/font, JSON-LD, llms.txt, OG image, nginx caching and edge-cache work.
---

# Static Site Performance Playbook

Applies to trilingual static-export sites (`output: 'export'`,
`trailingSlash`, `images.unoptimized`, `app/[lang]/` + `generateStaticParams`)
served by nginx on your VPS.

## When to use

- PageSpeed/LCP/TBT regressions, heavy JS/CSS, font or image weight.
- SEO/GEO work: OG images, JSON-LD, `llms.txt`, `robots.txt`, mailto visibility.
- Accessibility fixes, nginx/vhost edits, Cloudflare cache rules, deploys.

## Workflow

1. **Measure first (local Lighthouse, no API quota).** PageSpeed API
   anonymous quota exhausts fast (HTTP 429) — run Lighthouse locally.
   See [references/measure.md](references/measure.md).
2. **Fix by impact order:** images (WebP + `<picture>`), kill full-dict
   client bundles, shared modal state via event bus, fonts (`display: swap`),
   dead CSS/JS, Umami `lazyOnload`, narrow RSC props, `content-visibility`
   below the fold, container padding traps.
   See [references/perf-fixes.md](references/perf-fixes.md).
3. **SEO + GEO:** OG/Twitter images, JSON-LD `@graph`, no dead `href="#"`,
   root redirect with `<noscript>`, `llms.txt` in 3 languages, Cloudflare
   email-obfuscation OFF, honest `aggregateRating`/`openingHours`.
   See [references/seo-geo.md](references/seo-geo.md).
4. **Accessibility:** measure locally, fix contrast per background, fix
   overlaps with layout (not z-index), keep `<dl>` clean, fix
   label-content mismatches, verify with screenshots.
   See [references/accessibility.md](references/accessibility.md).
5. **Infra:** 443 `default_server` ban, nginx surgical-edit rules, Cloudflare
   cache/purge API, deploy + verify chain, baselines.
   See [references/infra.md](references/infra.md).

## Rules

- NEVER overwrite a live vhost wholesale (caused a 526 outage) — patch
  exact lines, keep a `/tmp/*.bak`, `nginx -t` before reload.
- After every copy/text deploy, purge the Cloudflare edge cache.
- Judge `gtag` variance on the median of 3 runs, never on one.
