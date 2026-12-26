## Pitfalls (all of them cost rework here)

**Edge cache = "nothing changed"** — after a text-only deploy, origin is
already correct and `curl` on the domain still returns the old sentence. Not a
deploy or build failure. Confirm on origin (`-H "Host: ..."
https://localhost/`), purge Cloudflare or wait for the TTL and check again.
Redeploying does not fix it and only wastes time.

**`.container` with `padding: X 0`** — overrides the container's lateral padding
and glues content to the screen edge on mobile (and misaligns it from the rest on
desktop). Use separate `padding-top`/`padding-bottom`.

**`content-visibility: auto` × `scroll-behavior: smooth`** — the smooth-scroll
target is computed with the placeholder's *estimated* height; sections grow
during the animation and the scroll ends hundreds of px above the target
(unreachable contact CTA). Use an instant jump (`scroll-behavior: auto`)
with `scroll-padding-top` for the sticky header. If you want to keep smooth
scrolling, force `content-visibility: visible` before scrolling.

**`aggregateRating` vs real reviews** — Google requires the marked-up rating
to be the one of the reviews **visible on the page**. If the Google profile has 30
reviews and the page shows 6, the JSON-LD carries 6 and Google's total goes in
text + link to the profile (`sameAs`).

**`openingHoursSpecification`** — only fill with confirmed real hours;
"atendimento por agendamento" in the copy is not hours.

**Divergent filename** — reference images via a centralized constant; an
`implante-dentario.webp` that exists as `implante-dental.webp` breaks just one
image, and it only shows on the card. Check with a loop over the content model
before the build.

**Cloned content with mixed languages** — when rewriting in batch, it is easy to
slip into another language ("patients", "personally", "orientamos
sobre higiene, Foods"). Re-read the whole file after generating.

**`content-visibility: auto` + anchor** — see above.
