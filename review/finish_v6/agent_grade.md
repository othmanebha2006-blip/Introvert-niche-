# Global image finish: reference (V1, V3) vs ours (nba_ep1_bulls_1996_v5_newvoice.mp4)

Method: ref frames 90..1900 every 15th (121 per video, 576x1024). Ours: ffmpeg fps=2 (= every 15th frame), area-downscaled to 576x1024 (134 frames).
Scripts and raw numbers: `finish/grade/m.py`, `finish/grade_metrics.json`. All pixel sizes are @576 unless marked @1080 (x1.875).

## TL;DR (headline finding)
**The global grade is not the problem.** Measured luminance, contrast, white point, black point, edge sharpness, noise and vignette are almost
identical between the two (see table). Ours is already *more* saturated and *more* "colourful" by the numbers. A global saturation, contrast or
sharpening boost would push ours further from the reference, not closer.
The "dull/cheap" feeling comes from the **colours we chose**, not from a grade:
1. **Hue monotony.** 84% of our coloured pixels are red+orange (tan floor, Bulls red) vs a spread of green/yellow/red/blue in the reference.
   Red jerseys on an orange-tan floor are *analogous* colours (~40 deg apart), so nothing pops. The reference puts red/yellow kits on a **green** pitch
   (complementary, ~120 deg apart).
2. **The floor is one flat tan (226,172,112) with faint plank lines.** The reference ground is two-tone vertical stripes with a clean ~7% lightness step.
3. **Brand primaries at 95-99% saturation** (BULLS (206,17,65), RED caption (225,5,25), MAGIC (0,112,192)) look like digital clip-art. The
   reference's reds and blues are slightly softened (sat ~0.77-0.87) and warmer.
4. Crowd and pill styling (details below). Headline typography already matches.

## 1. Verified measurements

| metric | V1 ref | V3 ref | OURS | verdict |
|---|---|---|---|---|
| Luma mean | 217.5 | 222.4 | 220.6 | same |
| Luma RMS contrast | 74.3 | 69.5 | 69.0 | same |
| Luma p1 / p5 | 13 / 20.9 | 12 / 20.3 | 15.8 / 38.3 | ours has less dark area at p5 (fewer big black masses) |
| p25 / p50..p99 | 242 / 255 | 251 / 255 | 238 / 255 | same |
| White-page fraction (Y>235) | 0.758 | 0.773 | 0.754 | same |
| Background white RGB (median) | 255,255,255 | 255,255,255 | 255,255,255 | both pure #FFFFFF |
| White blocks exactly 255 | 96% | 94% | 90% | same; no paper tint |
| Black point (p10 of Y<60) | 11 | 10 | 16 | ours slightly lifted |
| Headline black text RGB | 17,17,17 | 17,17,17 | 17,17,17 | identical |
| Saturation of coloured px, p50 / p75 / p90 | .51/.68/.83 | .51/.71/.81 | .52/.91/.99 | **ours is oversaturated at the top end** |
| Hasler-Susstrunk colourfulness (median) | 43.4 | 47.5 | 56.6 | ours already higher |
| Coloured area per frame (S>60,V>60), median | 8.4% | 7.7% | 14.9% | ours has more colour area |
| Per-frame hue entropy (bits) | 1.18 | 0.92 | 0.77 | **ours is the most monotone** |
| Laplacian variance (median) | 724 | 872 | 660 | about the same |
| Edge 10-90% width, white to black (@576) | 1.61 px | 1.62 px | 1.72 px | same. At 1080 ours is 1.7-1.9 px (sharper than the ref's ~3 px equivalent) |
| Ringing/halo next to edges | none | none | none | no sharpening in the ref |
| Noise in flat white (8x8 block std) | 0.039 | 0.037 | 0.041 | no grain in either |
| Corners | 255 | 255 | 255 | **no vignette** |
| Background or ground gradients | none | none | none | ref pitch rows 872-1016 are a constant (116,197,100) |
| Crowd vs foreground sharpness (max grad / range) | .68-.71 vs .67-.69 | | .77-.80 | **no depth-of-field blur in the ref** |
| Bitrate | 570 kbps (576p) | | 3.4 Mbps (1080p) | ours is technically cleaner |

Hue share of coloured pixels:
- V1: green 32%, orange/skin 20%, blue 17%, red 16%, yellow 9%
- V3: green 44%, orange/skin 20%, red 19%, yellow 15%
- OURS: **orange (floor) 55%, red 29%**, blue 7%, green 6%, yellow 2%

k-means dominant colours (10 clusters, coloured pixels), weights in brackets:
- Ref: pitch green light (124,203,107) [.13-.19], pitch dark (109,189,93) [.14-.19], gold/yellow (232-240,194-205,74-77) [.17], red (210-217,43-49,54-59) [.09-.14], light blue (116,193,239), royal blue (40,90,179), skin (223-235,187-200,154-170)
- Ours: floor tan (226,172,110) [.44], crimson (203,10,47) [.23], blue (6,84,162), green (61,165,82), skin (233,203,182)

### Ground: reference pitch vs our floor (verified)
- **Ref pitch**: top edge at y=804/1024 (78.5% of H). Black horizon line 4 px (@576), RGB about (5,15,5), i.e. ~7 px @1080. Below it are **vertical** stripes,
  **49 px wide (8.5% of W, about 92 px @1080)**, transitions at x = 42, 91, 140, 189, 238, 287, 336, 385, 434, 482, 532, so the stripes are phased so
  one boundary falls on the centre column. Two tones: **dark #6DBF5D (109,191,93)** and **light #7CCC6B (124,204,107)**. The step is +15 RGB (dL about 13, ~7%).
  The stripes are vertical and parallel (no perspective) and flat (interior std <1.2), with **no gradient toward the horizon**. Soft grey contact
  shadows sit under the feet.
- **Our floor** (render_bulls1996_v3.py `wood()`): top at y=1480/1920 (77%), black 7 px line (matches). Single fill (226,172,112) #E2AC70, horizontal
  plank lines every 34 px in (210,154,96), random vertical joints in (205,150,92), and a white 8 px arc. Interior std 3.7, so the low-contrast plank
  texture reads as noise/muddy. Its saturation (0.51) and luma (~182) are the same as the ref pitch: **the problem is hue and pattern, not intensity.**

### Headline text (verified)
- Font weight is the same: stem width / cap height = 0.186-0.194 (ref) vs 0.183-0.198 (ours), i.e. Anton in both. Text colour (17,17,17) in both, with no stroke or shadow in the ref.
- Width-fit: ref line width median 473 px = **82% of W** (p10-p90 434-489), ours 443 (77%). Cap height median 61-67 (ref) vs 63 (ours).
- **Vertical position: ref first line top at y=127 (12.4% of H, p10-p90 107-148); ours y=109 (10.6%)**, so ours sits ~18 px @576 (~35 px @1080) too high.
- Ref subtitle pill (V1 f400 "FROM ARGENTINA"): fill **#76AADC (118,170,220)** light blue, **3 px black outline (@576, about 6 px @1080)**, height
  ~58 px @576 (~105 @1080), white **non-condensed** heavy sans (Montserrat/Arial-Black-like), small corner radius. Ours: fill (224,4,24) pure red,
  no black outline, 85 px tall @1080, condensed Anton. (Only one ref pill was sampled, so treat the colour as an example.)
- Ref red title text, e.g. "MESSI 2012": (208-212,27-28,46-47) = **#D41C2E**. Ours red caption measured (206,17,66) / vidkit RED=(225,5,25).

### Crowd strip (verified, see grade_crowd_zoom.png)
- Ref crowd: band y~245-400 @576 (~15% of H, ~275 px @1080), **row pitch ~19-20 px @576 (~35 @1080)**, column pitch ~18 px (~32 @1080), ~8 overlapping
  rows, small figures, team colour + skin + white + black. Thick black base line under it.
- Ours: 5 rows at 44 px pitch @1080 (~24 @576), bigger figures, darker mean luma (108-126 vs 133-145) because there are many black/blue jerseys.

## 2. Guesses / interpretation (not directly measurable)
- "Premium" in the ref comes from complementary hue contrast (warm kits on cool green) and calmer, slightly desaturated primaries. Ours uses pure brand
  primaries next to an analogous floor, so it reads louder but flatter.
- The ref's apparent softness (1.6 px edges @576) comes from its 570 kbps upload. Our crisp 1080 lines are fine; don't blur them.
- The bald heads with a grey highlight patch (visible in full/o46_crop.png) lose the colour accent that the ref's brown spiky hair adds on every character.
  That is out of grade scope but contributes to the hue monotony.

## 3. Concrete recommendations (PIL/numpy), in priority order

### R1. Replace the wood() floor with flat two-tone vertical stripes (biggest win)
Measured ref geometry, translated to 1080x1920:
```python
STRIPE_W = 92                       # 49 px @576 * 1.875
FLOOR_A = (236, 186, 124)           # light honey  (same +15 RGB step as the ref)
FLOOR_B = (222, 170, 106)           # dark honey
def wood(g):
    for i, x in enumerate(range(-46, W, STRIPE_W)):          # phase: a boundary sits on x=540 (centre)
        g.rectangle((x, 1480, x + STRIPE_W - 1, H), fill=FLOOR_A if i % 2 else FLOOR_B)
    g.line((0, 1480, W, 1480), fill=INK, width=7)            # keep the 7 px black horizon (ref = 4 px @576)
    g.arc((150, 1500, 930, 2100), 180, 360, fill=WHITE, width=8)
```
- No plank lines, no joints, no gradient, no noise (the ref ground interior std is <1.2).
- Optionally cool the wood slightly toward honey/yellow (hue ~36-38 deg instead of 32 deg) to separate it from the crimson kits. FLOOR_A/B above already do this a little.
- If the series allows it: a **green court / green "pitch" variant** (124,204,107)/(109,191,93) restores the ref's complementary look exactly. The mock is in the compare image.
  Mock: `finish/grade_compare_floor.jpg` (ref | ours | wood stripes | green stripes).

### R2. Soften the brand primaries (cap saturation about 0.85, keep value high)
Measured ref targets: red #D41C2E (212,28,46) for text and (215,45,57) for kits; royal blue (40,90,179); light blue (118,170,220); gold (235,198,75).
```python
RED   = (212, 28, 46)     # was (225,5,25)  caption/pill red, matches the ref title red
BULLS = (212, 36, 58)     # was (206,17,65) less magenta, sat 0.83 instead of 0.92
MAGIC = (30, 100, 190)    # was (0,112,192) sat 0.84 instead of 1.0
GOLD  = (235, 198, 75)    # already close (235,195,75)
```
If you want a blanket post-pass instead of editing the constants: in HSV, for pixels with S>0.85 set S = 0.85 + (S-0.85)*0.3 and leave H and V unchanged.
**Do not** apply a global saturation multiplier above 1.0: our p90 saturation (0.99) is already above the ref's (0.81-0.83).

### R3. No global grade, sharpening, grain or vignette
- Levels: keep white = 255 (pure #FFFFFF bg, as in the ref). Optional black point: map ink to 10-17, e.g. INK (18,18,18) is fine and BLK (28,28,28)
  could go to (20,20,20). Our p10-of-darks is 16 vs ref 10-11, a negligible difference.
- Unsharp mask: **none** (ref has no halos, and ours is already sharper). Grain: none. Vignette: none (ref corners are 255).
- Crowd: no blur (ref crowd is as sharp as the foreground).

### R4. Headline and pill
- Move the headline's first-line top from about 204 px to **about 240 px @1080** (12.4% of H). Width-fit to about **82% of W (885 px)**, Anton #111111, no stroke.
- Pills: add a **6 px black (#111) outline**, height about **100-105 px @1080**, fill a softened colour (light blue #76AADC in the ref sample; for
  Bulls use RED (212,28,46)), white heavy non-condensed sans text. Ours currently has no black outline.

### R5. Crowd (if a crowd renderer is touched)
Row pitch 44 px to **about 34 px**, column pitch 44 px to **about 32 px**, 5 rows to **about 8 rows** (band about 275 px tall @1080). Figures overlap,
fewer black jerseys (ref mix is about 40% team colour, 30% white, 30% black or dark), and a thick black base line.

## Files
- `finish/grade_compare_floor.jpg`: ref | ours | ours with wood stripes | ours with green stripes (mock recolour of frame t=21.5 s)
- `finish/grade_side_by_side.jpg`: ref V3 f800 | ours f40 | ours f93 at full size
- `finish/grade_text_zoom.png`: headline and pill zoom, ref vs ours
- `finish/grade_crowd_zoom.png`: crowd zoom, ref vs ours
- `finish/grade_metrics.json`: raw global metrics; scripts in `finish/grade/`
