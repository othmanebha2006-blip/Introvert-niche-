# Style samples for the "obvious advice" series

`render.py <A|B|C> voice.wav segs.json fonts_dir out.mp4` draws every frame (cairo vectors + PIL text) and muxes the voice.
- A Clean Doodle, B Sketchbook, C Bold Pop, D Chalkboard, E Blueprint Manual (typewriter captions), F Dark Minimal (neon key words, slow push-in),
  G Sticky Notes (cork board, notes slap on), H Comic Panels (halftone, RING! sound effects, yellow narration boxes).
- A x G hybrids: I Pastel Sticky, J Index Card (slides in), K Polaroid ("Exhibit A"), L Doodle + sticky-note captions, M Torn Paper + taped caption strip.
- Voice: Kokoro TTS `bm_george` (sid 9 of kokoro-en-v0_19, sherpa-onnx 1.12.40; 2.x needs a lexicon file), speed 1.06, lines trimmed and joined with 0.12–0.4 s gaps.
- Fonts (Google Fonts): Gelasio Bold, Courier Prime Bold, Inter Bold/ExtraBold, Patrick Hand, Poppins Black, Cabin Sketch, Kalam, Permanent Marker, Bangers, Comic Neue.
- Set `FRAMES=1.0,3.0` to save still PNGs instead of a video.
