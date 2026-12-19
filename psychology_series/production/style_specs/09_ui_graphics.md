# 09 — UI / infographic elements (cards, gauges, phones, bubbles, pills, rings)

Reference = @unknown_myths0 V1/V2/V3 (576x1024, 30 fps). All "ref px" are measured on the 576 frame; **ours = ref × 1.875** (1080x1920). %H = fraction of frame height, %W = fraction of width.
Frame numbers are 1-based jpg indices (frame N = t (N-1)/30).

Crops (all in `/tmp/claude-0/s/364516040362/scratchpad/analysis/img/`):
| file | what |
|---|---|
| a09_v1_speech.png | white speech bubble "I need to be alone." (V1 f118) |
| a09_v1_phonechat.png | phone chat card + date card "THE NEXT DAY / TUESDAY" (V1 f360) |
| a09_v1_datecard.png | date card detail (V1 f200) |
| a09_v1_notif_pill.png | "● BOSS: call me. NOW" notification (V1 f90) |
| a09_v1_gauge_low.png / a09_v1_gauge_max.png | "HIS INTEREST?" gauge, LOW state and MAX state w/ red pulse rings (V1 f601 / f676) |
| a09_v1_pill_compart.png | solid accent pill "• COMPARTMENTALIZATION" (V1 f1006) |
| a09_v1_cortisol.png, a09_v1_modeswitch.png, a09_v1_threat.png, a09_v1_plancards.png | tube meter, FEEL/FIX switch, THREAT progress bar, stacked tag cards |
| a09_v1_follow.png | follow-CTA phone profile card (V1 f1396) |
| a09_v2_barchart_notif.png | "love you ❤" notification + "TEXTS FROM HIM / DAY" bar chart (V2 41.1 s) |
| a09_v2_priorities.png | "HIS PRIORITIES" ranked list card (V2 100.5 s) |
| a09_v2_calendar_thought.png | tear-off calendar "TIME PASSED / MONTH 1" + dark thought bubble "stay?" |
| a09_v2_daycounter.png | "DAYS WITHOUT A FIGHT 21" |
| a09_v2_commentbar.png, a09_v2_feltthis.png | comment input bar + scattered comment chips |
| a09_v3_argtags.png | tilted accent-outline tags "WE NEED TO TALK." (V3 8.0 s) |
| a09_v3_notif_youup.png | message notification "Jake / you up?" |
| a09_v3_replay.png | "◀◀ REPLAY 04" VHS memory card |
| a09_v3_sendto.png | "SEND TO" list with highlighted row + ring |
| a09_v3_profilegrid.png | profile header + 2x3 post grid |
| a09_v3_thought_glass.png | glass thought ellipse w/ trailing circles |
| a09_v3_commentbox.png | "ADD A COMMENT / my story:" bar + chevron |
| a09_v3_weekcard.png, a09_v3_clock.png, a09_v3_ring.png | WEEK progress dots, red LED clock, highlight ring |
| a09_ours_sendto.png, a09_ours_pill.png, a09_ours_bubble.png | the same element types in OUR ep01 render |
Working montages (frame-by-frame animation strips) are in `/tmp/claude-0/s/364516040362/scratchpad/a09/` (sp.png, chat.png, needle.png, compart_in.png, date_in.png, follow_anim.png, v3tags.png, dots.png, notif.png).

---------------------------------------------------------------------------------------------------

## 1. The design system in one paragraph

Every UI piece in all 3 videos is built from the SAME kit: **neutral charcoal "dark glass"** panels (no blue tint) with a 1–1.5 px grey hairline border and a brighter top edge, **one accent colour** used in exactly three ways (solid glowing fill / 2 px outline over a dark accent-tinted fill / accent text), **white or grey Inter-style neo-grotesk** text (not rounded), a **monospace** face for all data/timestamps/system text, wide-tracked small-caps **kicker labels** in grey, **skeleton placeholder bars** instead of fake text, and **one spring "pop" animation** with a large overshoot + visible undershoot for everything that appears. UI is big (cards 0.5–0.86 W), sits in the upper 8–45 % of the frame above the characters, and lives in world space (it receives the slow camera push-in).

## 2. Colours (measured)

| token | ref value | where measured |
|---|---|---|
| frame bg behind UI | `#060608` – `#0A0B0F` | V1 f360/f601 |
| glass fill top | `#17181C` – `#1A1E21` | phone f360 y≈245, gauge f601 |
| glass fill bottom | `#0E0F13` – `#121317` | phone lower body |
| glass header strip (phone) | `#141720` (a separate, very slightly bluer band 0–55 px from top, then hard step to `#0E0F13`) | f360 x=400 |
| border (hairline) | `#38393D` / `#3B3C40` at top edge, fading to `#202125` on sides/bottom | f360, f601 |
| inner faint glow | centre of phone body `#151723` vs edge `#0E0F13` — a ~ΔL+6 radial lift, r ≈ 0.4 W | f360 |
| speech/chat bubble fill | `#F5F6FA` / `#F6F7FB` (cool off-white, NOT pure white); 1 px edge pixel `#FFFFFF` | f118, f360 |
| bubble text | `#141418` | f118 |
| kicker / secondary text | `#74757B` (on date card) … `#9A9AA0` (gauge title) | f200, f601 |
| primary text on glass | `#F2F2F5` | |
| accent (theirs) | `#EB1A59`–`#F04F79` pure; rendered inside cards ≈ `#C6476F`/`#D5476E` (accent text is drawn at ~80 % brightness) | f90, f200, f360 |
| accent-tinted dark fill (outline pills) | `#2C151D` / `#31131B` (= accent mixed ~12 % into `#111`) | "fine." f360 |
| solid accent pill gradient | top highlight row `#EDA0B0` (1 px) → `#F04F79` → `#EB4269` → bottom rim `#A11A38`; outer halo `#320E1A`→bg over ~10 px | f1006 |
| dim/off gauge ticks | `#3A3A3E` | f601 |
| typing-dots pill | `#2A2B30`, dots `#E6E6EA` (lit) / `#8A8B90` (dim) | f300–314 |
| LED clock digits | accent with 4–6 px glow, on `#0C0D10` box with `#2A2B30` border | V3 35 s |

**Our accent mapping**: theirs red → our AMBER. Solid pill: top highlight `#FFE3AE`, body `#FFC060`→`#F5A63A`, bottom rim `#A8661A`, halo `#3A2808`. Tinted dark fill for outline items: `#2A2216`. Accent text inside cards: `#F2B04A` (≈ 95 % of AMBER, they dim theirs slightly). Because amber is light, text ON a solid amber fill must be dark `#1A1206` (they use white on red; white on amber fails contrast).

## 3. Typography (measured cap heights → sizes)

| role | ref look | family to use (installed) | ref cap h | **our px size** | tracking |
|---|---|---|---|---|---|
| bubble / chat text | neo-grotesk Bold, tight, lowercase allowed | **Inter Bold** `/usr/share/fonts/opentype/inter/Inter-Bold.otf` | 17 px (speech), 12 px (chat) | **46 px** speech, **32 px** chat | 0 |
| card title / kicker ("HIS INTEREST?", "SEND TO", "THREAT", "MODE") | grotesk SemiBold caps, grey | **Inter SemiBold** | 8–9 px | **22–24 px** | **+0.20 em** (5 px) |
| date-card kicker ("ONE DAY", "THE NEXT DAY") | same, grey `#74757B` | Inter Medium | 8 px | 22 px | +0.28 em |
| date-card big word ("MONDAY", "TUESDAY") | condensed bold, accent | **BigShoulders-Bold** (`/mnt/skills/examples/canvas-design/canvas-fonts/`) or Inter Display Bold horizontally scaled 0.78 | 20 px | **70 px** | +0.02 em |
| accent banner pill ("COMPARTMENTALIZATION", "EMOTIONAL DETACHMENT") | wide geometric caps Bold, white | Montserrat Bold (already in FONT_DIR) | 18 px | **48 px** | +0.10 em |
| data / timestamps / system ("TODAY 6:12 PM", "LOW / MAX", "FIXING…", "128 2.1M 31.4K", "REPLAY 04", "MONTH 1", "ADD A COMMENT", "2:41 AM") | monospace Bold/Medium | **JetBrains Mono Bold / Medium** `/usr/share/fonts/truetype/jetbrains-mono/` (IBM Plex Mono Bold also fine) | 7–14 px | 18–30 px (labels), 34–44 px (numbers) | +0.10–0.15 em for caps labels |
| buttons ("Follow", "Send") | grotesk Bold | Inter Bold | 12 px | 34 px | 0 |

The **monospace layer is the single biggest "premium / designed" cue** we lack: every element has one mono line (timestamp, unit, status) next to the sans text. Our UI is 100 % Nunito (rounded) → reads "kids' app".

## 4. Element catalogue (geometry, ref → ours)

All radii are measured on the outer border. Sizes include camera zoom at the measured frame; treat as targets.

### 4.1 Speech bubble (white) — V1 f106–125, V2/V3 everywhere
- Settled box 276×58 ref → **518×109 px** (0.48 W × 0.057 H). Text 46 px Inter Bold `#141418`; horizontal padding 0.9 × cap-height … ≈ 30 px ours each side.
- Corner radius ≈ 0.36 × h (**38 px**), NOT a full pill.
- Fill `#F6F7FB`; 1 px brighter rim `#FFFFFF`; immediately outside, 1–2 px of near-black `#030406` (a dark contact line that separates it from any bg) then a soft drop shadow (blur ≈ 10 ref ≈ 18 px, α 0.5, dy 4).
- Tail: sharp isosceles wedge, base 22 ref (41 px), length 22 ref (41 px), placed at **70 % of the width** (off-centre toward the speaker), angled ~35° toward the speaker's head; same fill, no outline.
- Position: bubble bottom ≈ 45 ref px above the speaker's head top.
- Variant: **thought bubble** = same box but tail replaced by 2 circles (dia 18 and 11 ref → 34/21 px) spaced 1 dia apart toward the head; V2 "stay?" uses a DARK glass version (fill `#1A1B20`, border `#38393D`).
- Variant: **key words in accent** inside white bubbles (V2 "**we** should go … **next month**").

### 4.2 Chat bubbles inside a phone — V1 f298–380, V2 30 s / 113 s
- Hers: white pill (radius = h/2), h 36 ref → **68 px**, text 32 px Inter Bold `#141418`, right-aligned to phone inner edge − 35 ref.
- His: dark-tinted outline pill: fill `#2C151D` (ours `#2A2216`), stroke **2 ref px → 4 px** accent, outer glow 6 px α 0.35, text white 34 px Inter Bold. Left-aligned.
- Vertical rhythm: 38 ref (71 px) between message centres; the whole stack scrolls up by one row (ease-out, 8 frames) when it overflows.
- Typing indicator: pill 70×30 ref (**131×56**) fill `#2A2B30`, 3 dots dia 6 ref (11 px) gap 10 ref (19 px); dots brightness-wave `#E6E6EA` ↔ `#8A8B90`, one dot dim at a time, **period 9–10 frames (0.32 s)**. Shown 0.4–0.6 s before each reply; disappears in 1 frame, reply pops the next frame.
- Timestamps per message (V2): JetBrains Mono 18 px `#6E6F75`, centred, "TUE 11:02 PM".

### 4.3 Phone frame — V1 chat, follow card, V2 post/chat, V3 reels
- 403 ref wide (0.70 W → **756 px**), aspect ≈ 0.52 (h ≈ 1450 px when fully shown, usually cropped by frame bottom).
- Corner radius 36 ref → **68 px**; border 1.5 ref → **3 px** `#393A3E` (top) → `#25262A` (bottom); notch: rounded rect 100×14 ref at top-centre fill `#0B0C10` (follow card).
- Header strip 55 ref (103 px): avatar circle dia 20 ref (38 px) `#3A3B40`, name Inter Bold 30 px white, sub-line ("active 2h ago") Inter Medium 18 px `#6E6F75`; header fill `#141720`, hard edge to body `#0E0F13`.
- Body gets a faint centred radial lift (`#151723` at centre → `#0E0F13`, r 0.45 W).
- **Skeleton bars** instead of fake text (follow card): pill bars h 11 ref (21 px) `#D9D9DD` α0.85 for name, h 7 ref (13 px) `#5A5B60` for subtitle; widths 0.45 W / 0.33 W.

### 4.4 Dark glass card (generic: gauge, date card, list, chart, send-to, priorities)
- Fill: vertical gradient `#1A1B20` (top) → `#121317` (bottom), α 0.92 (the background is almost invisible through it; there is NO strong blur needed — the bg behind these cards is already near-black).
- Border 1 ref → **2 px**, colour `#3B3C40` on the top edge fading to `#26272B` at the bottom (linear gradient on the stroke). Plus a 1 px inner top highlight line `#FFFFFF` α 0.06 inset 1 px.
- Drop shadow: blur 24 px, α 0.55, dy 10 px, colour `#000000`.
- Radius: 12 ref (**22 px**) on small cards (date, week, notifications), 20–22 ref (**40 px**) on big cards (gauge, priorities, send-to).
- Padding: 18–20 ref (≈ **36 px**). Title kicker sits 22 ref (41 px) below top edge, centred.
- Sizes measured: date card 228×82 ref (**427×154**), week card 140×40 ref (**262×75**), gauge 420×292 ref (**788×548**, 0.73 W), priorities 270×370 ref (**506×694**), send-to 342×340 ref (**642×638**), bar chart 300×170 ref (**563×319**), notification 230×64 ref (**431×120**), comment bar 365×58 ref (**684×108**, radius = h/2).
- List rows (priorities / send-to): row h 47–57 ref (**88–107 px**), row radius 10 ref (19 px), row fill `#202127` + 1 px `#2C2D33` border, gap 13 ref (24 px). Number/avatar column then Inter Bold 34–38 px label. **Highlighted row** = accent 2 px stroke + fill gradient `#2C151D`→`#3A1424` (ours `#2A2216`→`#3A2C12`) + accent number + an accent pulse ring around its avatar.
- Avatar: circle dia 46 ref (**86 px**), fill `#2A2B30` (tinted per person: `#3A3530`, `#2E3A35`…), white bust glyph (head circle 0.32 d + shoulders half-ellipse) — the avatar contents are CLIPPED to the circle.
- "Send" buttons: pill 64×32 ref (120×60) `#2A2B30` text `#C9CACF`; active = solid accent with white text.

### 4.5 Gauge / meter ("HIS INTEREST?") — V1 15–22.5 s
- Card as 4.4. Semicircular dial, radius ≈ 0.42 × card width, centre at 72 % of card height.
- **21 ticks every 9°** (180°→0°). Minor tick: length 10 ref (19 px), width 3 ref (5 px), round caps. **Major ticks at 0°, 45°, 90°, 135°, 180°**: length 16 ref (30 px), width 4 ref (7 px). Horizontal end ticks at 180° and 0° are long flat dashes 18 ref.
- Tick colour: lit (angle ≤ needle) `#F2F2F5`; unlit `#3A3A3E`. Red zone = last 5 ticks (≥ 80 %) turn accent once needle is in the zone.
- Needle: white line width 4 ref (**7 px**), round cap, length 0.92 × dial radius; hub = circle r 7 ref (**13 px**) fill `#2A2B30` stroke 2 ref (4 px) white.
- Labels "LOW"/"MAX": JetBrains Mono Bold 24 px `#9A9AA0`, tracking +0.12 em, under the end ticks; "MAX" turns accent at max.
- Card title Inter SemiBold 24 px `#9A9AA0`, tracking +0.2 em.
- **Needle swing (f632→f643, 11 frames)**: ease-in-out (cubic), ticks light up as the needle passes them. **4 frames after arrival** (f647) needle + MAX + red-zone ticks switch to accent (instant colour switch). f649: card does a +4 % scale "punch" (2 frames up, 4 frames back). f650: accent radial glow fades in under the hub (radius 0.35 card w, α 0.35, 3 frames). f650–658: pulse rings (see 4.9). Afterwards the needle **jitters**: settles at +8° above horizontal with ±2° noise at ~6 Hz.
- An extra "scan" effect when the card enters (f571–586): a 2 ref-px bright horizontal line (white α 0.6, glow 6 px) sweeps top→bottom across the card over ~15 frames.

### 4.6 Progress bar / tube meters ("THREAT", "CORTISOL", bar chart)
- THREAT card: card tinted with accent (fill `#1E1016`, border accent α 0.6). Bar track h 14 ref (**26 px**) radius h/2 fill `#0A0B0E`; fill = solid accent with 6 px glow; header "● THREAT" (dot dia 6 ref, Inter Bold +0.18 em) left + "44%" JetBrains Mono Bold right; status "FIXING…" JetBrains Mono 18 px `#7A7B80` +0.2 em below. Value animates with a count-up (number and bar in sync, ease-out 0.6 s).
- CORTISOL tube: vertical capsule 40×230 ref, liquid accent gradient with a wavy top surface (sine amp 2 ref, moving), 3 tiny bubbles rising, 3 scale ticks on the right.
- Bar chart (TEXTS FROM HIM / DAY): bars width 20 ref (38 px), radius 4 ref (8 px), fill `#E6E6EA`, values above in Inter Bold 26 px, x labels "W1…W6" JetBrains Mono 16 px `#6E6F75`; last two bars accent. Bars grow from baseline one by one, 4-frame stagger, each with the spring pop on height.

### 4.7 Pills / tags / notifications
- **Solid accent banner** ("• COMPARTMENTALIZATION", "• EMOTIONAL DETACHMENT"): 494×44 ref → **926×82 px** (0.86 W!), radius ≈ 10 ref (19 px) — rounded RECT, not a full pill. Gradient top `#F04F79` → bottom `#EB4269`, 1 px top highlight `#EDA0B0`, 1 px bottom rim `#A11A38`, outer glow 10 ref (19 px) accent α 0.45 + bg darkens around it. Leading white dot dia 6 ref (11 px). Text Montserrat Bold 48 px white +0.10 em, subtle 1 px dark text shadow. Ours: amber gradient as §2, text `#1A1206`.
- **Outline accent tag** ("WE NEED TO TALK.", "WHERE WERE YOU?!", "FIX IT"): fill `#2A1520`→`#1E0F18` (ours `#2A2216`→`#1C160C`), stroke 1.5 ref (**3 px**) accent α 0.8, radius 6 ref (11 px), text Inter Bold caps white +0.10 em, small white dot at top-left corner inside. **Rotated −3°…+3°** each (random per tag). Size ≈ 220×40 ref → 412×75.
- **White label tags** ("PLAN A", "CALL BANK", "$2,400"): white `#F2F2F5` rounded rect radius 4 ref, dark text Inter ExtraBold caps, rotated ±3°, stacked with 8 ref gap; each drops in with the spring.
- **Notification** ("BOSS: call me. NOW", "Jake / you up?", "love you ❤"): dark glass radius 12–16 ref (22–30 px) fill `#1B1C20`, border `#37383D`; avatar circle left; sender name Inter SemiBold `#8A8B90`, message Inter Bold white (V3: 2 lines, 30 + 40 px); **accent badge dot** dia 10 ref (19 px) on the top-right corner with glow. Sub-caption below in Inter Medium 22 px `#8A8B90` ("still says it every night").
- **Comment bar** (CTA): full pill 684×108, fill `#141519` α0.95, border `#2E2F34`, avatar left (dia 60 px), kicker "ADD A COMMENT" JetBrains Mono 20 px `#6E6F75` +0.15 em over typed text Inter Bold 40 px white; round accent send button dia 71 px with white arrow + glow. Typing rate ≈ 8–10 chars/s (keystrokes, each char lands with a 1-frame caret blink). Followed by **comment chips** (pill 250×75 px, dark glass, avatar glyph + "felt this") popping around the frame with 4–6 frame stagger.
- **Time/location label** ("THE DAY HE LEFT", "3 MONTHS AGO", "BEFORE"): small dark glass pill, accent dot left, Inter SemiBold caps 24 px +0.2 em `#C9CACF`, top-centre at y ≈ 0.12 H.
- **WEEK progress card**: "WEEK" Inter SemiBold +0.25 em grey, big digit Inter Bold 56 px white, 4 dots dia 12 ref (22 px) filled `#E6E6EA` / empty `#2E2F34`, last filled dot turns accent at the "final" state.

### 4.8 Memory / VHS card ("◀◀ REPLAY 04"), calendar, LED clock
- REPLAY card: rounded rect radius 6 ref, warm sepia fill `#3A332A` with vertical scratch lines (1 px, α 0.1), border `#6A6358` 1.5 px; header "◀◀ REPLAY 04" JetBrains Mono Bold 30 px `#D9D2C5` +0.12 em; blinking red REC dot top-right (period 1 s); contains a mini scene (the characters at 0.35 scale); projected by a light cone from below.
- Tear-off calendar: white card radius 6 ref, accent header strip (h 0.22 × card), header text Inter Bold caps white +0.1 em; body text JetBrains Mono Bold 52 px `#141418` ("MONTH 1"); 2 binder rings on top. Page flip = old page rotates up around top edge (3D squash, 6 frames) and fades.
- LED clock: JetBrains Mono Bold accent digits with 5 px glow, box `#0C0D10`; time changes by hard cut every 0.5–0.7 s.

### 4.9 Highlight / pulse rings, burst rings, arrows
- **Pulse ring** (gauge max, highlighted row, gut, avatar): accent stroke **2 ref → 4 px**, centred on the target. Measured radii (V1 f650→655, ref px): ring A 146 → 212 → 253 → 277 (+66, +41, +24 px/frame = ease-out), ring B born simultaneously 80 ref further out (226 → 286 → 324 → 350 → 367); a second pair born **3 frames later**. Each ring lives **6–8 frames**, alpha 0.9 → 0 linear, max radius ≈ 0.65 W. In ours: start r = 0.25 W (270 px), end r = 0.65 W (700 px), ease-out cubic over 8 frames@30 (16@60).
- **Static highlight ring** (V3 83 s, send-to avatar): circle stroke 3 ref (6 px) accent, inner radial glow accent α 0.25, gently breathing ±4 % at 1 Hz.
- **Burst ring** (V3 f259–267, exit of tags; V1 f1409 on "Following"): pulse ring + **14 radial ticks** (length 8 ref → 15 px, width 2 ref → 4 px) sitting on the outside of the circle, ring rotates ~10°/frame while expanding from 0.5× to 1.4× target size in 6 frames, fades last 3 frames.
- **Red slash / X**: thick accent line 6 ref (11 px) round caps, drawn tip-to-tip over 3 frames with glow, across a thought bubble.
- **Chevron arrow** (CTA "below"): accent "V" stroke 4 ref (7 px) round joins, 34 ref wide, bobbing 6 ref down/up at 1.5 Hz.
- "!" and "?" glyphs over heads: white Inter Black, 30 ref tall, popped with the spring and a 2-frame shake.

### 4.10 Icons / glyphs
Flat, single colour, round line caps, no gradients: hearts solid accent with soft glow; padlocks accent; avatar busts white; send arrow white in accent circle; mute icon white speaker + accent "x". Stroke widths 2–3 ref (4–6 px). No emoji images.

## 5. Motion (frame-by-frame measured)

### 5.1 The pop = an under-damped spring, not back_out
Width of the element / settled width, frame by frame (30 fps):

| frame from start | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| chat "fine." (f316+) | ~0.05 | 0.72 | 1.06 | 1.24 | **1.27** | 1.19 | 1.06 | 0.94 | **0.87** | 0.87 | 0.88 | 0.93 | 0.97 | 1.00 |
| speech bubble (f100+) | 0 | 0.15 | 0.51 | 0.87 | 1.13 | **1.21** | 1.21 | 1.17 | 1.08 | 0.99 | 0.94 | **0.92** | 0.93 | 0.96 → 1.0 @f15 |
| her chat bubble (f330+) | 0 | 0.34 | 0.73 | 1.07 | 1.10 | **1.11** | 1.08 | 1.0 | 0.96 | 0.89 | **0.87** | 0.90 | 0.94 | 0.98 → 1.0 @f19 |
| date card (f174+) | 0.1 | 0.3 | 0.7 | 0.95 | 1.1 | **1.2** | 1.2 | 1.15 | 1.05 | 1.0 | 0.98 | 1.0 | | |
| accent banner pill (f968+) | 0.14 | 0.45 | 0.77 | 1.0 | 1.05 | **1.065** | 1.065 | 1.065 | 1.04 | 0.99 | **0.96** | 0.96 | 0.97 | 0.99 → 1.0 @f17 |

Fit: `s(t) = 1 − e^(−ζωt)·(cos ω_d t + (ζω/ω_d)·sin ω_d t)`, ω = ω_d/√(1−ζ²):
- **SMALL items** (bubbles, chat, tags, notifications, icons, buttons): **ζ = 0.40, ω_d = 21 rad/s** → peak +25 % at 0.15 s, trough −8 % at 0.30 s, settled (±1 %) by 0.45 s.
- **CARDS** (date, gauge, list, phone): **ζ = 0.50, ω_d = 17 rad/s** → peak +16 % at 0.18 s.
- **WIDE BANNERS** (width > 0.7 W): **ζ = 0.65, ω_d = 15.7 rad/s** → peak +6.5 %, trough −4 %.
- Opacity: 0 → 1 over the first **2 frames** only (the element is effectively opaque from frame 1; the pop is carried by scale, not fade).
- Pivot: chat messages scale about their **outer-side edge** (his: left edge; hers: right edge; vertical centre). Speech bubbles scale about the **tail tip**. Cards/pills scale about their centre.
- Text inside a bubble **types on during the pop**: ≈ 3 chars/frame (90 chars/s) — "I need to be alone." complete 7 frames after start. Chat messages appear complete (no typing). Comment bar types at keyboard speed (8–10 chars/s).
- Stagger between sibling items (list rows, chips, tags, bars): **4–6 frames**.

### 5.2 Exits
- Small items: **scale 1 → 0.56 → 0.17 → 0.05 → gone in 3–4 frames** (ease-in, no fade, no overshoot) — V1 f125–128.
- "Dismissed / resolved" items (argument tags, old thoughts): **burst ring** around it while it scales to 0 over 5–6 frames and drifts 10 ref px up.
- Cards normally leave with the scene crossfade (5–8 frames) or a dip-to-black (V1 f163–173: whole frame to ~black over 10 frames, next card pops on the black).

### 5.3 Idle life while on screen
- UI is in world space: it receives the camera push-in (phone grew ≈ 9 % over 2.4 s ≈ 3.7 %/s in V1 f298→370) — this keeps "static" cards from looking pasted on.
- Bubbles slow vertical drift 0.3–0.6 ref px/frame (≈ 1 px/frame ours @30) and a ±1 % width breathing (f111–125).
- Accent elements breathe their glow (α 0.35 ↔ 0.5, 1 Hz); badge dots and REC dots blink.

---------------------------------------------------------------------------------------------------

## GAP vs OUR VIDEO + EXACT FIXES

Observed in our ep01 (`ep01_mix.mp4`, crops `a09_ours_*.png`, contact sheet `ep1/chk/all.jpg`):

1. **Glass colour is navy, not charcoal.** `engine.glass()` fills `#232C52`→`#121833`; our measured card `#212949`/`#232B49` on bg `#0A1023`. The UI melts into the blue scene, and with the white α0.30 stroke it looks like a generic app template.
   **Fix** (engine.glass): fill gradient `#1A1B20`→`#121317` at α 0.92; stroke 2 px as LinearGradient `#3B3C40` (y) → `#26272B` (y+h); inner top line `rgba(1,1,1,0.06)` 1 px inset; drop the "top sheen" rectangle (theirs has none); soft_shadow(spread=24, alpha=0.55, dy=10) with pure black. Default r: 22 (small) / 40 (large).

2. **Everything is too small.** Our "CAUGHT HIM" pill ≈ 0.31 W, SEND TO card text 22 px, kickers ≈ 18 px, pupil meter 0.5 W with a thin bar. Reference: banners 0.86 W, gauge 0.73 W, phone 0.70 W, lists 0.47–0.59 W, bubble text 46 px, list labels 38 px, kickers 22–24 px. **Fix**: use the sizes in §4 (ours column). Rule: a UI card that is the subject of the beat must be ≥ 0.55 W; a label pill ≥ 0.45 W; minimum on-screen text 22 px (kickers) / 32 px (body).

3. **Wrong fonts.** All UI is Nunito (rounded). **Fix**: let `text_img` take a font path, add `FONTS = {'ui': Inter-Bold.otf, 'ui_semi': Inter-SemiBold.otf, 'ui_med': Inter-Medium.otf, 'mono': JetBrainsMono-Bold.ttf, 'mono_med': JetBrainsMono-Medium.ttf, 'cond': BigShoulders-Bold.ttf, 'banner': Montserrat[wght] @700}` (paths in §3; variable-font weight via `f.set_variation_by_name('Bold')`). Bubbles/chat/list labels → Inter Bold; kickers → Inter SemiBold +0.2 em, colour `#9A9AA0`; every card gets one mono line (timestamp, unit, status, counter) in JetBrains Mono `#6E6F75`. Keep Nunito only if the caption agent wants it for captions.

4. **Our accent pills are outline-only on navy** (`pill(..., solid=False)` → glass + 3.5 px amber border) and the "solid" variant is a flat gradient without rim/halo. **Fix** — three accent treatments:
   - `accent_banner()`: rounded rect r = 0.23·h (not h/2), gradient `#FFC060`→`#F5A63A`, 1 px top line `#FFE3AE`, 1 px bottom line `#A8661A`, outer glow = 6 stacked rrect strokes widths 4..24 px, amber α 0.08 each (or blurred copy, σ 10 px, α 0.45), dark text `#1A1206` Montserrat 700 +0.10 em, leading dot dia 11 px `#1A1206`.
   - `accent_outline()`: fill `#2A2216`→`#1C160C`, stroke 3–4 px AMBER α 0.85, glow σ 6 px α 0.35, white Inter Bold text; optional rotation ±3°.
   - accent text: `#F2B04A` only for the ONE key word/number per card.

5. **Animation curve.** `pop()` = back_out(s=1.9) over 0.28 s → ~+12 % overshoot, no undershoot, then dead stop — reads mechanical/cheap. **Fix**: replace with a spring:
   ```python
   def spring(t, t0, zeta=0.40, wd=21.0):
       if t < t0: return 0.0
       u = t - t0; w = wd / math.sqrt(1 - zeta*zeta)
       return 1 - math.exp(-zeta*w*u) * (math.cos(wd*u) + zeta*w/wd*math.sin(wd*u))
   POP_SMALL=(0.40,21.0); POP_CARD=(0.50,17.0); POP_BANNER=(0.65,15.7)
   alpha = clamp((t-t0)/0.066)            # 2 frames @30
   def pop_out(t, t1, dur=0.11): return (1 - ease_in(prog(t, t1, dur)))  # 3-4 frames, no fade
   ```
   Pivots: chat bubbles about their outer edge, speech bubbles about the tail tip, cards about centre. Siblings stagger 0.13–0.2 s. Typewriter text inside speech bubbles at 90 chars/s starting at t0.

6. **Speech bubble shape.** Ours: full pill r = h/2, centred stubby triangle tail, pure white `#F6F8FF`, Nunito ExtraBold 40–46 px. **Fix** (`ui.bubble`): r = 0.36·h; fill `#F6F7FB`; 1.5 px `#05060A` outer contact stroke + shadow σ 18 px α 0.5 dy 4; tail = wedge base 41 px, length 41 px, at 70 % of width toward the speaker, tip angled to the head; h = 1.9 × font size is OK (ref 58/24 ≈ 2.4 → use **h = 2.3 × size**, padding-x = 0.75 × size). Text Inter Bold `#141418`.
   Thought variant: 2 circles (34/21 px) not 3; dark-glass thought variant for doubts ("stay?").

7. **No pulse/burst rings, glows or "punch" on reveals.** Our reveals (`SENT`, `THAT'S YOUR ANSWER`, highlighted send-to avatar) just appear. **Fix**: add
   ```python
   def pulse_rings(ctx, x, y, t, t0, r0=270, r1=700, life=0.27, waves=2, gap=0.1, sep=150, color=AMBER):
       for k in range(waves):
           u = prog(t, t0 + k*gap, life)
           if 0 < u < 1:
               r = lerp(r0, r1, ease_out(u)); a = 0.9*(1-u)
               for dr in (0, sep):
                   ctx.arc(x, y, r+dr, 0, 2*math.pi); ctx.set_source_rgba(*hexc(color)[:3], a); ctx.set_line_width(4); ctx.stroke()
   ```
   plus `burst_ring` (same + 14 radial ticks 15×4 px outside the circle, rotating 10°/frame, 6 frames) for dismissals, a +4 % 6-frame card punch, and an accent radial glow (r 0.35 card w, α 0.35) behind the key value. Fire a pulse on every "verdict" word.

8. **Layering/clipping bugs in our UI** (visible in `a09_ours_sendto.png`): pendant-lamp cords are drawn on top of the SEND TO card; avatar faces overflow their circles (heads sit on the top edge of the circle instead of inside). **Fix**: draw all UI after the set and lights (UI layer above everything except captions) and `ctx.arc(...); ctx.clip()` the avatar contents to the circle; use the simple white bust glyph (head circle 0.32 d at 0.40 d from top + shoulder half-ellipse) like the reference.

9. **Data/meter visuals are generic.** Our "PUPIL SIZE" is a thin progress bar; their meters are rich (21-tick dial with lit/unlit ticks, hub, labels in mono, red zone, needle jitter, scan line). **Fix**: implement `gauge(ctx, cx, cy, w, value, t)` per §4.5 (21 ticks @9°, majors every 45°, lit `#F2F2F5` / unlit `#3A3A3E`, needle 7 px, hub r 13 + 4 px ring, LOW/MAX JetBrains Mono 24 px, last 5 ticks amber when value ≥ 0.8, needle swing cubic in-out 11 frames, then colour flip + punch + pulse rings + jitter ±2° @6 Hz). Use it for any "level" beat (interest, attraction, anxiety). Bars (`progress_bar`) per §4.6: 26 px track, glowing fill, mono % readout counting up.

10. **No skeleton/mono "system" detail on phone & list cards.** Add: header strip with hard edge, timestamp line in mono, skeleton bars for unimportant text, typing-dots pill (131×56, wave period 0.32 s) before every reply, scroll-up of the stack when full.

11. **Placement.** Ours often floats small pills at y ≈ 0.06–0.08 H with nothing else. Reference composition: the UI card occupies the band **y = 0.08–0.45 H**, centred, while characters occupy 0.45–0.75 H; single label pills sit at y ≈ 0.12 H; banners right above the characters' heads (y ≈ 0.28 H). Keep caption zone (≈0.76 H) clear.

12. **Idle motion.** Our cards are perfectly static screen-space overlays. **Fix**: render UI through the same camera transform as the set (so it gets the 2–4 %/s push-in), add ±1 % breathing and 1 px/frame drift to bubbles, blink badge dots (1 Hz), breathe accent glows (α 0.35↔0.5 at 1 Hz).

Priority order for implementation (biggest perceived-quality gain first): 1 (charcoal glass) → 3 (Inter + mono) → 5 (spring pop) → 2 (sizes) → 4 (accent treatments) → 7 (rings/glow) → 6 (bubble shape) → 8 (layer bugs) → 9/10/12.
