# Accessibility

## Accessibility (incl. agentic-browsing category)

Measure: `lighthouse --only-categories=accessibility` locally (same Chrome
setup as above). PSI also has an `agentic-browsing` category with
`agent-accessibility-tree` ("Accessibility tree is not well-formed") — on
these sites it flagged the SAME node as axe `definition-list`, so fixing axe
fixes both. Reference: site-a a11y 0.93→1.0 + agentic 0.67→1.0; site-b
0.96→1.0; site-c already 1.0.

1. **color-contrast**: compute WCAG ratios in Python before picking colors
   (oklch→sRGB conversion for Tailwind v4 tokens). Brand colors usually fail
   BOTH directions (text-on-bg AND white-on-fill): site-a primary
   `oklch(0.6)` → `oklch(0.52 0.16 155)` (4.8 on bg, 4.9 white-on); site-b
   accent `#e56b50` → `#a8431f` (5.3 on cream, 6.0 white-on), muted
   `#63706b` → `#5a6763`. MARGIN matters: 4.55 passes but any darker
   background variant (e.g. method `#e4e8e0`) drops it below 4.5.
2. **Per-background contexts**: a global find/replace breaks accents sitting
   on DARK backgrounds (`.results` on `#102b2b` needs the LIGHTER orange —
   restore with a scoped override). Dark-bg small text needs ≥4.5 too
   (kicker), large display text ≥3.0. When a section bg change flips both
   text colors (site-b `.contact`: dark kicker 2.49 on new bg), recolor the
   text to cream instead of reverting the bg.
3. **Overlaps**: absolutely-positioned cards (rotated hero-score) can overlap
   links at mobile widths → contrast 1.01 AND tap-target issues. Fix with
   layout (in-flow `position:static` under 540px), not z-index hacks. The axe
   detail names the overlapped node in `subItems`.
4. **definition-list**: `<dl>` may contain ONLY `dt`/`dd`/`div`/`script`/
   `template`. Move note `<p>`s to siblings (keep `mt-4` spacing). This one
   failure tanks BOTH axe and `agent-accessibility-tree`.
5. **label-content-name-mismatch**: control's accessible name must CONTAIN
   its visible text. Language switcher showing "PT" with
   `aria-label="Selecionar idioma"` fails → use `` `${short} — ${label}` ``.
   Brand link with `aria-label="example-b.com início"` vs visible "EXAMPLE."
   fails → drop the aria-label (name falls back to visible content).
6. Verify with screenshots: `chrome-headless-shell --headless
   --screenshot=... --window-size=390,844 --virtual-time-budget=5000 <url>`
   after color/layout changes.
