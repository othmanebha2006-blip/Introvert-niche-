# 06 — FLOOR, REFLECTIONS, SHADOWS, DEPTH-OF-FIELD

Method: automatic mirror-axis detection + least-squares reflection fit on every 30th frame of v1/v2/v3
(scripts: analysis/a06_mirror.py, a06_fit2.py, a06_horizon.py; raw log analysis/a06_mirror.txt, ~180 frames),
plus pixel probes on hi-res stills. Reference px are 576x1024; "ours" = x1.875 (1080x1920).

Images:
- img/a06_overview.png, img/a06_overview2.png — 12 reference wide shots (floor/reflection context)
- img/a06_v2_refl_crop_boost.png — reflection, brightness x3.5 (shows no squash, no tint, soft edges)
- img/a06_man_mirror.png — one character + reflection (reflection half boosted x5)
- img/a06_floor_lamps_boost.png — lamp pools / floor-lamp glow on floor (x2.2)
- img/a06_pools.png — 3 more sets (horizon highlight line, warm floor band)
- img/a06_bgframe_zoom.png, img/a06_bg_dof_zoom.png — background edge sharpness (no DOF)
- img/a06_outro_blur.png — the only blurred frames (TikTok end card, not content)
- img/a06_ours_sheet.png — 12 frames of our ep01; img/a06_cmp_contact.png — ref (left) vs ours (right) floor contact

## 1. Floor / horizon line position
The floor line = the line the feet stand on (= mirror axis). Detected per frame by mirror correlation:

| shot type | y (ref px) | fraction of H | ours (px @1920) |
|---|---|---|---|
| wide/full-body (the vast majority, v1/v2/v3) | 712–776, median 730 | 0.695–0.758, **median 0.713** | **1369** (range 1334–1455) |
| v1 standard set (t=1.5–14 s, 29–31 s, 53–57 s, 76–82 s) | 712–754 | 0.70–0.74 | 1344–1413 |
| v2 (0–4 s, 54–56 s, 66–74 s, 102–116 s) | 712–776 | 0.70–0.76 | 1344–1455 |
| v3 (1.5–15 s, 24–29 s) | 708–746 | 0.69–0.73 | 1325–1400 |
| close/seated medium shots (v1 20–23 s, v2 122–124 s) | 874–956 | 0.85–0.93 | 1640–1790 |

So in a wide shot the feet sit at **~71% of frame height**, leaving 29% of the frame (~550 px ours) as glossy floor
filled by the reflection. Ours lands at 0.648–0.664 on screen (feet at ~1250–1275 px) — ~110 px too high, so our floor band is
too tall AND our characters float in the middle.

## 2. Floor colour & gradient (measured, RGB)
- Wall just above the seam: #101116 (16,17,22) v2 / #0A0B0F v3 / lamp-lit #2F2A25 v1.
- **Floor just below seam: #0A0B0E ≈ (9,10,12)**; at +100 px ref: (8,9,11); at frame bottom: **#050407–#040508** (lum 4–5).
  The floor is a NEUTRAL near-black (B only +2..+3 over R), ~0.55–0.6x the wall luminance.
- Floor vertical gradient: lum 11 → 9 (first 25%) → 6 (75%) → 4–5 at bottom. Roughly linear in y plus the global vignette.
- No perspective lines, no tiles, no texture on the floor (checked boosted x3.5 crops). Pure smooth gloss.
- **Seam/horizon highlight:** a 1–2 px line, ~+4..+6 lum above the wall (#16171C), e.g. v2 y=772 / v3 y=733.
  Often a 2nd identical line 15 px (ref) higher = top of baseboard, with a slightly darker (−5 lum) band between them
  (v2: lines at 757 & 772, band 760–770 at lum 11 vs wall 17).
- Ours: wall above seam #21243B (33,36,59), floor #0F162A (15,22,42) → **~2x too bright and strongly blue-saturated**
  (B−R = 27 vs ref 3). Seam = 6 px #2A3460 bar (too thick, too blue). 17 perspective lines at 2.5% white (ref has none).

## 3. Mirror reflection of characters & props
Fitted model R(y) = floor(y) + α(d)·blur_σ(char)(mirror(y)) over ~60 wide shots:

| quantity | reference | ours (ep01) |
|---|---|---|
| α at contact (d=3–30 ref px) | **0.145** (median; range 0.12–0.19; 0.22 once in a lamp-lit scene) | 0.27 |
| α at d=30–70 | 0.10–0.12 | 0.20 |
| α at d=70–120 | 0.085–0.09 | 0.17 |
| α at d=120–180 | 0.05–0.06 | 0.125 |
| α at d≈210 | 0.04 | ~0.1 |
| fade law | **α(d)=0.155·exp(−d/150 ref px)** = 0.155·exp(−d/281 px ours) (fits all 5 points within ±0.01) | linear 0.30→0 with ^1.2 |
| blur | Gaussian **σ≈3 ref px (≈5.5 px ours)**; does not clearly grow with distance (σ 2–4 throughout) | σ 2.2 px ours (≈1.2 ref) — too crisp |
| vertical squash | **none (1.00)** — measured: head 239 px above feet ↔ 220 px below; hand 92 ↔ 73; arm 156 ↔ 137: a CONSTANT −19 px, not a ratio | none |
| "sink" offset | **reflection is shifted up by 19 ref px = 36 px ours**: the bottom 19 px of the character (feet/shoe caps) are NOT reflected, so the reflected legs start straight out of the real feet with no reflected rounded foot ends | 0 (mirror exactly at floor line; plus our props sometimes end above the floor line → visible gap) |
| tint | **none** — reflection RGB above floor = (36,36,38) for white (250) source: neutral, just α | neutral but over a blue floor |
| ripple/streaks/noise | none | none |
| what reflects | only things standing on the floor: characters, chairs, tables, wine bottle, desk, frame on desk, floor lamp pole. **Back-wall content (windows, railings, string lights, frames on the wall) is NOT reflected.** | whole world layer (ok) but bg props on floor (plants) don't reflect |
| separation line | 2–4 px darker gap between foot bottom and reflection start (the char's dark outline / AA) | — |

Visual consequence: the reflection is a faint (15%), soft, ghostly copy that reads as "glossy black floor", while the
character is 250-lum pure white → huge contrast. Ours is ~2x brighter over a navy floor, so it reads as "foggy/dull".

## 4. Contact shadows / cast shadows
- No cast shadows anywhere (lights are frontal/above; characters never cast directional shadows on wall or floor).
- Contact AO is extremely subtle: beside the feet, the 12 px above the floor line is darkened ~25–35%
  (lum 15–17 → 9–13) over ~±20 ref px (±38 ours) horizontally. Below the floor line there is no visible darkening
  (the reflection takes that role). Under furniture legs: same, barely measurable.
- Ours: no AO (fine) — optional add, see fixes.

## 5. Light on the floor (pools, streaks)
- **Desk-lamp pool (v1 t=38 s):** flat ELLIPSE, nearly uniform fill (47,42,37)=#2F2A25 over floor (9,9,12),
  i.e. additive warm ≈ (+38,+33,+25). Width ≈470 ref (≈880 ours), height ≈77 ref (≈145 ours) → aspect h/w ≈ 0.16.
  Edge feather only ~6 ref px (~11 ours) — a crisp, designed shape, not a radial gradient.
- **Wall-lamp / pendant floor band (v1 t=29.5 s):** directly under the floor line a warm band (41,36,29)→(34,29,24)
  for ~28 ref px (~52 ours), then a crisp drop to floor (17→9 within 10 px). It sits entirely BELOW the seam.
- **Floor lamp (v2 t=102 s):** warm glow spot at lamp base, ~(69,56,42) max, ~60 ref px wide, fading in ~40 px; the lamp
  pole reflects faintly (α≈0.1).
- No vertical light streaks on the floor (no "street-light on wet asphalt" streaks). Bright bulbs above are not reflected.
- Ours: amber radial gradient pool centred 18 px below the seam with α 0.30 → produces a warm band (64,54,51) that
  straddles the seam by ±20 ref px and **bleeds up onto the wall**, plus our lamp cone's 0.02 tail reaches the floor;
  result = a glowing orange horizontal smear across the whole width (see a06_cmp_contact.png right).

## 6. Depth of field
- **There is NO depth-of-field blur on the content.** Edge 10–90% widths: characters 1.9–2.6 ref px; background
  picture frame 1.9–2.3 (top edge 2.3–3.8); moon edge 1.7; city windows crisp. A Laplacian sharpness scan of every
  10th frame of all 3 videos finds blur ONLY in the last ~4 s (the TikTok end card), not in scenes.
- Foreground is never blurred; characters are always sharp.
- The "blurry depth" the user perceives comes from: (a) background luminance kept at 10–60 lum vs characters 245–255
  (≥4:1 lum ratio, so the bg recedes), (b) soft bloom halos around bulbs/lamps, (c) the soft, low-α reflection,
  (d) haze gradients (lamp cones). Background props have dimmed, desaturated colours (e.g. cloud (60,62,70), file
  cabinet (40,42,50)).
- Ours: `bokeh_window` paints 16 large glow_dot bokeh circles + many lit windows (fake shallow DOF city) — this is not
  in the reference style; ref windows show crisp small lit squares + moon. If any bg blur is wanted, cap at σ≤1.5 px ours.

## GAP vs OUR VIDEO + EXACT FIXES

1. **Floor line too high on screen.** Ours 0.65–0.66 H on screen; ref 0.713 H. Fix: in wide shots choose world FLOOR and
   camera so `zoom*FLOOR + M[1,2] ≈ 1369` (0.713·1920). For seated/medium shots use 0.86–0.90 H (1650–1730).
2. **Floor & wall colours.** Replace `_bg_base` floor gradient (#141A33→#05070F) with **#0A0B0E at the seam → #050507
   at y=H** (linear). Wall near seam must be ≈ #101116 (lum ≈17), i.e. floor ≈0.6x wall. Kill the blue: keep B−R ≤ 4
   on floor. (Wall top colours belong to the set/lighting agent, but the wall-just-above-seam should be ~#101116–#14151B.)
3. **Seam.** Replace the 6 px #2A3460 bar with: 2 px line #17181D (α 1) at `floor_y-1`, plus optional baseboard: a 2 px
   #15161B line at `floor_y-28` and fill between at #0D0E12. **Delete the 17 perspective lines.**
4. **Reflection params** (comp.py): α0 **0.155** (was 0.30→0.236 eff), **exponential fade length 281 px** (was linear to 0),
   **blur σ 5.5 px** (was 2.2), **sink 36 px** (new), no squash, no tint. Reflect only the world layer (characters +
   floor-standing props). Move plants/tables/chairs that stand on the floor into the world layer so they reflect;
   keep windows/shelves/wall decor in bg (not reflected).
5. **Lamp pools.** Replace the radial-gradient pool in `lamp_cone` with a flat ellipse, top edge ≥ floor_y+4 (never above
   the seam): centre y = floor_y + 0.5·h, w = 2.0–2.4×cone half-width (≈880 px for a desk lamp), h = 0.16·w,
   colour additive (+38,+33,+25) (i.e. #26211A screen/add), feather σ ≈ 6 px. For pendant/wall lamps a band right under
   the seam: +32,+27,+20 at floor_y fading linearly to 0 by floor_y+52, crisp. Remove the cone's floor tail (cone
   gradient should end at floor_y with α 0, not 0.02 at floor_y+60).
6. **Contact AO (optional, subtle).** Per character: ellipse centred at (foot_x, floor_y−6), w = stance_width+76 px,
   h = 24 px, black α 0.30, Gaussian σ 6 px, drawn into the bg buffer before the world layer.
7. **No DOF.** Do not Gaussian-blur backgrounds (max σ 1.5 px). Remove `bokeh_window` glow_dot bokeh circles (or reduce to
   r ≤ 6 px, α ≤ 0.5); keep lit windows as crisp 8x10 squares. Get depth from luminance separation (bg ≤ 60 lum, chars 250).

### numpy/cv2 recipe (drop-in for comp.py reflection block)
```python
REFL_A0, REFL_LEN, REFL_SIGMA, REFL_SINK = 0.155, 281.0, 5.5, 36   # @1080x1920, scale with zoom

def floor_reflection(out, wl, fy, zoom=1.0):
    """out: float32 BGRA canvas (bg already in). wl: premultiplied BGRA float32 world layer.
       fy: screen y of the floor line (feet bottoms)."""
    if not (0 < fy < H): return out
    sink = int(round(REFL_SINK * zoom)); n = H - fy
    d = np.arange(n)
    src_rows = fy - 1 - sink - d                      # mirror about (fy - sink/2): drop bottom `sink` px
    ok = src_rows >= 0
    ref = np.zeros((n, W, 4), np.float32)
    ref[ok] = wl[src_rows[ok]]
    # downscale-blur-upscale for speed (same look): sigma in output px
    s = REFL_SIGMA * zoom
    ref = cv2.GaussianBlur(ref, (0, 0), s, sigmaY=s)
    a = (REFL_A0 * np.exp(-d / (REFL_LEN * zoom))).astype(np.float32)
    ref *= a[:, None, None]                            # premultiplied: scales colour AND alpha
    seg = out[fy:]
    seg[..., :3] = ref[..., :3] + seg[..., :3] * (1 - ref[..., 3:4] / 255.0)
    return out
```
Then composite the world layer over `out` as now (the real feet cover the first rows of the reflection).

Floor + seam (pycairo in `_bg_base`):
```python
g = cairo.LinearGradient(0, floor_y, 0, H)
g.add_color_stop_rgb(0, 10/255, 11/255, 14/255); g.add_color_stop_rgb(1, 5/255, 5/255, 7/255)
ctx.rectangle(0, floor_y, W, H - floor_y); ctx.set_source(g); ctx.fill()
ctx.rectangle(0, floor_y - 28, W, 26); ctx.set_source_rgb(13/255, 14/255, 18/255); ctx.fill()   # baseboard
for yy in (floor_y - 30, floor_y - 2):
    ctx.rectangle(0, yy, W, 2); ctx.set_source_rgb(23/255, 24/255, 29/255); ctx.fill()        # highlight lines
# NO perspective lines
```
Flat lamp pool (numpy, additive, after bg render):
```python
def floor_pool(img, cx, floor_y, w=880, rgb_add=(25, 33, 38)):   # BGR order
    h = 0.16 * w; cy = floor_y + 4 + h / 2
    yy, xx = np.ogrid[:H, :W]
    r = np.sqrt(((xx - cx) / (w / 2)) ** 2 + ((yy - cy) / (h / 2)) ** 2)
    m = np.clip((1.0 - r) * (w / 2) / 11.0 + 0.5, 0, 1)        # ~11 px feather
    m[:floor_y + 2] = 0                                        # never above seam
    img[..., :3] += m[..., None] * np.float32(rgb_add)
```
Verification target after fix (run analysis/a06_fit2.py on our frames scaled to 576x1024): α(3–30)=0.14–0.16,
α(70–120)=0.08–0.09, σ≈3 (ref px), floor median RGB below axis+60 ≈ (8–10, 9–11, 11–13), axis/H ≈ 0.71.
