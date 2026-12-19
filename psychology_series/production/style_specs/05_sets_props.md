# 05 — BACKGROUNDS / SETS / PROPS (agent a05)

All reference px are on 576x1024; **[x1.875]** gives our 1080x1920. "L" = luminance 0–255 (mean of RGB, or Rec.709 where noted).
Images: `analysis/img/a05_*.png`. Sheets of sampled frames: `a05_sheet_v1.png`, `a05_sheet_v2.png`, `a05_sheet_v3.png`. Ours: `a05_ours_sheet.png`.
Side-by-side reference pairs: `a05_pair_v2_20.0_v2_1.0.png` (restaurant, spot room), `a05_pair_v2_6.5_v3_20.0.png` (bedrooms),
`a05_pair_v3_10.0_v3_2.0.png` (street lamp, platform), `a05_pair_v1_7.0_v3_43.0.png` (rooftop, void spot),
`a05_pair_v1_41.0_v3_27.0.png` (office, bar), `a05_pair_v3_74.0_v3_83.5.png` (warm window room, sunset rooftop).
Zooms: `a05_dinner_table_zoom.png`, `a05_dinner_window_zoom.png`, `a05_ferris_zoom.png`, `a05_v3_bed_zoom.png`.

---

## 0. The one-paragraph answer

The reference sets are **flat 2D vector shapes, almost invisible in the dark**. There is no real 3D. The "premium depth" comes from five cheap tricks stacked together:
1. A near-black, almost neutral wall, `#07080B`–`#0B0C11` (L 8–12, blue only +3..+5 over red).
2. **One** warm, desaturated light source per set: a cone plus a floor pool.
3. Background objects drawn at very low contrast (fills of L 15–60, no dark outlines, a 1–2 px lighter top rim) and softened slightly.
4. A heavy radial vignette: corners and top/bottom edges at L≈3.
5. The glossy floor reflection.

Props that matter to the story (glasses, candle, plates, phone, flowers, plant) are drawn **in character style**: white/light-grey fill with a thin dark outline, sitting inside the light pool.

Measured over 30 reference frames, **mean frame luminance is 18–37 (median ≈ 24)**, and **50–89 % of pixels have L < 20**.
Ours is at **41–50**, with only **8–35 %** of pixels below 20. That single statistic is most of the "cheap" look: our sets are navy-blue, lit everywhere, busy and saturated.

---

## 1. Catalogue of every set (with timecodes)

| # | Video, time | Set | Light source(s) | What is visible / lit | Dark space |
|---|---|---|---|---|---|
| S1 | V1 0–5.5 | **Night fairground** | Warm string lights, high (y≈296) | Ferris wheel at right (x 380–576, y 0–480), grey-blue spokes `#2A2E38`–`#A1A2A5` rim highlight, gondolas `#3F3A38`. Bulbs r≈4 px, core `#C0AA86` (L 146–175, **not blown out**). A faint red/orange blob at far left (`#17120E`). | Everything below y=300 apart from the characters. Sky `#0D0E11`. |
| S2 | V1 5.5–9.3 | **City rooftop** | Off-screen warm glow at the right edge (`#584938` at x 535, y 575) | Skyline blocks `#1D2034`/`#12161E`, windows `#3D332F` (dim tan, ~20 % lit), railing `#1E1B21` with top rail `#2E323A`. Sky `#1C1C28` haze behind the buildings, `#030306` at the top. | Top 35 %, bottom 25 %. |
| S3 | V1 12.4–14.8, V2 12.9–37, 57–99 | **Dim living room / sofa** (string lights in V2) | String bulbs r≈10 px, `#FFEBC1` core | Sofa `#322920` (warm) / `#323136`, back wall `#121114`, a frame on the wall barely visible (+3 L). | Everything above the bulbs. |
| S4 | V1 15–28, 52–58, 76–78 | **Pendant void** (she alone, phone) | One pendant lamp, a cone to the floor | Only the cone, the floor pool and a faint dado line on the wall (+4 L). | ≈85 % of the frame. |
| S5 | V1 29–47 | **Two-floor office** (camera pans down) | Desk-lamp glow plus the laptop's blue glow | Desk `#1B1C21`, filing cabinet `#1D2127` with white labels, slab between floors `#1A1413` with a warm ceiling glow. | Ceiling and walls. |
| S6 | V1 58–62, 79–81 | **Rain** | Soft glow behind her (warm) | Cloud `#101320`–`#3A3F4A`, rain streaks 1 px, L≈30–40. | Everything else. |
| S7 | V1 62–70 | **Dark desk** | Laptop glow (bluish) and desk lamp | Desk, lamp, cup, all at L 20–40. | ≈90 %. |
| S8 | V1 70–76 | **Cave** | None (moonlight later) | Rock `#21293C` (bluish!), inside `#04050A`, a sharp arch edge. | The interior. |
| S9 | V2 0–5, 124–128 | **Spotlit room + door** | Ceiling spot, wide cone | Door `#16171C`, frame `#191D23`, track-light bar top left `#1B1C1F`, cone `#5A4734` (L 70), the door glows **blue** when it opens. | The top 30 % and the right wall. |
| S10 | V2 5.3–8, 48.5; V3 20, 49.8 | **Bedroom at night** | Small bedside pendant (left) plus a red LED clock | Bed: blanket `#171A25`, frame `#17181D`, headboard `#1D1E23`, pillow `#2E3036`. Lampshade `#262528` with an underside glow `#8A7C68`. Clock text red on `#681519`. V3: a window with moon `#C2C8D0`, panes `#08070C`, frame `#121114`. | 70 %. |
| S11 | V2 18–28; V3 36.8–41.6 | **Restaurant / dinner date** | V2: 4–5 string bulbs. V3: **a single pendant over the table** | V3: window behind (frame `#16171C`, panes `#070B13`, moon, skyline barely visible, windows `#8A7656`), table top lit `#665542`→`#75644F`, pedestal `#4B4036`, chairs `#26221D`, floor pool `#C3A77F`. | 80 %. Walls at L 8. |
| S12 | V2 118 | **Bed, top-down** | Phone glow | The one "blue" set: bed `#333E59`, blanket `#222B49`, bg `#0D101D`. | Corners. |
| S13 | V3 0–4.5, 70–73 | **Train platform** | Two warm downlight cones (left and right) | Train body `#292D33`, top `#202124`, lit windows `#766246` with passengers, a **red stripe `#B93245`** (the only saturated element), door glass `#2D2E31`, platform `#0E0F12`, dashed edge line. | The ceiling (L 3–8). |
| S14 | V3 4.9–7.3, 66–69, 76–78 | **Hallway, door 48** | Two wall sconces, warm | Sconce wash `#4F3E32`–`#645647`, wall `#0F1117`, door `#1B1F23`, number plate `#69553E`, warm light under the door on the floor. | Centre wall, top. |
| S15 | V3 7.4–9.0 | **Street lamp** | Street-lamp head `#FCE9D2` | Lamp post `#272A37` (5 px wide), a building silhouette `#111625`, windows `#7E674F` (sharp, 14×18 px), sky `#090D11`. | ≈80 %. |
| S16 | V3 9–11 | **Night skyline / bridge** (also 78–81) | None | Bridge cables and posts at L 20–30, windows tan. | Most of it. |
| S17 | V3 11.5–15, 29–36, 58–62 | **His room: moon window, sofa, TV** | Moon window, TV glow (blue) | Wall `#0F121D`, panes `#090A0F`, sofa `#13171D`, TV `#0D1119` with a game frame, red clock. | 75 %. |
| S18 | V3 25–29 | **"LATE BAR"** | Red neon sign plus a warm string | Neon `#FE3149` letters with glow (`#5B1C26` halo), red curtains `#180D10`, string bulbs r≈3 px. | Below the sign. |
| S19 | V3 42.3–44.5 | **Pure void + spotlight** | One pendant | See the recipe below. | ≈88 %. |
| S20 | V3 44.9–49.6 | **Projector** | A cold projector cone (blue-grey) from a screen card | A cone from the card down to him. | Everything else. |
| S21 | V3 73–75.6 | **Warm-window room** | Window (sunset / warm moon) throwing a **diagonal light shaft** | Panes `#E0C08A`-ish, skyline silhouettes in front, shaft `#4A3828` on the wall, a grey-white agave plant (character style). | The right half. |
| S22 | V3 81.5–85 | **Sunset rooftop** | Golden moon `#CA9D69` (r≈50 px), string bulbs | Sky gradient `#16131B` (top) → `#3B2F2F` → `#523C34` (horizon), wall `#0E0F14`, a railing line `#4D4F5C`. | Top and bottom. |
| — | All | **UI "void" sets** (phone chat, cards) | None | Same base, `#06070A`→`#0B0C11`, plus vignette. | — |

**Count:** about 22 distinct sets, but they reuse ~6 templates: (A) void plus one pendant, (B) room plus a back-wall element (door/window/bed/sofa) plus one light, (C) string-light room, (D) exterior night (street, rooftop, bridge, fairground) with far silhouettes, (E) two-light symmetric (platform, hallway sconces), (F) one coloured accent light (neon bar, blue door, TV).

---

## 2. Layer structure and how depth is built

### 2.1 The vertical structure (identical in every set)
Median background colour in a side column (x 10–60), measured every 100 px, typical (v3_13, v3_38, v1_54):

| y (576) | y (1080x1920) | % H | colour | L |
|---|---|---|---|---|
| 25 | 47 | 2 % | `#030404` | 3 |
| 125 | 234 | 12 % | `#050407` | 5 |
| 225 | 422 | 22 % | `#06070A` | 7 |
| 325 | 609 | 32 % | `#07080B` | 8 |
| 425 | 797 | 42 % | `#08090C` | 9 |
| 525 | 984 | 51 % | `#090A0F` | 10–11 |
| 625 | 1172 | 61 % | `#090A0E`–`#0B0C11` | 10–12 (the brightest wall band) |
| 725 | 1359 | 71 % | `#07080B`–`#0A0B10` | 8–10 (floor line ~ here) |
| 825 | 1547 | 81 % | `#040505`–`#060608` | 4–6 |
| 925–1024 | 1734–1920 | 90–100 % | `#030404`–`#040404` | 3–4 |

- The **wall is brightest just above the floor** (y ≈ 55–70 % of H), not at the top. It falls to L≈3 at the top and bottom edges.
- **Horizontally:** at y=200 in unlit sets (v3_8, v1_71), the edge columns are L 6–9 and the centre is L 18–25. So there is a radial vignette with corner/centre ≈ 0.25–0.35.
- **Hue:** neutral with a tiny cool cast (R:G:B ≈ 8:9:12). It is **not navy**. The exceptions are the cave rock `#21293C`, the top-down bed `#333E59` and the street `#111625`, each a cool accent object on the same near-black base.

### 2.2 The floor
- Floor line y (detected as the strongest row gradient): **717–778 px on 576**. Mode ≈ 731–748 → **1370–1400 px on 1080x1920 (71.5–73 % H)**. Use **FLOOR = 1390**.
- At the floor line there is a **1–2 px seam slightly brighter than the wall** (+4..+7 L): e.g. `#120F12` on a `#0B0B0E` wall (v3_43), `#131417` (v1_1).
- The floor directly below is about 1–3 L **darker** than the wall above (`#09080B` vs `#0C0B0E`). It fades to `#040404` by 85–90 % H.
- There are **no perspective lines, no tiles and no planks** on the floor in any of the 30 frames sampled.
- Reflection: a character's white leg (L 250) mirrors at L 44–50 against a bg of 9, i.e. **≈ 15 % opacity just under the line**. It fades to about 5 % at 60 px (112 px on 1080) and is gone by about 110 px (≈200 px on 1080). The reflection specialist covers the details.

### 2.3 Depth cues per layer (measured)
| Layer | Example | Max L of its fills | Contrast vs wall | Edge softness (10–90 %) on 576 | Gaussian σ to use on 1080 | Outline |
|---|---|---|---|---|---|---|
| **Far** (skyline, Ferris wheel, bridge, far buildings) | v1_1 wheel, v1_7 skyline, v3_10 buildings | 20–60 (wheel rim highlight up to 160 only where lit) | ΔL +5…+25 | wheel 7–8 px; skyline edges 2–3 px | **σ 4–5 px** for the wheel/bridge; σ 1.5 px for skyline blocks | none |
| **Mid** (back wall: door, window frame, bed, sofa, cabinets, train) | v2_1 door, v3_38 window, v3_20 bed | 25–60 (lit side up to 100) | ΔL +10…+50 | 3–5 px | **σ 2–3 px** | none. A 1–2 px **lighter top rim** (+10–15 L) and a vertical gradient (top +12 L lighter than bottom) |
| **Light volume** (cones, sconce washes, shafts) | v3_43, v2_1, v3_74 | 60–145 | — | 30–35 px feather | **σ 18–22 px** on the cone polygon | — |
| **Near / action** (table, props, characters) | v3_38 table | props 200–250, table 86–110 lit | maximum | 1–2 px | **sharp (σ 0)** | props: thin dark outline 2–3 px on 1080 |

So depth = (1) contrast falls with distance, (2) blur rises slightly with distance, (3) only the action plane is lit, (4) the vignette eats the periphery.
Size is not used much; the far skyline windows are 6–14 px wide on 576.

---

## 3. Drawing style of background objects

- **Flat solid fills, rounded rectangles** (corner radius 3–6 px on 576 → 6–12 on 1080). Pillows and clouds are made of fully rounded capsules/ellipses (see `a05_v3_bed_zoom.png`).
- **No black outlines on set pieces.** Edges are defined by value steps only (e.g. headboard L 30 on wall L 18).
  The "drawing/outline" look the user notices is the **characters and props**, which carry a dark outline (≈ `#0A0B0E`, ~2 px on 576). Set pieces do not.
- **Top-lit soft gradient** on every volume: the pillow goes from L 59 at the top to L 45 below in 8 px (`a05_v3_bed_zoom.png`). Blanket: a 1 px rim at L 47 over a body at L 35.
  That is the whole "3D" impression: a top-down linear gradient (+20–30 % brightness at the top), a 1–2 px highlight line on top edges, and nothing else.
- **Windows** (`a05_dinner_window_zoom.png`):
  - Frame bars 10–12 px (19–22 on 1080) in `#16171C`; panes `#070B13`.
  - Muntins split the window into 2x2.
  - Skyline silhouettes are inside the pane at only +3–5 L (`#0E1018`).
  - Lit windows are tan `#8A7656`/`#7E674F`, 6×9 px (11×17 on 1080), with ~12–18 % of slots lit.
  - Stars are 1–2 px dots at L 120–160.
  - The moon is a white `#EEF` crescent/disc, r≈25 px (47 on 1080), with a dark halo ring `#1E1F25`, 8 px wide.
- **Lamps:**
  - Pendant: a thin cord (1 px, `#3A3A3E`); a trapezoid shade 50 px wide × 14 px tall on 576 (94×26 on 1080), dark `#3F3A37`→`#645749`; and a bright underside ellipse `#FFEFD4`, 3–4 px tall (6–8 on 1080), cut sharp.
  - Street lamp: a curved post `#272A37` 5 px wide (9 on 1080) and a head `#FCE9D2`.
  - Sconces: a small trapezoid with an upward-and-downward fan wash on the wall.
- **String lights:**
  - Wire: a 1 px catenary `#1A191D` (2 px on 1080) with a sag of about 20–30 px over the frame width.
  - Near bulbs (V2): r=9–10 px on 576 (17–19 on 1080), core `#FFEBC1` (L 220), a halo ring 6 px out at L 55–67 (glow σ≈8 px on 1080), each on a 2 px stem plus a tiny cap.
  - Unlit bulbs: `#17181D` with a +8 L rim.
  - Far bulbs (V1, V3): r=3–5 px, core `#C0AA86`, no halo.
- **Neon (bar):** letter strokes 4 px in `#FE3149`, glow σ≈10 px at 40 % alpha, halo `#5B1C26`. For us: amber neon `#FFB547` on the same recipe.

## 4. Props

Character-style props: **white/light grey fill, thin dark outline, saturated accent bits.** They are measured in `a05_dinner_table_zoom.png` (v3 38.0 s). Head Ø = 52 px on 576 = **97 px on 1080** is the size unit "Hd".

| Prop | Size on 576 | Size on 1080 | Relative to head | Fill | Outline / detail |
|---|---|---|---|---|---|
| Wine glass | 38 tall, bowl 16 wide, stem 2 px, foot 14 wide | 71 tall, bowl 30, stem 4 | 0.73 Hd tall | Glass white `#D8D8D8` 2 px line. Wine fill **red** (bowl lower half, `#C83A4A`→`#F77979`, keep red or use our amber for an "amber" drink). | Outline = the white glass line itself, plus a dark 1 px outer edge |
| Candle | 12×40 + flame 6×10 | 23×75 + flame 11×19 | 0.77 Hd | `#F1FAFD` | Flame `#FFF3D5` with a glow σ 10 px @1080 |
| Wine bottle | 14×60 | 26×112 | 1.15 Hd | Light grey `#E1E1E1` (V3) or dark `#3A1A1F` with a red cap (V2) | Label = lighter rectangle |
| Plate | 50×8 ellipse | 94×15 | 0.96 Hd wide | `#DEDCDD` | Dark under-line 1 px; food sits on top |
| Food | pasta 30×10 `#EFD18B` + tomato r4 `#FF6568`; steak `#AA7253` + peas `#95B582` | ×1.875 | — | flat | — |
| Dining table (pedestal) | top 255 wide × 6–8 thick, top surface at 103 px above the floor | 478 wide × 13 thick, top at **193 px above the floor** | 4.9 Hd wide, 2 Hd tall | Lit top `#665542`→rim `#75644F`; skirt/pedestal `#4B4036`; dark side leg `#030409` in V2 | No outline. The front edge has a 1–2 px lighter rim |
| Chair (seen behind the characters) | back 8 px posts, seat at about 55 px above the floor | 15 px posts, seat 103 px above the floor | seat ≈ 1.06 Hd | `#26221D` (lit) / `#3E3734` | none |
| Bed | 430×90 (V2) | 806×170 | 8.3 Hd wide | blanket `#171A25`, frame `#17181D`, headboard `#1D1E23` | rounded tops, rim highlight |
| Sofa | ≈300×70 | 560×130 | — | `#322920` or `#323136` | rounded arms |
| Door | 75×215 (V2) | 140×400 | 4.1 Hd tall | `#16171C`, frame `#191D23` 8 px; knob a 3 px dot | panel insets +3 L |
| Phone (held) | 14×24 | 26×45 | 0.46 Hd | Screen `#9CC3FF`/blue glow, body white with outline | glow σ 8 px, alpha 0.5 |
| Alarm clock | 70×28 | 131×52 | — | body `#101116`, digits **red LED** `#FF3B3B` on `#681519` | — |
| Pendant lamp | shade 50×14 | 94×26 | 0.97 Hd wide | `#3F3A37` top → `#645749` | underside `#FFEFD4` |
| Plant (V3 74) | ≈70×55 leaves + 30×30 pot | 131×103 + 56×56 | — | leaves **white/grey `#D0D0D5`** (character style), pot `#202226` | dark outline |
| Filing cabinet | 70×280 | 131×525 | — | `#1D2127`, white label plates, red padlocks | — |

**Rules:**
- Props on the action plane are drawn **white/light with a dark outline, like the characters**. Set furniture is drawn dark and flat.
- Saturated colour appears only in tiny food/drink/LED/accent spots (<0.5 % of pixels).
- There are no green plants and no brown wooden shelves full of cups.

## 5. The light (per set) — the hero element
Spotlight measured on v3 42.3–44.5 s (S19) and v3 38 s (S11):
- **Lamp:** cord from y=0 to the shade at y≈355 (35 % H; **665 on 1080**). Underside at y≈366 (686).
- **Cone polygon:** top width = shade width (≈ 50–65 px → **94–122**). Width at the floor line = **340 px (638 on 1080)**. Height 370 px (694).
  That gives a half-angle ≈ **20°**. V2's room cone is wider: 225 → 424 px, a half-angle of 15° starting from a broader top.
- **Cone fill colour:** `#4E3F33`–`#534436` (L 60–68), **nearly flat top to bottom**. It is brighter only in the first 60 px under the shade (`#B39268`, L 143, a hot spot ~ a small radial glow). In V2 it is dimmer: `#5A4734` (L 70) on a bg of 18.
  As alpha over black: **warm `#FFE3B8` at ≈ 0.24 alpha** (core) → 0.22 at the floor.
- **Cone edge feather:** 14→45 L over ≈ 32 px on 576 → **gaussian σ ≈ 20 px on 1080** applied to the filled polygon.
- **Floor pool:** an ellipse centred on the floor line, **width ≈ 365 px (684 on 1080), half-height ≈ 12–15 px (22–28 on 1080)**. Centre `#9D7F58`–`#C3A77F` (L 130–170).
  It is clipped so that **only ~10 px (19 on 1080) of the pool extends below the floor line**. Most of the pool sits *on* the line, like a light band on the far edge of the floor.
- Pendant **glow halo** around the underside: small, r≈25 px at L 40 (σ≈12 px on 1080). There is no big blob.
- **Colour of the light is warm-neutral** (`#FFEFD4` core, ≈ 15 % saturation in the cone), **not orange**. The cone pixels have R−B ≈ 27 at L 62.

---

## 6. BUILD RECIPES (1080x1920, pycairo + numpy/cv2)

### Common helpers (pseudocode)
```
W,H = 1080,1920; FLOOR = 1390
def layer(): return new transparent cairo ARGB surface W×H
def soft(surf, sigma): arr = surf→float; return cv2.GaussianBlur(arr,(0,0),sigma)   # premultiplied ARGB, blur all 4 channels
def over(base, top): premultiplied over

BASE(wall):            # every set starts here
  vertical gradient over 0..FLOOR: stops (0.00 '#030404'), (0.25 '#06070A'), (0.55 '#090A0E'), (0.95 '#0B0C11'), (1.0 '#0A0B0F')
  floor FLOOR..H: (0 '#09090C'), (0.35 '#060608'), (1.0 '#030404')
  floor seam: rect y=FLOOR-1, h=3, '#141316' alpha 1     (+5 L line)
  radial vignette multiply (applied at the END on the whole frame, before UI):
     centre (540, 1150), r_inner=380 → factor 1.0, r_outer=1250 → factor 0.28 (smoothstep);
     plus a vertical multiply: top 0→18 % H ramps 0.45→1.0, bottom 82→100 % ramps 1.0→0.55
CONE(x, y_shade, half_top=50, half_floor=320, core='#FFE3B8', a=0.24):
  polygon (x-half_top, y_shade+12) (x+half_top, y_shade+12) (x+half_floor, FLOOR) (x-half_floor, FLOOR)
  fill with linear gradient alpha a*1.05 (top) → a*0.92 (floor); blur σ=20; add (screen/over)
  hot spot: radial at (x, y_shade+40) r=140, core alpha 0.35 → 0, σ already soft
  pool: ellipse centre (x, FLOOR-4), rx=342, ry=26, radial alpha 0.75 '#E8C894' → 0; clip to y < FLOOR+19; blur σ=6
PENDANT(x, y_shade): cord line (x,0)-(x,y_shade) 2 px '#2E2E33'
  shade trapezoid top 54 wide at y_shade-24, bottom 96 wide at y_shade; gradient '#3F3A37'→'#645749'
  underside ellipse (x, y_shade+2) rx 46 ry 6 fill '#FFEFD4'; glow σ 12 alpha 0.5
FAR(surf):  soft(surf, 4.5)  then multiply RGB by 0.85
MID(surf):  soft(surf, 2.5)
Volumes: fill with a linear gradient top→bottom (top +25 % brighter), then a 2 px line on the top edge at +12 L.
NO outlines on set pieces. Props in the action plane: fill '#E9E9EC', outline '#0A0B0E' 2.5 px.
```

### R1 — Dark void + spotlight (S4 / S19 / S9) — the workhorse, use for ~40 % of shots
1. BASE.
2. Optional wall hint (MID): a dado line at y=FLOOR−560 (≈830), 3 px, `#101114` (+4 L); a faint vertical panel seam every ~320 px, 2 px, +2 L. Alpha is so low that it reads only on a phone at full brightness. Use it, but keep ΔL ≤ 5.
3. PENDANT(x=540, y_shade=665) and CONE(540, 665, half_top=50, half_floor=320, a=0.24).
4. Optional door (V2 variant): at x 880–1020, y FLOOR−400…FLOOR. Fill `#16171C`, frame 15 px `#191D23`, 2 panel insets +3 L, knob a 5 px dot `#2A2B30`. MID blur. When "he leaves", fill the door opening with a gradient `#1E3A8A`→`#0E1A40`, glow σ 40, alpha 0.6. Recolour that glow to our amber if wanted.
5. Characters stand in the pool (feet on FLOOR) with the reflection.
Target stats: mean L 20–25, ≥ 80 % of pixels < L 20.

### R2 — Café / restaurant interior at night (S11, V3 style) — replaces our `cafe_bg`
1. BASE.
2. **Back window** (MID, σ 2.5), centred x=540, frame rect x 290–790, y 440–880 (500×440):
   - Frame bars 20 px `#16171C`; panes `#070B13`; 2x2 muntins 14 px. Sill at y 870–890, `#1A1A1E`, with a top rim of +12 L.
   - In the panes: skyline rectangles 60–130 wide, heights 120–260, colour `#0D0F17` (Δ +4 L).
   - Lit windows 11×17 `#8A7656` at alpha 0.85, 15 % of slots, on a 22×30 grid.
   - Moon: a crescent at (660, 560) r 47 `#EEF1F6`, plus a halo ring r 62, width 14, `#1E1F25`.
   - Stars: 14 dots, 2–3 px, `#9AA0AA` α 0.7.
   - No bokeh circles.
3. PENDANT(x=540, y_shade=850), so the lamp hangs in front of the window's lower muntin. CONE(540, 850, half_top=48, half_floor=330, a=0.26). Pool as above, rx 360.
4. **Chairs** (MID, behind the characters): two chair backs at x≈290 and x≈790: posts 15×190 plus a top rail, `#26221D`, seat at FLOOR−103.
5. **Table** (sharp, action plane, drawn after the characters' back legs/torso so that it covers their laps):
   - Top: an ellipse-capped slab x 301–779 (478 wide), y FLOOR−193 to FLOOR−180. Fill `#665542`, front rim 3 px `#75644F`.
   - Underside skirt: a 10 px darker `#4B4036`.
   - Central pedestal: 26 px wide `#3A322A` down to the floor; foot 150×10 `#2A241F`.
6. **Props on the table** (character style, sharp; y = table top):
   - Plates (94×15 ellipse `#DEDCDD`, outline 2.5 px `#0A0B0E`) at x 400 and 680.
   - Food: pasta `#EFD18B` mound with a tomato r 7 `#FF6568`; steak `#AA7253` with peas `#95B582` r 5.
   - Two wine glasses (71 tall) at x 480 and 615. Liquid fill red `#D8455A`, or **amber `#FFB547`** for our brand.
   - Candle 23×75 at x 540 with a flame 11×19 `#FFF3D5`, glow σ 10 α 0.6.
   - Bottle 26×112 at x 575 `#E1E1E1` with a label.
7. Optional V2 variant: replace the pendant with a string of 5 bulbs across y≈300–330 (catenary; bulbs r 18, `#FFEBC1` core plus a halo σ 8 α 0.35; one of them unlit `#17181D`), and spread the light with a broad soft radial at (540, 330) r 700, `#FFE3B8` α 0.10 instead of a cone.

### R3 — Bedroom at night (S10)
1. BASE (wall stops slightly cooler: mid `#0A0B10`).
2. **Moon window** (MID) at x 120–470, y 500–1000: frame `#121114` 18 px, panes `#08070C`, a moon disc r 50 `#C2C8D0` at (300, 640) with a halo ring, 3–4 tan city windows, stars.
3. **Bed** (MID, σ 2.5), x 220–1030:
   - Headboard: rect 40×360 at x 220, top at FLOOR−360, `#1D1E23` with a rounded top and a top rim +12 L.
   - Mattress/frame: rounded rect x 220–1030, y FLOOR−200…FLOOR−110, `#17181D`.
   - Blanket: a rounded blob over the mattress (top edge a gentle curve 40 px high), gradient `#1F2330`→`#171A25`, top rim 2 px at +12 L.
   - Pillow: a capsule 190×70 at the head end, gradient `#3A3C44`→`#2E3036`.
   - Legs 12 px down to FLOOR, `#121317`.
4. **Nightstand** at x 40–190, y FLOOR−170, `#101116`. **Alarm clock** 131×52 on top: body `#0E0F12`, digits "7:00" in red LED `#FF3B3B`, glow σ 8 α 0.6. This is one of the few saturated spots; amber is OK too.
5. **Bedside pendant/lamp** at x 95: shade 94×26 at y 820, underside `#FFEFD4`. Cone small: half_top 40, half_floor 150, a=0.16, ending at the nightstand top. Plus a soft radial wall glow at (95, 900) r 260 `#FFE3B8` α 0.10.
6. The rest stays black. Target mean L ≈ 19.

### R4 — Street at night (S15)
1. BASE (wall stops: mid `#0A0B12`, a slightly cooler night sky).
2. **FAR buildings** (σ 4.5, ×0.85): 4–6 blocks, x-spread across the frame, tops at y 380–700, fill `#0F1320`–`#111625` (ΔL +4..+6 over the sky).
   Windows 26×34 `#7E674F`/`#A08A60` at alpha 0.9, ~12 % of slots, only on 2–3 buildings near the centre-left. **Sharp** (draw the windows after the blur, σ 0.8). This matches the reference: the windows are crisp, the blocks are soft.
3. **Street lamp** (MID, sharp-ish σ 1.5):
   - Post: 10 px `#272A37` from FLOOR up to y 800, curving over (radius 40) to a head at (590, 800).
   - Head: a 50×10 ellipse `#FCE9D2`, glow σ 14 α 0.6.
   - Cone: half_top 25 → half_floor 260, a=0.18.
   - Pool rx 300, ry 22.
4. Optional far horizon haze: a horizontal band y FLOOR−250…FLOOR, `#141720` α 0.4, σ 60 (the reference has a faint lift just above the floor).
5. Floor = the same glossy black, plus a reflection of the lamp post (alpha 0.12).
6. Optional: a pulse ring or text tags go here (UI agents).

### R5 — Rooftop / skyline at night (S2, S22) — the "romantic exterior"
1. BASE. Sky: top `#030306`, y 700 `#1C1C28` (haze behind the skyline), y 1100 `#0E0F14`.
2. **FAR skyline** (σ 4, ×0.85) between y 690 and 1130: blocks 110–260 wide, `#1D2034`/`#12161E`, lit windows 15×17 `#3D332F`→`#5A4A3A` (dim!), 20 % of slots.
3. **Off-screen warm glow** at the right edge: radial at (1080, 1080) r 220, `#FFD9A0` α 0.20, σ 40.
4. **Railing** (MID, σ 1.5) at y FLOOR−200…FLOOR:
   - Top rail 8 px `#2E323A` with a top rim of +12 L.
   - Balusters 6 px every 56 px, `#1E1B21`.
   - Bottom rail 6 px.
5. Sunset variant (S22): a sky gradient `#16131B` → `#3B2F2F` (y 470) → `#523C34` (y 700); a golden moon r 95 at (850, 470), `#CA9D69` with a soft glow σ 30 α 0.35; a string of 10 bulbs r 7 `#9C8373`–`#FFE6C0` along y 700–720; the wall below `#0E0F14`.

### R6 (bonus) — Two-light corridor / platform (S13, S14)
- BASE.
- Two CONEs at x 150 and x 930, angled inward 8°, a=0.20, half_floor 260.
- Mid object between them (MID σ 2.5): a door, or a train body x 0–1080, y FLOOR−650…FLOOR−90, `#292D33`, top band `#202124`.
  - Train windows: 190×200 rounded r 12, `#766246` (warm interior), with tiny grey passenger heads.
  - Doors `#2D2E31` with a diagonal glass glint (+10 L line).
- **One saturated stripe**: a 9 px line at y FLOOR−130 in our accent `#FFB547` (the reference uses red `#B93245`).
- Platform edge: a dashed line at FLOOR+15, dashes 38×5 `#2A2B30`, gap 38.

---

## 7. Shot-level dark-space rules (measured fractions)
- Lit area (L > 40) per frame: 6–15 % in R1/R3/R4, up to 25 % in the restaurant or a string-light room. **Never > 30 %.**
- The light always lands on the characters' feet / the action plane. The pool's centre is within ±120 px (on 1080) of the action centre.
- The top 30 % of the frame is (almost) always unlit, L ≤ 8. That is where the title or UI cards go.
- The bottom 22 % (below about 1500) is the reflection plus caption zone, L ≤ 6 apart from the reflections.

---

## GAP vs OUR VIDEO + EXACT FIXES

Measured on our `ep01_mix.mp4` (8 frames, scaled to 576): mean L **41–50** vs ref **18–33**. Pixels < L20: **8–35 %** vs ref **50–89 %**. Our side-column wall colours are `#2C2C3B`, `#26293A`, `#1F2236` (L 30–45, blue +15..+20 over red) vs ref `#08090C`–`#0B0C11` (L 8–12, blue +3..+5).

| # | What ours does (sets.py / comp.py) | Reference | Exact fix |
|---|---|---|---|
| 1 | `_bg_base` gradient `#0E1328`→`#1A2244` (navy, L 20–35); `cafe_bg` uses `#0C1126`→`#1C2547` | Neutral near-black `#030404`→`#0B0C11`, peaking just above the floor | Replace it with the BASE stops in §6. Remove the navy completely. Max wall L 12. |
| 2 | Floor `#141A33`→`#05070F` plus a **3 px seam `#2A3460`** (bright blue) plus **17 perspective lines** α 0.025 | Floor `#09090C`→`#030404`; seam +5 L neutral (`#141316`); no lines | Seam colour `#141316`, height 3. **Delete the perspective-line loop.** |
| 3 | **Two** pendants/cones at x 260 and 820, cone colour `AMBER #FFB547` α 0.22 → 0.02, hard polygon edges, glow_dot r 120 | **One** light per set; warm-neutral `#FFE3B8` at α ≈ 0.24 nearly flat top to bottom; edge feather σ 20; small halo | One CONE per set (§6 helper). Colour `#FFE3B8`, a 0.24→0.22, gaussian σ 20 on the cone layer. Shrink the halo to r 25, σ 12. Keep amber only for UI accents/props, not for light. |
| 4 | Pool: ellipse ry = width·0.13 ≈ 39 px, α 0.30, extends below the floor | Pool rx 342, ry 22–28, centre α ≈ 0.75 (L 130–170), clipped ~19 px below FLOOR | Pool per §6: brighter but thinner, clipped at FLOOR+19. |
| 5 | `bokeh_window`: frame `#2A2F4F`, gradient pane `#0B1030`→`#23295A`, 14 buildings, **32 %** lit windows `#FFCF7A` α 0.3–0.8, **16 coloured bokeh blobs** (amber/coral/sky) | Pane `#070B13` flat; skyline +4 L; 12–18 % lit windows `#8A7656`; moon plus stars; **no bokeh** | Rewrite as the R2 window. Delete the bokeh loop. Lit-window colour `#8A7656`, size 11×17, prob 0.15. |
| 6 | Wainscot `#161D3B` with panels (+3.5 % white strokes), rail `#2B3360` | At most a +4 L dado line | Delete the wainscot block. Optionally add a dado line at y 830, `#101114`, 3 px. |
| 7 | `shelf()` with brown `#5A3E2B` shelves and rows of cups at y 520 (two shelves) | No decorative clutter; the top 30 % is empty and black | Remove the shelves. |
| 8 | `plant()` green `#1E4A45`/`#2A6158` with a purple pot `#3A3352` | Only one plant in 3 videos, drawn **white/grey with a dark outline** (character style) on a dark pot | Remove it, or redraw: leaves `#D0D0D5`, outline `#0A0B0E` 2.5 px, pot `#202226`, only when the script needs it. |
| 9 | Café tables: bright saturated amber-orange tops (visually ~`#C58A3A`, not pixel-measured) on thin dark legs | Pedestal table 478 wide, top at FLOOR−193, lit `#665542`/`#75644F`, dark pedestal; props sit on it | R2 table recipe. |
| 10 | No per-layer blur at all (everything razor sharp) | Far σ≈4.5, mid σ≈2.5, action sharp (1080 scale) | Render far, mid and action into separate surfaces; `cv2.GaussianBlur` far σ 4.5 and mid σ 2.5 before compositing; multiply far RGB × 0.85. |
| 11 | Set pieces drawn as flat single colours (no top light) | Every volume has a top-down gradient (+25 %) and a 1–2 px top rim (+12 L) | Add `vol_fill(ctx, path, base)`: a linear gradient lighten(base, +25 %) → base, then stroke the top edge 2 px at lighten +12 L. |
| 12 | Vignette (`make_vignette`) is mild; our corners stay L ≈ 8–20 (blue) | Corners L 3; edges/centre ≈ 0.3; top and bottom 18 % ramps | Vignette: radial smoothstep centre (540, 1150), r 380→1250, factor 1→0.28, × a vertical ramp (top 0.45, bottom 0.55). Apply before UI. |
| 13 | Props on tables (cups) drawn in amber/brown | Props white `#E9E9EC` / `#DEDCDD` with a 2.5 px dark outline `#0A0B0E`; accents only in food/drink | Restyle `cup()` and all props: white fill, dark outline 2.5 px, accent fill only in liquid/food (amber coffee OK). |
| 14 | Same café set for most of the video | 6–10 different sets per 80 s, each reused 2–3 times (bookend) | Build R1–R6 as functions with parameters (light x, door/window/bed toggles). Cut sets every 3–5 s, and reuse the opening set at the end. |
| 15 | `FLOOR = 1340` (69.8 % H) | 71.5–73 % H (1370–1400) | `FLOOR = 1390`. Move the caption baseline accordingly; the reflection zone gets 1390–1650. |
| 16 | Overall frame statistics | mean L 18–33; 60–89 % px < L 20; lit area ≤ 25 % | Add an automated QA check per rendered frame: `mean(L)` must be in 16–34 and `(L<20).mean() ≥ 0.55` (UI-heavy frames may be exempt). Fail the render otherwise. |

**Sanity numbers to hit after the fix** (downscale our frame to 576x1024 and compare): side-column median at y=525 ≈ `#090A0F`; at y=25 ≈ `#030404`; cone interior L 55–70; pool centre L 130–170; window pane L ≤ 12.
