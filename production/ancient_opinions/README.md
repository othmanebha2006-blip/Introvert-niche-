# Ancient Opinions renderer
One script, three looks: `A` Museum Statues (3D), `B` Clay Theatre (3D), `C` Painted Pot (2D).

- `scene3d.js` styles A and B (three.js). `vase.js` style C (canvas). `common.js` timing (`K`) and captions.
- `npm i three esbuild` in any folder, then `./bundle.sh <that folder>`. Run the bundle again after every edit.
- `node render.js still out/ 1.5,3.4 ABC` test frames. `node render.js A out.mp4 60 2` silent video (fps, workers).
- `python3 audio.py voice.wav mix.wav` voice + effects + lyre bed (numpy, scipy, soundfile). Everything but the voice is synthesised here.
- `words.json` word times. The sample voice is a temporary computer voice (Kokoro, bm_george).
- Style C uses clay-coloured people on black ("red-figure"). Never use solid black figures: next to "what did X think of Y" topics they can look like a racist caricature.
