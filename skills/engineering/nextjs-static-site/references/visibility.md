## Visibility — steps 5-7

### 5. SEO
Per-page metadata (`title` template, `description`, canonical, OG/Twitter with
1200×630 image), `sitemap.xml` with all URLs, `robots.txt`, heading
hierarchy, `width`/`height` on every image, real internal links (no `href="#"`).

**Done when:** `curl` of the built HTML shows canonical, OG and a single H1 per page.

### 6. GEO and AEO
- `public/llms.txt`: company facts (NAP, catalog, FAQ) + summary in English.
- `robots.txt` explicitly allowing AI crawlers.
- JSON-LD `@graph`: `Dentist`/`LocalBusiness` (address, geo, `telephone`,
  `openingHoursSpecification`, `medicalSpecialty`, `availableService`),
  `Person` for the technical lead with `hasCredential`, `WebSite`, `WebPage`,
  `FAQPage`, `BreadcrumbList`, `Service`/`MedicalProcedure`.
- AEO: direct answers at the top, FAQ in native `<details>` (no JS) with
  short factual answers.

**Done when:** the JSON-LD parses and all marked-up content is visible on the
page.

### 7. Performance
WebP images with `srcset`; fonts via `next/font` with only the weights actually
used; minimal client islands (mobile menu, on-demand map); render deferral of
below-the-fold sections with `content-visibility: auto`.

**Done when:** mobile Lighthouse ≥ 0.90 performance, 1.00 a11y, 1.00 SEO.
