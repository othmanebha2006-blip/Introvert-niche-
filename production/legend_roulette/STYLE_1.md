# STYLE 1 (saved 2026-12-31): the Rapper Drop look
The user's name for the finished look of "Rapper Drop" episodes 1 to 5. Newest full example: `ez.js` + `ep_ez.js`.

- **Picture:** three.js toy world, 1080x1920, 60 fps. Matte vinyl-toy people: big round head, round white eyes, small red nose, box body, ball hands, white shoes. Bright simple rooms, soft shadows.
- **Hook (0 to about 6.6 s):** red spin machine and red background, `Rapper DROP` logo, names over the booths. The wheel moves in 24 fps steps so every person is recognisable, stops, then the guest strikes a pose. Line: "You just won a day with a rapper, and it's, it's, it's, NAME?!"
- **Captions:** heavy slanted capitals, white with the last words in cyan (`#54d9fb`), dark outline. Same colours in the hook. Blue time chip in the top left corner.
- **Cuts:** new shot every 1 to 3 s with a slow push in; quick zoom, speed lines and white flash on the shock lines.
- **You:** curly dark hair, blue hoodie. One narrator voice for everybody.
- **Sound:** the reference's spin sound, light beat under the voice, small effects on every action, -14 LUFS. Pauses cut to about .085 s.
- **End:** "DAY n FAILED" banner, red wipe, black figure of the next guest with one clue.
- **Script:** see `SCRIPT_FORMULA_day_with_roulette.md`.
- **Make an episode:** `audio_join_*.py` (voice) > `*_prep.py` (captions, mouths) > `ep_*.js`, `cast_*.js`, `sets_*.js`, `*.js` (story) > `audio_*.py` (sound) > `render.js` > `retime.py` (encode).

## Celebrity series (second channel): style 1 in other colours
The user decided on 2026-12-31 that it uses this same style with a new name, caption colour and machine colour. `EP.tone` recolours the machine (`tone.js`; no tone = red), `EP.capColor` the captions, `EP.logoTop` and `EP.block` the name. Celebrities for the wheel: `cast_cel.js`. Colour samples: `colors.js` + `colors_ep.js`.

**Chosen by the user on 2027-01-01:** silver and black machine (theme `final`: `tone {h:225,s:.1,l:1.2,turn:.1}`), captions white, and blue (`#3f9dff`) only for names and the words that matter. In the caption lists a plain word goes in the white field, so "AND IT'S..." is all white. The image they chose carries the name "Celeb Drop"; they have not commented on the name. Hook sentence, chosen the same day: "You just won a day with a celebrity, and it's, it's, it's..."

**Since 2027-01-02:** the series is called Actor Drop and its guests are actors. New episodes start from `ep_tc.js` / `tc.js` with `swap:ACT`.
