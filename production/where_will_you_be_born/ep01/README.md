# EP01 "Red Shoes" (Strasbourg 1518)
1080x1920, 30 fps, 73.5 s, 43 shots, -15.5 LUFS.
Globe spins 3.78 s (user asked for 3.5 to 4 s), pin lands at 4.12 s, place name at 4.36 s.
1. `voice.py` cleans the recording; the hook line is taken from the same recording and turned into a higher voice in `mix.py`.
2. `w.py` word times -> `times.py` -> `map.json` (captions, three extra pauses).
3. `build.sh` -> `ep.html` (`base.js` globe and first scenes, `ep.js` all other scenes and the timeline `SH`); `range.js` renders frames.
4. `mix.py`: effects, dark music and the dance tune, all synthesised here.
geo.js, world.js and fonts come from `../../where_you_wake_up/`.
