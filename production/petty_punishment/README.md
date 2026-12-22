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
