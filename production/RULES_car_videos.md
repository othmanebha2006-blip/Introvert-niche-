# House rules: "Car Names Decoded" videos (@Mecmation)

These rules apply to every future video. They come from what worked in episode 2 (Mercedes-AMG) and from the reference samples.

## 0. Word timing (rule, 27 Nov 2026)
- **Always use forced alignment** (`force_align.py`, pocketsphinx with its bundled English model). It aligns the exact script text to the voice word by word.
- The old method (`align.py`, pause-based) drifted by up to 2 seconds on a voice with few pauses (Audi episode), so the visuals came before the voice.
- Names and numbers are spelled out the way they're spoken ("A6" = "a six", "TFSI" = "t f s i"), using the `REP` table in `force_align.py`.
- After aligning, compare against the voice before rendering.

## 0b. Nothing outside the script (rule, 29 Nov 2026)
- **Every visual shows only what the voiceover says.** No extra facts, figures, specs, models or ideas that aren't in the user's script.
  - Examples: no power figures the script doesn't give, no extra cars, no images used just to fill space.
- If something would help but isn't in the script, suggest it to the user. Never add it on my own.

## 0c. No pauses in the voice (rule, 29 Nov 2026)
- Before building, run `tighten.py`: every silence of 0.12 s or more in the voiceover is cut down to 0.04 s.
- The words are remapped to the new timing, and the character follows through `build/timemap.json`, so the mouth stays in sync.
- The originals are kept as `voiceover_orig.mp3` and `words_orig.json`.
- **Short gaps (1 Dec 2026):** gaps of 0.08–0.12 s are also cut, but only when they fall between two words (never inside a word, where they are stop consonants).

## 0d. Perfect sync and a clear voice (rule, 30 Nov 2026)
- **Visuals start exactly when their word starts:** never before and never after. No lead offsets.
  - After forced alignment, run `refine_onsets.py`: it moves each word's start to where its sound actually begins, because the aligner sometimes gives the pause to the next word.
- **The hook's badges fly at the first spoken word of the name** (e.g. "911"), not before it.
- **Voice clarity (after `tighten.py`):**
  - high-pass at 80 Hz, -2 dB at 250 Hz, +2.5 dB at 2.5 kHz;
  - de-esser, gentle 2:1 compression, limiter.
  - Check the spectrum before and after.
- **The phrase matcher strips all punctuation** (`.,:?!;`), and captions break after `:` and `?` too.
- **Race tracks show no landmarks** unless the script names them.

## 1. Format
- 1080×1920, **60 fps** (user rule, 1 Dec 2026; the character is extracted at 30 fps and each frame is held for 2 output frames, so it plays exactly as given), about 60–75 s, final loudness -14 LUFS (true peak -1 dB).
- **Background (rule, 28 Nov 2026):** one plain flat colour, **#E6E6E3** (light warm grey), measured from the user's reference video. The same colour everywhere: no grid, no vignette, no gradient, only a very faint grain. This replaces the old graph-paper grid.
- **No header (rule, 28 Nov 2026):** no title, no brand name, no progress bar and no section label at the top. The top of the screen is free for the scene.

## 2. Character
- **The character plays exactly as in the user's video (rule, 28 Nov 2026):**
  - at each moment, the same source frame (the character video and the voiceover are the same recording);
  - the same pose, the same mouth and the same blinks.
  - **No added motion:** no bob, no re-centring per pose.
  - The sprite sits at a fixed spot, so the character never shakes. Checked: the shoes don't move by a single pixel.
- The @Mecmation character is **always shown full body**, from hat to shoes, below the caption.
- Lip-sync comes from the voice itself, using 5 mouth shapes plus random blinks and a slight body sway.

## 3. Cars
- **Realistic images generated in ChatGPT** (prompts in `CAR_IMAGE_PROMPTS.md`). Pure side view, front facing right, every car in the same style.
- **Check before importing:** the right body for the model, and the right badge (ChatGPT sometimes copies the previous car's badge).
- **Imported with `import_cars.py`:**
  - background removed;
  - car scaled to its real length, so sizes compare correctly;
  - wheel centre found from the rotational symmetry of the hub;
  - brake calipers stay still while the wheels turn.

## 3b. Wheels must roll straight and smooth (rule, 28 Nov 2026)
- After `import_cars.py`, always run `wheel_check.py --fix <cars>` then `wheel_check.py --rims <cars>`:
  - `--fix` finds the true hub centre: the point around which the tyre and the rim lip are perfect circles;
  - `--rims` sizes the spinning disc to the rim edge.
- Then look at a spin strip (the wheel at 6 angles) for every car: the logo must stay centred and the rim edge must not move.
- On black rims with black tyres, rim detection is unreliable; keep the previous size and check by eye.
- **Brake calipers never spin:** before rotating, the caliper is replaced by the same rim from another symmetric sector, then the real caliper is put back on top.

## 4. Motion (from the reference analysis)
- **A car is never parked:**
  - wheels turning, with speed lines, road dashes and dust behind;
  - enters from the left, leaves to the right as the next car arrives.
- **Something new happens every 0.5–1 second**, tied to the word being spoken.
- **Props interact with the car:** a crown drops on the roof, a plug flies into the charge port, the car climbs a hill, a burnout, the rev counter climbs.
- **Hook:**
  - from the first frame, a car already moving;
  - the brand's name or logo flies in fast, with a yellow circle drawn around it;
  - the camera pulls back to the whole range.
- **Clear explanation:**
  - a decoder bar at the top showing the name, with the current part circled;
  - a "part = meaning" card under it.
- **Ending:** a cheat sheet that sums up the whole system, then "FOLLOW @Mecmation". The last frame matches the first, so the video loops.

## 4a. The hook for every "model names explained" video (fixed rule, 28 Nov 2026)
Reference clips: `production/reference_hooks/hook_audi_rsq8.mov`, `hook_mercedes_gle.mov`.
1. **First frame:** a **rear view** of one real car from the brand, sitting still in the middle of the top area.
   - The car carries a full, real name (e.g. Audi RS Q8 TFSI quattro, Mercedes GLE 450 d 4MATIC).
   - The tail lights glow red.
2. **The badges fly off the car:** when the brand's name is spoken, each part of the name pops out of its **real place on the boot lid** with a small burst of coloured lines.
   - It then flies up and lands in a row above the roof, one part every ~0.15–0.3 s, left to right.
   - Example: RS → Q → 8 → TFSI → quattro.
3. **Badge style:**
   - rounded keycaps with a thick black outline;
   - chrome/silver 3D letters;
   - **each part in its own colour** (red, orange, yellow, green, blue);
   - the brand's real badge look where it exists (Audi RS with the red rhombus, Mercedes 4MATIC lettering).
3b. **Slow push-in (rule, 28 Nov 2026):** from the first frame the camera zooms in on the car slowly and smoothly, about 1.45× over the whole hook (~2.5 s), never fast.
   - The zoom grows upward from the car's bottom, so the car never reaches the caption.
   - The badge row stays a fixed size, so it's always fully on screen.
4. **The full name stays above the car** while "explained in one minute" is spoken. Nothing else is on screen: no grid of cars, no stopwatch, no logo.
5. **Hand-off to the first idea:** the car slides out to the left, and the badge row dissolves into the first concept's title (e.g. LETTER = SIZE).
   - A grey silhouette of a car (side view) comes in for the first explanation.
6. **Needed per episode:** one **rear-view image** of the hook car, generated with the rear-view prompt in `CAR_IMAGE_PROMPTS.md`. The badges are drawn by the pipeline, so the image should have **no badges** on the boot.

## 4b. Explain once, no text cards (rule, 27 Nov 2026, from the user's notes on the Audi video)
- **Every idea gets one explanation only:** the voice says it, and the picture shows it with a car, a key, an icon or an animation. That's all.
- **No sentence cards** that repeat the idea in words. Examples of what is now banned:
  - "Q = SUV", "A = LOWER CARS", "HATCH · SALOON · ESTATE";
  - "NUMBER = POSITION IN THE RANGE", "HIGHER = BIGGER + PRICIER";
  - "COMPACT" / "LARGER" labels, and length labels repeated next to the cars.
- **What stays:**
  - the name's keys at the top (the letters and numbers being explained), circled at the moment they're spoken;
  - icons and animations (a pump, a plug, a battery, a staircase, a stamp);
  - a single word only when the picture can't show it (for example "RENN" / "SPORT" under the letters R S).
- The reference videos explain with few elements, so the viewer understands the idea at a glance. The video must not feel like code.
- In the pipeline: `compose2.TEXT_CARDS = False` (the default) switches off every `meaning()` card.

## 5. Captions (final rule, v4, 27 Nov 2026: matches the user's second sample exactly)
- Font: **Montserrat Black** (`production/fonts/Montserrat-Black.woff`), **ALL CAPS**, letter spacing tightened (-5.5%).
- Colours: **yellow fill `#F6E824`, thick black outline (≈10% of the text size), solid black shadow** offset down-right (≈7.5%).
- **1–3 words at a time:** words are joined if the chunk is 11 characters or fewer ("IF YOU", "WANT A", "THIS IS IT.", "AND THE"); longer words stand alone. A new chunk always starts after a comma or full stop.
- **Punctuation kept** ("COMING,", "THIS IS IT.").
- **No pop animation:** each chunk simply replaces the previous one. It stays until the next chunk, or disappears in a pause longer than 0.6 s.
- Text size 76 px (made a little smaller at the user's request), one line, centred above the character's head. The size shrinks automatically if the line is too wide.
- (Earlier styles, the white/black Helvetica of v3 and its inverted version, are no longer used.)

## 6. Sound (updated 28 Nov 2026)
- **No background music** (user rule, 28 Nov 2026). The audio is the voice plus the sound effects only.
- **The sound effects stay as before, at a low volume** (peak about 12% of the mix):
  - a whoosh when a car enters or leaves;
  - a pop when a badge or card appears;
  - a stamp, a ding, an engine rev and a tyre squeal at key moments.
- Final loudness -14 LUFS.
