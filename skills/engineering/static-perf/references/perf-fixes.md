# Performance fixes

## Performance fixes (ordered by impact)

1. **Images**: PNG maps/photos → WebP via ffmpeg
   (`ffmpeg -y -i in.png -vf scale=1024:1024 -c:v libwebp -quality 70 out.webp`,
   plus a `-640` variant at q65). Serve with `<picture>` (`srcSet` 640w/1024w
   + `sizes`), `width`/`height` (no CLS), `loading="lazy"` below fold,
   `decoding="async"`. Delete unused assets (`dark-map.png`,
   `placeholder.*` shipped in `public/` by the v0 scaffold).
2. **Kill full-dict client bundles**: `lib/i18n.ts` (3 locales, ~40KB) must
   NEVER be imported at runtime by client code. Sections are SERVER components
   receiving dict slices as props. Islands only: menu/accordion/form state
   (`site-nav`, `faq-list`, `lead-form`, `calculator`), plus two micro-clients:
   `track-link.tsx` (`<a>` + `trackEvent`, optional `onNavigate`) and
   `html-lang.tsx` (`document.documentElement.lang` effect). `import type`
   the Dict — type-only imports don't ship. Verify: locale strings must NOT
   appear in `out/_next/static/chunks/*.js`; Umami event names MUST.
3. **Shared modal state without context**: `lib/audit-bus.ts` (module-level
   profile + `window.dispatchEvent`) with `AuditButton` (fires
   `trackEvent('open-audit')` + event) and `AuditModal` (listens, reads
   profile via `getAuditProfile()` at open). No provider, no dict in bundle.
4. **Fonts**: `next/font/google` with `display: 'swap'` (+ `preload: true`
   for the LCP face). Drop unused faces (Geist_Mono → system
   `ui-monospace` stack saved a full download). Check
   `out/_next/static/media/*.woff2` sizes; both faces preloading is fine
   only if both are used above the fold.
5. **CSS/JS dead weight**: remove `@import 'tw-animate-css'` (only core
   `animate-ping/pulse` were used — then reduce to ONE `animate-ping` on the
   active marker + `motion-reduce:animate-none`, drop `animate-pulse` dots).
   Remove `@vercel/analytics` (dead outside Vercel). `backdrop-blur` on
   sticky headers and `blur-3xl` blobs are paint-heavy — keep static, never
   animate them.
6. **Umami**: `next/script` with `strategy="lazyOnload"` (NOT
   `afterInteractive` — that injects a head `<link rel="preload">` competing
   with LCP). Exception: site-c uses a plain `async defer` script tag so
   the tracker is visible in static HTML for `curl | grep` checks.
7. **HTML bloat**: RSC flight data serializes every client component's props
   into the HTML — pass narrow props (e.g. `nav={t.nav}` not `t={t}`).
   160KB+ HTML hurts slow-4G parse; gzip covers the wire (~24KB).
8. **`content-visibility: auto` below the fold** — the single biggest lever
   for a long, image-heavy page. The browser skips layout, paint AND image
   decode of off-screen sections. Measured on example-d.com (Oct 2026):
   23 images on the home page saturated the main thread → LCP 6,3 s, TBT 523 ms.
   Adding `.defer-render { content-visibility: auto; contain-intrinsic-size: auto
   720px }` to every section below the hero → **LCP 1,8 s, TBT 110 ms,
   performance 0,59 → 0,97**. Content stays in the DOM (crawlable).
   - ⚠️ **Trap**: `content-visibility: auto` × `scroll-behavior: smooth` breaks
     in-page anchors. The smooth scroll targets the *estimated* placeholder
     height; sections grow during the animation and the scroll lands up to
     **1025 px** above the target (CTA unreachable). Fix: drop
     `scroll-behavior: smooth` (keep `scroll-padding-top` for the sticky
     header) or force `content-visibility: visible` before scrolling. Regress
     anchors after every change to this CSS — see `nextjs-static-site`.
   - Keep `contain-intrinsic-size` honest per breakpoint; a wrong estimate
     shifts the scroll target.
9. **Container padding trap**: a `.container` element must never get
   `padding: X 0` — that zeroes the horizontal gutter and glues content to the
   screen edge on mobile. Use `padding-top`/`padding-bottom` separately.
   Verify with a `scrollWidth <= clientWidth` check at 320/360/390/412/768px.
