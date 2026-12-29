# EP02 "Two Years" (Canada, High Arctic)
Built on EP01's engine (`../ep01`). Expected layout: `ep1/`, `ep2/` and `build/` side by side, as in EP01.
1. `voice.py`: cleans the recording (`voice_in` as 48 kHz mono wav -> `voice_clean`): rumble filter, less boom, clearer highs, even lines, 2:1 compression, de-esser. No pauses cut, same length.
2. `times.py`: word times -> `caps.json` (file time + 2.05 s; 1.1 s extra silence after the last "Two years.").
3. `patch.py`: EP01 page + `ep2.js` -> `ep2.html`; `range.js` renders the frames.
4. `mix.py`: reference hook (`../ep01/hook48_v3.wav`) + voice + original music, -15.5 LUFS.
Real clock: globe stops 3.33 s, knife hits 3.73 s, place name 4.05 s. 78.0 s, 2340 frames.
The number E9-1207, the name Lukasi, the grandmother and the son are invented; the relocation is real.
