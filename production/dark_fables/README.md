# Dark Fables renderer
One story, three art directions (`A` midnight outline, `B` paper cut, `C` shadow tale), drawn on canvas in `scene.js`.

- `node render.js still out/ 1.5,3.2 ABC` renders test frames; `node render.js A out.mp4 60` renders a silent video.
- `python3 audio.py` builds `audio/mix.wav` (needs numpy, scipy, soundfile). The bed, howl and booms are synthesised there and ducked under the voice.
- `audio/vo.wav` is a temporary computer voice (Kokoro, bm_george). `audio/words.json` holds each word's start time for the captions.
