# Day-with roulette renderer (three.js in headless Chromium)
- `kit.js` materials, shapes, rabbit, character rig (`makeChar().pose({...})`). `cast.js` the people on the wheel. `main.js` sets, shots, captions, timing (`K`, `CAPS`).
- Only style `A` (matte toy, the reference look) is used. The hook is red by the user's request. `B` and `C` branches in `kit.js` are leftovers from a dropped idea.
- `npm i three esbuild` in any folder, then `./bundle.sh <that folder>`. Run it again after every edit.
- `node render.js still OUTDIR 1.5,3.4 A` test frames. `node render.js A out.mp4 60 4` silent video (fps, workers).
- `tts.py` temporary Kokoro voice into `v/`. `python3 audio.py v mix.wav` voice, effects and beat, all synthesised.

# Full episode on a split voice (Drake)
- `reel.js` the red machine (shared), `cast_rap.js` people, `drake.js` sets + story (`SHOTS`, `CAPS`), `env.json` voice loudness at 60 Hz (moves the mouths).
- `./bundle.sh <folder> drake.js`, then `DUR=97.15 node render.js A out.mp4 60 4` (about 30 minutes on 4 cores).
- Voice split: sherpa-onnx with `UVR-MDX-NET-Voc_FT.onnx`, 10 s pieces, one process only (two run out of memory).
- `python3 audio_drake.py voice_stem.wav mix.wav`: voice gets gain only; effects and beat are synthesised here.
- The split voice and the reference videos are not stored in git.

## Rapper Roulette rebuild (drake.js)
Entry `drake.js` joins one module per scene: `hook.js` + `reel.js` (red spin machine), `street.js`, `kitchen.js`, `studio.js`, `studio_b.js`, `hall.js`, `arena.js`; people in `cast_rap.js` / `cast_reel.js`; rig in `kit.js`; captions, chips and glow in `finish.js`.
- Build: `./bundle.sh <folder with node_modules> drake.js`
- Full render: `DUR=97.15 node render.js A out.mp4 60 4`; part of it: add `START=<seconds>`.
- The original audio is muxed unchanged with `-c:a copy`. Audio and video files are not kept in this repo.
- Style test only: voice and script belong to @blueroomfiles.

## New episodes
`episode.js` holds the per-episode settings (winner, logo word, captions, end, crowd). An episode is one settings file, one entry and its data:
- Snoop Dogg, "The Brownies": `ep_snoop.js` (settings), `snoop.js` (shots), `cast_snoop.js`, `carint.js`, `snoop_prep.py` (captions + mouth movement from the voice), `audio_snoop.py` (beat + effects).
- Eminem, "I'm Having Fun": `ep_em.js` (settings), `em.js` (shots), `cast_em.js` (Eminem + three American rappers that replace Drake, Central Cee and DJ Khaled on the wheel through `EP.swap`), `sets_em.js` (drive-through, order box, roller coaster, night street, car side), `audio_join_em.py` (voice edit), `em_prep.py` (captions + mouths), `audio_em.py` (music + effects).
- Soulja Boy, "I Did That First": `ep_sb.js` (settings), `sb.js` (shots + the 2D cave painting), `cast_sb.js` (him, teacher, space suit), `sets_sb.js` (bedroom, school, classroom, go-karts, rocket, moon), `audio_join_sb.py`, `sb_prep.py`, `audio_sb.py`.
- 50 Cent, "It's Not Your Birthday": `ep_fc.js` (settings), `fc.js` (shots + score panel + wipe), `cast_fc.js` (him, Mom, horses, tears, party hat), `sets_fc.js` (porch with cake, shop, party, giant screen, long paper receipt), `audio_join_fc.py`, `fc_prep.py`, `audio_fc.py`.
- Eazy-E, "You Sat on His Hat": `ep_ez.js` (settings), `ez.js` (shots), `cast_ez.js` (him with hair that lifts, normal and flat cap, grandma, next guest), `sets_ez.js` (living room, hat wall, kitchen, fridge view, lowrider, studio extras), `audio_join_ez.py` (pauses cut to .085 s on the first edit), `ez_prep.py`, `audio_ez.py`.
- Lil Jon, "The Baby Is Asleep": `ep_lj.js` (settings), `lj.js` (shots), `cast_lj.js` (him, glasses that slide and crack, milk on his lip, the baby, burger worker, next guest), `sets_lj.js` (living room with a window that breaks, garage, house, burger counter, meditation room, baby carrier and blanket, cup, phone, stage lamps), `audio_join_lj.py`, `lj_prep.py`, `audio_lj.py`.
- Future, "You're In Love": `ep_fu.js` (settings), `fu.js` (shots), `cast_fu.js` (him with wide hat, glasses that slide and a still face, the sound engineer), `sets_fu.js` (mixing desk, mail pile, calendars, auto-tune knob, gold record, studio door, restaurant, phones in the arena, big arm with the BABY bracelet, hearts), `fix_word_fu.py` (the voice spelled one "twenty-four" as letters, the clean take goes there), `audio_join_fu.py`, `fu_prep.py`, `audio_fu.py`.
- Celeb Drop 1, The Rock, "The Eyebrow" (celebrity series: silver machine, white captions, blue for names and words that matter): `ep_rk.js` (settings), `rk.js` (shots), `cast_rk.js` (him, caterpillar, cocoon, butterfly, loose eyebrow, director), `cast_cel.js` + `cast_cel2.js` (the 16 celebrities of the wheel, map `CEL_ALL`), `sets_rk.js` (barber room, leaf, gym with mirror, pancakes and salad, jungle film set, dressing room, ring, signs), `audio_join_rk.py`, `rk_prep.py`, `audio_rk.py`. The spoken hook is made by `hook_celeb_clean.py`.
- Actor Drop 2, Tom Cruise, "Scared of Heights" (same series, renamed; the wheel now holds actors only, see `ACT` in `cast_tc.js`): `ep_tc.js` (settings), `tc.js` (shots), `cast_tc.js` (him, nine more actors), `sets_tc.js` (bedroom, helicopter, lunch outside a tower, cinema that is a plane, parachute, cake), `hook_actor_clean.py` and `audio_join_tc.py` (voice), `tc_prep.py` (captions), `audio_tc.py` (mix, reuses the instruments of `audio_rk.py`).
- Rapper Drop 8, MC Hammer, "Can't Touch This": `ep_mh.js` (settings), `mh.js` (shots), `cast_mh.js` (him, your pocket pants, staff, cop, the man in the pocket, Flavor Flav for the tease), `sets_mh.js` (lawn, closet, crossing, practice, backstage, the two hundred people), `audio_join_mh.py`, `mh_prep.py`, `audio_mh.py`, `mh_data.json`. Pants: `pants()` in `cast_mh.js` follow the feet and take `sw` (sway) and `wind`.
- Hook rules since episode 4 (`hook.js`, `finish.js`): the spin moves in whole 24 fps steps and does not dim the side booths, so every person can be recognised; hook captions are cyan like the rest. `tease(q, name, deco)` in `hook.js` ends an episode on the black "???" figure of the next guest.
- `EP.over` draws 2D effects under the captions (speed lines, ride photo).
- `pfp.js`: channel profile picture for Rapper Drop (`pfp_entry.js`) and Celeb Drop (`pfp_celeb.js`).
