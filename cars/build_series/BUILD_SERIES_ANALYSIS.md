# "$15,000 build" series: analysis of the 2 reference videos (2026-12-20)

Reference: 2 TikToks from one channel (576x1024, 30 fps), same format:
- v1 Jeep Cherokee XJ: 92 s, 238 words, ~163 wpm
- v2 Lexus GX470: 83 s, 232 words, ~177 wpm

Transcripts: `reference/script_v1.txt` and `reference/script_v2.txt`, with word timings `reference/words_v*.json`.
Frames every 2 s: `reference/frames_v1_cherokee.png` and `reference/frames_v2_gx470.png`.

## 1. Script formula (identical skeleton in both videos)

| # | Beat | v1 Cherokee | v2 GX470 |
|---|------|-------------|----------|
| 1 | HOOK (0-5 s): "If you gave me $15,000 to build the ultimate off-road vehicle, I'm building this." | same | same |
| 2 | BASE CAR: "First, I'm picking up a [year] [model] with the legendary [engine], [drivetrain], and preferably a [joke about rust]." | 1999 Cherokee, 4.0 inline-six, "floor that hasn't started returning to the earth" | 2006 GX470, 4.7 V8, "frame that's still mostly metal" |
| 3 | WHY THIS CAR: "These things are ... [3 strengths]" | lightweight, solid axles, simple to repair "in the middle of absolutely nowhere" | Land Cruiser Prado base, solid rear axle, low range, center diff lock |
| 4 | SUSPENSION: "Next, I'm installing a [x]-inch lift, upgraded shocks ..." | 3.5" lift, control arms, slip yoke eliminator | rear air springs to coils, 2" lift |
| 5 | TIRES: "I'm throwing on [33]-inch all-terrain tires ..." | 33" A/T, steel wheels, trim fenders | 32" A/T, factory 17" wheels |
| 6 | TRACTION / ARMOR (with a joke) | 4.56 gears + rear locker: "4WD doesn't mean all four wheels are doing their damn job" | rock sliders: "supporting your body weight vs 5,000 pounds of Lexus" |
| 7 | PROTECTION | sliders, skid plates, bumpers: "becoming a geological artifact" | skid plates: engine, transmission, transfer case |
| 8 | RECOVERY: "I'm also installing a winch and carrying recovery equipment" + joke | "confidence will exceed available traction" | winch behind the factory bumper |
| 9 | RELIABILITY / MAINTENANCE | unibody, steering, cooling | diff fluids, CV axles, timing belt, water pump |
| 10 | ENGINE STAYS STOCK + joke | "reliability > horsepower when the nearest civilization is a suspicious gas station 40 miles away" | "323 lb-ft is plenty at 3 mph up a mountain" |
| 11 | FINAL TOUCH: "Finally, I'm adding a full-size spare and an onboard air compressor." | same | same |
| 12 | PUNCHLINE: "For 15 grand, I've essentially built a mountain goat with [funny luxury/flaw]." | "air conditioning and unresolved electrical issues" | "heated leather seats and a six-disc CD changer" |

Rules seen:
- First person ("I'm ..."), one modification per sentence, list rhythm: First / Next / Then / I'm also / Finally.
- Every 1-2 sentences there is a dry joke, often about the car's weakness (rust, electrics, weight).
- Real numbers in every beat (year, litres, inches, gears, lb-ft, pounds, miles). These numbers become the on-screen text.
- No CTA at the end: the video ends on the punchline. The channel's TikTok end card is added by TikTok.
- 230-240 words means 80-92 s. Our channel can aim at ~170-190 words (60-70 s) with the same skeleton.

## 2. Visual analysis

**Layout (9:16)**
- Top ~45%: the scene (car or diagram) with a label/number above it.
- Middle: the caption.
- Bottom ~45%: the presenter (2D stick-body character, full body, idle + gestures, lip sync).

**Background**
- Light grey studio gradient with a soft floor (similar to ours).
- Some diagram shots use a light grid "blueprint" paper.
- Jokes get special backgrounds, e.g. earth strata for "geological artifact".

**Caption**
- 2-3 words at a time, white bold condensed caps with a black outline.
- ONE keyword per chunk in yellow.
- Sits just above the presenter (y ~ 50%).

**Hook (0-5 s)**
- The FINISHED build (lifted, roof rack, bumpers, red wheels) drives over a bumpy terrain line.
- Above it: a price counter that rolls up ($6,622 / $7,488 ...) and lands on "$15,000" with a small tag "USED PARTS · DIY LABOR".
- The brand logo flashes on "I'm building this".

**Base car**
- The STOCK car (black, factory wheels) appears with "1999 JEEP CHEROKEE" above it.
- Then an X-ray / cut-away of the engine with "4.0L INLINE-SIX".
- A blue scan line passes over the car on "legendary" / "factory 4WD".

**The car is built up step by step (the core idea)**
- The same car image changes on each mod: stock → lifted → bigger tyres → sliders → bumpers → winch → roof rack → spare.
- The label above lists the parts that have been added so far, as stacked tags (ROCK SLIDERS / SKID PLATES / STEEL BUMPERS).
- The new part glows yellow (outline) on the car when it is named.

**Diagrams for technical parts**
- Top-down chassis with axles (SOLID AXLES, highlighted in yellow), lift spring/shock, control arm, slip yoke, ring-and-pinion "4.56 GEARS", locker diff, steering linkage, cooling, CV axle, timing belt.
- Simple flat vector style on grid paper.

**Jokes illustrated literally**
- Rust holes in the floor; car fossil in rock layers; a CONFIDENCE vs TRACTION bar gauge.
- RELIABILITY vs HORSEPOWER on a balance scale; a lonely gas station with a "40 MI" sign.
- A mountain goat on the roof in the final shot.

**Ending**
- Back to the finished build on the mountain, "$15,000" tag, goat on the roof.
- Then the TikTok end card (auto).

**Pace**
- The visual changes every 2-3 s.
- Cuts are mostly hard cuts or quick slides; the car slides/drives in and out.

## 3. Our version: what we keep, what we change

**Keep**
- The script skeleton.
- The hook "$15,000 / ultimate off-road" (we can vary the budget and goal: $10k drift car, $20k overland...).
- The build-up of one car.
- Numbers on screen, literal jokes, final punchline.

**Ours**
- The user's NEW character, and the user's own caption style (waiting for both).
- 60 fps, 1080x1920, -10 LUFS, stereo.
- Keys/props drawn in code.
- Car images from ChatGPT as an EDIT CHAIN of one car: stock → lift → tyres → armor → winch → rack → final. One prompt per stage, each an edit of the previous image so the car stays identical.

**Safe zones**
- Keep text below y ~200 (TikTok search bar).
- Cars ≤ 920 px wide.

**Our own script**
- Never copy their sentences or jokes.
- Write new jokes and pick other cars.

**Candidate cars**
- 4Runner 3rd gen, Land Cruiser 80, Tacoma 1st gen, Wrangler TJ, Nissan Xterra, Mitsubishi Pajero, Suzuki Jimny, Ford Bronco 2nd gen, Land Rover Defender 90, Toyota Hilux, Nissan Patrol Y61, Isuzu Trooper, Subaru Outback (rally), Chevy K5 Blazer.

## 4. LOCKED HOOK TEMPLATE (user 2026-12-20)
"If you gave me [PRICE] to build the [GOAL], I'm building this."
- PRICE and GOAL change every episode and fit the car, e.g.:
  - $12,000 / ultimate trail rig
  - $8,000 / cheapest daily drift car
  - $20,000 / ultimate overland camper
  - $5,000 / most reliable winter beater
- The ending repeats the price: "For [N] grand, I've built ..."
