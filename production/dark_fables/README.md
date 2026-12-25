# Dark Fables renderer
One story, three art directions (`A` midnight outline, `B` paper cut, `C` shadow tale), drawn on canvas in `scene.js`.

- `node render.js still out/ 1.5,3.2 ABC` renders test frames; `node render.js A out.mp4 60` renders a silent video.
- `python3 audio.py` builds `audio/mix.wav` (needs numpy, scipy, soundfile). The bed, howl and booms are synthesised there and ducked under the voice.
- `audio/vo.wav` is a temporary computer voice (Kokoro, bm_george). `audio/words.json` holds each word's start time for the captions.

## Episode 1, The Owl's Door (`ep01/`)
1. `voice_prep.py <voice 48k mono wav> <ctc model dir>` keeps the recording untouched, pauses included, and writes `voice.wav` and `words.json` (word times; `*word` in `script.txt` means a red caption).
2. `scene_ep01.js` holds the owl, mice, school kids, sets and the shot list. Shots start on script lines, so a new voice take moves the pictures with it.
3. `audio_ep01.py` builds `mix.wav` (update the end time in `build.sh` if the voice length changes).
4. `build.sh <work dir>` renders styles A and C at 60 fps. `node render_ep01.js still out/ 3.6,25 AC` renders test frames.

## Episode 2, The Heron Who Fed the Fish (`ep02/`)
Same steps, with `ep02.html`, `render_ep02.js`, `ep02/scene_ep02.js`, `ep02/audio_ep02.py`, `ep02/build.sh`.
Voice: `voice_prep.py` gives word times, then `python3 louder.py in.wav ep02/voice.wav 4.5` makes it louder and changes nothing else. The final mix gets no loudness processing.

## Episode 3, The Snake Who Asked for One Feather (`ep03/`)
Same steps with the `ep03` files. The recording was quieter, so the voice got +9 dB with `louder.py`; nothing else was changed in it.
