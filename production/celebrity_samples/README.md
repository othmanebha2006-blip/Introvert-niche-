# Celebrity niche: three samples to choose from (2026-12-31)
Style 1 is the Rapper Drop look (`../legend_roulette/STYLE_1.md`). These are new looks for a second channel, about 9 s each. Not used: the user decided the same day to keep style 1 for this series, in other colours (see STYLE_1.md).

| | Look and characters | File | Hook sentence | Hook picture |
|---|---|---|---|---|
| Style 2 | Paper cut-out people, 12 pictures a second | `paper.js` | You just woke up as a celebrity, and it's, it's, it's, NAME?! | Flip-book of faces in three strips |
| Style 3 | Fuzzy hand puppets, hinged mouths, rods | `plush.js` | You're a celebrity's new assistant, and it's, it's, it's, NAME?! | The boss's chair turns round |
| Style 4 | Pixel game people, 180x320 grid | `pixel.js` | A celebrity just moved in next door, and it's, it's, it's, NAME?! | Moving truck with a shadow inside |

Any hook sentence can go with any look. The voice is a temporary computer voice; the user records the real one. Rules as in the rapper series: only harmless jokes, no copied voices.

Make: `tts_samples.py SCRATCH` (voice), `audio.py SCRATCH` (sound), `build.sh NODE_FOLDER VOICE_FOLDER OUT paper|plush|pixel`, then `DUR=.. node OUT/render.js A out.mp4 24 2`.
