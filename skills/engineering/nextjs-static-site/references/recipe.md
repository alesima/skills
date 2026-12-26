## Build — steps 1-4

### 1. Inventory the legacy
Survey: source URL (images, copy), contact section (full NAP: address,
phone, email, hours, technical lead), images with real dimensions,
third-party scripts (Google Ads/Analytics), and the map embed. Confirm
missing data with the client — **never invent hours, prices, credentials or
reviews**.

**Done when:** every text and every image of the old site has a destination
in the new one (or justified disposal), and the NAP is closed.

### 2. Decide the architecture
- **Language**: local-audience site → single `pt-BR`, root route `/`. Trilingual →
  `app/[lang]/` + `generateStaticParams`. Confirm before coding: i18n triples
  content and QA cost.
- **Routes**: home + one page per catalog item (`/servicos/<slug>/`). That is what
  captures long-tail search ("aparelho em [cidade]", "invisalign [cidade]").
- **Content**: single model in `lib/content.ts` (services, FAQ, testimonials) +
  `lib/site.ts` (NAP and links). Pages render from the model — so the sitemap,
  JSON-LD and `llms.txt` all derive from the same place.

**Done when:** routes and the data model are written before the first
component.

### 3. Scaffold
`next.config.mjs` with `output: 'export'`, `trailingSlash: true`,
`images.unoptimized: true`; TypeScript; Tailwind v4 (`@tailwindcss/postcss`);
`app/layout.tsx` with global metadata, `next/font/google` and a single
`<html lang>`.

Under `output: 'export'`: `middleware.ts` **breaks** the build (move it to `.bak` and
replicate the logic in nginx); `app/sitemap.ts` and `app/robots.ts` need
`export const dynamic = 'force-static'`, otherwise the build fails at "collecting
page data".

**Done when:** `npm run build` produces `out/` with all routes listed.

### 4. Pages and sections
Home: hero (H1 with local keyword), quick-answer block, grouped catalog,
differentials, how-it-works, about + technical lead, reviews, FAQ, contact
(NAP + map), final CTA. Item page: breadcrumb, local H1, original content,
steps, indications, item FAQ, related items, CTA.

**Done when:** each page has a single H1 and every catalog item has its own
page with original text (not a rewrite of the card).
