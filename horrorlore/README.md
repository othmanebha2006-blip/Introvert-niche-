# HORRORLORE-style POV horror shorts — reusable pipeline

Original 3D-toon horror/lore shorts in the format measured from 3 reference videos
(see `STYLE_BIBLE.md` for every measured number). Everything is generated locally:
3D scenes in Blender (Cycles, as a Python module), narration with Kokoro TTS, procedural
music/SFX, captions + grade in a numpy compositor. Your own brand (`BRAND` in the script).

```
setup.sh                    one-time install (Blender module, TTS model, font, ffmpeg)
build.py                    ONE COMMAND: script -> work/<ep>/FINAL.mp4
STYLE_BIBLE.md              the format, measured at 30 fps (timings, captions, layout, sound)
scripts/                    reference scripts extracted caption-by-caption (study material)
episodes/<ep>/script.py     the episode: hook roster, title, captions (text, spoken, red, shot, pause)
episodes/<ep>/shots.py      one Python function per shot id -> builds that 3D shot
lib/toon.py                 renderer setup, materials, primitives, toon CHARACTER rig, candle, lights, camera
lib/sets.py                 the kid (YOU) + sister presets, hallway, bedroom, exterior street, clock, desk, salt circle
lib/hook.py                 the containment-lab hook: tube row, glass, monsters, landing animation
lib/textures.py             procedural face decals, fabrics, wood, wallpaper, paper notes
tools/voice.py              TTS takes + master timeline (all timing comes from here)
tools/render_shots.py       render story shots (preview | final)
tools/motion_check.py       tiny filmstrips of every animated shot (check motion before final)
tools/render_hook.py        hook (30 fps, motion blur) + title card
tools/sound.py              music, SFX cue sheet, voice chain, bed dynamics, -15 LUFS
tools/compose.py            captions, overlays, flashes, push-ins, grade -> video.mp4
tools/qa.py                 30 fps QA vs the references (cuts, captions, flashes, brightness) + sheets
../ref/tools/               the analysers used on the references (captions, cuts, audio, F0)
```

## Make a new episode
1. `cp -r episodes/ep01_midnight_man episodes/ep02_<name>` and rewrite `script.py`
   (write the story with the rules in STYLE_BIBLE §1; Claude can write it: ask for
   "a new HORRORLORE-style episode about X").
2. Edit `shots.py`: one function per `shot_id` used in the script. Most shots are a few
   lines built from the library (`S.you('o','worried')`, `S.hallway()`, `K.camera(...)`).
   Return `dict(mode='still', push=(1,1.07), flicker=True)` or `dict(mode='anim')`.
3. `python3 build.py episodes/ep02_<name> --preview` and look at
   `work/<ep>/preview_sheet.jpg`, `hook_preview/sheet.jpg`, `motion_sheet.jpg`. Fix, repeat
   (re-render single shots: `python3 tools/render_shots.py episodes/<ep> preview <shot_id>`).
4. `python3 build.py episodes/ep02_<name>` (about 2–3 h on 4 CPU cores) → `work/<ep>/FINAL.mp4`,
   plus `work/<ep>/qa/` sheets and the table vs the refs.

Re-run parts only: `--steps sound,compose,mux,qa`. Redo a single final shot:
`FORCE=1 python3 tools/render_shots.py episodes/<ep> final <shot_id>` then `--steps compose,mux,qa`.

## Your own voice
Record one take per caption (hook, story, ending in script order) as
`episodes/<ep>/voice/000.wav, 001.wav …` — `voice.py` uses them instead of TTS and the whole
timeline follows your timing. Default TTS voice: Kokoro `am_onyx` (≈88 Hz, like the refs);
change with `HL_VOICE=am_michael python3 build.py …`.

## A finished voiceover / soundtrack (one audio file)
If you already have the whole narration (or a full TikTok sound: voice + music + SFX) as one file:
1. `python3 tools/align.py episodes/<ep> my_audio.mp3` → `work/<ep>/track.wav` + `words.json`
   (Whisper word timestamps; needs `pip install openai-whisper` and the model download). It prints
   the transcript and a caption skeleton.
2. In `script.py` set `VOICE_TRACK = True` and write the captions (1–4 words each) so they cover
   the track's words in order; put Whisper's spelling in `spoken` when it differs (`'Polepot.'`).
   Optional `END_FLASH = <s>` to put the ending flash on the track's hit.
3. `python3 tools/voice.py episodes/<ep>` must print `mismatches 0`; then build as usual. The mix
   is the track itself (no procedural music); the hook is rendered on the usual 4.57 s flash.
Example: `episodes/ep04_pol_pot`.

## Speed knobs (tools/render_one.py `Q`)
final = stills 1080×1920 @20 spp, animation 720×1280 @10 spp rendered on every 2nd frame
(the compositor crossfades in-betweens), OIDN denoise. A GPU machine can raise both.
