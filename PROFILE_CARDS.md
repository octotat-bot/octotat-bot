# Profile card renderer

The design follows the portfolio source in octotat-bot/portfolio-website: docs/tokens.json, app/fonts.ts and content/site.ts. Midnight #070b14, burgundy #800020, claret #d0344f and ivory #efe9dc. Anton, Geist and Geist Mono are open-source faces from the pinned Google Fonts revision in the renderer. License notices are in fonts/. Font binaries are cached locally and embedded in each SVG as subset WOFF data URIs. No external font requests are made by the SVG.

## Preview on macOS or Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-profile.txt
STATIC=1 CARD_OUTPUT_DIR=preview python3 scripts/render_readme_cards.py
```

Open preview/hero.svg and the other SVGs in Chrome. STATIC=1 omits both CSS keyframes and SMIL. To preview the whole README locally with static cards, temporarily render to cards/ with STATIC=1, then regenerate animated files before committing.

```sh
python3 scripts/render_readme_cards.py
```

The renderer consumes data/contributions.json only; refresh_contributions.py fetches the public calendar separately. The scheduled workflow runs both daily, validates static and animated output, and commits updated cards. Counts are limited to the public calendar. Unknown days are not imputed, totals with + are lower bounds, and unknown streaks are marked with an em dash. Date range is a rolling 365 days (UTC); today's count may be incomplete.

Images use CSS keyframes for all content motion and a decorative SMIL ring in the hero. Reduced-motion CSS disables CSS animation and hides the SMIL-only group; the browser can still advance its hidden SMIL timeline, with no visible motion. The static mode omits the SMIL group completely. No scripts, external image references or foreignObject are present. Image delays are authored relative to individual image load, so lazy loading can shift timing on GitHub.
