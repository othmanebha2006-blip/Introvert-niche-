# 01 — Male character (bald white figure): anatomy and construction

Reference = 576x1024. Every px value is given as **ref px → our px at 1080x1920 (x1.875)**. Body proportions are also given in **D = head diameter**, because the figure is drawn at different scales in different shots and D is the only stable unit.

Frames measured (t = seconds, frame = t*30+1):
v1 t4.0 (angry, pointing), v1 t1 (running), v1 t48.2 and t50 (bust close-ups); v2 t1 (front standing), v2 t5.5 (sitting on bed), v2 t12 (walking, knee bent), v2 t14 (sitting on couch), v2 t20 (side view at table), v2 t84.5 (standing, arm up); v3 t1 (walking with flowers), v3 t13.8 (front standing), v3 t26 (bar, red neon light), v3 t60 (sitting with phone).
Tools: a01work/rows.py (white run-lengths per row), fit.py (least-squares circle fit), bb.py (bounding box + head fit), vgrad.py (fill colour per height band).

Images:
- img/a01_poses_A.png: front standing (v2 t1), walking (v2 t12), side 3/4 (v3 t1), pointing (v1 t4), all at 3x
- img/a01_poses_B.png: sitting x2, side view at a table, standing next to her under red light
- img/a01_poses_C.png: running, standing with an arm up, front standing, sitting with a phone
- img/a01_v1_t4_male.png: 4x crop of the pointing pose
- img/a01_closeup_strip.png, img/a01_closeup_bust.png: bust close-ups
- img/a01_ours_t38_standing.png, img/a01_ours_t34_sitting.png: our current render
- **img/a01_verify_mock_vs_ref.png**: the pycairo recipe below (right) next to the reference v2 t1 (left) at the same scale. Proportions match within about 2 px.
- img/a01_mock_1080.png + img/a01_male_mock.py: the recipe rendered at 1080x1920 with D=120, plus its code

---

## 1. Headline numbers (standard wide shot)

| Quantity | Reference (ref px) | In D | Ours at 1080x1920 (D = 120) |
|---|---|---|---|
| Head diameter (white fill) | 52.8–66 (v3 t13.8: 52.8, v1 t4: 53.4, v2 t84.5: 57, v2 t1: 65.9) | 1 | **120 px** (6.25 % of H) |
| Head shape | perfect circle. Fit residual 0.37–0.48 px | — | `arc()` circle |
| Total figure height, head top to foot tip (white) | 208–260 px = **20.3–25.4 % of frame height** | **3.93 D** (3.93, 3.93, 3.94, 3.94, 4.05) | **472 px** (24.6 % H) |
| Outline thickness (black, outside the fill) | 3–3.5 px | **0.05 D** | **6 px** |
| Outline colour | near-black, ~(12,12,14) = `#0C0C0E` (core 0–4 where it crosses bright objects) | — | `#0B0B0D` |
| Fill colour | **(246,247,251) = `#F6F7FB`**, flat. The median is identical in all 7 wide shots | — | `#F6F7FB` |
| Limb width (arm = leg, white) | 14 px at D 52.8 · 17–18 px at D 66 | **0.27 D** | **32 px** (+6 px outline each side = 44 px stroke) |
| Torso width (white, front view) | ~20–22 px at D 66 | **0.33 D** | **40 px** |
| Torso width (pure side view) | 18 px at D 61 | 0.30 D (same as a limb) | 36 px |
| Neck | **none in wide shots.** The head sits straight on the torso with only the 3–4 px outline seam between them | 0 | 0 |
| Torso length (seam under head → bottom of torso) | 87 px at D 52.8 · 107 at D 66 | **1.62–1.65 D** | 194 px |
| Arm length (shoulder top → fingertip end) | 84 at D 52.8 · 103 at D 66 | **1.56–1.60 D**. Hanging hands end **level with or slightly below the torso bottom** | 190 px |
| Visible leg (torso bottom → foot tip) | 64 at D 52.8 · 82 at D 66 | **1.21–1.24 D** | 147 px |
| Shoulder block width (outer, just under the head) | 37 px at D 52.8 · 40 at D 66 | **0.61–0.70 D** | ~80 px |

Height split, top to bottom: head 1.00 D | torso 1.63 D | visible legs 1.23 D (plus about 0.07 D of seams/caps) = 3.93 D.
So the head is about **1/4 of the figure height**. This is a big-headed, short-legged "chibi stick" proportion. **The legs are SHORTER than the torso.**

---

## 2. Part by part

### Head
- A true circle in every wide shot. A least-squares fit on 4 shots gives a mean edge residual of 0.37–0.48 px (that is JPEG noise).
- **Flat fill, no shading** in wide shots. The luminance grid over the v2 t1 head is 244–254 everywhere except the facial features. No rim light, no gradient, no specular.
- It has a black outline of 0.05 D. Against the near-black background this outline **disappears into the background** (bg 15–16, outline 12–13). So the figure reads as a "white cut-out with dark separation lines" rather than "a white shape with a visible black border". The outline only shows where it crosses something brighter (red platform line, white limbs, the other character, a lit wall).
- It is bald: no hair, no ears, no nose.
- Face (front view, measured on v2 t1, D = 66):
  - Eyes are solid black dots ⌀ ≈ 0.11–0.12 D, centres at ±0.22 D, 0.07 D above the head centre.
  - The mouth is a single dark stroke, width ≈ 0.40 D, thickness ≈ 0.06 D, at +0.20 D below the centre.
  - Brows are short thick strokes: length ≈ 0.22 D, thickness ≈ 0.07 D, at −0.30 D, tilted for emotion.
  - In 3/4 view the whole face slides ~0.12 D toward the facing side (v1 t4, v3 t13.8).
- Facial ink is near-black (~#141416), the same as the outline.

### Neck / head-torso joint
- **There is no neck.** The torso's white starts 2–4 ref px below the head's white (v2 t1: head white ends at y 535 and the torso starts at 538; v3 t13.8: 583 → 588). That gap is just the head outline.
- The head is drawn ON TOP of the torso, so its outline cuts across the top of the shoulders.

### Torso
- A capsule (stadium) **only ~0.33 D wide**, barely fatter than a limb (0.27 D). It is NOT a wide chest.
- The rounded bottom end is clearly visible as a black "U" outline over the leg tops (v2 t1 y 636–646, v3 t13.8 y 670–675).
- The wide-looking "shoulders" come from the two arm roots merging with the torso top. Together they form a rounded block 0.61–0.70 D wide directly under the head. **There is NO outline between the arm root and the torso at the shoulder.** The dark V-shaped seam starts only at the armpit, where background shows between the arm and the torso.
- In side view the torso is the same width as a limb (18 ref px at D 61).
- Leaning poses rotate the torso capsule around the hip.

### Arms
- A round-capped tube of 0.27 D. Two segments of ~0.70 D each (centreline). The joint is a **round join**: the elbow is a smooth rounded corner with no seam or joint ball (v2 t14 elbow, v1 t4 pointing arm).
- **No hands, no fingers.** The arm simply ends in the round cap. When holding a phone/flowers the cap overlaps the prop.
- At rest the arms hang angled outward 8–13° from vertical (v2 t1: left 12.6°, right 8°). They are drawn **in front of the torso**, with full outlines along their length.

### Legs
- The same tube, 0.27 D wide. Thigh ≈ shin ≈ 0.68 D (centreline). The knee is a **round join**, a smooth rounded corner (v2 t20 knee crop: one continuous tube).
- **No feet / shoes.** The leg ends in a round cap. Standing foot tips sit 0.4–0.5 D apart (centre to centre). Hip roots are at ±0.10 D from the torso centre, so the legs almost touch at the top. **The far leg is half-hidden behind the near leg** and separated only by the near leg's black outline (v2 t1: the near leg shows 17 px of white, the far leg only 8–9).
- The legs start INSIDE the torso: the hip joint is ~0.25 D above the torso bottom, and the torso is drawn over them.

### Overlaps and depth
- **Far-side limbs are NOT darker or transparent.** Far leg fill (207–216) equals near leg fill (206–224) in the same frame. Every part uses the same `#F6F7FB` fill. Depth comes only from the 0.05 D black outline that the front part draws over the back part.
- Z-order observed (back → front): far leg, near leg, torso, arms (with the shoulder seam hidden), head, face.

### Lighting on the figure
- In wide shots the fill is flat white. A warm spotlight cone does NOT tint the white: the fill stays at 246–248, clipped. The cone only lifts the background and the outline (v2 t1: outline/gap pixels inside the cone are 35–55, which is why the outline seems to vanish on the lit side).
- Coloured practical light does tint it: under red neon (v3 t26) the fill becomes (243,232,236) ≈ 3–5 % pink.
- In some seated shots the lower legs darken with a vertical gradient: v2 t14 goes from 247 at the torso to 205–190 at the feet (×0.80); v2 t5.5 shins are 217 (×0.88). This is a scene darkening layer (floor-level gradient/vignette) composited OVER the character. It is not part of the character art.
- No cylinder/tube shading across a limb: a horizontal profile across a shin is flat (219–224 edge to edge).

### Contact with the floor
- **No drop shadow and no contact-shadow ellipse under the feet.** Background just beside the foot tips equals background 20 px away (v2 t1, v3 t13.8).
- The floor reflection starts directly at the foot tips (with the black outline line at the contact). It is a mirrored copy at ≈ 15–18 % brightness (45 L over a 10 L floor), fading over ~0.6 of the figure height. Details belong to the reflection/floor topic.

### Bust close-ups (v1 48–52 s)
- The construction changes: an **oval head**, a **neck**, and **shoulders**.
- **Head**: slightly tall ellipse. 236 x 255 ref px (t48.2) and 266 x ~284 (t50), so **height/width = 1.07–1.08**. Width = 41–46 % of frame width (236–266 ref px → 442–499 px).
- **Head shading (close-up only)**: base `#F6F7FB`. A soft crescent on the lower-left darkens it to 228 at the left edge (over ~0.12 D) and to 211–217 (`#D3D4D8`) at the chin (over the bottom ~0.4 D). The light comes from the upper right.
- **Outline**: ~1.5–2 ref px of near-black (the ratio to D drops to ~0.007; the outline is a fixed few px, not scaled).
- **Neck**: a rectangle 0.18 D wide x 0.11 D tall, flat white. A grey shadow strip on the right edge, value ~167 (`#A7A7AB`), ~2–3 ref px.
- **Shoulders**: a dome starting 0.6 D wide right under the neck and widening to ~1.34 D within 0.5 D, cut off by the frame or by a flat bottom edge.
  - Its fill has a radial gradient: centre 242 → edges 200–205 → bottom 226.
  - A thin grey **collar line**: a U-arc ~0.45 D wide, value ~165–170, 2–3 ref px.
- **Face in close-ups**: still dot eyes (no iris, no catchlight, no blush), thick arched brows, and a single mouth line.

---

## 3. Construction recipe (pycairo, 1080x1920, standard wide shot)

Unit: **D = 120 px**, the head white diameter. Any shot scale = change D only. The reference range is D = 99–124 px (figure height 20–25 % of H).
Constants: `OL = 0.05*D` (6 px), `LW = 0.27*D` (32 px), `TW = 0.33*D` (40 px), `FILL = #F6F7FB`, `OUT = #0B0B0D`.
Input: `cx`, `feet_y`. Then `top = feet_y - 3.93*D`.

1. **Anchor points**
   - Head centre `hc = (cx, top + D/2)`.
   - Torso top edge `seam = top + D + 0.6*OL`.
   - Torso centreline from `(cx, seam + TW/2)` to `(cx, seam + 1.60*D - TW/2)`. Rotate it around the hip for leaning.
   - Hip joints `(cx ± 0.10*D, seam + 1.35*D)`.
   - Shoulder roots `(cx ± 0.18*D, seam + LW/2)`.
2. **Legs** (far leg first, then near).
   - Each leg is a polyline hip → knee (0.68 D) → foot (0.67 D).
   - Stroke it with `LINE_CAP_ROUND` and `LINE_JOIN_ROUND`: first `OUT` at width `LW + 2*OL`, then `FILL` at width `LW`.
   - Rest angles: ±4° outward.
3. **Torso**: the same two-pass round-cap stroke along its centreline. Outline pass width `TW + 2*OL`, then fill pass width `TW`.
4. **Arms** (far arm first, then near arm).
   - Polyline shoulder → elbow (0.71 D) → cap end (0.69 D). Same two-pass stroke at `LW`.
   - Rest: 12° and 8° outward from vertical.
5. **Shoulder patch**: stroke a `FILL` line of width `LW` (round caps) from the left shoulder root to the right one, with no outline. This erases the arm outlines where the arms join the torso, so the dark seam only appears from the armpit down.
   - Skip the patch for an arm that crosses in front of the body (pointing, hugging). In that case the arm keeps its outline over the torso, as in v1 t4.
6. **Head**: `arc(hc, D/2)`, then `stroke_preserve` with `OUT` at width `2*OL`, then `fill` with `FILL`. Drawn after the body, so its outline cuts the shoulder top.
7. **Face**, all in `#141416`. Offset x by ±0.12 D in 3/4 view.
   - Eyes: filled circles r = 0.06 D at (±0.22 D, −0.07 D).
   - Brows: round-cap strokes, length 0.22 D, width 0.07 D, at y −0.30 D. Rotate ±15–25° for emotion.
   - Mouth: a stroke 0.40 D wide, width 0.06 D, at +0.20 D. Curve it for emotion.
8. **No shading, no gradient, no rim, no shoes, no hands, no hair, no badge, no drop shadow.** Scene light and floor darkening are composited by the set/comp layers on top.
9. **Bust close-up variant**:
   - Head ellipse: rx = 0.5 D, ry = 0.54 D, D ≈ 470 px.
   - Lower-left shading: radial gradient from #F6F7FB to #D3D4D8 over the bottom-left 40 %.
   - Neck: rect 0.18 D x 0.11 D with a #A7A7AB 3 px right-edge strip.
   - Shoulder dome: 0.6 D → 1.34 D wide, with a radial gradient 242 → 202.
   - Collar arc: #A8A8AC, 4 px.
   - Outline: 3–4 px only.

Verification: a01_verify_mock_vs_ref.png puts this recipe (script img/a01_male_mock.py, D = 66 at reference scale) next to v2 t1. Head size and position, shoulder block, torso U-bottom, arm length (cap just below the crotch line), half-hidden far leg and total height (3.86–3.93 D) all line up within about 2 px.

---

## GAP vs OUR VIDEO + EXACT FIXES

Measured on ep01_mix.mp4 at t = 38 s (standing, arms up) and 34.5 s (sitting), plus the close-ups at ~27–30 s. Code in production/engine.py (`Char`). Note: the rendered video shows hair, shoes and shading that the current `engine.py` text partly lacks, so fix both the code and any older drawing path used for ep01.

| # | Ours now | Reference | Fix |
|---|---|---|---|
| 1 | **Proportions**: head ≈ 130 px over a ~620 px figure, **≈ 4.8 D tall**. Long thin torso tube (50 px ≈ 0.38 D, ~1.9 D long) and very long legs (220 px ≈ 1.7 D visible). In code: T=116, UA+FA=116, TH+SH=142, R=44 (D=88), so torso 1.32 D, arm 1.32 D, leg 1.61 D | 3.93 D: torso 1.63 D, visible leg 1.23 D, arm 1.58 D | Re-derive all lengths from D. With `R = 44*s` (D = 88 s): T (hip→shoulder) = **1.35 D = 119 s**; UA = 0.71 D = **62 s**; FA = 0.69 D = **61 s**; TH = 0.68 D = **60 s**; SH = 0.67 D = **59 s**. Put the hip 0.25 D inside the torso bottom. Check figure height = 3.93 D (346 s px) |
| 2 | **Neck gap** 14 s between shoulder and head, plus the head centre offset (14+44) s | No neck. Head white ends 0.05 D above the torso white | `head = sh + V(..., R + 0.5*OL)` so the head bottom touches the torso top. Delete `neck` |
| 3 | **No dark outline.** The edge is a light grey-blue rim (~197 L) with an inner gradient. The figure looks like a soft 3D toy, not a crisp cut-out | 0.05 D near-black outline (`#0B0B0D`) on every part, flat `#F6F7FB` fill | `OUT = '#0B0B0D'`, `OUTW = 0.05*D = 4.4*s` (already 4.6 in code; keep it and make sure the render path actually uses it). Fill colour `BODY = '#F6F7FB'` |
| 4 | **Tube shading** across limbs and torso (245 on the light side → 197 on the shadow side), plus soft gradients | Flat fill, zero shading in wide shots | Remove every gradient/shade pass on the body in wide shots. Keep shading only for the bust close-up variant (section 3, step 9) |
| 5 | **Far limbs** drawn as translucent grey ghosts (`BODY_FAR '#DCDCE0'`, the far arm in t38 is ~35 % opacity) | Far limbs are the same white, fully opaque; separation comes from the front part's outline | `BODY_FAR = BODY`, alpha 1. Keep the back-to-front order |
| 6 | **Navy hair cap** on him | Bald | Remove the hair for 'him'. The male identity is the plain white circle |
| 7 | **Navy shoe nubs** on the feet | No feet; the leg ends in a round cap | Delete shoes. The leg polyline ends with `LINE_CAP_ROUND` |
| 8 | Amber chest badge / pocket square | None on the male figure | Remove (keep amber only for UI/props) |
| 9 | Limb width 22 s = 0.25 D; torso 30 s = 0.34 D | 0.27 D / 0.33 D | `LIMB_W = 0.27*D = 23.8 s`; `TORSO_W = 0.33*D = 29 s`. Remove the 0.86 hip taper: it should be a plain capsule |
| 10 | Arm outlines cross the shoulder line, or the shoulders are rounded separately | Arm roots merge into the torso top with no seam; seam only from the armpit down | After drawing the arms, stroke a FILL-only line of width LW between the two shoulder roots (`sh ± 0.18 D`), unless an arm crosses in front of the body |
| 11 | Draw order in code: far leg, **far arm**, near leg, torso, **head**, near arm | Head is on top of everything except arms that are raised in front of the face | Order: far leg → near leg → torso → far arm → near arm → shoulder patch → head → face. Draw a raised near-arm after the head only when it crosses in front of the face |
| 12 | Close-up bust: navy shirt, hair, brown iris eyes with catchlights, pink blush | White bust (oval head 1.07–1.08 tall, neck 0.18 D, shoulder dome with soft radial shading and a grey collar arc), black dot eyes, no blush | Implement the bust variant from section 3, step 9. Use the same dot-eye face as wide shots, scaled. No iris, catchlight or blush on him |
| 13 | Contact glow / soft ellipse under the feet in some shots | No contact shadow at all; the reflection starts right at the foot tips | Remove the contact-shadow ellipse under the feet. Let the floor reflection pass handle grounding |
| 14 | Figure scale in wide shots: him at t38 ≈ 620 px = 32 % H | 20–25 % H (D = 99–124 px) | For 2-shot and standing wide shots use D ≈ 110–120 px (s ≈ 1.25–1.36 with R = 44 s) |
