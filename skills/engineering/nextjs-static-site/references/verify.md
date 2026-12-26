## Verify and edge

## Verification

**Horizontal overflow** (the symptom is "content glued to the side"):
```bash
# on each viewport: scrollWidth must be <= clientWidth
python3 - <<'PY'
import sys; sys.path.insert(0,'/tmp/opencode/qa')
from lib import *                      # helpers do QA (Playwright)
from playwright.sync_api import sync_playwright
for w in (320, 360, 390, 412, 768):
    with sync_playwright() as p:
        ctx, bc = launch(p, w, 844, mobile=(w < 700))
        page = bc.new_page(); page.goto(BASE + '/', wait_until='networkidle')
        page.wait_for_timeout(1500)
        d = page.evaluate("""()=>({sw:document.documentElement.scrollWidth,
            cw:document.documentElement.clientWidth,
            bad:[...document.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>
                document.documentElement.clientWidth+1)
                .map(e=>e.tagName+'.'+(e.className||'')).slice(0,6)})""")
        print(w, d)
PY
```

**Anchor regression** (delta ≤ 2px, mobile and desktop): for each
`/#id` link, load the home, click the link and measure
`scrollY - (targetTop + scrollY - scrollPadding)`. The target must end up
visible just below the header.

**Content and links**: `curl` the built HTML looking for a raw `mailto:`, no
`href="#"`, one image per card and parseable JSON-LD.

---

## Cloudflare

HTML is only cached at the edge with a **Cache Rule** ("Cache everything"); without
it `cf-cache-status` stays `DYNAMIC` and every visitor pays the trip to origin.
The API token (zone-scoped) lets you configure everything without the dashboard — see
your deploy process docs for the token flow, the exact ruleset format and the purge.

For **GEO**, turn off the zone's email obfuscation: it swaps the `mailto:`
for `/cdn-cgi/l/email-protection#…`, invisible to crawlers that do not run JS
(GPTBot, ClaudeBot and the like read a hash, not an address).
