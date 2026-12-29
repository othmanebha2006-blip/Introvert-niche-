# Hook + typography spec (1080x1920, 30 fps, f = frame number, t = f/30)

Measured from v1 (Mexico), v2 (Monaco), v3 (Albania). All three hooks use the SAME timeline and maths.
Labels: [M] = measured/fitted with small error, [E] = estimate by eye or from few samples.

## 0. Timeline
| f | what |
|---|---|
| 0-131 | blue "night" globe spins, hook text already on screen at f0 (no entrance), knife vibrates above globe |
| 91 | country borders switch on (hard cut, no fade; f90 has none) |
| 117 | rotation reaches the target and stops; knife vibration also reaches 0. Hold f117-131 (only the slow zoom continues) |
| 132 | **full white frame** = hit. THERE IS NO DROP / STAB ANIMATION. The knife simply is in the target when the flash clears |
| 133-142 | flash fades, new palette, title pops, globe shakes, knife rocks, rings pulse |
| 175-185 | subtitle pops in |
| 216 | hard cut to scene 1 |
Voice: "Where do you wake up this time?" f0-53, silence, country name spoken f~140, subtitle f~179.

## Coordinate system
Everything of the globe group (globe, ring, shadow, knife, pulse rings, glow) is drawn in "globe units" around the centre and scaled by s:
`ctx.translate(540+shakeX, 960+shakeY); ctx.scale(s,s)`; globe radius **R = 430**. Stars, background and text do NOT zoom or shake.

Zoom s [M]:
- f 0..131: `s = 1 + 0.06*f/132` (linear)
- f >= 132: `s = 1.155 + 0.00049*(f-132) - 0.111*exp(-(f-132)/8.6)`
  check: 134 1.06, 138 1.10, 142 1.127, 146 1.140, 150 1.150, 160 1.165, 170 1.173, 180 1.179, 200 1.189, 215 1.196

## A. Globe (f 0-131)
- centre (540,960) [M]. R=430 (806 -> 912 px diameter over the hold).
- Draw order: background, stars, vignette-free ring disc, ocean, land+borders, facet shadow, outline, (glow, highlighted country, pulse rings), knife, text, vignette.
- **Ring / atmosphere**: flat solid disc radius **473** (=1.10R) behind globe, `#2e3e62`. Hard edge, no glow. Visible band = 35.5 units.
- **Globe outline**: stroke centred on R=430, width **15**, `#11111c` (use #14121c). 
- **Ocean**: radial gradient centred at (-80,-105) units (upper-left), distance -> colour [M]:
  0 `#5b87b2`, 75 `#567aa4`, 135 `#4f7097`, 195 `#47648b`, 255 `#3e577a`, 315 `#384e71`, 375 `#304465`, 435 `#293959`, 495 `#24314f`, 540 `#202a48`.
- **Land** `#a4a072`, coast stroke 5-6 units `#14121c`, round joins [E]. Borders same colour, ~4-5 units.
- **Facet shadow**: one flat polygon, FIXED to the screen (does not rotate with the land), clipped to globe:
  `(120,-413) (250,-172) (190,0) (237,172) (63,425)` then close around the right side outside the globe (430,430),(430,-430).
  Fill black-violet alpha ~0.38: land becomes `#64604c`, ocean right side about `#26304f` -> `#1b2038` at the rim.
- **Projection**: orthographic, north up, roll 0 (fit error <0.5 deg) [M]. Data: Natural Earth **110m** land + 110m countries matches the coast detail.
- **Rotation** [M, max error 1.1 deg, mean 0.14, same in all 3 videos]:
```
rem   = 1420 * Math.pow(Math.max(0, 1 - f/117), 2.6)      // degrees left to travel
lon0  = targetLon + rem                                    // centre longitude; land moves to the RIGHT
lat0  = targetLat + 10*Math.sin(rem/1420 * 7.0)            // +-10 deg nodding, ends at 0
```
  speed: 31.5 deg/frame at f0, 23 f20, 17 f40, 10 f60, 5 f80, 1.4 f100, 0 at f117. No motion blur, no overshoot.
- Final centre (lon,lat): Mexico (-102.35, 10.14), Monaco (7.24, 34.06), Albania (19.86, 34.06). Rule: lon = target lon, lat = min(34, target lat - 10), so the target sits a bit above the middle.
- **Background**: `#1c2335` flat + vignette (section F). 
- **Stars**: ~30 tiny round dots r 1.5-3 px, colour #ffffff at alpha 0.15-0.45, static, slow alpha twinkle. Real positions in the free zones: (788,368) (779,411) (841,426) (24,426) (609,1446) (810,1461) (897,1468) (810,1541) (115,1548) (43,1619) (529,1685) (425,1706) (352,1757) (16,1779) (690,1779) (978,1781) (153,1815) (1025,1820) (25,1908) (287,1909) + a few random at top. They stay visible after the hit.

## B. Knife
Polygon in globe units, origin = TIP, already in REST pose (leaning slightly right); rotate about the tip by `dev`. Overlay checked on v1 f131, v2 f60, v2 f205: exact.
- Blade: `(-18,-317) (55,-317) (50,-163) (0,0) (-21,-163)`; light `#f8f8e8`.
- Dark half (right of ridge): `(19,-317) (55,-317) (50,-163) (9,-36) (15,-163)`; `#c7b597`. The lowest 35 units are solid outline colour (strokes merge).
- Cap/pommel (mushroom dome): start (-34,-330); C (-14,-362)(0,-383)(18,-383); C (36,-383)(50,-362)(70,-330); C (40,-311)(-4,-311)(-34,-330). `#963829` (v1/v3 look `#8b3526` through the vignette).
- Outline everywhere width **10**, `#14101a`, round joins. Draw blade first, cap over it. No handle other than the cap, no shading on the cap.
- **Idle position**: tip at (+14.5, -226) units (over the upper globe, clear of the hook text). It scales with s, y never bobs.
- **Idle vibration** [M, error 1 px]: `dev = 0.089 * Math.max(0,1-f/117) * Math.sin(0.8665*f)` rad (period 7.25 frames, +-5.1 deg at start fading linearly to 0 at f117). = cap top moves +-31 units sideways.
- **After hit**: tip exactly on the projected target point. Target in units: Mexico (-11,-78), Monaco (0,-72), Albania (0,-62). It jumps there between f131 and f133 (down ~150 units), hidden by the white frame.
- **Hit rock**, dev in degrees per frame: 133 +6.2, 134 +4.6, 135 -0.8, 136 -3.8, 137 -2.9, 138 0, 139 +1.4, 140 +0.7, 141 -0.8, 142 -0.4, 143 +0.3, 144 +0.6, 145 +0.2, 146 -0.5, 147 -0.9, 148 -0.5, 149 +0.3, 150 +0.7, 151 +0.4, 152 -0.1, 153 -0.4, 156 +0.1, 158 +0.3, 162 -0.1, then 0. (period ~6.3 -> 8 frames, decaying)
- No squash and stretch on knife or globe.
- Small target dot (visible in v2 only, tiny state): ring at the tip, radius ~11 units: black outline 6, yellow `#fbeb57` inside. For small countries draw this; for big ones fill the country instead.

## C. Hit and after
- **Flash**: white over everything (under the vignette: corners stay darker). `alpha = min(1, 1.2*exp(-(f-132)/3))` : 132 1.0, 133 .86, 134 .62, 135 .44, 136 .32, 137 .23, 138 .16, 139 .12, 140 .08, 142 .04 [M].
- **Shake** (globe group only, px at 1080; from v2, same style in others) dx,dy:
  133 5,10 | 134 -8,8 | 135 -7,11 | 136 9,11 | 137 8,11 | 138 8,13 | 139 11,10 | 140 -5,-5 | 141 -8,-5 | 142 -9,-5 | 143 0,-5 | 144 -9,11 | 145 -10,10 | 146 9,10 | 147 7,9 | 148 4,9 | 149 0,9 | 150 2,8 | 151 -4,7 | 152 -6,3 | 153 -7,3 | 155 4,3 | 156 6,5 | 158 1,3 | 160 -1,3 | 162 1,1 | 164 -2,2 | 168 0,0.
- **Pulse rings** [M]: 3 rings centred on the target, start at f132. For i=0,1,2: `p = ((f-132)/43 + i/3) % 1; r = 40 + 300*p` units (7 units/frame, a new ring every 14.3 frames, 100 units apart). Stroke **8** units, colour `#ffb8a0`, `alpha = min(0.95, 1.2*(1-p))`. In the bright version alpha x0.5.

### Dark/red palette (v1, v3; bad place)
| part | hex |
|---|---|
| background | `#171312` (vignette to #0b0a09) |
| ring disc r 473 | `#2a1a1b` |
| outline | `#130f12` |
| ocean, same gradient centre | centre `#383234` -> mid `#262223` -> edge `#1a181a` |
| land lit / in shadow | `#6a6462` / `#474241`, borders `#14100f` |
| glow | radial at target, r 0-260 units, `rgba(255,75,50,a)`: a .92 @0-20, .6 @100, .38 @150, .19 @200, 0 @260. Over land AND ocean |
| highlighted country | fill `#f24b27` (v1 Mexico full country), black outline 6 on top of glow |
Resulting ocean colour at distance 20/60/100/150/200/250 from the target: e04c3a c54532 a44331 7c3e37 573835 3a3334.
Borders inside the glow get tinted dark red because the glow is above them.

### Bright/money palette (v2; good place)
| part | hex |
|---|---|
| background | `#2592d7` |
| ring disc | `#eedd45` |
| outline | `#121018` |
| ocean | light `#59c0f2` near centre -> `#2f91d2` -> `#2687c9` edge; in shadow `#1f5885` |
| land lit / in shadow | `#aeea92` / `#688f56` |
| glow | radial at target r 0-430: `#fbe94f` a .95 @0-40, .6 @110, .4 @170, .2 @260, 0 @400 |
| bills | 273x115 px, fill `#9be388`, outline 5 `#14121c`, inner rect line 2.5 `#4d8a50` inset 12, centre circle r 27 `#b9c59a` with thin dark-green line, two short dashes left and right [E sizes] |
| confetti | rects ~16x26 px, `#ff5f7f #5ff0f0 #ffe94a #ffffff #7df09a`, no outline |
Bills: about 10-12 on screen, already falling at f133, 12-13 px/frame down, spin 2-4 deg/frame. Confetti ~40 pieces, ~17 px/frame, tumbling. Both drawn over globe and knife, UNDER the text.

### Title pop (country name) scale by frame, both v1 and v3 identical [M]
133 .87 | 134 1.24 | 135 1.29 | 136 1.19 | 137 1.09 | 138 1.075 | 139 1.075 | 140 1.067 | 141 1.046 | 142 1.023 | 143 1.009 | 144 1.009 | 145 1.02 | 146 1.02 | 147 1.014 | 148 1.002 | 149+ 1.0. 
Scale about x=540 and the BASELINE (baseline stays at 285.5). Full opacity, only the flash covers it. Not affected by shake.

### Subtitle pop [M, error 0.6%]
`t=(f-175.5)/9; scale = easeOutBack(t)` with s=1.70158: `1+2.70158*(t-1)^3+1.70158*(t-1)^2`.
176 .24 | 177 .62 | 178 .87 | 179 1.025 | 180 1.083 | 181 1.10 | 182 1.075 | 183 1.033 | 184 1.008 | 185 1. About x=540 and the baseline.

## D. Hand font = **Patrick Hand** Regular (match correlation 0.94-0.97, letter spacing 0, no bold)
All centred with textAlign center at x=540. y = alphabetic baseline. `lineWidth` = full canvas stroke width, stroke first (lineJoin round), then fill.
| text | size | baseline y | fill | lineWidth | shadow |
|---|---|---|---|---|---|
| hook line 1 "Where do you wake up" | 108 | 189.4 | `#ebeaeb` | 12-14 `#100f16` | soft dark halo: shadowBlur ~8-14, offset 0, alpha .75 |
| hook line 2 "this time?" | 108 | 305.6 | `#eba13f` | 12 | same |
| title dark version (MEXICO, ALBANIA) UPPERCASE | 216 | 285.5 | `#ebeaeb` (seen as #d3d1d2 under vignette) | ~8, almost invisible on the black | - |
| title bright version (MONACO) | 240 | 285.6 | `#ebeaec` | **38** `#14121a` | none |
| subtitle dark (Jalisco, The Accursed Mountains) | 120 | 420 | `#eb8038` (seen #e67c35) | 8 | small halo |
| subtitle bright (The penthouse) | 120 | 420 | `#f1ee55` | **18** `#14121a` | none |
| big counter (1 -> 159, v3 f2069-2215) | 248 | 399.4 | `#e0452b` | **36** `#14101a` | none |
- Title text is UPPERCASE, subtitle normal case. Text widths: hook line 1 x 129-952; MEXICO 231-851; MONACO 158-924; "The Accursed Mountains" 22-1054 (no auto-shrink on subtitles).
- Counter: integer only, `value = 1 + 158*smoothstep((f-2083)/88)`, holds 1 before and 159 after, no scale pop, no comma, centre stays 540.
- Same font is used inside the scenes (BUSES, TAXES, 1M + 1M = ?, search bar text).

## E. Captions = **EB Garamond Bold (700)** (correlation 0.94-0.98; Cormorant/Crimson are worse)
- Size **108**, centre x=540, baseline **y=1190.6** always. Letter spacing 0. One line only.
- Shrink: `size=108; while (measureText(txt).width > 900) size -= 4;` (seen: 104, 96, 92, 84, 76, 64, 48). Baseline does not change.
- Fill `#fbf9f7`; stroke lineWidth **12** at size 108 `#120f12` (about 0.11*size when smaller), round joins; drop shadow: canvas `shadowColor rgba(0,0,0,.85); shadowBlur 28; shadowOffsetY 5` (gaussian sigma 14).
- Entrance: scale .88, .926, .98, 1.0 on frames 0,1,2,3 (linear, 0.1 s, about x=540 and baseline). Opacity 1 from the first frame. No exit animation, it just disappears.
- Captions are above the vignette and do not follow scene cuts, zoom or shake.
- **Chunking**: per clause/sentence (never across . , or a new "and" clause). Take 3 words at a time; if exactly 4 words remain, show all 4 (never leave 1 orphan word). 7 words = 3+4, 5 = 3+2, 6 = 3+3, 9 = 3+3+3. Max seen 4 words / 23 characters (search line excepted).
  Examples: "He just has | to wait at | the bus station"; "At school | your best friend | doesn't come to class"; "You take the | one with the slide"; "If you're tall | enough to hold | a gun"; "And in your pocket | your phone lights up".
- Punctuation: full stops and commas removed; `?`, apostrophes and curly quotes kept ("A job ... Good money.” as one quoted speech). Sentence case kept. Numbers as digits: "You're 7", "for 3 days", "130,000".
- **Timing**: chunk appears at the start of its first word (within +-3 frames), stays until the next chunk (0-1 empty frame between), and before a pause disappears ~0.1 s (2-4 frames) after the last word ends. Silence = no caption. During the hook f0-215 there are no captions.
- **Smaller variation**: only the final call line `Search “how to move to Monaco”` (size 64), `Search “Albania blood feud”` (76), `Search “the searching mothers of Mexico”` (48): one line, same y, straight from the shrink rule, not a different style.

## F. Vignette (above scene and hand text, below captions)
Radial black, centre (540, 875). [M fit, error ~1 level]
- dark videos (v1, v3): alpha 0 at r 500-600 -> .60 at r 1160 (x squash ~1.1). Text at the top loses ~10%.
- bright video (v2): alpha 0 at r 850 -> .49 at r 1310.

## Not certain
Coast/border stroke widths, bill and confetti sizes/speeds and the star count are eye estimates. Shake numbers come from v2 only. Title pop formula is not known: use the table.

## Fonts on disk
- /tmp/claude-0/s/246927730724/scratchpad/dl/fonts/PatrickHand-Regular.ttf
- /tmp/claude-0/s/246927730724/scratchpad/dl/fonts/EBGaramond-Bold.ttf (static 700, made from the variable file)
- /tmp/claude-0/s/246927730724/scratchpad/dl/fonts/EBGaramond[wght].ttf (original variable; EBGaramond-Variable.ttf is the same file)
