# Benchmark Atlas website

A static, dependency-free decision aid and benchmark log for the Kaggle 2x T4
machine. A workload finder ranks only measured configurations, and a workbench
adds an explorer, comparison, scaling lab and session planner; charts and tables
hold the evidence.

## Open it
Open `index.html` directly, or serve the folder with any static server:
```
python3 -m http.server 8000
```
then visit `http://127.0.0.1:8000/`.

## Stack
- HTML + CSS + vanilla JavaScript. No framework, no web fonts, no chart
  library, no runtime build step.
- One generated `data.js` (~80 KB) read from the archived CSV/JSON files. It
  embeds `benchmark-index.json`, the canonical record set behind the finder.
- Charts are DOM bars and inline SVG. There are no video files, posters,
  autoplay elements or animation runtimes.
- Page payload is about 196 KB of HTML, CSS, JS and data before images, or
  roughly 41 KB compressed. The social card and logo are the only images.

## Data pipeline
```
python3 ../scripts/extract_ruffbench.py
python3 scripts/build_data.py
python3 scripts/build_geo_assets.py   # benchmarks.html, llms.txt, llms-full.txt
python3 scripts/check_data.py          # asserts headline numbers match the rows
```
reads:
- `../benchmarks/image-models/benchmark/results.csv`
- `../benchmarks/image-models/benchmark/optimization-results.csv`
- `../benchmarks/image-models/benchmark/server-archive/results/clip_by_prompt.json`
- `../benchmarks/video-generation/benchmark/results.csv`
- `../benchmarks/video-generation/benchmark/server-archive/results/clip_scores.json`
- `../benchmarks/minimax-h3-image/benchmark/results-summary.csv`
- `../benchmarks/inkling-2-mini/results/inkling_results.csv`
- `../benchmarks/inkling-2-mini/results/ora_results.csv`

`build_data.py` writes `data.js` and `benchmark-index.json` from the same
rows. The index carries one record per measured configuration with an
evidence state, protocol, provenance and recommendation tier. Failures and
abandoned runs are records too, never successes. `build_geo_assets.py`
writes the crawler assets from that data so the model sections, the finder
and the numbers cannot drift.

## Charts
- Horizontal bars: reply speed, prompt speed, image throughput, training
  memory, H3 precision and the one-vs-two-T4 comparison.
- Scatter: model speed against graphics memory, with the 15 GB card line.
- Bonsai 2.5 27B: one-card and two-card speed, 100K/262K context, MTP draft bars and the vision/long-horizon results.
- Log-scale bars: video seconds per clip, because the range is 27.6 s to
  1053 s.
- Task matrix: pass/fail across the three Spark agent tasks.
- Workload finder: task, card count, context and priority filters over the
  canonical index. It returns an explicit no-match state instead of guessing.
- Workbench: a 40-record explorer with search and tier filters, a three-way
  comparison table, a GPU scaling lab for measured one-vs-two-card pairs, and
  a session planner built from measured per-run costs.
- Quick answers: the same generated answers used by the FAQ schema, visible
  in a disclosure under the finder.
- Failure registry: measured failures and abandoned runs with stage, cause
  and whether a retry is worth the GPU time.
- Every chart has a title, units, a direction cue, an accessible label and
  an equivalent `<details>` table.

The website no longer renders or ships video; the old Manim source was
removed with the last animated assets.

## Interaction and accessibility
- Native `<details>` disclosures keep the long tables out of the first
  read while preserving every row; the quick answers use the same pattern.
- The desktop nav groups chapters under Tools, Language and Reliability;
  below 920 px it becomes one scrollable menu.
- Charts expose `role="img"` and an aria-label; the tables are the
  screen-reader-friendly source of record.
- `prefers-reduced-motion` disables bar transitions and smooth scrolling.
- Light and dark colour schemes use the same tokens; no hard-coded
  light-only chart colours.

## Evidence
`shots/` holds the latest desktop light, desktop dark, workbench and mobile
captures plus `report.json` with console errors, failed requests and overflow
checks. Design decisions are in `docs/DESIGN.md`.
