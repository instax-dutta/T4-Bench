# Design direction: light instrument logbook

## Category and first screen
This is a benchmark atlas for people deciding what to run on the same free
Kaggle 2x T4 notebook. It is not a product landing page. The first screen
answers the practical question immediately: the machine, four headline
numbers, and a speed-versus-memory map of the chat models.

## Direction card
- **North star:** a clean measurement sheet from an instrument lab, not a
  dark GPU dashboard. The page should feel annotated, precise and easy to
  scan in one sitting.
- **Tone:** light, quiet, exact. Thin rules and generous whitespace do the
  structural work. No gradients, glow, glass or decorative card stacks.
- **Palette:** cool paper `#F3F4EE`, ink `#101511`, muted `#5F6A62`,
  hairline `#CCD2C8`, signal vermilion `#D94B2B`, verified teal `#0D7A6B`.
  Dark mode swaps the same tokens rather than inventing a second brand.
- **Typography:** system sans for prose and display, monospace for numbers,
  units and small labels. No web fonts. Display text is sans, not serif.
- **Charts:** the chart is the visual asset. Horizontal bars for rankings,
  a scatter for speed versus memory, a task matrix for pass/fail, and a
  log-scale bar row for video so 27.6 s and 1053 s can share one axis.
  Every chart has a title, units, a direction cue and a table underneath.
- **Language:** define the measurement in the section lead. "Reply speed"
  means generated tokens per second. "Prompt speed" means reading the
  input. "One card" means 15 GB. No unexplained acronyms in the headline.
- **Density:** readable report density. Long narrative tables move into a
  native `<details>` disclosure; the visible page keeps one chart, one short
  interpretation and the decision. The workbench tables are the working
  surface and stay visible behind their filters.
- **Motion:** only chart bars growing once on load and normal hover/focus
  feedback. No video, no scroll hijack, no autoplay. Reduced motion is a
  full static fallback.
- **Memorable moment:** the Inkling scatter with the 15 GB wall on the
  right and a numbered legend on the left. It shows why the fastest file
  is not always the biggest one.
- **What we gave up:** ManimGX clips, posters, the dark field, serif
  display type, the eight equal section rhythm, and a separate animation
  for every chapter. The charts now carry the explanation.

## Page structure
Masthead -> workload finder with quick answers -> workbench -> chat/coding ->
Inkling on one card -> Spark 1.7B vs 4B -> Bonsai 2.5 27B long context ->
images and video -> memory limit -> engines and failures -> how to read this
-> sources. The workbench holds the explorer, three-way comparison, GPU
scaling lab and session planner, all driven by the same index. The desktop
nav groups those chapters under Tools, Language and Reliability; below 920 px
the same links move into one scrollable menu.

Each chapter uses one of three layouts, not the same card row nine times:
full-width chart, split chart/interpretation, or a table-led matrix.

## Alternatives considered
| Direction | Why not |
|---|---|
| Dark GPU dashboard with neon accents | It reads as marketing and makes the light report content harder to read. |
| Editorial photography | There are no product photographs in the evidence; generated images would be decoration. |
| Manim clips for every chart | The saved files were small but still added video elements, posters and a second explanation layer. Inline SVG and DOM charts are lighter and more accessible. |
| Monochrome table only | Accurate, but hides the comparative story the site exists to show. |

## Delivery constraint
Static HTML + CSS + vanilla JS. No package manager at runtime, no web
fonts, no analytics, no video, no chart library. The page payload is the
HTML, one stylesheet, one data file and one app file. Charts are built
from the archived CSV/JSON with DOM and SVG.
