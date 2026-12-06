# Profile cards

Design adapted from the supplied scripts/profile.json, render_readme_cards.py, fetch_fonts.py and fetch_data.py. Instrument Serif and Geist use pinned open-source font sources, subset into WOFF with pyftsubset. Font notices are in fonts/.

The workflow attempts GitHub GraphQL using the built-in token, or an optional repository Actions secret PROFILE_READ_TOKEN if provided. If GraphQL cannot retrieve the public calendar and pinned repositories, it uses the verified public calendar fallback and retains the last known pinned list. No private repository metadata is written. Only add a narrowly scoped token if needed, never paste it into a chat or repository file.

## Static preview

```sh
python3 -m pip install -r requirements-profile.txt
python3 scripts/fetch_fonts.py
STATIC=1 CARD_OUTPUT_DIR=preview python3 scripts/render_readme_cards.py
```

Open preview/hero.svg in a browser. For the animated README use the renderer without STATIC. Add a future transparent ASCII portrait at assets/ascii-portrait.png; the renderer embeds it if present. No placeholder photo is generated.
