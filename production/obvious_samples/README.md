# Style samples for the "obvious advice" series

`render.py <A|B|C> voice.wav segs.json fonts_dir out.mp4` draws every frame (cairo vectors + PIL text) and muxes the voice.
- A = Clean Doodle (closest to the reference), B = Sketchbook (wobbly boiling lines, notebook paper, highlighter captions),
  C = Bold Pop (thick outlines, saturated colour per cut, bounce-in, word-by-word kinetic captions).
- Voice: Kokoro TTS `bm_george` (sid 9 of kokoro-en-v0_19, sherpa-onnx 1.12.40; 2.x needs a lexicon file), speed 1.06, lines trimmed and joined with 0.12–0.4 s gaps.
- Fonts (Google Fonts): Gelasio Bold, Courier Prime Bold, Inter Bold/ExtraBold, Patrick Hand, Poppins Black.
- Set `FRAMES=1.0,3.0` to save still PNGs instead of a video.
