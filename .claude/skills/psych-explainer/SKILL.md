---
name: psych-explainer
description: Produce a new episode of the animated relationship-psychology TikTok series (white outlined stick-figure characters, dark cinematic sets, one-word captions, amber accent UI). Use when the user asks for a new episode, script, or video in this series, or to re-render / fix an existing one.
---

# Psych-explainer episode pipeline

Everything lives in `psychology_series/production/`. The look was matched frame-by-frame to the reference
channel; the measured specs are in `production/style_specs/` (read the relevant file before changing a style rule).
Our own identity vs the reference: **amber accent `#FFB547`** (not red), our own voice, Montserrat captions, our scripts.

## 0. Setup (fresh container)
```bash
pip install pycairo opencv-python-headless numpy pillow soundfile sherpa-onnx
# ffmpeg must be on PATH. Fonts ship in production/fonts (Inter, Montserrat, JetBrains Mono, Nunito).
# ASR model (once): sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8 from the k2-fsa/sherpa-onnx GitHub releases
#   -> $ASR_MODELS/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/
```

## 1. Script (~70 s, ~200-240 words)
Structure that works (see `psychology_series/scripts/EP01_*.md` and the reference breakdowns `psychology_series/V*_breakdown.md`):
1. Hook question in the first 2 s ("Why does a man keep staring at you?") + twist ("But the second you look back, he looks away.")
2. Relatable scene (catch him once, twice) -> the viewer's wrong belief ("Most women think...")
3. "But psychology says it's the complete opposite." -> named concept ("Researchers call it ...") + 1-2 concrete facts
4. Inside his head (his inner voice, 3 short lines) -> contrast (a man who doesn't care vs one who does)
5. Practical test ("Next time you catch him...") with 3 signs
6. Share CTA ("Send this to the friend who...") -> punchline -> "Comment X if ..." (hard stop)
Short sentences, spoken rhythm, 2nd person. Give the user the script ready to paste into their TTS/voice recording.

## 2. Voice -> timings
```bash
python3 voice_prep.py RAW.mp3 $EP_DIR            # tightens pauses (max 0.32 s), -14 LUFS, writes voice.wav + words.json
```
It prints every word with its **index** and start time. Use the indexes (`TI(i)`) for shot starts whenever a word repeats.

## 3. Episode file `epNN.py`
Copy `ep01.py` as the template. It must define `END`, `EP = episode.Episode(SHOTS, BGS, CAPTION, FLOOR, END)` and call
`episode.main(EP, END, EP_DIR, sys.argv)` under `__main__`.

- `SHOTS = [Shot(start, fn, xf=0.05), ...]`. Start each shot on a word (`TI(i) - 0.06`). `xf=0` = hard cut (use for
  "twice", snap beats). **12-26 shots per 70 s, ~2.5-3.5 s each; never hold one composition > 4 s.**
- Each `fn(t)` returns `ShotOut(bg_key, cam=(zoom, cx, cy), world(ctx,t), ui(ctx,t), shake=..., refl=..., grade=...)`.
  `world` draws in world coordinates (1080x1920 canvas, floor y = `FLOOR` 1390); `ui` draws in screen space
  (use `sx(world_pt, cam)` to pin UI to a character).
- Camera: always `drift_zoom(t, shot_start, z0, rate 0.012-0.02)` (never static). Punch-ins with
  `beats=((t, +0.25..0.35, 0.45),)` on key words; one `impact_shake` per episode on the climax word.
  Wide café: zoom 1.0, cy ~950. Two-shot: zoom 1.35-1.45 centred between heads. Close-up: `Char.bust()` on `closeup` bg.
- Sets (`BGS`): `cafe_bg`, `void_bg`, `spotlight_bg(x)`, `bedroom_bg`, `street_bg`, `rooftop_bg`, `corridor_bg`,
  `restaurant_bg`, `closeup_bg` (sets.py / sets_more.py). Use 6-9 different sets per episode.
- Props: `chair_back` (returns seat y), `table_round` / `dinner_table` (draw after seated characters), `cup2`, `phone2`.
- Characters (engine.py `Char(kind, x, y, s, d)`; kinds `him`, `her`, `friend`; d = facing ±1):
  `pose` = dict over `BASE`/`SIT` angles (`nu/nf` near upper/fore arm, `fu/ff` far arm, `tor`, `ht` head tilt,
  `flu/fll/nlu/nll` legs); `look` -1..1 (head turn); `expr` = {mouth: smile|soft|flat|frown|wavy|grin|laugh|o|smirk,
  brow, lift, blush, happy, eye, iris, pupil, noblink, gaze}; `held` = {'near'|'far': cup|phone|heart|coffees}.
  Standing: `ch.ground(FLOOR)`. Walking: set `walk` (cycle phase, advance at constant speed) and `walk_amp=1`.
  Scale CS = 1.2 for café wides, 1.3 for single-character spotlight shots.
- Motion rules: look-aways use `snap` (2-3 frames), broad moves `sine_io`, expressive `cubic_io`; tween poses with
  `keys(t, [(t0, pose0), (t1, pose1)], snap)`. Holds are never frozen (idle bob + sway are automatic).
- UI (ui.py), max 1-2 elements on screen: `title_card` (hook, first 0.07 s), `accent_banner` (the one key phrase per beat),
  `accent_outline`, `kicker_text`, `label_pill`, `bubble` (speech/thought, typed), `list_card`, `progress_bar`, `gauge`,
  `comment_bar` + `chip` (CTA), `pulse_rings`, `reticle`, `hl_ring`, `dim_overlay`, `stamp`, `timer_ring`, `check_row`.
  Keep UI in the top 30 % (y 200-600) and away from the caption band (y ~1571).
- Captions: `CAPTION = lambda c, t: caption(c, t, build_chunks(WORDS), ACCENT)`; one word at a time, white.
  `ACCENT` = set of word indexes for **at most one amber keyword per sentence**.

## 4. Audio
Copy `audio_ep01.py` -> `audio_epNN.py`; re-key the SFX to the new words (pop on UI entrances, whoosh on cuts/look-aways,
chime on reveal banners, thud on the climax). Run it, then loudnorm the mixes:
```bash
EP_DIR=$EP_DIR python3 audio_epNN.py
cd $EP_DIR && for m in mix mix_nomusic; do ffmpeg -v error -y -i ${m}_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 44100 $m.wav; done
```

## 5. Build + QA (do all of it, every time)
```bash
python3 build.py epNN $EP_DIR --only-sheet     # contact sheet every 1.2 s -> $EP_DIR/qa_sheet.jpg  (LOOK at it)
python3 build.py epNN $EP_DIR --parts 4        # full 60 fps render (~8 min/part), mux, 30 fps QA strips
```
QA checklist (view the sheet, then the `qa_30fps/strip_*.jpg` frames):
- Every shot starts on the intended word (print `[s.start for s in SHOTS]` and check it is increasing).
- No character clipped by the frame edge, no floating figures (feet on floor / hips on seats), no limbs through props.
- No UI over faces or over the caption; no text over the moon/window highlights.
- Brightness per frame (`episode.frame_stats`): mean L 16-34, >= 55 % pixels < L20, lit <= 25 %.
- Reflections subtle (ghosts barely visible), background only lightly soft, vignette present.
- Cuts every 2.5-3.5 s, linear 0.1 s crossfades, no ghosting; camera always moving.
Fix, re-render the sheet, then the full video. Deliver `<ep>_mix.mp4` (music) and `_nomusic` copies, re-encoded at crf 21
into `psychology_series/videos/` (gitignored), and send them to the user.

## Style rules (summary of style_specs/)
- Characters: flat white `#F6F7FB` bodies, near-black `#0B0B0D` outline, no shading, no neck/hands/feet, round caps.
  Male 3.93 head-diameters tall; female 0.9x with A-line dress + ink waist seam, bun with amber scrunchie.
- Lighting: near-black neutral wall, one warm cone `#FFE3B8` (alpha ~0.24) per light, crisp floor pool, warm glow only
  where a practical light is.
- Colour: everything neutral/dark except amber accents (UI + one prop) and coral hearts / pink blush.
- Typography: Inter for UI/titles, JetBrains Mono for labels/data, Montserrat ExtraBold 50 px for captions.
- UI motion: springs (small ζ.40 ω21, card ζ.50 ω17, banner ζ.65 ω15.7), pulse rings on reveals.
