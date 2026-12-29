# "Where do you wake up this time?" production

Three 10-second style samples of the same story (India, the Sundarbans masks).
Scripts are written from `/SCRIPT_FORMULA_where_you_wake_up.md`.

| Style | Page | Look |
|---|---|---|
| 1 | `style1.html` | The reference's own visual language: thick outlines, ringed eyes, flat polygon shading |
| 2 | `style2.html` | Ink Storybook: cream paper, brush ink, red as the only colour |
| 3 | `style3.html` | Shadow Glow: backlit silhouettes, one glowing colour per shot |

## Build
- Pages expose `window.ready()` and `window.draw(t)` on a 1080x1920 canvas.
- `node render.js style1.html out.mp4 30 10 3` renders a silent video; `node render.js style1.html stills/ 0.5,1.2` renders stills. Needs Playwright.
- After editing the sources: `bash s1_build.sh` (style 1) or `bash build3.sh` (style 3). Style 2 is one file.
- `world.js` = topojson countries-50m from the npm package `world-atlas`, wrapped as `window.WORLD=...;`.
- Sound: `voice2.py` (timing), `voice3.py` (deeper voice), `mix.py` (mix, uses `sfx.py`). The voice is a temporary Kokoro voice; model files come from the kokoro-onnx GitHub release `model-files-v1.0`.
- `BRIEF.md` is the storyboard. `analysis/` holds the measurements of the references: shots, hook and text, characters, motion, sound.

## Sound rules (measured)
Slowing wheel clicks, riser, 0.18 s of total silence, big hit on the white flash. Low drone under the story.
The drone stops dead before the twist line. No whooshes or pops on cuts.
