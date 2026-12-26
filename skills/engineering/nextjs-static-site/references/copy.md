## Copy (pt-BR)

Writing rules the client enforces and that are easily lost in a batch
generation:

- **No em/en dashes.** No `—` (em dash) or `–` (en dash) in the copy. A pause
  becomes a comma; an explanation becomes a period; a time range uses `a`
  (`09:00 a 19:00`, `9h a 19h`). Before publishing:
  `grep -rIl "—\|–" app components lib public README.md` must come out empty.
- **One language only.** When rewriting 13 pages at once, a sentence in another
  language slips through. Re-read the whole file after generating and run the
  language check.
- **A section title is a promise, not a list.** "Cuidado odontológico com
  responsável técnica, tecnologia e humaneza" packs three ideas and still
  misspells a word. Prefer "Excelência, tecnologia e cuidado humanizado".
- **Text inside an image is still text.** The `og-image.svg` repeats address,
  phone and CRO: changing the NAP requires regenerating the PNG
  (`rsvg-convert -w 1200 -h 630 public/og-image.svg -o public/og-image.png`),
  otherwise the share card keeps the stale data.

**Done when:** no em/en dash in the repo, no word in another language, and
the OG image regenerated when the NAP changed.
