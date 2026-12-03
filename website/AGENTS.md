## Purpose
Static benchmark visualisation site: all measured data, rendered with lightweight HTML/CSS/JS and ManimGX clips.

## Ownership
- `index.html`, `styles.css`, `app.js`, `data.js` - the site
- `assets/**` - compressed clips and posters
- `manim/scenes.py` - animation source
- `scripts/build_data.py` - data generator
- `docs/DESIGN.md` - visual direction card
- `README.md` - build and open instructions

## Local Contracts
- Never hand-edit numbers into the HTML; regenerate `data.js` from the unified benchmark files.
- No runtime dependencies, web fonts or chart libraries.
- No video, autoplay clips or poster frames. Charts are DOM or inline SVG and must stay readable without animation.
- Every chart has an equivalent `<details>` table.
- Long tables stay behind a native disclosure; the visible section keeps one chart and one plain-language interpretation.

## Work Guidance
- Keep the cool-paper, ink and signal-vermillion palette; avoid gradients, glow, glass and stacked decorative cards.
- Use sans display type and monospace numbers. Do not bring back the old serif/dark dashboard direction.
- Check light, dark and 390 px mobile layouts. Capture evidence with Playwright.

## Verification
- `node --check app.js`
- `python3 scripts/build_data.py`
- `python3 scripts/build_geo_assets.py`
- `python3 scripts/check_data.py`
- Serve the folder and capture desktop light, desktop dark and mobile screenshots; record console errors, failed requests and horizontal overflow in `shots/report.json`.
- `node ../scripts/verify-dox.mjs ..` from the unified root.

## Child DOX Index
- `website/docs/AGENTS.md` - design direction and visual evidence
