# Props, ground and motion finish: reference vs ours

Reference frames are 576x1024 and 1-based. The `@1080` values are the 576 values x1.875.
Ours = `videos/nba_ep1_bulls_1996_v5_newvoice.mp4`, sampled at 1 fps into `finish/ours/NNN.jpg` (NNN is the second).
Tags used below: **[V]** = verified by pixel measurement. **[G]** = guessed or inferred.

Images (all in `/tmp/claude-0/-home-user-Introvert-niche-/a8f70d42-1194-5833-830c-5af32c7d61b2/scratchpad/finish/`):
- `cmp_ground.jpg`, `cmp_shadow.jpg`, `cmp_shadow_grass.jpg`, `cmp_pill.jpg`, `cmp_tag2.jpg`: reference crop next to our crop
- `motion_curves.png`: pop, camera-push, dive and pulse curves (reference vs ours)
- `crops/`:
  - props: card2, tv_phone, polaroid_tac, v1props, v3props, goal, starburst_zoom, pills_ref
  - motion: enter_card, enter_news, m_v1 (frames 89-101), m_v3 (1400-1460), m_r3 (613-648), blur_check (keeper 1416-1420)
  - ground: horizon, ref_shadow_grass
- `scan.py`, `sheet.py`, `zoomest.py`, `plot.py`: the measuring tools

---------------------------------------------------------------------------------------------------
## 1. Ground (grass pitch)

| item | @576 | @1080 | tag |
|---|---|---|---|
| Ground top (horizon) y | 800-826, depending on shot and camera push | 1500-1550 | V |
| Horizon line | solid near-black (0-20, 10-29, 0-15) | ~7-8 px | V |
| Horizon line thickness | 4 px (y800-803) | 7.5 | V |
| Stripe direction | **vertical**. No perspective: the width is the same at every y from 815 to 1015 | | V |
| Stripe width | exactly 48 px, 12 stripes across, edges at x = 0, 48, 96, ..., 528 | 90 px, edges at k*90 | V |
| Stripe A (even index, starts at x=0) | (109,191,93) #6DBF5D | | V |
| Stripe B | (124,204,107) #7CCC6B | | V |
| Vertical gradient, texture or noise | none. Flat colour from the horizon to the bottom (x=40: identical 109,191,93 from y=850 to 1010) | | V |
| Light band below the line | 4-6 px of lighter, desaturated green under the black line | | V as pixels, G as cause: probably JPEG ringing, not a designed feature. Do not copy. |
| Ground depth | horizon to frame bottom, about 220 px (21.5% of H) | 413 px | V |

**Player shadows [V]**
- On white: flat ellipse, uniform (210,210,210), edge anti-aliased over 2-3 px only (no blur).
  - Running pair, ref3 640: 124 x 15 px. Standing pair, ref3 613: 136 x 16 px.
- On grass: the same flat ellipse, read as a darker green.
  - (98,160,84) on stripe A and (102,165,87) on B.
  - That matches black at alpha ≈ 0.15-0.18 over white and green alike.
- Size and position:
  - Width ≈ 0.35-0.38 x character height. Height ≈ 0.11-0.12 x shadow width.
  - The top of the ellipse sits at foot level. When a foot is on the horizon line (V1 1200, ref3 900), the ellipse hangs just below the line.
- @1080: about 232-255 x 28-30 px for a character whose head-to-foot height is about 680 px.

**Feet vs horizon [V]**
- On grass shots the soles sit on the horizon line or 0-15 px below it @576. Examples: V1 1200, ref3 900 (on the line); ref3 450 (~10 px below).
- Ours: soles sit ~40-60 px @1080 below the black line (24 s, 51 s, 57 s). That reads as standing "in" the floor.

**Ours [V]**
- Wood fill (226,172,112).
- Horizontal plank lines 2 px every 34 px, plus random vertical seams.
- 7 px ink line at y=1480 and a white 8 px arc.
- Shadow: `rig.shadow` is a black ellipse at alpha 40 with **6 px GaussianBlur**. On wood it nearly vanishes (see cmp_shadow.jpg).

---------------------------------------------------------------------------------------------------
## 2. Props: the shared style language

**Rule 1: flat fills plus one black outline [V on every prop sampled].**
- Props sampled: card, newspaper, polaroid, TV, phone, trophy, glass case, pill, tags, starburst, goal.
- The outline is near-black (0-20).
- Outline width per prop:

| prop | @576 | @1080 |
|---|---|---|
| card | 6 | 11 |
| tag / pill | 5 | 9 |
| trophy, newspaper, starburst | 4-5 | 8-9 |
| polaroid | 4 | 7.5 |
| TV outer | 5 | 9 |
| goal frame | 4 | 7.5 |

**Rule 2: no drop shadows anywhere [V].**
- Below the card, the tags, the TV and the polaroid, the outline goes straight to white.

**Rule 3: no gradients [V].**
- Flat fill measured on the card at 3 points: (232,197,106).
- The newspaper body grey (226,223,208) is a flat second block.

**The only shading is a "highlight stroke" [V]:**
- Silver trophy: one vertical white bar on the left of the cup, about 8 px wide @576.
- Glass case: 2-3 thin diagonal white glare lines on (236,249,255).
- Hair: a grey arc highlight.

### Per-prop numbers (@576; multiply by 1.875 for 1080)

**Pill**, "HE'S BACK" (V1 1430) [V]
- Size 275 x 71 px.
- Corner radius ≈ 17 (0.24 x height).
- Black outline 5 px. Fill crimson (145,17,66).
- **Text: white heavy geometric sans** (Roboto Black/Bold look), not Anton. [V look; G exact font]
- Text cap height ≈ 0.45 x pill height.
- Other pills ("THE RECORD NOBODY…", "vs THE CHAMPIONS…", "TREBLE TEAM?"):
  - same sans
  - fills: black, red (226,37,48) and navy
  - corner radius 6-10 on the wide strip pills

**Tag** (luggage tag), "TOO OLD" red, "TOO SLOW" / "BICYCLE KICK" black [V]
- Height 72 px (65 + outline). Black outline 5 px. Radius ≈ 10.
- **Punch hole:** a white dot with a black ring, ~8 px, 12 px in from the left edge.
- Rotation: TOO OLD ≈ +6° (CCW), TOO SLOW ≈ -4°, BICYCLE KICK ≈ +4-5°.
- Text: the same heavy sans. White on red, white on black, yellow (234,216,88) on black.

**Fill colours [V]**

| prop | colour |
|---|---|
| Card gold | (232,197,106) #E8C56A |
| Card name bar | dark brown (58,32,0) with gold text |
| Card rating text | dark brown |
| Starburst | (245,214,72) #F5D648, 4 px black outline, 10 sharp points, red Anton text (224,39,45), no text stroke |
| Trophy silver | (216-223,221-224,226-227) |
| Glass case | (236,249,255), plinth (59,63,74) |
| Newspaper | cream (244,242,230), lower panel (226,223,208), black 4-5 px outline, tilted ~3° |
| Polaroid | white frame, 4 px outline; photo bg (232,237,245); 2 px inner photo outline; caption in Anton |
| TV | outer black 5 px, bezel (41,41,43) 11 px, inner black 3 px, screen white; red "NEWS" pill; ticker = yellow (228,208,99) Anton on a dark bar |
| Phone | bezel near-black 13 px, large corner radius (~40); screen (242,243,247); notch |
| Tactics board | brown frame (123,88,68) 25 px with **no** black outline; pitch (47,126,78); lines = semi-transparent white 2-3 px; marks in yellow |
| Sunburst rays behind the hero | cream (251,246,216) on white |

**Goal net [V]**
- Net bg (241,241,241). Grid lines grey ≈ 175, 2 px, pitch 12.3 px (23 @1080).
- Posts white with 4 px black outline.
- Ours `K.goal`: 22 px pitch, 185 grey. That is already close.

### Ours vs reference [V]
- `K.pill`: outline is `darker(bg)` at 4 px and radius 16 @1080. Reference: black, 9 px, radius ≈ 0.24 x height (~32 for a 133 px pill).
- `K.tag`: no outline and no hole. Reference: black 9 px outline plus the punch hole.
- Our pill and tag text is **Anton**. Every reference pill and tag uses a heavy wide sans (headlines stay Anton/Bebas-like).
- `K.scoreboard`: no outline.
- Tiles 4 px, calendar and bars 7 px, trophy 4-5 px @1080. The reference standard is 8-11 @1080.
- Trophies and glass have no highlight stroke.

---------------------------------------------------------------------------------------------------
## 3. Motion finish

**No motion blur, no smear frames, no camera shake [V].**
- Motion blur: the keeper moves 49 px/frame @576 (1417-1418) and stays crisp (crops/blur_check.jpg). The ball is crisp too.
- Camera shake: the horizon y rises monotonically 802→826 and the starburst centre stays fixed at (288,576±2). There is no per-frame jitter anywhere sampled.

**No squash/stretch on characters [V].**
- The dive is a rigid pose plus rotation: 0°→20°→45°→60°→70° over 1417-1421.
- Run cycle (ref3 619-654):
  - Head top y drifts only with the camera push (469→465). There is **no vertical body bob**.
  - Legs and arms cycle with a ~5-frame step, so ~10 frames per stride (x-centroid peaks at 624/629/634/639/644/649).
  - Mostly animated on 1s; a few near-holds (621, 628).

**Pop-in curve** (scale per frame, frame 0 = first visible) [V] (`motion_curves.png`)

| element | curve | length |
|---|---|---|
| Headline text "MESSI 2012" | 0.66, 1.00, **1.105**, 1.07, 1.01, 1.0 | 5 frames |
| Newspaper | 0.61, 0.77, 0.89, 0.97, 1.02, **1.045**, 1.045, 1.035, 1.02, 1.006, 1.0 | 11 frames |
| FIFA card | 0.22, 0.56, 0.79, 0.95, 1.05, **1.086**, 1.089, 1.065, 1.04, 1.006, 0.997, 1.0 | 12 frames |
| Ours POP8 (all sizes) | 0.2, 0.62, 0.98, 1.10, 1.08, 1.02, 0.99, 1.0 | 8 frames |

- Large props: smooth back-ease, overshoot +4.5% to +9% at frames 5-6, settled by frame 10-11.
- Ours uses the same curve for everything. Big props pop too snappily; text starts too small.
- The card entrance is preceded by **one blank white frame** (274).

**Starburst "MAD"** (V3 1450+) [V]
- Slams **in from large**: 1.33 → 1.09 → 1.00 over 2 frames. Holds 3 frames.
- Then a **continuous scale pulse**: amplitude ≈ ±4-7%, period ≈ 12 frames (0.4 s).
- No rotation.

**Shared-element transition** (V1 92-102) [V]
- Grid crossfades to white over 4 frames (92-95).
- At the same time the chosen tile flies from its grid slot to centre and grows.
- Left-edge step px/frame: 25, 31, 37, 38, 37, 33, 27, 18, 5. That is a sine ease-in-out over 9 frames (0.3 s).
- The headline pops on frame 96.
- After landing, frames 102-124 are **pixel-identical**: no camera push in that shot.

**Camera push** [V]
- About 8% total, zoom about the frame centre (288,~505-513).
- Shape is **S-curve (ease-in-out)**: 1394→1448 on V3, and ref3 619→652 over about 33 frames.
- Then it holds. Some shots are fully static (V1 102+).
- The newspaper shot has a slower linear push of about 2%/s.
- Ours: 12% x (1-e^(-t/2.6)). This is ease-out only. It starts fastest at cut-in and keeps creeping for the whole location.

**Fast actions: impulse launch, ease-out arc [V]**
- Keeper dive: **no anticipation**. The first frame jumps (-17,-46) px, the next (-24,-42).
- Then x decelerates (-23, -20, -14, -11, -7, -5, -1), while y arcs up and falls ballistically.
- Total move -124 x -47 px @576 in 10 frames, then a hard hold.
- Ours: `land()` = eased drop over 6 frames plus a 5-frame squash (1.05/0.93). Squash is not in the reference [V]; keep it subtle or drop it.

**Secondary motion [V]**
- Sweat drops and grey "steam" puffs above heads while running.
- Tag pops on its word (1415, scale 0.75 → 1.0 in 2 frames).
- Everything else holds still.

---------------------------------------------------------------------------------------------------
## 4. Prioritised changes for ours (NBA court, 1080x1920)

**P1. Player shadows.** In `rig.shadow`, drop the GaussianBlur: draw the ellipse at 4x and LANCZOS down so the edge is about 2 px.
- Colour (0,0,0,44): ≈ 0.17 alpha, which gives #D2D2D2 on white and darker wood on the court.
- Size: width 0.36 x character height, height 0.115 x width. For our standard rig that is about 240 x 28 @1080.
- Top of the ellipse at sole level: `gy - h*0.35`, not `gy + 4 - h/2` plus the blur pad.

**P1. Feet on the floor line.** Put `gy` 0-25 px below the court's black line. Today it is ~40-60 px below. Alternatively raise the line to sit just above the soles.

**P1. Pills and tags: shared outline and font.**
- `K.pill`: outline INK, width 9 (`ow=9`); radius = round(0.24 x h) (~30-32).
- `K.tag`:
  - add the INK 9 px outline
  - add the punch hole (white circle Ø15 with a 4 px INK ring, centre 22 px from the left edge) instead of the "· " text bullet
  - keep the ±4-6° tilt
- Font for pills and tags: a heavy wide sans. **Inter ExtraBold/Black** is installed at `/usr/share/fonts/opentype/inter/` [V]. The reference looks like Roboto Black [G].
- Keep Anton for headlines, the starburst word, the card name and the TV ticker.

**P2. Outline width standard for props: 9 px INK @1080 (8-11).**
- Raise tiles (4→8), trophy (`lw`→9), scoreboard (add 9 px INK around the bar) and bars/calendar (7→9).
- No drop shadows. No gradients.

**P2. Highlight strokes.** Add one flat white stroke on:
- `obrien` and `mvp_trophy`: a vertical bar, 15 px wide, left third of the cup
- any glass or screen prop: 2 diagonal 6 px glare lines

**P2. Pop curves by element size.** Keep POP8 for small tags and stamps. Add:
- `POP_TEXT = [0.66, 1.0, 1.105, 1.07, 1.01, 1.0]` for headline words
- `POP_BIG = [0.22, 0.56, 0.79, 0.95, 1.05, 1.086, 1.089, 1.065, 1.04, 1.006, 0.997, 1.0]` for props wider than 40% of W (logo cards, calendar, bars, trophy)

**P2. Starburst behaviour.**
- Enter with keys [1.33, 1.09, 1.0, 1.0, 1.0].
- Then `s = 1 - 0.05*(0.5 - 0.5*cos(2π·(f-5)/12))`, a loop for as long as it is on screen. No rotation.

**P3. Camera push.** Replace the exponential ease-out with an S-curve of about 8% over 1.1-1.8 s, then hold:
- `z = 1 + 0.08 * smoothstep(min(1, dt/1.5))`
- Optionally allow static shots for card/photo beats.
- Zoom centre = frame centre. We use 0.47 x H; the reference measures 0.49-0.50 [V].

**P3. Fast moves.**
- Use impulse-start, ease-out-cubic travel over 8-10 frames, then a hard hold.
- For leaps, add a parabolic y.
- Rotate the body progressively (~+15°/frame) instead of squash/stretch. Never motion blur. Never shake.

**P3. Court ground** [G: the reference has no court].
- To match the reference ground language, use flat **vertical** two-tone bands: 90 px wide, (226,172,112) / (214,158,98), so ΔL is about the 13-15 of the grass.
- Drop the random seam lines and the thin horizontal plank lines.
- Keep the 7-8 px INK top line and the white arc.
- The reference ground is otherwise texture-free.

**P3. Run cycles.** No head/torso vertical bob. Step period about 5 frames (stride 10). Sweat drops plus 2-3 grey puff circles above the head as secondary motion.

### Not checked / unknown
- Easing of tag slide-ins.
- Reference crowd and character line widths (covered by other agents).
- Exact font family of the pills [G Roboto].
