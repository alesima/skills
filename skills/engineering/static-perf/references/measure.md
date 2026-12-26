# Measure first

## Measure first (local Lighthouse, no API quota)

PageSpeed API anonymous quota exhausts fast (HTTP 429). Instead:

1. One-time: `npx -y @puppeteer/browsers install chrome-headless-shell@stable`
   (lands in cwd — move it to `/tmp/opencode/chrome-headless-shell/`).
2. Run: `env CHROME_PATH=/tmp/opencode/chrome-headless-shell/linux-*/chrome-headless-shell-linux64/chrome-headless-shell npx -y lighthouse https://<dom>/<lang>/ --only-categories=performance --form-factor=mobile --chrome-flags="--no-sandbox --disable-gpu" --output=json --output-path=/tmp/opencode/lh.json --quiet`
3. Extract score, LCP/FCP/TTFB/TBT, `unused-javascript` items, `network-requests` table.
4. Reference scores (mobile lab, US vantage → transatlantic TTFB): site-a
   0.89→0.95, site-b 0.82, site-c 0.84.
