# Horror-Lore POV Series — Style Bible (measured from 3 references)

References analysed at 30 fps (all 576x1024, 30 fps, AAC 44.1 kHz):
| Ref | Topic | Length (w/o TikTok outro) | Captions | Shots | Median shot |
|---|---|---|---|---|---|
| R1 | Bloody Mary — "DON'T SAY HER NAME" | 61.2 s | 75 | 55 | 0.80 s |
| R2 | Kim Jong-il — "CRY HARDER" | 79.9 s | 125 | 94 | 0.77 s |
| R3 | Stalin — "NEVER STOP CLAPPING" | 60.8 s | 89 | 63 | 0.90 s |

Extracted scripts with per-caption start times: `scripts/R1_bloody_mary.txt`, `scripts/R2_kim_jong_il.txt`, `scripts/R3_stalin.txt`.
(The last ~4 s of each file is TikTok's own download outro, not part of the edit.)

---------------------------------------------------------------------------
## 1. Structure (identical in all three)

| Time | Beat | What happens |
|---|---|---|
| 0.00–4.0 | HOOK | Roulette carousel of glass containment tubes in a red-lit lab. 6 caption chunks: `ONE OF THESE / <MONSTERS|DICTATORS> HAS / [red]ESCAPED. / <LET'S SEE / WHO TAKES YOU / [red]TONIGHT!>` or `<NOW YOU / LIVE UNDER / [red]HIM!>` |
| ~4.0–4.5 | landing | Carousel decelerates and stops on the chosen tube; 1–2 frame blackout flicker at ~4.1 s |
| 4.57 | flash | exactly 2 frames pure white (frames 137–138 in all 3 refs; pointer + brand still visible on top) |
| 4.67–7.4/8.7 | TITLE CARD | Push-in on the chosen tube: character inside, red anime speed-rays radiating from centre, giant name (white + red second word / second half) + letter-spaced tagline. Heavy boom + sub drone. No narration. |
| ~7.5–58 | STORY | Second-person present tense POV ("you"). Opens with PLACE. then YEAR/SETTING. One caption = one breath chunk (1–4 words). Every caption change is (almost always) a hard cut to a new shot. |
| last ~2 s before end | FLASH + STING | 2 frames white flash, then 1–3 RED captions: the final twist line (a quote or a question to the viewer). Ends on it, no outro. |

Story writing rules (all three):
* Sentence fragments. "NOON. THE LOUDSPEAKER: THE GREAT LEADER IS DEAD."
* Rule of three and countdowns: "ONE MINUTE. FIVE MINUTES. TEN." / "Bloody Mary" x3.
* A rule is stated early (the "game"), broken in the middle, consequence at the end.
* Somebody else pays (the director, the neighbour, the man beside you) — then the threat turns to YOU in the last line.
* 1–3 red caption moments mid-story on the scariest fact ("IS DEAD.", "HIS SPOT IS EMPTY.", "MARY.", "STARVE TO DEATH.").
* Last line: red, after a white flash, either a quote from the monster ("SAME TIME TOMORROW.") or a question to the viewer ("COULD YOU CRY ON COMMAND?", "WHO ELSE HEARD YOU LAUGH?").
* Pace: ~2.6 words/s, captions 0.3–1.4 s, average 0.75 s. Hook captions ~0.6 s each.

---------------------------------------------------------------------------
## 2. Captions (measured)

* Font: Montserrat ExtraBold/Black, ALL CAPS, tight tracking.
* Position: centred horizontally, cap-band at y = 702–732 of 1024 (centre ≈ 70.5 % of height). In 1080x1920: centre y ≈ 1353, cap height ≈ 56 px (font size ≈ 80 px).
* Fill white #FFFFFF; red captions #D42633. Thin black stroke (~2.5 px @576 → ~5 px @1080).
* Soft outer glow behind text (white glow for white text, red glow for red text), wide radius (~18 px @576), ~35 % opacity — makes the text read on any background.
* Pops on instantly (no animation), replaced instantly at the next chunk. Width can reach ~92 % of frame for long chunks.
* Watermark/brand areas: none in the story. Leave right side y 770–870 (of 1024) free — TikTok UI.

---------------------------------------------------------------------------
## 3. Hook room ("the containment lab")

* Dark industrial room, red emergency light. A rotating red alarm beacon at the top sweeps a red cone across the frame (period ≈ 0.8 s).
* Brand text at top centre (y≈160/1024): red letters with bright core and heavy red glow, inside a dark frame.
* Row of nameplates (y≈240): dark panels with thin red outline, white bold caps monster/person name.
* Glass cylinders (y≈295–770): frosted glass with vertical streak highlights, a spot light in the lid casting a cone, white glowing ring at the base, fog at the floor of the tube, floating dust particles.
* Broken/empty tubes between them: a dark silhouette with 2 glowing red eyes standing behind in red haze (the ones that "escaped").
* Fixed gold selector: thin vertical gold line at x = 50 % with small gold triangles top and bottom.
* Floor: black with yellow/black hazard stripes (y≈815).
* Motion: the whole row slides right→left. Very fast at frame 0 (≈1 tube per 2 frames), exponential slow-down, final settle at ≈4.0 s with the chosen tube centred. Light motion blur.

## 4. Title card
* Same tube, now filling the frame (push-in ≈ 1.6x), character posed (hands on glass, salute, holding something).
* Red speed rays streaming outward from centre, flickering every frame, plus red glow at the edges and top.
* NAME: Montserrat Black ~175 px @1080, white with black outline; the red part on the second line (or second half of the word: STA|LIN, KIM JONG-|IL, BLOODY|MARY).
* Tagline under it: white, letter-spaced (~0.35 em), ~42 px @1080, black outline. e.g. "DON'T SAY HER NAME".
* Holds 2.7–4 s. Starts on the white flash.

---------------------------------------------------------------------------
## 5. Story look

* "AI-generated" stylised 3D: soft-lit low-poly-ish CG, like a stop-motion puppet in a dollhouse.
* Characters: large egg-shaped head (≈ 1/3 of body height), matte skin, no outlines. Eyes = two big white discs touching each other, thin dark rim, small coloured iris with black pupil + catchlight. Thin arched brows, tiny line mouth, pink blush circles, freckle/stubble stipple, half-disc ears. Chunky hair shapes. Boxy torso, tube arms, mitten hands. Clothes have real fabric texture: stitched seams, buttons, pockets, patterns (stars, stripes, plaid).
* Characters animate subtly: blinks, small head turns, breathing, arm moves. Never big acting.
* Sets: real rooms with props, practical light sources visible (ceiling lamp, candle, TV, bulb, headlights). Low-key lighting, warm tungsten practicals vs cool blue ambient. Lots of darkness and vignette.
* Camera: mostly slow push-in or slow drift (motion score 0.4–1.5 on a 0–255 diff scale); POV-from-behind shots of "you"; close-ups for emotion; inserts of props (candle, hands, photos, pots). Shallow depth of field on close-ups.
* Grade: desaturated, slightly crushed blacks, warm highlights, soft bloom on lights, faint grain.

## 6. Sound
* Narrator: deep male (median F0 88–95 Hz), slow, calm, intimate, close-mic. ~-15 LUFS integrated overall.
* Hook: driving dark trap/horror beat with heavy sub-bass (bass band constantly high), alarm feel.
* 4.6 s: massive boom on the flash + sub drone under title; no voice on the title.
* Story: continuous low dark drone/pad (bass present in ~65 % of 0.1 s windows; never total silence) + spot SFX (door, giggle, candle, knock, heartbeat).
* Final flash: hit + reverse/sting, red line spoken with more weight.

---------------------------------------------------------------------------
## 7. Verified: EP01 (The Midnight Man) vs the references, 30 fps (`tools/qa.py`)

| metric | EP01 | R1 | R2 | R3 |
|---|---|---|---|---|
| duration s | 69.6 | 65.5 | 84.1 | 65.0 |
| detected cuts | 55 | 55 | 93 | 62 |
| hook luma | 61.5 | 64.8 | 66.3 | 66.6 |
| story luma | 39.7 | 25.1 | 54.0 | 61.4 |
| white flash frames | 137-138 + 2 at end | 137-138 + 2 | same | same |
| caption timing vs voice | median 16 ms, max 33 ms (1 frame) | | | |
| loudness | -15.6 LUFS | -15.3 LUFS avg | | |
| 1-frame glitches | none | | | |

Editing rules learned while matching:
* Cut on every caption: inside a multi-caption still, compose.py cycles wide -> 1.3x punch-in -> 1.14x
  offset framing, and also cuts mid-caption when a caption is held > 1.15 s (cut list median 0.8 s).
  (The detector undercounts punch-ins on dark frames, so its median reads 1.2 s.)
* Last hook caption clears when its word ends (refs: 3.83–4.03 s); landing and flash carry no caption.
* No black frame between the title and the story: the refs hard-cut straight in.
* The hook render needs ×2 exposure in comp to read as bright as the refs' lab.
* Story bed dips out around scares (DIPS in sound.py); a constant drone sounds flat.
