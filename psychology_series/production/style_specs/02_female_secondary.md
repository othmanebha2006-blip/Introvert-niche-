# 02 — The FEMALE character and all secondary characters / variants

Scale: reference is 576x1024. ×1.875 gives our 1080x1920. **R** = the head radius of the character being drawn. All
recipes are in R units, so they work at any zoom. Numbers come from numpy measurements on frames named below.

Crops (all in `/tmp/claude-0/s/364516040362/scratchpad/analysis/img/`):
- `a02_v3_82_girl_neutral_x5.png` — THE canonical neutral standing woman (V3 82.0 s, f2461). Use this as the model sheet.
- `a02_v1_53_her_vs_him.png` — her and him side by side, same floor (V1 53.5 s), for the size ratio.
- `a02_v3_bar_girl_x5.png` — woman with an arm raised: waist seam, hem, ponytail (V3 27.5 s, f0826).
- `a02_v1_52_closeup_x2.png` — close-up head: how hair is drawn when big (V1 52.0 s, f1561).
- `a02_v3_64_sitting_girl_x4.png` — seated woman: the dress stays a trapezoid and the thigh is drawn over it (V3 64.5 s).
- `a02_v3_ponytail_motion.png` — 15 frames, every 4th, f2440–f2496: the ponytail is rigid and moves with the head.
- `a02_v3_bar_extras_x2.png` — background extras: grey, cropped at the frame edge (V3 27.5 s).
- `a02_v1_53_him_x5.png`, `a02_v3_63_him_sitting_x3.png` — him, for comparison.
- `a02_ours_her_crop.png`, `a02_ref_vs_ours_her.png` — our current HER next to the reference.

---------------------------------------------------------------------------------------------------
## 1. Core finding: there is only ONE female template and ONE male template

All three videos have the same two templates. Every woman uses the woman template: the girlfriend, the "someone new" date in V3,
the girls at the bar, the two girls on the sofa, the three girlfriends on the rooftop and the women in the thought bubbles. Every
man uses the man template: him, the boys in the "BAR" bubble and the bar crowd.
- Nobody has different hair, clothes, skin, colour or accessories. **The only female markers are (1) the ponytail, (2) the red
  scrunchie and (3) the A-line dress.** Men are bald white tubes.
- In scenes with 3+ characters they are told apart only by **pose, expression, held prop, position and lighting**
  (examples: V3 bar 25–29 s, rooftop 81.5–85 s, sofa 62–66 s; V2 "BAR" thought bubble 57–59 s). There is never colour coding.
- The "new girl" at the V3 dinner (36.8–41.6 s) is pixel-identical in design to the girlfriend. The script and the scene tell you
  who she is.
- I saw **no children, no elderly people and no other body types** in V1–V3. "mom", "emma.k" and others appear only as text or
  avatar icons in UI cards. The avatar icons are a tiny head plus shoulders. Female avatars have the ponytail and a red dot.

## 2. Woman vs man: proportions (measured)

| measure | HER | HIM | ratio |
|---|---|---|---|
| total height, V1 53.5 s, same floor y=742 | 182 px (561–742) | 202 px (541–742) | **0.90** |
| head diameter | 48 px | 54 px | 0.89 |
| limb tube width | 12 px | 14 px | 0.86 |
| height / R | 7.45 R (V3 neutral: 160/21.5) | 7.5 R | same proportions |

**She is a uniformly scaled copy of the body plan at 0.90×**, with a dress in place of the torso and a ponytail added.
V2 61.2 s gives the same top-of-head offset: her head top is 19 px lower than his at the same feet line.
At 1080: in a standing two-shot, R_him ≈ 50 px and R_her ≈ 45 px. Her height is ≈ 335 px (0.175 H) and his ≈ 375 px (0.195 H).
In the wide 3-girl rooftop shot each girl is 160 px ref = 300 px at 1080 (0.156 H), with R ≈ 40 px.

### Neutral standing woman, measured on V3 f2461 (R = 21.5 px ref; y measured upward from the feet; x from body centre)
| element | ref px | in R | at 1080 when R_her = 45 |
|---|---|---|---|
| head top | 160 above feet | 7.45 R | 335 |
| head centre | 139 | 6.45 R | 290 |
| dress top (shoulder line; the head overlaps it by ~0.1 R) | 114 | 5.30 R | 239 |
| waist seam (dark line across the dress) | 85 | 3.95 R | 178 |
| hem | 45 | 2.10 R | 95 |
| legs visible below hem | 43–46 | 2.0 R | 90 |
| shoulder width of dress | 27 | 1.25 R | 56 |
| hem width (V1: 40 px/R24; V3 bar: 39 px/R22.5) | ~38 | **1.70 R** | 77 |
| leg tube width | 10–11 | 0.50 R | 22 |
| arm tube width | 11 | 0.51 R | 23 |
| gap between legs | 3 px dark line, so the legs touch | — | — |
| outline / interior line, full dark width | ~3 px (FWHM 2.5) | **0.14 R** | 6.3 |

Bodice = 1.35 R (dress top to waist seam). Skirt = 1.85 R (waist seam to hem). The arms hang just outside or over the dress edges.
Their **inner dark outlines and the waist seam form a visible capital "A"** (`a02_v3_82_girl_neutral_x5.png`). That "A" is the
signature read of the female body at small sizes.

How her limbs differ from his: they are the same round-capped tubes, ~0.86–0.9× as thick. She has no feet and no hands, just
round caps. Her legs come out from under the hem as two parallel tubes that touch, with only the 0.14 R outline between them.
His legs come straight out of the torso tube, and the torso has no waist line.

## 3. Ponytail: geometry and construction
Measured on V3 f2461 (facing right, so the back is −x; head centre (149,462), R 21.5) and V1 53.5 s (R 24). Both agree within 0.1 R.
- **Root / scrunchie** at (−0.95…−1.1 R, −0.65…−0.72 R) from the head centre. That is ON the head outline at about 50–60° from the top,
  toward the back of the head.
- **Furthest back point** at x = −1.72…−1.9 R, y ≈ +0.3…+0.5 R. So it sticks out 0.75–0.9 R behind the head.
- **Tip** at (−1.6…−1.77 R, +1.07 R): pointed, at the level of the bottom of the head (the chin line), pointing down.
- Width at mid-length ≈ 0.74 R. Length from root to tip ≈ 1.8 R.
- Shape: a curved **leaf / comma**. The outer edge is a strongly convex curve. The inner edge is a gentle concave curve
  that disappears behind the head. White fill and the same 0.14 R black outline as the body.
- It is **rigid**. Over 60 frames of waving and laughing (`a02_v3_ponytail_motion.png`) it only rotates with the head tilt (±8°).
  It never swings or bounces on its own. When she turns toward the camera it gets ~20% narrower, because it is foreshortened.
- It is always on the back side. It flips with facing direction.

Recipe (pycairo, head-local coordinates, facing +x, y down; draw it BEFORE the head so the head outline covers the root):
```
P0=(-0.95R,-0.72R)                         # root
move_to(P0)
curve_to((-1.75R,-0.80R), (-1.98R,+0.30R), (-1.65R,+1.08R))   # outer edge to tip
curve_to((-1.35R,+0.60R), (-1.05R,+0.10R), (-0.55R,-0.30R))   # inner edge, ends inside the head
close; stroke black width 2*0.14R (round join), then fill #F7F7F7
```
**Scrunchie**: in close-up it is a red ball of diameter ≈ 0.21 R (24 px on a head of R 115), at the root,
drawn AFTER the head (it sits over the head outline), colour **#E8224E**, with a lighter highlight (~#FF6A85, r 0.05 R, upper-left).
It has **no black outline**. In wide shots it is only ~4×4 px ref (≈8 px at 1080). Compression makes it read as #A44066.
Colour share: scrunchie pixels ≈ 0.2% of the figure's area. **It is the only colour on any character in all three videos.**

## 4. The dress (standing and sitting)
Recipe (R = her head radius, origin = midpoint between the feet, y up = negative):
1. Far arm tube, then far leg (both drawn first, so they sit behind).
2. Legs: two tubes of width 0.50 R, centres x = ±0.26 R, from y = −2.35 R (hidden under the hem) to y = −0.25 R, with round caps.
   Each is a black stroke of width 0.50 R + 2·0.14 R, then a white stroke of 0.50 R.
3. Ponytail (or our bun), so the head overlaps it.
4. Dress, one closed path:
   - top edge y = −5.30 R, half-width 0.62 R, shoulder corners rounded r = 0.30 R;
   - sides go straight down to the waist (half-width 0.68 R at y = −3.95 R);
   - from the waist, straight lines flare to the hem corners (±0.86 R, −2.10 R), corner radius 0.10 R;
   - the hem bulges 0.05 R downward at its centre.
   Stroke black 2·0.14 R, fill white.
   **Waist seam**: a horizontal black line at y = −3.95 R across the dress, width 0.13 R, BUTT caps, ending at the dress outline.
   It is the same ink as the outlines. It is **not** coloured.
5. Head: circle R, centre y = −6.45 R, so the head bottom overlaps the dress top by ~0.15 R. A thick black line at the chin over the dress is right.
6. Face features (another agent covers these), then the scrunchie.
7. Near arm last. When relaxed, the arm runs from the shoulder (±0.45 R, −5.05 R) to the hand at (±0.85 R, −2.75 R), with a slight outward elbow.
   Its black outline over the dress makes one leg of the "A".

Sitting (`a02_v3_64_sitting_girl_x4.png`): the dress stays an **upright trapezoid**. It is not draped. The hem sits at seat height.
The near thigh is drawn **over** the skirt, horizontal and forward from the hip at about the middle of the skirt. Then comes the shin, straight down.
The far thigh sits behind the skirt.

Shading on the woman (on white, kept subtle):
- Fill is neutral #F6F6F6–#FEFEFE (grey 243–254). It is **not blue-tinted**.
- Legs right under the hem get a soft cast shadow: brightness 190–225 right below the hem, rising to 243 over 12 px ref
  (≈0.55 R). Recipe: multiply a vertical gradient from 0.80 to 1.0 over 0.55 R onto the legs, clipped to the leg shapes.
- In close-up the face bottom is #E4E5E9 against #F6F7FB at the centre (≈ −7% at the bottom 25% of the head). The ponytail tip is #C3C4C6.
- Characters outside the lamp pool are a uniform 0.94–0.96× brightness (her p50 236 vs his 245 at V1 53.5 s).

## 5. Close-up hair (only at very large scale)
V1 52.0 s (`a02_v1_52_closeup_x2.png`, head R ≈ 115 px ref): the hair is still **white**, defined only by black outlines.
- A hairline arc across the forehead, from the left temple (−0.95 R, −0.1 R) up to about (+0.15 R, −0.55 R) and down to the back side.
- A white side lock hangs outside the head outline on the front-left cheek. It sticks out ~0.08 R and runs down to y ≈ +0.55 R.
- 2–3 faint grey strand lines (#9A9CA0-ish, ~0.012 R) on the cap and the ponytail.
- The ponytail and the glossy red ball scrunchie are on the back side. Sparkles appear beside the scrunchie on "see him".
- The shoulders are a broad dome, darker (#AAABAD centre → #898A8C edge), because they are in shadow below the lit face.
**In wide shots there is no hairline, no cap and no strands. The head is a plain white circle.**

## 6. Secondary and background characters: how they are rendered
| case | where | rendering (measured) |
|---|---|---|
| **Crowd / bar extras** | V3 25–29 s, f0781/f0826 | Same template and **same size** as the main characters (same depth plane). Placed at the frame edges, **40–60% off-frame**. Fill **#909094** (p50 142–147 against 245 for the leads, i.e. ×0.58). Outline stays dark (#0F–#12), so this is a dimmed fill, not alpha. The edge is slightly softer (≈1.5× the transition width, ≈ gaussian σ 0.7 px ref / 1.3 px at 1080). Looping "party" poses (arms up). |
| **De-emphasised second lead** | V3 date girl when the memory bubble appears, 39.7–40.0 s | Fill ramps from #E7E6E8 to **#C3C3C5** (×0.79) over **8 frames** (0.27 s), ease-out, and stays there. Face lines stay black. |
| **Thought / memory bubble minis** | V2 57–59 s "BAR"; V3 40–41.5 s hug memory | **0.40–0.45×** the main scale (83–87 px ref against 202–237). Full white, full contrast. They stand on a thin floor line inside an oval whose interior is warm sepia **#503524** at the centre, fading to ~#1A100E at the rim. Small red hearts and props go inside. |
| **Flashback scene** ("3 MONTHS AGO") | V2 18.4–28.4 s | The whole frame gets a warm/sepia grade. The characters stay white. The time label is a small pill at the top. |
| **Several identical women** | rooftop 81.5 s, sofa 62–66 s | Identical. Told apart by expression (closed-eye laugh, wink, smile), pose (arm on a friend, waving) and position (spaced ~0.9–1.0 body width apart). |
| **Several identical men** | V2 BAR bubble | Identical bald figures. Told apart only by different arm poses and open-mouth laughs. |
| **Main characters vs extras** | everywhere | The leads stand **in the key light pool, centre stage**, at full white. Extras stand outside it. Extras are never smaller in a flat scene, only dimmer and cropped. |

## 7. How to draw OUR bun + amber scrunchie in the reference's visual language
The reference language is: white shape, the same black 0.14 R outline, drawn behind the head, rigid, and one small colour accent with no outline.
Bun recipe (head-local coordinates, facing +x, back = −x, y down):
1. Bun = circle, **radius 0.40 R**, centre at polar angle **40° from the top toward the back**, distance **1.08 R** from the head centre,
   i.e. **(−0.69 R, −0.83 R)**. If |look| < 0.2 (facing the camera), use 20° toward the back side, i.e. (−0.37 R, −1.01 R).
   Never put it dead-centre on top: the head would read as a bald man with a knob.
2. Stroke black #0A0A0C with width 2·0.14 R, fill **the same white as the head (#F7F7F7)**. Draw it BEFORE the head circle, so the head
   outline cuts across the bun base. Visible protrusion ≈ 0.5 R.
3. Draw the head (white circle with outline), then the face.
4. **Amber scrunchie**, drawn AFTER the head: a capsule (rounded rectangle, fully rounded ends), **length 0.50 R, thickness 0.18 R**.
   - Centre on the head outline at the same polar angle (distance 1.00 R), rotated tangent to the head (perpendicular to the radius).
   - Fill **#FFB547**. Lower/inner 45% in **#E0901F** (darker band). 1 highlight stroke #FFE2A8, width 0.05 R, along the upper outer
     edge, 60% of its length.
   - **No black outline**, like the reference scrunchie. Optional: a 0.06 R soft amber glow (alpha 0.25) so it pops on near-black sets.
   - Minimum size at 1080: at least 12×6 px, so it survives TikTok compression.
5. Close-ups only (R ≥ 150 px): one curl line inside the bun (arc radius 0.22 R, from 200° to 340°, #B5B7BC, width 0.03 R).
   Add the white hairline and the side lock from §5. Still no dark hair colour.
6. Rigid: it rotates with the head and has no physics.
The bun gives her her own silhouette while keeping the reference's "one white shape + one accent dot" rule.

Secondary women in our episodes: use the reference ponytail (§3) with the same amber scrunchie. In the reference every woman carries
the accent. HER is then told apart from her friends by the bun silhouette alone, with no extra colours.

---------------------------------------------------------------------------------------------------
## GAP vs OUR VIDEO + EXACT FIXES
Measured on `ep01_mix.mp4` at t = 3.0 s (`a02_ours_her_crop.png`, `a02_ref_vs_ours_her.png`) and in the code (`engine.py` Char).

1. **Dark navy hair caps on her (and him).** Ours: her hair = #232A49, bun = #252B4A, on a background of #161E3C. The bun is invisible
   and she reads as wearing a helmet. The reference has NO hair caps on anyone in wide shots.
   → Delete the hair cap. Draw the bun per §7 in white #F7F7F7 with a black outline. Set `HAIR` to white for the female hair parts.
2. **Friend has a brown bob (#6B4A3A) and a coral bow. `guyB` has a navy cap, `guyC` has spiky hair.** The reference never uses hair, colour or
   clothes to tell characters apart.
   → Friend = the ponytail template (§3) with an amber scrunchie. All male extras = the plain bald `him` template.
   Tell people apart by pose, expression, props and position only.
3. **Extra colour on the characters:** amber waistband (5.5 px line), pink blush #FF8FA3, pink tongue #FF6F8A, navy shoes #333C67,
   an amber badge on his chest. The reference has exactly one colour blob per woman (the scrunchie, ~0.2% of her area) and zero on men.
   → Waistband: replace with a **black** waist seam (width 0.13 R, colour OUT) at 3.95 R above the feet. Remove the shoes (round white caps).
   Remove blush and tongue in wide shots (an open mouth is a solid black shape). Remove the chest badge.
4. **Bluish, low-contrast fills.** Ours: dress #D9DEEA, face #EEF2F6, him #EDF4FC. The reference is neutral **#F6F6F6–#FEFEFE**.
   → BODY = '#F7F7F7', BODY_FAR = '#E9E9E9' (the far limb is only ~5% darker). No blue SHADE tint. Use the gradients in §4 only.
5. **Outline is not dark enough and is too thin.** Our edge profile at her head: bg 45 → 108 → 214, a grey rim. The reference goes
   bg 18–27 → **3–15** → 245, i.e. the outline is darker than the background.
   → OUT = '#0A0A0C'. Outline width = 0.14 R per side of the full dark band. Currently OUTW 4.6·s with R = 44·s is 0.105 R; set it to
   **6.2·s**. Make sure no glow or reflection pass lightens the rim. Apply any rim light inside the fill, never over the outline.
6. **She is the same size as him** (`Char('her', …, CS)` and `Char('him', …, CS)`). → Her scale = **0.90 ×** his scale
   (head R 0.89×, limbs 0.86–0.9×). Keep feet on the same floor line.
7. **Dress shape.** Ours: a bell/trapezoid starting at the shoulders with curved flares, no hem outline weight, and the skirt draped over the
   thigh when sitting. → Use the §4 recipe: bodice 1.35 R, straight-line flare 1.36 R → 1.72 R wide, hem at 2.10 R above the feet, slightly
   convex hem with rounded corners. When seated, keep it an upright trapezoid and draw the near thigh over it. Add the leg cast shadow
   under the hem (×0.80 → 1.0 over 0.55 R).
8. **Proportions** (ours, R units): T = 116/44 = 2.6 R torso, legs 142/44 = 3.2 R, so the total is ≈ 8.4 R and the head looks small.
   Reference: 7.45 R, head 2 R, dress 3.2 R, legs visible 2.0 R. → For her: dress top 5.30 R, hem 2.10 R, legs 2.35 R long (hidden top),
   arms 0.5 R thick (LIMB_W = 22·s is 0.5 R ✔). Matching the male proportions is the other agent's topic; keep them consistent: both 7.45–7.5 R.
9. **Extras.** We draw every character at full brightness. → Background extras: render normally, then multiply the RGB of that character
   layer by **0.58** (fill becomes #909094, outlines stay dark) and gaussian-blur it with σ ≈ 1.3 px. Place them 40–60% off-frame at the
   left and right edges, at the same size as the leads, outside the light pool. To de-emphasise a second lead during a memory: ×1.0 → ×0.79
   over 8 frames (ease-out).
10. **Thought / memory bubble minis.** Ours `mini = Char(…, 0.62)`. → Scale **0.40–0.45×** the scene characters, full white. The bubble
   interior is a warm radial #503524 → #1A100E with a thin floor line, plus small red/amber hearts.
11. **Close-ups.** Ours: dark navy hair cap with a rim, and big brown irises with catchlights (frame "when he looks"). Reference close-ups keep the
   hair white, defined only by a black hairline, side locks and faint grey strands. The eyes stay solid black dots/ovals.
   (Eyes are another agent's topic. For hair: never use a dark fill.)

Priority for the biggest visible win: 1, 4, 5, 3, 6, then 7–10.
