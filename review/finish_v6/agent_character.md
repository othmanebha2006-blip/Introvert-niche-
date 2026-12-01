# Character rendering finish: reference vs our rig.py

Sources measured: V1 f390 (blue #9 and red player, large, D≈195 px), V3 f315 (white #7, D≈144 px), ref3 f568 (Rooney, D≈154 px), plus V3 f670 and f825 viewed for facing. Our side: `production/football/rig.py`, rendered directly at scale 1 (R=100, so D=200 px at 1080 wide), and the video frame at 25.9 s.

**Units.** `D` is the head's OUTER diameter, outline included. All ratios are in D. Three columns are given:
- px@576: the V3-315-sized character (D=144).
- px@1080: the same character ×1.875 (D=270).
- rig@R100: the value to put in rig.py, whose head has R=100 and D=200.

**Tags.** [V] means measured with numpy on two or more characters and agreeing. [V1] means measured on one character. [G] means a visual judgement or guess.

## Visual evidence (all files in this folder)
- `cmp_head_ref_ours_proposed.png`: the reference head (V3 f315, 4x) next to OURS now and the PROPOSED prototype, all at the same D.
- `cmp_body_ref_ours_proposed.png`: the reference V1 f390 body next to OURS and PROPOSED, aligned on head top. The red lines mark head top, head bottom, shirt bottom, shorts bottom and sole.
- Reference crops:
  - `ref_head_4x.png`, `ref_v1_390_redhead.png`, `ref_v3_315_eyes8x.png`, `ref3_568_eyes6x.png`
  - `ref_ear_hair_zoom.png`, `ref_v1_390_torso4x.png`, `ref_v1_390_feet4x.png`
  - `ref_v1_390_blue.png`, `ref_v3_315.png`, `ref3_568.png`, `ref_facing_check.png`
- Our crops are in `ours/`. The prototype code is in `proto/` (`patch.py` plus a patched copy `rig_proto.py`; run `compare.py <scratchpad>`). `tools/` holds the measuring scripts.

## 1. Head
| item | reference | px@576 / px@1080 | rig@R100 | ours now | tag |
|---|---|---|---|---|---|
| shape | perfect circle. Inner-edge circle fit rms 0.27 px; ellipse w/h 1.006-1.008 on 4 heads; no chin, no flattening | - | keep 1.0 | 1.0 | V |
| head outline | 0.043-0.047 D, pure black (L 5-20) | 6.2 / 11.6 | **8.6** | 6 (0.030 D) | V |
| fill | neutral grey radial ramp (R=G=B), no blue tint | - | see formula | flat (226,228,234) plus blurred white blob | V |
| ear outline | ≈0.031 D (about 0.7 of the head outline) | 4.5 / 8.4 | **6** | 4.5 | V1 |

**Head shading formula** [V], fitted on 4 heads (rms 1.3 grey levels, the same parameters every time):
- Let `r_in` be the inner radius and `p` the position relative to the head centre, in units of `r_in`.
- `L = 255 - 72 * max(0, |p - (-0.30, -0.35)| - 0.80)`
- Results: L=255 over the upper-left two-thirds; about 213 at the bottom rim; 207 at the lower-right rim; 255 at the left rim; about 225 at the right rim at mid-height.
- The ramp is smooth with no banding. The values are 0..48 levels below white.
- Ours only reaches about 233 at the bottom, so it is about half as strong.

## 2. Face
Offsets are from the head centre. `+x` means toward the side the character faces.

| item | reference | rig@R100 | ours now | tag |
|---|---|---|---|---|
| face turn | 3/4 shots: all features shifted +0.10 D (+15 px@576). Frontal shots: 0 (Juve player, V3 825) | FACE_DX 0 or ±20 | 0 always | V (2 chars) |
| eye centres | ±0.145 D from face-mid (spacing 0.29 D); dy −0.015 D | ±29, ey −3 | ±34, +4 | V |
| eye size | w 0.11 D × h 0.15 D (16×21 @576); vertical oval | rx 11, ry 14.5 | rx 15, ry 19 (35% too big) | V |
| eye outline | ≈0.023 D | 4.2 | 4 | V1 |
| pupil | black vertical ellipse, about 0.62 of eye width × 0.65 of eye height. Pushed to the gaze side so it TOUCHES the rim, leaving a white crescent on the other side | prx 6.8, pry 9.5, offset (rx−prx−1.5)·gaze | round, r 9, centred | V1 + visual |
| eye highlight | white dot, about 0.022 D, at the pupil's upper-left | r 2.3 | r 3 | V1 |
| brows | hair-coloured, uniform thickness 0.042 D, round caps, slight arch. Length 0.166 D. Centre 0.157 D above head centre (about 20 px@576 above the eye) | L 33, t 8.4 uniform, by = ey − 28 | tapered 10→5, L 34 | V |
| nose | small grey chevron ">" (about (147,147,147)), stroke ≈0.017 D, box 0.05×0.07 D, at face-mid +0.03 D, dy +0.05 D | grey 150, w 3.4, at (+5, +10) | arc "c", grey 110, at (+6, +27) | V |
| mouth (line) | black, w 0.16 D, thickness ≈0.028 D, round caps, **dy +0.18 D** | ±16, w 5.5, my = cy + 36 | ±14, w 5, **my = cy + 56 (too low)** | V |
| blush | pale pink ellipses, peak colour (251,224,233) on white. At face-mid ±0.22 D, dy +0.08 D (just under and outside the eyes). About 0.12×0.06 D, edge slightly soft | ±44, cy + 16, 24×12, (255,150,170,α≈85-110), blur 2.2 | ±52, cy + 37, 34×14, α120, blur 4 (too big, low, blurry) | V |
| ears | plain filled D-shape with no inner line. Centre dy +0.055 D; protrudes ≈0.06 D past the outline; height ≈0.16 D. Fill is per-character skin: (206,169,139) tan, (235,209,190) light | ellipse ±14 × (−6..+28) at r−2 | has a darker inner arc; centre +17 | V1 |
| hair | hugs the skull (no volume for crop styles) with a black outline the same as the head. Black (27,26,31) / (21,21,23); brown (43,33,23) | - | ok | V |
| hair highlight | FLAT grey bar (134,134,136) on black hair, i.e. hair + 47% toward white. Opaque, rounded ends, thickness ≈0.046 D, length ≈0.32 D, along the top-left of the hair | width 9, colour = mix(hair, white, 0.47) | white α200, width 6 | V1 |

## 3. Body
Measured on V1-blue, V3-315 and Rooney. All three agree within ±0.02 D.

| item | reference | rig@R100 | ours now | tag |
|---|---|---|---|---|
| neck | none. The shirt top is hidden behind the head; sleeves start ≈0.06 D below head bottom | keep | ok | V |
| head bottom → shirt bottom | 0.74-0.77 D | 150 | 150 ✓ | V |
| shorts (outer height) | 0.14-0.16 D; as wide as the torso; white; centre notch line on the lower half | y 4..34 from hip, outline 6.6 | 6..26 (0.11 D) | V |
| shorts bottom → sole | **0.71-0.72 D** | THIGH 85 + SHIN 85 | 102 + 104 (0.94 D: legs 30% too long) | V |
| total height (head top → sole, hugging hair) | 2.59-2.61 D | ≈520 | 559 (2.80 D) | V |
| torso width (outer) | 0.355-0.37 D. Rounded-corner rectangle (corner radius ≈0.045 D) | SHIRT_W 69, corner radius 9 | 82 (0.43 D outer), square corners | V |
| body outlines (shirt, sleeves, shorts) | 0.031-0.036 D | **6.6** | 4-4.5 | V |
| limb stroke | 0.031 D | 6 | 6 ✓ | V |
| shirt fill | FLAT base colour. One hard-edged shade band on the screen-right **25%** of the torso interior, colour = **0.85 × base**. Examples: (47,112,216)→(39,93,184); white 255→216; (218,40,28)→(186,34,24). No gradient | band from SHIRT_W·0.25; 0.85 | band from SHIRT_W·0.14 (36%), ×0.78 | V |
| sleeves | outlined rectangles with square ends, about 0.15 D wide × 0.20 D long, angled to follow the upper arm; **both sleeves base colour** | width 32 (no taper), length 42 | 34→26 wide, length 36; right sleeve shade colour | V (colour) / G (size) |
| hands | black dots, 0.08-0.10 D | r 9-10 | r 11 | V1 |
| socks | tube in kit colour (or black) with a black outline ≈3.5 px@576. Outer width 0.083-0.09 D. Covers the shin from about 15-20% below the knee down to the shoe | 17 outer / 10 inner, from 0.20·shin | football: all-black 24 from 0.52·shin; basketball: 20/13 from 0.62 | V |
| shoes | black, length ≈0.12 D, height ≈0.09-0.11 D. Toes point OUTWARD (left foot left, right foot right) in front stance; faint grey sole line | about 26×18 | 40×20, both point the facing direction | V1 + visual |
| floor shadow | flat ellipse, w ≈0.9 D, h 0.11 D. Core L 210 on white (black at α≈0.18 = 46/255). Edges almost hard (≈2 px@576) | 180×22, α46, blur σ1.5 | 160×26, α40, blur 6 | V |

## 4. Edges and anti-aliasing
- The reference has 1 intermediate pixel per edge at 576, which is about 1.9 px at 1080.
- Ours (SS=2 + LANCZOS) has 1 px at 1080, so it is about 2x crisper.
- The softness is partly TikTok compression [G]. Optional fixes: `GaussianBlur(0.6)` on each character sprite at 1080, or SS=3.

## 5. Prioritised changes (prototype verified visually in `cmp_*_proposed.png`)
1. **Leg length**: THIGH 102→85, SHIN 104→85. Shorts from 6..26 to 4..34 (outline 6.6). This fixes the gangly look and makes total height 2.6 D.
2. **Head outline**: 6→8.6. Shirt, sleeve and shorts outlines: 4-4.5→6.6. Ear outline: 4.5→6. Limbs stay at 6.
3. **Head shading**: replace the flat (226,228,234) fill and blurred highlight with the neutral radial ramp in §1. The darkest value becomes about 207, versus 233 now.
4. **Face layout**:
   - eyes ±34→±29, ey +4→−3
   - eye size 15×19→11×14.5
   - big rim-touching elliptical pupil
   - mouth y +56→+36
   - nose: grey chevron at (+5, +10), grey 150 (was a "c" arc at +27, grey 110)
   - blush: smaller, higher, crisper
   - optional FACE_DX ±20 for 3/4 shots
5. **Torso**: SHIRT_W 82→69 with rounded corners. Shade band 36%→25% and ×0.78→×0.85. Both sleeves in base colour; sleeves a bit larger (32×42).
6. **Socks and shoes**: coloured tube with outline (17/10), from 0.2 of the shin. Shoes about 26×18, splayed outward.
7. **Floor shadow**: `shadow(180, 22)`, α 40→46, blur 6→1.5.
8. **Hair highlight**: opaque mix(hair, white, 0.47), width 9 (was white α200, width 6). Brows: uniform 8.4 with round caps and a slight arch (was tapered). Ears: drop the inner arc.
9. Optional edge softening (§4).

## Unverified or guessed
- Whether the shade band and head shading stay on screen-right when a character faces left. Every measured character faced right or front. I think the light is fixed upper-left in screen space, which would mean these should NOT flip with `facing`; rig.py currently flips the whole sprite.
- Sleeve size and angle: estimated from crops, not fitted.
- Brown-hair highlight colour: assumed to use the same 47% mix.
- Number font size on the shirt: the reference is about 0.08-0.12 D tall; ours is about 0.13 D. Minor, not changed.
- Fan and crowd figures: the frames given (V3 1720-1740) show a boot graphic, not fans, so fans were not analysed.
