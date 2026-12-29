# EP02 "Two Years" (Canada, High Arctic)
Built on EP01's engine (`../ep01`). Expected layout: `ep1/`, `ep2/` and `build/` side by side, as in EP01.
1. `voice.py`: cleans the recording (`voice_in` as 48 kHz mono wav -> `voice_clean`): rumble filter, less boom, clearer highs, even lines, 2:1 compression, de-esser. 
   `trim.py`: shortens each pause by about a third (avg 0.41 -> 0.28 s, never under 0.2 s) -> `voice_tight.wav`.
2. `times.py`: word times -> `caps.json` and `map.json` (scene times are written on the first version's clock, `caps_v1.json`, and mapped to the new voice; +2.2 s; 0.9 s extra silence after the last "Two years.").
3. `patch.py`: EP01 page + `ep2.js` -> `ep2.html`; `range.js` renders the frames.
4. `mix.py`: reference hook (`../ep01/hook48_v3.wav`) + voice + original music, -15.5 LUFS.
Real clock: globe stops 3.33 s, knife hits 3.73 s, place name 4.05 s. 69.8 s, 2094 frames (v2, second recording).
The number E9-1207, the name Lukasi, the grandmother and the son are invented; the relocation is real.
