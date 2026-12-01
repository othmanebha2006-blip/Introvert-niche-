# Stadium crowd strip: reverse-engineered spec

Sources: V3 f664 (Atletico, start of shot, used for the base geometry), V3 f760/f830, V1 f540 (Barca), V1 f1250/f1270 (Benfica).
Tags: [M] = measured with numpy/cv2, [L] = seen in 4-10x zoom crops, [G] = guess or inference.
Scale: 576x1024 -> 1080x1920 is x1.875.

Comparison crops:
- /tmp/claude-0/-home-user-Introvert-niche-/a8f70d42-1194-5833-830c-5af32c7d61b2/scratchpad/finish/crowd_compare_full.png (full width, reference upscaled vs ours)
- /tmp/claude-0/-home-user-Introvert-niche-/a8f70d42-1194-5833-830c-5af32c7d61b2/scratchpad/finish/crowd_compare_zoom.png (same physical area, zoomed)
- Working crops and scripts: /tmp/claude-0/-home-user-Introvert-niche-/a8f70d42-1194-5833-830c-5af32c7d61b2/scratchpad/finish/crowd/

## 1. Vertical layout (base framing at the start of a shot, before the camera zoom)

| item | 576 px | 1080 px |
|---|---|---|
| strip top (back-row head tops) [M] | y 250 | y 469 |
| front-row body bottom [M] | y 396-397 | y 743 |
| strip height [M] | ~147 | ~276 |
| white gap under the crowd [M] | 6-7 (y 398-404) | 12 |
| black rail [M] | y 405-409: 3 px solid plus 1 px antialiasing each side (core ~3.5) | 7 px solid, y ~759-766 |
| rail colour [M] | (12-17, 12-17, 12-17), neutral near-black. The crowd outline is warmer. | same |

- The rail runs full width, with plain white (254) above and below [M].
- The 576-px values are identical at V3 f664 and V1 f540, because both shots use the same template [M].
- Nothing sits above the back row: plain white. There is no gradient, vignette or shadow anywhere (white measured 253-255) [M].

## 2. Rows

There are 7 rows [M] (seven skin-tone peaks in every clean frame). The back row is row 0.

| | 576 px | 1080 px |
|---|---|---|
| head-centre y, rows 0-6 [M] | 256.6, 276.5, 296, 315.5, 335.3, 355, 374.5 | 481, 518, 555, 592, 629, 666, 702 |
| vertical pitch, constant (no perspective) [M] | 19.7 | 36.9 |
| horizontal pitch, growing linearly toward the front [M] | 14.65 + 0.69*i: 14.65, 15.3, 16.0, 16.7, 17.4, 18.1, 18.8 | 27.5 + 1.29*i: 27.5, 28.8, 30.0, 31.3, 32.6, 33.9, 35.2 |

- Front-to-back size ratio is about 1.28 [M]. The same 0.7 px/row step was measured in V1 f540, V1 f1270 and V3 f760.
- Positions are a strict grid: x jitter is under 1 px [M].
- Alternate rows are staggered by half a pitch, brick pattern [L] (phase not measured numerically).
- Figures run full bleed, cut at the left and right frame edges [L].
- Sharpness is the same in every row: Laplacian variance 13.6k-16.8k with no trend, gradient p99 163-169 [M].
- Back rows are not darker: mean skin luminance per row is 155-174 with no trend [M].
- There is no blur and no depth fade.

## 3. Figure (row i, p = horizontal pitch of that row)

**Head** [M/L]
- A circle. Outer diameter is about 0.85*p [M, approximate].
  - At 576 px: back row ~12.5, front row ~15-16.
  - At 1080 px: back row ~23.5, front row ~30.
- Neighbouring heads almost touch: 1-2.5 px gap at 576 [M, from outline-pair spacing].

**Hair** [M/L]
- A flat-bottomed cap over the upper half of the head. The hairline sits at the head centre (measured 0-0.5 px below it).
- Fill only. No outline stroke along the hairline [M]: the profile goes hair to skin directly, with no dark line.
- About 60% of heads have hair. The rest are a plain skin circle [M].

**Body** [M/L]
- A rounded "tombstone" shape.
  - Width about 0.96*p, so neighbouring bodies nearly touch.
  - Top corners strongly rounded, radius about 0.4*width (shoulders) [L].
  - Bottom corners radius about 0.2*width [L].
- The body sits behind the head and its top is hidden by the head.
- The visible body runs from about head bottom - 2 px down to head centre + 1.05*p.
  - Front row at 576: head centre 374.5, bottom 395.
  - At 1080: bottom is head centre + ~37 px.
- Rows overlap continuously. The heads of row i+1 cover the bodies of row i, so each back body shows only about 7 px (576) or 13 px (1080) of shirt between head rows [M, from the red-shirt band of 263-270].
- There is no white horizontal gap between rows [M/L].

**Draw order** [G, consistent with what is seen]
- Back row to front row.
- Within each figure, body then head.
- Within a row, any order (bodies barely overlap).

**Outline** [M]
- About 1.3-1.6 px at 576, so 2.5-3 px at 1080.
- Dark warm brown-black. Core about (30,20,16); antialiased median (35-70, 22-46, 18-38).
- The same outline is used on heads and bodies, including white shirts.

## 4. Palettes (kmeans per head/shirt sample, % of figures) [M]

**Skin**, about equal shares:

| colour | share |
|---|---|
| (249,227,212) | 20% |
| (245,215,198) | 15% |
| (229,185,152) | 17% |
| (195,142,107) | 20% |
| (136,91,66) | 24% |

**Hair**, applied to 60% of heads:

| colour | share |
|---|---|
| black (24,17,15) | 28% |
| very dark brown (47,32,23) | 22% |
| brown (92,59,40) | 25% |
| blond (200,164,102) | 20% |

**Shirts**: 2-3 team colours in roughly equal shares.

| team | colours and shares |
|---|---|
| Benfica | red (210,14,28) 47%, white (252,250,248) 46% |
| Atletico | red (196,57,45) 50%, white 50% |
| Barca | blue (16,73,136) 36%, garnet (142,11,59) 32%, yellow (241,212,86) 31% |
| Juve | black (25,20,20) 40%, white 32%, yellow (243,214,88) 28% |

- A Bulls equivalent would be red (206,17,65) about 45%, white about 45%, black about 10%. The black share is a guess [G]. The reference never uses black-heavy crowds, except Juve.
- White shirts are paper-white, the same as the background. They are separated only by the outline [M].
- Shirt colours come in clumps, not i.i.d.: same-colour patches 3-6 figures wide across 2-4 rows, giving diagonal and blob shapes [L, clearly visible in both full-strip crops].
  - Suggestion: pick the colour from low-frequency value noise (cell about 4p by 3 rows) plus about 25% random flips [G].

## 5. Motion [M]

**Camera**: the whole frame slowly zooms in (Ken Burns) at about +0.09%/frame in shot.
- Centre about x 278-288, y about 512-540.
- The rail moves from y 408 to 398 over about 180 frames.

**Crowd**: after homography alignment to the rail, every figure bobs vertically on its own.
- Horizontal motion dx ≈ 0.
- Period about 42 frames (1.4 s at 30 fps). The aligned residual peaks at a lag of 18-24 frames and is back to the noise floor at 702-708 frames vs 664.
- Amplitude about ±1.2 px at 576, so ±2.2 px at 1080. Median |dy| at half-period is 1.17, p90 2.45.
- Each figure has a random phase. No per-row coherence: the per-band median dy is about 0.
- The head and body most likely move together [G].
- Suggested implementation: `y_off = 2.2*sin(2*pi*t/1.4 + phase_k)` at 1080.
  - A pre-rendered static strip is wrong: it needs a per-figure sprite offset per frame, or 42 cached frames that loop.

## 6. Differences vs ours (`arena()` in render_bulls1996_v3.py, v5 frame at 25.9 s, measured) [M/L]

1. **Rows**: 5 rows at a 44 px pitch; the reference has 7 rows at 36.9 px.
   - Our strip is about 255 px tall (514-769 in the video frame); the reference is about 276.
2. **Horizontal pitch**: ours is a constant 44 px; the reference grows 27.5 → 35.2 px from back to front, so its figures are about 35% smaller and denser.
3. **Heads**: ours are 30x32 ovals; the reference uses circles of 23.5 → 30 px growing per row.
4. **Hair**: ours is a chord with a black outline, which draws a black line across the forehead. The reference has no line at the hairline, and its hair fills exactly the upper half.
   - Our hair options include None, but the shares differ: ours is about 20% bald and 40% black; the reference is about 40% bald.
5. **Bodies**: ours are 42x44 rounded rects with radius 12 drawn below the head (top y+22).
   - In the reference they are tombstones with big shoulder radius, width 0.96p, mostly hidden by the next row's heads.
   - Ours show white horizontal gaps between rows; the reference has none.
6. **Bottom**: our front-row bodies are cut flat by a white rectangle at top+228, and the rail at top+224..231 overlaps it, so there is no white gap and the rail sits directly on the bodies.
   - Reference: front bodies end with rounded bottom corners at 743, then a 12 px white gap, then a 7 px rail (y 759-766 at base framing).
   - Our rail is 8 px (top+224..231) and touches the crowd.
7. **Shirt palette**: ours is (BULLS, BULLS, BLK, WHITE, BLK), about 40% black. Black shirts make our strip far darker and heavier than any reference crowd except Juve.
   - The reference shares are about 50/50 team colour and white, chosen in clumps; ours are i.i.d. per figure.
8. **Skin palette**: ours ends at (110,72,50), which is darker than the reference's darkest (136,91,66). The reference light tones are pinker: (249,227,212) and (245,215,198).
9. **Outline**: ours is INK, 3 px at 1080, which matches the reference thickness. The reference colour is warm dark brown (about 30,20,16) rather than pure black, and with figures 35% smaller it reads finer.
10. **Motion**: ours is static (pre-rendered background). The reference bobs each figure ±2.2 px at 1080 with a 1.4 s period and random phases.
11. **Position**: ours sits at strip top 548 in code (514 in the frame at 25.9 s, after the camera move). The reference template puts the strip at y 469-743 with the rail at 759 (1080 coordinates, before zoom).
    - Keep whatever our stage layout needs, but keep the 12 px gap and 7 px rail relation.
