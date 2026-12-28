# Day-with roulette renderer (three.js in headless Chromium)
- `kit.js` materials, shapes, rabbit, character rig (`makeChar().pose({...})`). `cast.js` the people on the wheel. `main.js` sets, shots, captions, timing (`K`, `CAPS`).
- Only style `A` (matte toy, the reference look) is used. The hook is red by the user's request. `B` and `C` branches in `kit.js` are leftovers from a dropped idea.
- `npm i three esbuild` in any folder, then `./bundle.sh <that folder>`. Run it again after every edit.
- `node render.js still OUTDIR 1.5,3.4 A` test frames. `node render.js A out.mp4 60 4` silent video (fps, workers).
- `tts.py` temporary Kokoro voice into `v/`. `python3 audio.py v mix.wav` voice, effects and beat, all synthesised.
