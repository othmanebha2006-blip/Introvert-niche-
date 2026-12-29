# Character drawing style: measured spec

Code: `notes/face.js` (functions + options). Demo page: `work5/face.html?s=adult|child|duo|cry|glasses|sweep|body|calH`.
Source of truth for every number: 576x1024 frames, resampled into head units and read off a grid.

## 0. Units
- **Head unit (hu)**: W = temple outline to temple outline (centre lines) = **1000 hu**. Origin = midpoint between the eyes, y down.
- Every character is ONE rig. Iris spacing is 459 hu in all of them; expression, hair, jaw length and neck width change.
- px in 1080x1920 = hu x W/1000. Standard close-up **W = 645 px → 1 hu = 0.645 px** (source frame v2:2150, W = 343.8 source px).
- Other W seen (1080 space): extreme close-up 645-670, 25-year-old 585, grin with box 529, long-hair mother 484, child bust 460, old man in door 412, bench full body 272, figure from the back ~190-270.
- Accuracy (line-art overlay on 3 frames, `work5/ov.png`): head outline, eyes, nose and mouth mostly within about 10 hu; brows, ears, hair outline and long-hair lower face up to about 25 hu. Hands and full bodies were compared by eye only. Colours are medians after video compression, ±3 per channel, and vignette darkens some.

| hu | 10 | 13 | 18 | 27 | 36 | 88 | 165 | 460 | 690 | 1000 |
|---|---|---|---|---|---|---|---|---|---|---|
| px @645 | 6 | 8 | 12 | 17 | 23 | 57 | 106 | 297 | 445 | 645 |

## 1. Head, ears, neck, shoulders
**Paint order (this creates the look):** neck → body → back hair → ears → head fill → head stroke → *clip to head path* → light/shadow planes → sockets → nose ridge → eyes → brows → nose → mouth → stubble → front hair → drops → glasses.
The planes are painted AFTER the stroke, clipped to the head path. They cover the inner half of the stroke, so the outline is ~32 hu where untouched (left temple, chin) and ~18 hu where a plane reaches the edge (left cheek, right jaw), with small sharp notches at the change. Keep this.

**Head path, right half (mirror for left), child jaw = 690**
`(0,-740) C(300,-740 498,-510 502,-90) C(503,40 478,140 445,215) Q(412,285 374,332) L(357,362) C(318,520 205,688 0,690)`
- widest at y -90…0 (±502); ±445 at ear bottom (y 215); **jaw kink** at (374,332)→(357,362); ±262 at y 550; chin is a round U.
- Bald skull top -745; under hair the skull does not show.

**Lower-face stretch (ageing control):** everything under y = 100 is scaled so the chin lands on `jaw`:
`y' = 100 + (y-100)*k + 45*(k-1)*sin(pi*(y-100)/590)`, `k = (jaw-100)/590`. Eyes, sockets, ears and brows do NOT stretch.

| age | jaw (chin y) | neck half width | chin→neckline | px @645: jaw / neck width |
|---|---|---|---|---|
| child 7 | 690 | 165 | 435 | 445 / 213 |
| 15 | 760 | 180 | 440 | 490 / 232 |
| 25 man | 880 | 245 | 445 | 568 / 316 |
| mother | 890 | 180 | 480 | 574 / 232 |
| old | 940-990 | 180-190 | 510 | 606-639 / 239 |

**Ears** (big, low, always both visible, right one is fully shadow colour): left ear `(-470,-120) C(-520,-190 -600,-190 -642,-110) C(-692,-10 -672,150 -632,226) C(-588,312 -510,308 -440,235)`, stroke 27. Inner hole `(-512,-66) C(-560,-105 -606,-80 -614,-10) Q(-616,55 -592,98) L(-512,166)` in s2, no outline, straight vertical edge against the head. Scale 1.03, old 1.13.

**Neck:** straight-sided tube, very long, stroke 30. Under-chin shadow = one polygon, lower edge from (-nw, jaw+108) via (-20, jaw+225) to (+nw, jaw+350): it falls down to the right. Two tendon lines, 13 wide: (-70,jaw+188)→(-34,NB-30), (66,jaw+252)→(40,NB-30), x scaled by nw/165. NB = neckline y.

**Shoulders:** no arms on busts, a bell shape: ±(nw+35) at NB-30, ±430 at NB+70 (control), ±600 at NB+640, ±700 far down. Stroke 30. Adult x1.10.

**Lines**

| line | hu | px @645 | colour |
|---|---|---|---|
| head, hair, body, neck | 30-36 | 19-23 | `#171013` |
| ears, collar | 26-28 | 17-18 | `#171013` |
| hand outline (38 hand units) | 23 | 15 | `#171013` |
| mouth line | 20 | 13 | `#171013` |
| nose, lower eye rim | 17-18 | 11-12 | `#1a0e0e` |
| lips, tears, chin crease, crease over eye, bags, folds, lashes | 12-14 | 8-9 | `#1a0e0e` |
| hair strands | 9-11 | 6-7 | hair line colour |
| stubble | 9 | 6 | `#171013` |

All lines: round caps, round joins, constant width, near-black with a red-violet tint, never pure black. Outer : inner is about 2.5 : 1.

## 2. Eyes
**The right eye is the left eye TRANSLATED by +460, not mirrored.** Same for the socket (+476). Brows and lashes are mirrored.

Left eye white, for openness `o` (`wt=-113*o`, `wb=28+85*o^0.85`):
`(-392,0) C(-345,.72wt -275,wt -215,wt) C(-165,wt -128,.8wt -103,.62wt) L(-78,-4) C(-112,.6wb -165,wb -232,wb) C(-300,wb -360,.6wb -392,0)`; width 314, inner top corner is a small angle. Fill `#f9f7f8`.

| state | o | white top / bottom | lid top | iris radius |
|---|---|---|---|---|
| sleepy / crying | 0.35-0.38 | -40 / +45 | -82 | 88 |
| normal | 0.68 | -75 / +90 | -138 | 88-92 |
| terrified | 1.0 | -113 / +113 | -187 | 66 |
| shock (small pupil) | 1.0 | same | same | 55-57 |

- Upper lid: solid black crescent, thickness `|1.44*wt - 27 - wt|` = 42 (sleepy) to 74 (wide), with pointed tips past the white: outer (-434,20), inner (-44,-6).
- Lower rim 17 wide following the white + 8.
- Iris `#49413f` flat grey for everybody, no ring. Pupil `#0d0809`, r = 0.68R - 17 (44 at R 88, 28 at R 66). One highlight `#fdfbfb`, r = 0.255R, offset (-23,-26) from the centre, always upper left.
- Iris rest centre x -222 / +238, y -3. Range ±62 x, ±42 y, clipped by the white. In the normal state the lid covers the top of the iris.
- Crease above the eye: arc 13 wide, 90 above the lid top, ends 45-55 lower. Follows the lid when blinking.
- Closed: one heavy, nearly straight stroke (-430,20)→(-44,-2), ~22 thick, the outer end lower; crease stays.
- Lashes (women only): 2 straight strokes, 14 wide: (-446,-158)→(-385,-98), (-462,-46)→(-404,4) at o=1.
- Bloodshot (villain only): 4 zigzags, 11 wide, `#6b2426`, entering from the corners.

**Sockets, the signature.** Three flat layers, no blur, on children too:
1. Socket blob s1: left x -461…-42, y -217…+260, rounded, straight cut on the nose side.
2. Bag crescent s2. Left thin: outer bottom 193, inner edge 146. Right heavier: bottom 229, inner edge 143. Tapers to points at the outer corners.
3. Bag wrinkles from about 25 up, or when tired: row 1 from (-392,214) through y 268 to (-80,211); row 2 60 lower and 72 narrower; 12 wide.

**Brows:** filled crescents, thin outer tail, thickest in the middle (20-45), blunt inner end r 8. Neutral: outer (±396,-208), inner (±68,-292), peak about -328. Wide-open adds about -30. Worried: inner -30…-45. Angry: inner +95…110, outer -55…-70, plus two vertical lines (-34,-215)→(-26,-140), (46,-212)→(38,-112).

## 3. Nose, mouth, marks (y values are before the stretch)
- **Nose** (18 wide, moves down with the stretch, not scaled): `(-106,203) C(-142,238 -134,284 -96,279) Q(-80,278 -68,265) C(-38,300 36,300 62,264) Q(76,280 96,277) C(132,270 126,226 98,202)`. Two filled half-moon nostrils at x -78…-17 and 12…76, y 238-258. No bridge line: the bridge is the light plane + shadow plane.
- **Nose-to-mouth folds**, 12 wide, on children too: (±136,264)→(±210,340)→(±210,490). Grin: they swing out to (±333,470).
- **Closed mouth**, centre y 455: line ±170, 20 wide; upper lip cupid bow top -43, notch -22; lower lip bottom about +48; fill = grey lip colour (never pink). Closed smile: corners +22 wider and 46 higher. Sad: corners 30 lower.
- **Chin crease** at y 558, x ±72, 14 wide.
- **Talk**: black lozenge `#150e11`, x ±183, y -40…+43 at rest to +150 open, 8 white cells `#fbf9f9` 26-46 high tapering at both ends, 7 hu black gaps.
- **Grin**: half width 272 (+12 stroke), corners at -60, upper edge sags to +6, bottom +114 (open +214); 8 teeth ~58 wide, 42 high, hugging the upper edge. Tongue arc `#4d2c30` only when very open.
- **Crying / shouting**: half width 162, almost flat top, U-shaped bottom +70…+160, teeth at the top only.
- **Tears**: vertical ruler shape: square top 40 wide just under the eye, 53 at 62 % of the length, pointed end; length 300-380 (px 190-245); `#fbf9fa`, outline 13. x -240 and +222. First tear = 72 bead.
- **Sweat**: beads 72 high, 38 wide, outline 12, fill `#fbf8f8` (aqua `#a5efe6` for thrown drops). Spots: (338,-205) (42,-200) (372,-292) (98,-185) (214,205).
- **Stubble** (25+): 25 single vertical ticks, 31 long, 9 wide, leaning ±4, denser on the shadow side, clipped to the jaw.
- **Forehead lines**: y -425, then -82 each, half width 330 then -42 each, 11 wide.
- **Sunken cheeks** (old): 5-point polygon in s3 on each side, x ±(234…445), y 238…448.
- **Moustache**: x ±462, top at nose + 28, tips 262 lower, outline 23, one inner line per side. **Beard**: two-pronged flat shape under a straight-cut chin.

## 4. Light and shade
Light = upper LEFT, always, whatever the scene. Flat polygons with straight edges. No gradients or blur on the character; softness comes only from the full-frame light and vignette.

| plane | polygon | colour |
|---|---|---|
| forehead light | (-108,-548) (-148,-385) (-290,-322) (-456,-205) (-438,-330) (-452,-440) (-300,-512) | hi |
| left cheek light | (-478,154) (-318,214) (-206,350) (-335,384) → edge | hi |
| nose ridge | (-42,-122) (16,-118) (28,188) (2,226) (-45,200) | hi |
| chin light | (-98,600) (72,591) (28,674) (-58,676) | hi |
| right temple | (385,-540) (292,-310) (402,-168) (402,164) (442,206) → edge | s1 |
| right side strip | (418,-560) (402,-150) (440,-40) (443,92) (480,160) → edge | s3 |
| right jaw | (434,240) (372,306) (304,352) (226,480) (62,692) → edge | s1 |
| nose shadow | (14,-70) (25,190) (40,262) (104,262) (118,228) (92,150) (80,-60) | s1 |
| under chin | see neck | s3 |

| skin | base | hi | s1 | s2 | s3 | lip |
|---|---|---|---|---|---|---|
| pale (v2) | `#f4e2cb` | `#f8f6f6` | `#b0a093` | `#7d6c61` | `#918077` | `#8f8179` |
| wan (v3) | `#d6c5b4` | `#f8f0df` | `#93857b` | `#564748` | `#6e6058` | `#6a6061` |
| tan (v1) | `#c1a48a` | `#edcdb4` | `#866b5e` | `#4b3a37` | `#614f48` | `#62514f` |
| orange tan (v2 joke; estimated by eye) | `#d9722e` | `#f59c4c` | `#a34e1d` | `#5e2c12` | `#7c3b15` | `#7a3b1e` |
| brown (NEW, not in the videos) | `#8f6548` | `#bd8d68` | `#5f4234` | `#33241f` | `#432f27` | `#4d3431` |

New tones: s1 ≈ base x 0.68-0.72, s2 ≈ base x 0.40-0.50, s3 ≈ base x 0.50-0.60. Shadows go grey-violet, not orange.

Clothes shadow: right-hand zigzag strip (205,NB-60) (385,NB+310) (250,NB+735) (380,NB+1150) → edge, `rgba(12,2,14,.38)` on colour; on white cloth pale blue `rgba(70,105,150,.24)`.

## 5. Hair and clothes
| hair | shape (hu) | strands |
|---|---|---|
| buzz (child, 15) | cap top -738; angular hairline (-445,-398) (-335,-520) (-100,-580) (138,-575) (338,-500) (436,-388) | ~34 short slanted ticks + a slightly lighter patch |
| swoop (adult "you", v2 boy) | top -856; parting peak (-216,-608), sweeps down to (462,-388) | 2 long parallel curves, upper right |
| long | top -912, half width 582; centre part peak (4,-610); front curtains end in points (±535,150) over the ears; back mass ±690 down to a zigzag hem at 1390-1535 | 8 radiating + 8 vertical |
| bun | same curtains, half width 540, top -886; bun x ±215, top -1106 | 8 radiating |
| bald | grey temple wedges x 424…500, y -405…-112 | none |
| NEW: fringe, curly, beanie | same construction, not in the videos | 5 curves / small open rings / ribs |

Colours fill / strand: black `#211c21`/`#5b5259`, dark brown `#332828`/`#61565c`, brown `#935b2b`/`#5b4048`, grey `#85807c`/`#574c56`, silver (moustache) `#aeaaa7`/`#6d666b`, white `#eeebe4`/`#8d868a`. Ginger and blond in the code are new. Hair has no big shadow shape, only strands. Hats do have a dark right-hand polygon.

Clothes: (a) **flat collar**: two parallelograms per neck, (±225,NB-62) (±325,NB+75) (±74,NB+292) (±6,NB+172), outline 26, cream `#d3cda6`/`#ded5c0`; (b) **crew neck**: rim 62 thick in a darker tone, WITHOUT outline; (c) **jacket**: centre line 13 + short toggles. Optional chest stripes 80 high at NB+590, +930, +1270. Folds: only 3 short, nearly vertical lines, 12 wide, low on the chest (NB+790…1100).
Colours seen: green `#4f6449`, coral `#c05640`, blue `#3a558c`, plum `#4c4450`, black `#1f1f22`, white `#e9e7ea`, pink, yellow, purple.

Glasses: sunglasses = yellow frame `#f2cf2c`, 40 thick, no black outline, lens `#1c1e28`, 2 slanted grey-white bars. Round glasses = black, 40 thick.

## 6. Hands, arms, bodies
**Hand** (own unit: palm ≈ 590 wide; scale to head: **1000 hand units = 0.60 W**). Drawn like a mitten: separate finger capsules behind a palm disc, thumb on top.
- Fingers: parallel-sided capsules, 122-146 wide, round tips; tips at y -690, -790, -752, -632 (index → little). **Two outer fingers completely in s1.** Outline 38.
- Nails: small house/arch shape 66 x 86, outline 13, slightly lighter than skin.
- Palm: domed top edge (-256,-262) Q(40,-410) (334,-282), round bottom at y ~330; closed outline, so the wrist reads as a separate piece.
- Marks: one crease arc (-148,-54)→(242,-40) and 3 short ticks above it, 16 wide. Shadow strip on the right edge.
- Thumb: banana capsule 146 wide from (-430,-385) to (-190,95), overlapping the palm.
- Poses: open; grip (fingers ~35 % shorter, in front of the object); point (index tip -1000, others stubs, no nails).

**Arm:** straight tube, 420 units wide (~0.25 W), parallel sides, no elbow, shadow strip on the right. Sleeve is slightly wider than the arm, concave cuff, outline 38. It has no shoulder: it starts off-screen or behind the body. Draw the arm after the body.

**Full body (long coat):** head 1370 hu high; coat hem about 3700 hu below the head centre on the silhouette, 1880 on the woman from the back. Overall figure = 2.7 heads (back-view woman) to about 4.5 heads (menacing silhouette).
- Seated: thighs = one horizontal bar ±1000 wide, 350 high; shins = two vertical tubes 330 wide; shoes 860 long.
- **Back view**: head oval ±500, ears poke out behind the hair, hair ticks slanted in loose groups, coat ±490…510, arms are thin crescents behind the coat with a small round hand, legs two rectangles 300 wide, flat dark shoes. Walking = one leg shorter by ~190.
- **Silhouette**: single flat `#120d12`, no outline; head ±510, neck ±195 x 160, shoulders sloping from ±420, coat hem ±925, arms = 285-wide capsules with a visible notch at the shoulder; eyes only: white almonds 210 x 72 with a pupil, or red with a glow.

## 7. Age differences
| | child 7 | 15 | 25 | old |
|---|---|---|---|---|
| jaw | 690 | ~760 | 880 | 940-990 |
| neck | thin | thin | thick | thin, longer |
| hair | buzz or swoop | same as child | swoop | grey, bun / bald / cap |
| bags | socket + crescent | + 0-1 wrinkle rows | + 2 rows | + 2 rows |
| extra | striped crew neck | collar | stubble, collar | forehead lines, sunken cheeks, moustache, ears x1.13 |

Eyes stay the same size at every age. The child is not cute: same grey sockets and folds, just a short jaw. In a two-shot the child's W is 80-85 % of the adult's and the head sits lower.

## 8. Finish
- **Grain: practically none.** High-frequency luminance noise in flat areas 0.2-0.6 / 255 (1.1 on brick), frame-to-frame 0.1-0.8. Use ≤ 0.012, or skip it. No paper texture, no line boil visible in stills.
- **Vignette: strong**, over characters too. Dark scenes, brightness relative to centre: top corners 0.65-0.70, left edge at mid height ~1.0, bottom corners 0.20-0.35. Centre about (540, 820). Sunny scenes about half. Implemented in `finishFrame` as a multiply radial, stops 0 / .42:0 / .62:.14 / .78:.42 / .96:.80.
- **Light:** one large soft warm or cool radial behind the head, on the background; multi-colour in some night scenes.
- **Blur:** none on characters. Caption shadow and lamps/glows only.

## 9. Code: how to use
```js
drawFace(ctx,{x:540,y:880,W:600,age:'adult',skin:'tan',hair:'fringe',hairColor:'darkbrown',
  blink:0,look:[.35,0],wide:.68,mouth:'talk',open:.3,brow:[-10,0],bags:2,stubble:true,tears:0,
  clothes:{type:'collar',color:'#4f6449',trim:'#d3cda6'}});
drawArm(ctx,{from:[950,1950],to:[905,1390],W:430,skin:'brown',sleeve:'#6b4a5a',pose:'point'});
finishFrame(ctx,1080,1920,{vignette:1});
```
- Fear: `wide:1, iris:66, sweat:4, brow:[-15,-10]`. Shock: `wide:.95, iris:57`. Crying: `wide:.38, mouth:'cry', tears:1`. Anger: `brow:[95,-70]`. Villain: `wide:1, iris:55, bloodshot:true, brow:[110,-55]`.
- Blink: animate `blink` 0→1→0. Talking: animate `open` 0↔.6 with `mouth:'talk'`. Breathing: `bob` ±6. These timings/ranges are suggestions, motion was not measured here.
- The `cal*` scenes in the demo copy the source poses to check the numbers. They are test patterns: do not publish them. Use new combinations (fringe, curly, beanie, brown skin, new clothes colours) for the real cast.

Known differences: sunglasses are slightly narrower than the source; the police cap, bow tie, necklace, tie and shoes are not implemented; the old-man cap is replaced by a beanie.
