# VIDEO ENGINE SPEC (from the user, 2026-12-10) - the governing rules for every new car video

This spec replaces any older rule it contradicts (BADGE_DECODED_RULES.md, REFERENCE_ANALYSIS.md, CAR_ART_GUIDE.md):
no header / tracker / section labels, 60 fps, loudnorm -10 LUFS, Montserrat Black chunk captions with hard cuts,
no grey ghost placeholders, one car at a time driving in/out in 0.3 s, image cars only, cheat-sheet ending,
64-68 s length. The user's text follows verbatim.

---

## LOCKED STYLE (user approved 2026-12-11: "Wow, save the style")
**Reference result: `videos/cars_ep12_nissan_models.mp4`. Code template: `cars/nissan_ep12/render.py`** (+ `audio.py`, `prep_images.py`, `sheet.py`).
Every new episode copies this folder, then changes only the script data (CARS, GROUPS, COUNTERS, props, HOOK_KEYS, CHEAT rows, LEN_MM).
Do not change the look below unless the user explicitly asks:
- **Hook:** plain light grey #E6E6E3 (user 2026-12-14, was white), rear-view car (REAR_W 720), push-in 1 -> 1.45, glowing tail lights, 4 badge keys fly to two rows (y 112 / 222) 0.15 s apart with a pop each; the rear slides out right at first name - 0.22 s.
- **Scene background (from the first explained name, hard cut):** light grey #E6E6E3 frame (user 2026-12-14, `PAPER` in scene_bg.py), faded blue-grey parallax mountains + asphalt road with white scrolling dashes behind the cars (`cars/lib/scene_bg.py`), speed lines.
- **Cars:** AI images, cut out, real length in mm (PPM 0.175), spinning rims, drive in/out 0.3 s, trims swap in place with a squash bump + thud. **Size (user 2026-12-16):** the longest car of an episode at most ~920 px wide (pick PPM = 920 / longest mm), keys max ~950 px, caption max 940 px, so the phone UI never covers them. Stereo audio always (a mono file would not save on the phone). **Wheels (user 2026-12-17):** no body bounce (bob = 0); after prep_images.py run `python3 ../tools/refine_wheels.py` then `python3 ../tools/center_wheels.py` (exact axle, sub-pixel) so the rims spin on their own axle and the car glides straight; the spinning disc = the measured rim radius. **TikTok top safe zone (user 2026-12-19):** nothing important above y ~200: key rows at y 290 (main) / 425 (sub) (was 185/330), hook keys land at y 232/352, hook rear zoom max 1.3, cheat sheet box from y 140 (h 860); props above cars must stay below the sub row (bottom ~460).
- **Keys:** rounded coloured keycaps at the top, yellow hand-drawn circle on the current main key, sub keys pop on their word; counters count up in gold/red keys; props (crown, plug, bolt, cylinders, red X); big "?" for the twist; cheat-sheet card at the end.
- **Main caption:** YELLOW #F6E824 (user 2026-12-14, replaces the red #FB3124) Montserrat Black ALL CAPS, black outline + shadow, size 70, centre y 1100, hard cuts, 1-3 words, never touching the beanie.
- **Character:** the user's clip, crop (0,330,1080,1520), scale 0.5, bottom-centre (x 270, y H-772), whitened with LUT v*255/246.
- **Sound:** whoosh on cars (unchanged), pops at half volume, NO rev sound, thud on swaps/gone names, screech on "gone/ended", ding on the cheat sheet; SFX at 0.12 x voice peak.
- **Audio master:** voice clarity chain, then `acompressor=threshold=-20dB:ratio=3:attack=3:release=60:makeup=2,volume=9dB,alimiter=limit=0.85:attack=1:release=30:level=false,loudnorm=I=-10:TP=-1:LRA=7`, AAC 320k 48 kHz.
- **Video:** 1080x1920, 60 fps, 4 parallel chunks.
- **QUALITY (user rule 2026-12-11: nothing may lose quality; before/after `cars/reference/quality_before_after.png`):**
  - Car cutouts (`prep_images.py`): soft anti-aliased 2 px edge with alpha from the distance to white + colour un-mixed from white (no jagged steps, no white halo). Resize only once, with Lanczos, from the full-size image.
  - Every image is drawn at WHOLE pixel positions (car x0 and bob rounded) so cairo never blurs it with bilinear sub-pixel sampling; scaled images (hook rear) use FILTER_BEST.
  - Character: light denoise of the source compression (hqdn3d 1.5), Lanczos downscale with bt709 + accurate rounding, light unsharp; multiplied onto white (no keying, so no edge loss). Ask the user to export the character video at the highest quality (it came at only ~0.9 Mbit/s).
  - Encoder: RGB -> YUV with the bt709 matrix (accurate_rnd + full_chroma_int) and bt709 tags, libx264 preset slow, crf 10, tune animation, profile high.
  - Vectors (background, keys, captions) are always drawn in code at full 1080x1920, never scaled bitmaps.

---
## 0. The two formats
**Format A – "Every [Brand] name explained in one minute"** (model names, trims and badges).
**Format B – "Every [Model] generation explained in one minute"** (one model, generation by generation, with a timeline).
Ask which format if not told.

## 1. Workflow for every episode (user update 2026-12-10: three stages)
1. **Script:** the user sends the script (and the format A/B; ask if not given).
2. **Prompts:** reply with ONE .txt file of ChatGPT prompts (section 4), one image per prompt, generated one by one,
   for every car the script mentions in script order (+ the rear-view hook image for Format A), plus a list
   "image -> script line". Nothing else is built at this stage.
3. **Character video:** the user sends the character video (its audio is the voiceover) together with the generated
   images; check the images (right model/generation/body, front facing RIGHT, no badges/text) and only stop to ask
   for a corrected image if one is clearly wrong, otherwise build the video (sections 2, 3, 5-9), check frames,
   send the MP4. On feedback change only what was asked and re-render.

## 2. Hard rules
- Length 64–68 s, never longer than ~69 s. If a script is clearly longer (> ~230 words) warn and suggest cuts/split before building.
- Nothing outside the script: no extra figures, specs, cars, facts or filler. Suggest, never add.
- Explain once: voice + ONE visual. No sentence cards repeating it in words. A single word only when a picture can't show it.
- Exact sync: every image/key/icon/number/car appears on the first sound of its word. No grey ghost placeholders; reserve the layout, draw each key only from its word onset.
- Constant motion: cars never parked (wheels turning, speed lines, road dashes). Something new every 0.5–1 s tied to the spoken word.
- No header: no title, brand name, progress bar or section label at the top (except the Format B timeline bar).
- No background music. Voice + soft short SFX only.

## 3. Video format
- 1080×1920, 60 fps, H.264 `-preset medium -crf 16 -pix_fmt yuv420p -tune animation`, keyframe every 60 frames, `+faststart` (~30–35 MB per minute).
- Audio AAC 320k 48 kHz, `loudnorm I=-10:TP=-1:LRA=7`, check with ebur128 (about -10 to -11 LUFS).
- Layout top→bottom: scene area (cars, keys, icons) top ~half; captions; character full body at the bottom, never covered.
- Background = the one the user gives, used as is.
- **Scene background (user rule 2026-12-11, every video from now on):** exactly like the user's reference IMG_2386:
  LIGHT GREY #E6E6E3 over the whole frame (user 2026-12-14, replaces the 2026-12-11 white), same in the hook, faded blue-grey mountains behind the cars (two layers,
  #CED7E0 / #BBC4D2, drifting slowly), and a dark asphalt road band (#595E62) with white dashes that the tyres sit on;
  long thin grey speed lines. **NOT in the hook:** the hook stays exactly as in the Jeep episode (plain white, rear-view car, badge keys); the mountains + road background starts with a hard cut on the exact frame the explanation starts (first word of the first explained name, when the first car drives in). Code: `cars/lib/scene_bg.py` (`draw_background`, `speed_lines`); preview `cars/lib/scene_bg_preview.png`.
- **Sound (user feedback, Jeep ep):** no engine rev "vrrr" sound at all; key/icon pops at half volume; car whoosh unchanged.

## 4. Car images (ChatGPT prompt file)
.txt file with this header, then one block per image:
```
INSTRUCTIONS FOR CHATGPT - READ FIRST
You will generate N images for a video, ONE image per reply, in the exact order below.
1. Start now with IMAGE 1 only. Do not ask questions, do not generate two images at once.
2. Each time I write "next", generate the next image in the list. Never skip or repeat a number.
3. Use the prompt of that image EXACTLY as written. Do not change the model, the year, the colour, the view or the style.
4. All side-view images must look like ONE matching set: same drawing style, same lighting, same camera height.
5. The front of every side-view car must face RIGHT. If it faces left, it is wrong.
6. NO badges, NO lettering, NO numbers on the side-view cars. No text anywhere (only the rear-view hook image has its badges).
7. Background transparent (if not possible: plain pure white). No ground, no shadow, no scenery, NO checkerboard pattern.
8. Under each image write only: "IMAGE X of N - FILENAME.png".
9. After the last image write "ALL N IMAGES DONE".
```
Side-view block:
`Side-profile illustration of a [YEAR] [MAKE MODEL TRIM] in [real factory colour name]: [visual details identifying this exact model/trim/generation: body, lights, grille, bonnet, roof, doors, wheel size and design]. Exact real proportions and design details of this exact model year. Badges: NONE, no lettering, no logos, no numbers anywhere on the car (list the brand's badges by name). Pure side view at 0 degrees, front of the car facing RIGHT, camera level with the car, whole car in frame with both wheels fully visible. Style: realistic automotive illustration, clean thin black ink outlines, coloured-pencil and marker shading with soft hatching, white paper highlights on the body, tinted grey windows with the interior faintly visible, glossy realistic wheels. Transparent background (if not possible: plain pure white), no ground shadow, no text, blank white number plate, high detail, 2048 px wide.`
Rear-view hook block (Format A): same style, camera exactly behind the car, level, whole car in frame, tail lights described, the real badges written out with their exact place on the boot. Choose a car whose rear badges are names the script explains (4 badges ideal).
Different colours for consecutive cars. When two trims share a body, describe what makes each different.

## 5. Pipeline
1. Voice: extract audio from the character video (mp3 + 16 kHz mono wav).
2. Forced alignment of the exact script to the voice (pocketsphinx or similar), word by word, with a spoken-form replacement table ("1967" → "nineteen sixty seven", "ZL1" → "z l one"). Every token must align.
3. Refine onsets to the real energy onset so visuals never lead the voice.
4. Tighten: silences ≥ 0.12 s → 0.04 s (0.08–0.12 s gaps between words), remap word times, keep a time map so the character video follows the same cuts (mouth stays in sync). Keep originals.
5. Voice clarity: `highpass=f=80, equalizer 250 Hz -2 dB, equalizer 2.5 kHz +2.5 dB, deesser, acompressor ratio 2 threshold -18 dB, alimiter 0.95`.
6. Character: extracted from the given video frame by frame through the time map, played exactly as given (no bob/shake/re-centring), full body, fixed position; extract at 30 fps, hold each frame 2 output frames.
7. Cars: remove background (incl. checkerboard), crop, scale every car to its real length in mm, find both wheel centres/radii (hub rotational symmetry), verify with a crop strip; wheels spin around the true hub, calipers never spin.
8. Helper `at(phrase, occurrence)` → start time of a word sequence; every visual keyed to it.
9. Render frames in parallel chunks, concat, mux, check loudness, inspect test frames before sending.

## 6. Captions
**MAIN CAPTION (user rule 2026-12-11, colour changed 2026-12-14):** exactly like `cars/reference/main_caption_reference.mov` (shape, outline, shadow, size, position) but
fill YELLOW **#F6E824** (user 2026-12-14: "change the caption color to yellow, the old one"; the red #FB3124 is no longer used), Montserrat Black ALL CAPS, very tight letters, thick black outline + solid black shadow down-right,
~70 px (user: a bit smaller), hard cuts, 1-3 words, centred above the character's beanie with a clear gap so it never touches the head (shadow bottom ~35-40 px above the hat; caption centre y=1100 with the character at scale 0.5).
Preview: `cars/lib/caption_preview.png`.
Montserrat Black, ALL CAPS, letter spacing -5.5%, black outline ~10% of text size, solid black drop shadow down-right ~7.5%, ~76 px, one line centred above the character's head (shrink if too wide). Fill yellow #F6E824 (Format A) or red (Format B) unless told otherwise. 1–3 words per chunk (join while ≤ 11 characters), punctuation kept, new chunk after every comma/full stop. No pop animation: hard cuts; chunk disappears in a pause > 0.6 s.

## 7. Cars on screen and motion
- One car at a time, side view, front right, on a dashed road line, with speed lines; drives in from the left in 0.3 s and out to the right in 0.3 s. Next car comes in as the previous leaves.
- Trim of the same car → swap in place (thud + rev) instead of full exit.
- Props interact with the car: crown drops on the roof, circle drawn around a feature, red X over a car that "died", horsepower counter climbs, gauge needle sweeps, cylinders for "V8", plug for "plug-in", bolt for "electric".
- Name keys: rounded keycaps, thick black outline, white bold letters, each its own colour (red, blue, gold, dark grey, green). The name being explained sits in a key at the top of the scene and gets a yellow hand-drawn circle at its word. Supporting words in smaller keys in a row under it, each popping on its word.
- Numbers pop in a gold or red key on their word; horsepower/big numbers count up (~1 s).
- "Here's the twist" → big question mark in the middle, no car.
- Recap "So a … is …" → the cars/keys named, each circled on its word, driving on a road.
- Ending: on "And if you want to learn more…" a cheat-sheet card: dark header "[BRAND] · CHEAT SHEET", one row per name (coloured key + 2–4 word meaning). Last frame should loop back well to the first.

## 8. The hook (first ~2 s)
Format A: frame 1 = rear-view car, big, centred in the top area, tail lights glowing. From t = 0.05 s, 4 badge keys pop off their real place on the boot with a small burst of coloured lines and fly up above the roof in two rows (2 + 2), each its own colour, ~54 px text, pop-pop-pop-pop 0.15 s apart, pop sound each. Camera pushes in slowly (~1.45×) anchored below the car. By ~2 s the car slides out and the first explanation car drives in.
Format B: most famous generation slides in from the left on the brand word (whoosh + thud); on "generation(s) explained" it shrinks into a grid of every generation (3 per row), each popping 0.05 s apart, all driving with speed lines; by the first year (~2 s) the grid drives out right and gen 1 drives in. Timeline bar at the very top for the whole video (first year left, latest right, red fill + white knob moving over the video). Each generation gets "GEN n" key circled on its year + year in a gold key.

## 9. Sound effects
Soft, short, ~12% peak of the mix: whoosh on car enter/leave; thud + rev on swap; pop for every key/icon/badge; rev on horsepower; tyre screech on "ended/died/killed"; thud on section changes; ding on the cheat sheet. Mix with voice, then loudnorm.

## 10. Deliverables
After the script: the ChatGPT prompt file + list "image → script line". After the images: OK / wrong + corrected prompt per image. After the character video: the MP4, its length, a short list of what each part shows. Ask before changing anything not in the script or these rules.
