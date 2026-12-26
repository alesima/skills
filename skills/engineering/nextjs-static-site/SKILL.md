---
name: nextjs-static-site
description: Converts a legacy institutional site (HTML + SCSS + Gulp) into Next.js App Router with static export, indexable pages, SEO/GEO/AEO and publishing on the VPS. Use when the request is "migrate to Next.js", "rewrite the site", "turn into Next.js", "create a clinic/company site with SEO", or when a one-page site needs to become a multi-page indexable site.
---

# Static Next.js site (export) — from legacy to live

Migration recipe for institutional sites (clinics, practices, service
companies) that today are one `index.html` + SCSS + Gulp and need to become a
multi-page site with local SEO, GEO and AEO, served by nginx on
`ubuntu@<your-vps-ip>`.

To **optimize** an existing Next.js site, use `static-perf`. To
**publish**, follow the `vps-static-deploy` skill (rsync + nginx + Cloudflare purge). This skill is the zero-to-live path.

## Steps

1. **Inventory the legacy** — every text/image gets a destination, NAP closed. Details: [references/recipe.md](references/recipe.md).
2. **Decide the architecture** — language, routes, data model before components. Details: [references/recipe.md](references/recipe.md).
3. **Scaffold** — export config, Tailwind, layout; `npm run build` lists all routes. Details: [references/recipe.md](references/recipe.md).
4. **Pages and sections** — one H1 per page, original copy per item. Details: [references/recipe.md](references/recipe.md).
5. **SEO** — metadata, sitemap, headings, images. Details: [references/visibility.md](references/visibility.md).
6. **GEO and AEO** — llms.txt, JSON-LD, direct answers. Details: [references/visibility.md](references/visibility.md).
7. **Performance** — WebP, fonts, islands, Lighthouse targets. Details: [references/visibility.md](references/visibility.md).
8. **Local verification** — overflow, anchors, links. Run [references/verify.md](references/verify.md) first.
9. **Publish** — your VPS deploy process + Cloudflare edge check. Details: [references/publish.md](references/publish.md).

Also read: [copy rules](references/copy.md) (pt-BR, no dashes), [pitfalls](references/pitfalls.md) (rework traps), [verify + edge](references/verify.md).
