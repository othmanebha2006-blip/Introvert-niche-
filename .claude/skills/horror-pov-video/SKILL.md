---
name: horror-pov-video
description: Write and produce an original HORRORLORE-style 3D-toon POV horror/lore short (lab-tube hook, "YOU" second-person story, red twist ending) with the horrorlore/ pipeline. Use when asked for a new episode, a new script in this format, or to re-render/fix an episode.
---

# Horror POV short — episode workflow

Read `horrorlore/STYLE_BIBLE.md` first (all measured numbers) and one reference script in
`horrorlore/scripts/` to match rhythm. Never reuse a reference story: write an original one
(copying a reference got <100 views on a previous series).

## 1. Script (`episodes/<ep>/script.py`, copy ep01 as template)
- HOOK: 6 chunks, `ONE OF THESE / MONSTERS HAS / ESCAPED.(red) / LET'S SEE / WHO <VERB> YOU / TONIGHT!(red)`
  (dictators: `... HAS / ESCAPED. / NOW YOU / LIVE UNDER / HIM!(red)`). ROSTER of ~14 names, 3–4 escaped.
- TITLE: 2 lines (white, red) + short letter-spaced tagline.
- STORY ≈ 70–120 captions, 1–4 words each, second person present tense, sentence fragments.
  Open with PLACE. then TIME. State the rule early, break it mid-story, countdown / rule of three,
  1–3 red captions on the scariest facts, someone else pays, threat turns to YOU.
- ENDING: after the flash, 1–3 red captions: a quote from the monster or a question to the viewer.
- Use `spoken` for numbers/times ("11:58 P.M." → "eleven fifty-eight P.M.").
- Consecutive captions on the same `shot_id` share a shot; aim for a new shot every 1–2 captions
  (refs: median shot 0.8 s).

**User gives a finished audio file** (voiceover or a full sound with music): don't write a new
story; run `tools/align.py`, then write captions that cover the transcript word for word and set
`VOICE_TRACK = True` (README "A finished voiceover"). Check `tools/voice.py` prints `mismatches 0`.
Dictator hooks use `lib/hook.py` DICTATOR_LOOKS kinds. The row slides in from the right, so the chosen
tube needs index ≥ 11 (it starts 10.5 tubes away) with 1–2 tubes after it, or the hook opens on an empty wall.

## 2. Shots (`episodes/<ep>/shots.py`)
One function per shot id, built from `lib/`: characters, sets, props and lights.

* **Look v2 defaults** come from `lib/` and need nothing per shot: ink outlines, puppet characters,
  grime, the warm/teal light palette and shallow depth of field. Read STYLE_BIBLE section 5.
* **Interiors** are lit by practicals. The candle's throw light makes the room glow amber. Blue only
  comes through windows.
* **Monsters** stay cold-lit on purpose. Name those lights `mm*`, or add your prefix to
  `toon.RAW_LIGHTS`, so the warm palette leaves them alone.
* **Face shots:** kid centred, camera via `_face_cam`.
* **Animation:** clear F-curves with `K.strip_keys` (Blender 5 API).

## 3. Build + verify (never skip the look)
First run a look-dev pass on a few representative shots (a face, a wide set, an insert, the monster)
and compare it with the refs. Aim for a story luma of 25–60:
```
python3 horrorlore/tools/lookdev.py horrorlore/episodes/<ep> face_rules,hall_walk,... --ref ref.jpg
```
Then build:
```
python3 horrorlore/build.py horrorlore/episodes/<ep> --preview   # look at the 3 sheets, fix, repeat
python3 horrorlore/build.py horrorlore/episodes/<ep>             # final + qa
```
Read `work/<ep>/qa/` sheets and the table: story_luma should sit between R1 (night) and R2,
2 white frames at 137–138, caption count/timing matching the timeline, no black or broken shots.
