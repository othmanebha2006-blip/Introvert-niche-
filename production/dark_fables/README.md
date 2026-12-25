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
