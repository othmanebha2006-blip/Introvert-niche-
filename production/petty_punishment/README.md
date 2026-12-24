# Petty Punishment: style samples
One 3D scene (three.js), one story, three render styles: `ink`, `clay`, `noir`.

- `scene.js`: characters, sets, palettes and proportions (`KIT`)
- `main.js`: style shaders, timeline (`CUT`), captions (`CAP`), acting, on-screen counters
- `shot.js`: writes frames with Playwright
- `tts.py` (temporary Kokoro voice) and `mix.py` (synthesised sound effects, music, final mix)

    npm install && python3 -m http.server 8123 --bind 127.0.0.1 &
    SS=1.25 node shot.js ink f/ink range 0 300 30      # style, folder, first, last, fps
    python3 tts.py am_michael && python3 mix.py        # needs m/k.onnx and m/v.bin (kokoro-onnx model files v1.0) and an out/ folder
    ffmpeg -framerate 30 -i f/ink/%04d.jpg -i out/mix.wav -af loudnorm=I=-15:TP=-1.5 -c:v libx264 -crf 17 -pix_fmt yuv420p -shortest ink.mp4

# EP01: The Wheel (60 fps)
- `ep.html`, `ep.js`: the episode (sets, shot list `SH`, on-screen counters, captions). One-pass renderer, about 4x faster than the samples.
- `ep01.json`: caption text and start times, written by `ep01/trim.py`
- `ep01/trim.py`: shortens the pauses in the voice; `ep01/asr.py`: word times; `ep01/sep.py`: splits a reference video's audio into voice and sound effects
- `ep01/epmix.py`: voice + sound effects. Every effect is cut from the three reference videos (not stored in git); nothing is synthesised.

      SS=1.25 node shot.js ep F range 0 3072 60
      ffmpeg -framerate 60 -i F/%04d.jpg -i mix.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -shortest ep01.mp4

# EP02: The Rack (60 fps)
- `ep2.html`, `ep2.js`: 31 shots looked up by name in `ep02.json` (`shot`), so a new voice only needs new timings
- `ep02/trim2.py` (pauses), then rubberband tempo 1.09, `ep02/caps2.py` (captions + shot starts), `ep02/epmix4.py` (voice + reference-video sounds only)

      SS=1.5 node shot.js ep2 F range 0 4436 60

## Series rule: the dance
In all three reference videos dance music starts right after "by this guy" and the villain bobs his head to it.
- Music: 12 beats from reference video 3 (starts 2.927 s, one beat = 0.39 s), looped on the beat (`ep02/epmix4.py`)
- `music` in `ep02.json` lists the [start, end] of each dance; `bop(T)` in `ep2.js` tilts the head on every beat
- Never add a pause to the voice for the dance: he dances while the narrator talks
- ONLY the head moves. Tied hands, legs and body stay still, or it looks illogical
