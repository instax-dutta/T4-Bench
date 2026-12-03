## Purpose
Static decision aid and benchmark log: a workload finder and workbench over a canonical measured index, plus every chart and table behind it, rendered with lightweight HTML/CSS/JS.

## Ownership
- `index.html`, `styles.css`, `app.js`, `data.js` - the site
- `benchmark-index.json` - generated canonical index (records, evidence states, failures)
- `assets/**` - social card and logo only
- `scripts/build_data.py` - data and index generator
- `scripts/check_data.py` - headline and index assertions
- `docs/DESIGN.md` - visual direction card
- `README.md` - build and open instructions

## Local Contracts
- Never hand-edit numbers into the HTML; regenerate `data.js` from the unified benchmark files.
- One canonical index. `build_data.py` emits `data.js` and `benchmark-index.json` from the same rows; the site reads the copy embedded in `data.js`. Never maintain a third list.
- Every index record carries a status (`measured_pass`, `measured_failure`, `abandoned`, `not_measured`, `planned`), a protocol (cold or warm) and a source report. No record may claim a measurement it does not have.
- Unrun work is `planned` or `abandoned`, never a result. Failures keep their measured stage, cause and retry verdict.
- The finder ranks measured, non-avoid configurations only. When nothing matches, it says so; it never estimates.
- The workbench (explorer, three-way comparison, GPU scaling lab, session planner) reads only `D.index` and the generated data. It must not carry a second list or hand-written measurement.
- Planner per-run costs come from measured fields. State what each estimate excludes; never present a planner total as a benchmark.
- No runtime dependencies, web fonts or chart libraries.
- No video, autoplay clips or poster frames. Charts are DOM or inline SVG and must stay readable without animation.
- Every narrative chart has an equivalent `<details>` table. Workbench tables are the interface itself.
- Long narrative tables stay behind a native disclosure; the visible section keeps one chart and one plain-language interpretation. The explorer is intentionally visible so it can be filtered.

## Work Guidance
- Keep the cool-paper, ink and signal-vermillion palette; avoid gradients, glow, glass and stacked decorative cards.
- Use sans display type and monospace numbers. Do not bring back the old serif/dark dashboard direction.
- Check light, dark and 390 px mobile layouts. Capture evidence with Playwright.
- Findings stay task-first: name the job, the card budget and the trade-off, not a model leaderboard by raw speed alone.
- Keep cold and warm measurements distinct and label quality metrics as what they are.

## Verification
- `node --check app.js`
- `python3 scripts/build_data.py`
- `python3 scripts/build_geo_assets.py`
- `python3 scripts/check_data.py` - also rejects duplicate ids, bad statuses, unmeasured passes and failures without cause or evidence
- Serve the folder and capture desktop light, desktop dark and mobile screenshots; record console errors, failed requests and horizontal overflow in `shots/report.json`.
- Exercise the workbench: explorer filters, all three comparison selects, both scaling pairs, and a planner total above and below the session limit.
- `node ../scripts/verify-dox.mjs ..` from the unified root.

## Child DOX Index
- `website/docs/AGENTS.md` - design direction and visual evidence
