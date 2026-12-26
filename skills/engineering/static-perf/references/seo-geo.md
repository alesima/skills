# SEO and GEO

## SEO + GEO
- `openGraph.images` + `twitter.images` (1200×630 PNG generated from
  `public/og-image.svg` via `rsvg-convert -w 1200 -h 630`; keep the SVG as
  source). Never `summary_large_image` without an image.
- JSON-LD `@graph`: Organization + WebSite always; Product+Offer (visible
  prices only), HowTo (visible steps only), FAQPage (visible FAQ only —
  invisible FAQ markup = spam penalty).
- No `href="#"` anywhere (dead links hurt SEO): footer columns link to real
  `/#anchors` + locale paths (`/pt-BR/`, `/en/`, `/es/` — doubles as
  crawlable hreflang); drop placeholder privacy/terms links; remove dead
  header "Sign in".
- `app/page.tsx` root redirect: keep JS `negotiateLang()` + add `<noscript>`
  with `<meta http-equiv="refresh">` + 3 locale links (no-JS bots).
- `public/llms.txt`: PT facts + `## English summary` + `## Resumen en
  español` (plans with prices, audience, contact). `robots.txt` welcomes AI
  crawlers (GPTBot, CCBot, anthropic-ai, ClaudeBot, PerplexityBot,
  Applebot-Extended, Bytespider, Google-Extended) + sitemap line.
- Market/stats numbers keep visible `source` attributions (citable by LLMs).
- **Cloudflare email obfuscation kills GEO**: it rewrites every `mailto:` into
  `/cdn-cgi/l/email-protection#…`, which only in-browser JS can decode. Crawlers
  that don't run JS (GPTBot, ClaudeBot, PerplexityBot…) see a hash instead of
  the address. Turn it off per zone:
  `PATCH /zones/{zone_id}/settings/email_obfuscation` `{"value":"off"}`.
  Verify: `curl -s <url> | grep -c email-protection` → 0, and the plain
  `mailto:` is back in the HTML.
- **`aggregateRating` must match the page**: Google requires the marked-up
  rating to be the one of reviews *visible on that page*. If the Google profile
  has 30 reviews and the page shows 6 testimonials, the JSON-LD carries 6 and
  the 30 live in visible text + a link to the profile (`sameAs` on
  Organization/LocalBusiness).
- **`openingHoursSpecification`**: fill only with hours confirmed by the
  client. "Atendimento por agendamento" is not an opening hour — show it as
  text and leave the schema field out until the real schedule is known.
- **Brand proof from the client**: CRO number, address, phone, hours and the
  Google review count belong in `lib/site.ts` (single source of truth) and flow
  to the page, the JSON-LD, `llms.txt` and the README from there.
