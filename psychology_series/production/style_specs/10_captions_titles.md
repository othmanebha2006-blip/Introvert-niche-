# 10 — Captions, titles, typography (agent a10)

All numbers measured with numpy on the 576x1024 reference frames, then converted to OUR canvas 1080x1920 (x1.875).
"%H" means a fraction of frame height. The TikTok watermark is ignored.

Images:
- `img/a10_title_in_v1.png`: v1 title entrance, frames 1,2,3,4,5,6,7,8,10,12,15,18,21,24 (read left to right, then top to bottom)
- `img/a10_title_out_v1.png`, `img/a10_title_out_v2.png`: title exit (fade, rise and blur)
- `img/a10_title_zoom_v1.png`, `img/a10_title_zoom_v2.png`: title letterforms at 3x
- `img/a10_cap_zoom_all.png`: caption at 4x (who / guy / MAN)
- `img/a10_capsamples_v1|v2|v3.png`: 40 caption samples per video
- `img/a10_cap_pop_v2_3625.png`: caption pop, frame by frame (v2 frames 3625–3642, "and" → "unreachable")
- `img/a10_cap_seq_v1_300.png`: 72 consecutive caption frames (v1 300–371)
- `img/a10_font_match.png`, `img/a10_font_match2.png`: font candidates against the reference
- `img/a10_ref_vs_ours.png`: reference against our ep01, title and caption bands at the same scale
- `img/a10_spec_mock_vs_ref.png`: the spec below rendered (right) next to the reference (left)
- `img/a10_label_mono_v2.png`: "3 MONTHS AGO" monospace time label

---------------------------------------------------------------------------------------------------
## 1. Title card (hook): the same template in all 3 videos

Layout. The values are the same to ±1 px in v1, v2 and v3, so it is a fixed template, not fitted per title.

| element | ref px (1024 tall) | OURS 1080x1920 | %H | spec |
|---|---|---|---|---|
| kicker ("PSYCHOLOGY", "5 SIGNS") | caps y 117–126 (cap height 10), centre y 121.5 | centre y **228**, cap height 19 | 11.9 % | Inter SemiBold (600), **26 px**, tracking **+7.6 px (0.29 em)**, colour **#7C7C82** (median 108–110 grey, glyph peak 134), no glow, no shadow. "PSYCHOLOGY" is 132 px wide → 248 px |
| line 1 (white) | caps y 140–170 (cap height 30.5), centre 155 | centre y **291**, cap height 57 | 15.1 % | Inter ExtraBold (800, opsz 14), **78 px**, tracking +2 px, ALL CAPS, white with a horizontal falloff (below). No glow, no stroke, no shadow |
| line 2 (accent) | caps y 186/187–217, centre 202 | centre y **379** | 19.7 % | the SAME font and size as line 1 (not smaller); accent colour with a glow |
| line pitch | 46–47 px | **88 px** | 4.6 % | = 1.13 × font size |
| underline bar | x 256–319 (64 wide), y 234–237 | **120 × 6 px**, centre (540, **442**) | 23.0 % | accent at about 75 % brightness (peak 167,65,84 against the text's 242,50,76). Flat ends. Gap of 32 px under the line-2 caps |
| line widths seen | v1 L1 321 / L2 400 px; v2 277 / 210; v3 372 / 210 | max 750 px | max 0.69 W | the size is NEVER shrunk to fit, so copy must be short: **≤ 14–15 characters per line** |

Font: Inter ExtraBold. Evidence: the G has a spur and a flat bar, the R has a straight leg, and the S and ? match. Rendered Inter EB at the measured cap height is 0.960–0.965 of the reference width on all 6 title lines (a constant ratio, so the same font with about +2.7 % tracking). Montserrat is 1.05–1.08 and varies; Plus Jakarta Sans and Manrope vary 0.89–0.95.

**Horizontal "spotlight" falloff on both lines.** This is a large part of the premium look. Brightness by x (v1 white line): 198, 217, 232, 242, 246, 249, 244, 238, 228, 216, 200. The red line goes from 242 at the centre to 179 at the edges. There is no vertical gradient (the rows measure flat, 241–247).
`mult(x) = clamp(1 − 0.28·((x − 540)/337)², 0.68, 1.0)` (OUR px). Multiply the text RGB by this.
- White line: #FFFFFF at the centre → #B8B8B8 at ±337 px.
- Red line: centre #F2324C (242,50,76) → edge #B3273A. For us, AMBER: centre #FFB547 → edge #BD8634.

**Accent glow (line 2 only):** the glyph mask, Gaussian blurred with **σ ≈ 8.5 px** (4.5 px in the reference), in the accent colour at **0.5 opacity**, screen-added under the text. Measured halo: +45 R at 2 px from the glyph edge, about +5 at 14 px. The insides of the counters lift to (100,10,22) against a background of 10. The white line has no glow (the pixel right under a letter is 5,4,9, which is background).

**Background behind the title:** flat near-black, #030303–#050407, with no props in the band y = 180–470 (OUR px). Every reference keeps this band empty.

### Title animation
- **IN:** starts at frame 3–4 (t ≈ 0.07–0.10 s). The WHOLE group (kicker, both lines, bar) scales from 0 about the anchor point (540, **296**), which is 15.4 %H, between line 1 and line 2. It is at FULL opacity from the first visible frame (max luminance 254 by frame 5). Fitted width ratios at 30 fps from the start:
  `0.13 0.40 0.70 0.94 1.08 1.14 1.14 1.11 1.07 1.02 0.99 0.98 0.97 0.98 0.99 0.99 1.00`
  Exact fit (error 2e-4): an underdamped spring with **ω = 17 rad/s, ζ = 0.52**
  `s(t) = 1 − e^(−8.84 t)·(cos 14.52 t + 0.609·sin 14.52 t)`, t in s from t0 = 0.067 s.
  This gives an overshoot of +14 % at about 0.2 s, an undershoot of −2.5 % at 0.40 s, and it is settled by 0.55 s.
  The v2 and v3 entrances are identical (same widths frame by frame).
- **HOLD:** static. No drift and no breathing.
- **OUT:** at the end of the hook sentence (v1 fades f161–169, where the sentence ends at 5.51 s; v2 ends at f99, 3.3 s; v3 at f70, 2.3 s). It takes **8 frames (0.27 s)**: opacity 1 → 0 (measured 100, 92, 81, 68, 58, 47, 39, 31, 24, 17 %, close to linear), **rise −19 px** (−10 px in the reference, accelerating), and a **vertical blur** growing from 0 to about σ 4 px (max gradient 189 → 45). There is no scale on the way out.

---------------------------------------------------------------------------------------------------
## 2. Captions (subtitles)

| property | reference measurement | OURS 1080x1920 spec |
|---|---|---|
| words on screen | **ONE word, always** (v1: 224 changes in 81 s, about 2.8 words/s). A hyphenated "one-word" shows as "one" then "word" | 1 word |
| font | heavy geometric grotesk: double-storey a, single-storey g, straight-tailed y, wide round o/e. Best match **Montserrat ExtraBold**: "unreachable" aspect 0.995, Inter EB 0.937, Poppins (single-storey a) ruled out. Visually it looks slightly heavier than 800 → use wght **820–850** | Montserrat (already in FONT_DIR as Montserrat[wght].ttf) |
| size | x-height 14 px (v2), 12–13 px (v1); v3 caps cap height 16 px. Montserrat-equivalent size 27.8 px (v2), 24.4 px (v1), 21–22 px caps (v3) | **50 px lowercase** (x-height 27.5 px = 1.43 %H). With an ALL-CAPS style, **42 px** |
| case | v1 and v2 lowercase, proper nouns kept ("Instagram"); v3 ALL CAPS. Apostrophes kept ("he's", "can't"); no commas or periods | lowercase, strip `.,`, keep `' ? !` |
| colour | core (254,254,255) = **#FFFFFF**. **No keyword colouring at all**: 0 red or amber caption frames in 9,339 frames scanned (the red hits were props) | #FFFFFF |
| outline | **none** (the 1 px ring is anti-aliasing, not a dark stroke) | remove our `stroke=5` |
| shadow | black, below only: background 21 → 4 at 2 px under the glyph, −11 at 4 px, −5 at 5 px; above, only −7 at 3 px | `#000` at **0.80** alpha, offset **dx +1, dy +4 px**, Gaussian **σ 3.5 px** |
| x | centred (centre x 287.5–291.5 of 576) | 540 |
| y | x-height-band centre: v1 863, v2 838, v3 826 (caps). Baseline 870 / 845 / 834 = 85.0 / 82.5 / 81.4 %H | text-box centre **y = 1571 (81.8 %H)**, baseline about 1584 |
| z-order | on top of everything, including characters (it overlaps legs and bodies; the shadow separates them) | top layer |
| lead | first caption at frame 2 while the voice starts at 0.09–0.12 s, so it appears on or 1–2 frames before the word | onset = word start − 0.04 s |
| duration | median 23–25 frames per word (p10 7–12, p90 58–105). A word stays through pauses until the next word | keep until the next word, then hard cut |

### Caption pop (in)
Seen frame by frame (`a10_cap_pop_v2_3625.png`, `a10_cap_seq_v1_300.png`): the old word vanishes in one frame (hard cut, no exit animation) and the new word appears tiny on that same frame. Normalised widths of clean single-word examples at 30 fps:
```
0.30 1.18 1.39 1.14 0.91 0.91 1.00 1.05 1.05 1.00 1.00
0.48 1.22 1.37 1.09 0.88 0.91 1.00 1.05 1.03 1.00
0.32 1.15 1.37 1.08 0.87 0.92 1.00 1.03 1.00 0.97 0.99 1.00
```
Fitted spring (error 0.012), starting at scale 0 on the onset frame: **ω = 39 rad/s, ζ = 0.30**
`s(t) = 1 − e^(−11.7 t)·(cos 37.2 t + 0.314·sin 37.2 t)`.
At 30 fps this gives `0, .41, 1.18, 1.35, 1.07, .87, .91, 1.02, 1.05, 1.01, .98, .99, 1.00`: a peak of **+35 % at 0.1 s**, an undershoot of −13 % at 0.17 s, +5 % at 0.27 s, settled by 0.37 s.
Scale about the centre of the text's own box (top 825 / base 845 → 821 / 848 at the peak, so the centre stays fixed). Opacity is 1 throughout. There is no y slide and no rotation.
A few words skip the tiny frame and land straight on the overshoot frame (it is a 30 fps sample of the same curve). Some long words have a slower, fuller wobble; the same spring covers them.

---------------------------------------------------------------------------------------------------
## 3. Other on-screen typography (labels)
- **Time label "3 MONTHS AGO"** (v2): a **monospace** bold font (JetBrains Mono / Space Mono style), ALL CAPS, colour #DBDAD8. 12 characters in 233 px (19.4 px pitch → about 0.28 em tracking). It sits in a dark pill 290 × 55 px (→ 544 × 103 px OURS) with fill about #1E1D1B (bg + 10), a 1 px border #2B2B2B, radius about 14 px (→ 26 px), centred near y 138 (→ 259, 13.5 %H). Recommend `ofl/jetbrainsmono/JetBrainsMono[wght].ttf` at wght 700, 41 px, tracking 11 px.
- **"THE NEXT DAY / TUESDAY"** (v1): a red dot, a grey tracked kicker and a big red heavy word inside a glass card. "TODAY 6:12 PM" inside the phone is monospace grey.
- **Card kickers** "TEXTS FROM HIM / DAY": tiny grey, wide tracking, the same treatment as the title kicker.
- **"#2"**: accent-coloured bold numeral next to a grey username.
- **Bubbles**: white pill, dark heavy text, typed character by character. Dashed-outline "thought" bubbles for unsent text. (Card and bubble geometry is covered by the UI-card agent.)
- Typography system: **Inter** for titles and UI, **Montserrat EB** for captions, **mono** for time and data labels. Accent used only for meaning.

---------------------------------------------------------------------------------------------------
## GAP vs OUR VIDEO + EXACT FIXES

Our current code: `ui.caption()` with `build_chunks(maxw=3)`, Nunito Black 62 px, y = 1452, stroke 5, amber active word, unspoken words at 50 % alpha, pop 0.86 → 1 with back_out over 0.16 s. Our title is in `ep01.s01_hook.uifn`.

| # | ours now | reference | fix |
|---|---|---|---|
| C1 | 3-word chunks with karaoke highlighting; unspoken words greyed at 0.5 alpha | 1 word, all white | `build_chunks(words, maxw=1, maxc=99)`, also splitting on `-`. Delete the `active`, `cur_i` and alpha-0.5 logic. If we keep amber, colour **at most 1 emotional keyword per sentence (≤ 8 % of words)**; the reference uses none. (A stored memory note says the user earlier asked for red/amber keyword captions as our own upgrade, so keep that sparing variant.) |
| C2 | Nunito Black (rounded, childish) | Montserrat ExtraBold | `font='Montserrat', weight` = variation axes `[830]` (or the named 'ExtraBold') |
| C3 | 62 px (x-height about 30 px = 1.56 %H) | x-height 1.37–1.43 %H | **50 px** (42 px if ALL CAPS) |
| C4 | y = 1452 (75.6 %H) | 81.8 %H | `y = 1571` (text-box centre) |
| C5 | dark #0B0F1E stroke of 5 px plus a soft shadow (alpha 0.67, dy 3.7, blur 5.6) | no stroke; a tight black shadow | `stroke=0`; shadow `fill=(0,0,0,204)`, offset (+1, +4), `GaussianBlur σ=3.5` |
| C6 | pop 0.86 → 1.0 (+14 % range), alpha fade 0.08 s | scale 0 → 1.35 → 0.87 → 1.05 → 1 spring, full alpha, hard cut | `sc = spring(t - w.t0 + 0.04, 39, 0.30)` with `spring(t,w,z)= 1 - exp(-z*w*t)*(cos(wd*t) + z*w/wd*sin(wd*t))`, `wd = w*sqrt(1-z*z)`, `sc=0` for t<0; `scale_about(ctx, 540, 1571, sc)`; alpha = 1. Pre-render the glyph image at **1.4× size** and draw it at scale/1.4, so the overshoot frames stay sharp |
| C7 | the caption ends at the chunk end | stays until the next word | `t1 = next.t0` (already); last word +0.6 s |
| T1 | kicker 30 px Nunito Bold #A6AFD2 (blue-grey, too bright), centre y 262 | Inter SemiBold 26 px, #7C7C82, tracking 7.6, y 228 | change it |
| T2 | line 1: 86 px Nunito Black at y 345; line 2: **60 px** amber at y 437 (smaller) | both lines **Inter ExtraBold 78 px**, centres **291 / 379**, tracking +2 px | the same size for both lines; rewrite the copy to ≤ 15 characters per line. "WHEN YOU'RE NOT LOOKING" at 78 px is 1189 px wide, wider than the frame (e.g. "WHY HE STARES" / "WHEN YOU'RE AWAY?") |
| T3 | flat colours | horizontal spotlight falloff | multiply text RGB by `clamp(1-0.28*((x-540)/337)**2, .68, 1)`. In cairo: fill the text path with a `LinearGradient(203,0,877,0)` with stops 0: col×0.72, 0.5: col, 1: col×0.72 (add stops at 0.25 / 0.75: col×0.93) |
| T4 | no glow on the amber line | accent glow σ 8.5 px, 0.5 opacity | blur the line-2 alpha mask (`cv2.GaussianBlur σ=8.5`), tint AMBER, ×0.5, screen-composite under the text |
| T5 | underline 80 × 6 at y 486, full amber | 120 × 6 at y 442, about 75 % brightness | `rectangle(480, 439, 120, 6)`, AMBER × 0.78 |
| T6 | the title fades in (0.01 s), drifts in scale 1 → 1.03, fades out over 0.25 s | spring scale-in from 0 (ω 17, ζ 0.52) at t = 0.067 s, anchor (540, 296), full alpha; static hold; out = 0.27 s linear fade + rise of 19 px + vertical blur up to σ 4 | wrap the whole title in a `push_group` and `scale_about(ctx, 540, 296, spring(t-0.067, 17, 0.52))`. Exit at the end of the hook sentence: `a = 1-prog(t, te, 0.27)`, `dy = -19*prog²`, and apply a vertical box/Gaussian blur of `4*prog` px to the title layer (numpy: `cv2.GaussianBlur(layer, (0,0), sigmaX=0.01, sigmaY=4*p)`) |
| T7 | cups, shelves and lamp cones behind the title (y 170–260) | empty near-black band y 180–470 (#030303–#050407) | sets: keep the title band clear during the hook, or darken it with an overlay gradient (black at 0.85 alpha from y 150–480, feathered 120 px) |
| L1 | — | mono time labels | add JetBrains Mono 700 for timestamps and data labels |

**Fonts to download** (google/fonts raw; our `text_img` loads `{FONT_DIR}/{font}[wght].ttf`):
- Inter: `https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf`. Save it as `Inter[wght].ttf`, or make the loader accept `[opsz,wght]`. Its named instances are Thin…Black (ExtraBold works with `set_variation_by_name`); for exact control use `set_variation_by_axes([14, 800])`.
- Montserrat: already present (`Montserrat[wght].ttf`); otherwise `.../ofl/montserrat/Montserrat%5Bwght%5D.ttf`
- JetBrains Mono: `https://raw.githubusercontent.com/google/fonts/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf` (verified reachable)

A PIL/numpy mock of this spec (`a10w/mock.py` in the scratchpad) renders as in `img/a10_spec_mock_vs_ref.png`. Title and caption geometry, weight, falloff and glow line up with the reference.
