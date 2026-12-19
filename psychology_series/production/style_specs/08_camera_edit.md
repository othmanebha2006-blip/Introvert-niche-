# 08 — Camera, editing rhythm and transitions (reference V1/V2/V3 vs our ep01)

Method (all numbers are measured, not eyeballed):
- Every frame of V1 (2571), V2 (4093), V3 (2675) and our ep01 resampled to 30 fps / 576x1024 (2165 frames, `scratchpad/a08/ours/`).
- Per-frame: mean abs diff (MAD) on 288x512 grey; a **global similarity transform** (scale, dx, dy) per frame from LK optical flow + RANSAC (`estimateAffinePartial2D`, ≥25 inliers in 99 % of frames). That gives camera zoom and pan per frame.
- Shot boundaries: long-range diff D(i) = |mean(f[i-8..i-6]) - mean(f[i+6..i+8])| (caption band masked), peaks, then each transition fitted as `f = (1-u)·A + u·B` to get the **exact crossfade curve per frame**. V1 was cross-checked against the shot list in `V1_he_goes_cold_breakdown.md` (its dark-on-dark dissolves are below the auto threshold).
- Framing: white-figure blobs (V>185, S<50, tall components) every 5th frame → figure height, head-top y, feet y, x-centre, edge clipping.
- Scripts and raw data: `/tmp/claude-0/s/364516040362/scratchpad/a08/` (metrics.py, shots.py, rise.py, pershot.py, framing.py; v*.json per-frame data).
- Pixel values are given at 576x1024 (reference) and ×1.875 for our 1080x1920 canvas.

---

## 1. Shot count and shot length

| | content length | shots | shots / s | mean | median | p10 | p90 | max |
|---|---|---|---|---|---|---|---|---|
| V1 | 81.6 s | 22 (breakdown + measured) | 0.27 | 3.71 s | 3.32 s | 2.26 s | 5.65 s | 7.8 s |
| V2 | 132.4 s | 48 cut-points (37 distinct set/shot changes) | 0.36 | 2.76 s | 2.65 s | 1.18 s | 3.99 s | 7.5 s |
| V3 | 85.2 s | 25 | 0.29 | 3.41 s | 3.03 s | 1.44 s | 5.99 s | 9.1 s |
| **ours ep01** | 72.2 s | 17 "scenes" but only **8 visually distinct shots** detected | 0.24 (scenes) / 0.11 (visible) | 4.25 s / 9.0 s | 3.7 / 6.3 s | 2.2 s | 19.7 s | 24.9 s |

Key facts:
- Reference: **a new shot every 2.7–3.9 s (median ~3.0 s)**. Shots longer than 6 s only exist when there is a continuous camera move or a progressing gag inside them (V3 2.3–11.4 s pull-out; V3 19–27.5 s split screen; V2 5.3–12.8 s calendar flip).
- Shorter "insert" shots of 0.7–1.3 s exist (≈15 % of shots): a full-screen UI card, a close-up reaction, a bulb close-up.
- **Locations change almost every shot**: V1 ≈12 different sets in 81 s, V2 ≈15, V3 ≈16. Full-screen UI insert shots (phone chat, Instagram, calendar, Send-to list, follow card) are ≈15 % of shots.
- **Ours**: all 17 scenes in `ep01.py` return the set key `'cafe'`; ~70 % of the runtime is the same café wide shot with different zoom. The scene-change detector only finds 8 real visual changes. The viewer perceives one 72 s shot with zooms. **This is the biggest editing gap.**

## 2. Transitions (exact)

Crossfade curves fitted per frame (u = weight of the incoming shot, 30 fps):

| type | share | duration | curve (u per frame) | where |
|---|---|---|---|---|
| **Fast linear crossfade** | V1 11/12, V2 44/47, V3 22/24 of auto-detected cuts | **2–3 intermediate frames = 0.07–0.10 s** (≈0.033 s ramp per 0.37 of u) | typical `0.17 → 0.58 → 0.89` (3 frames) or `0.37 → 0.74` (2 frames). Linear, no easing. No dip in luminance (min luma during transition = min(lumA,lumB) in every case). | Between almost all shots, also between two beats of the same set |
| Crossfade + camera move | ~1 per video | 2-frame fade, then the camera moves | V1 29.0 s: fade f872–873, then **vertical tilt down 0.40 H in 10 frames** (f874–883), ease-in-out, per-frame dy (×512 grid) 17,25,32,36,35,28,19,9,3,1 | Changing floors / revealing a second space (`a08_v1_pan_29.3s.jpg`) |
| Hard cut | 1–2 per video | 0 frames | — | V1 12.5 s chat re-layout (`a08_v1_hardcut_12.5s.jpg`); V3 48.9 s in-card cut REPLAY 04→05; end of every video (to TikTok's outro) |
| In-card cut + flash | V3 46–49 s | 1-frame cut, the card brightens ≈+25 % luma then decays over 3–4 frames | `a08_v3_46.5s.jpg`, `a08_v3_48.9s.jpg` | "replay/tape" montage |
| Local keyword flash | ~1 per 20 s | onset 1 frame, decay 3–4 frames | white radial glow + ring Ø≈0.25 W centred on the object (V3 f827–830, "ATTENTION") | Emphasis word (`a08_v3_hardcut_27.5s.jpg`) |
| Element zoom-out exit | frequent | 3 frames | thought bubble scales to ~30 % and fades (V1 f2101–2103) | Leaving a thought/memory |
| UI slide | rare | ~10 frames | phone screen pushes horizontally Reels → Messages (V3 54.5 s, pan −263 px over 4 s incl. holds) | App navigation (`a08_pans.jpg` top row) |
| Whip / iris / zoom-through / dip-to-black / flash-to-white full frame | **0** | — | none found in 9,300 frames | never used |

**Ours**: `XF = 0.12` with smoothstep on both sides → total 0.24 s; measured curve `0.07 0.22 0.41 0.62 0.80 0.94` = **5–6 intermediate frames at 30 fps (11–12 at our 60 fps)**, i.e. **2× longer and eased**. Worse, because consecutive scenes are the same café with different camera, every transition is a visible **double exposure of the same characters/window at two scales** (`a08_ours_xfade_10.8s.jpg`, frames 324–330). In the reference the 3-frame fade is so short the ghost is barely registered, and it mostly joins different sets.

## 3. Camera moves

Per-frame camera transform, aggregated per shot (zoom total / rate, pan at 576 px):

| | shots pushing in (>0.4 %/s) | pulling out | static | median zoom rate | median total zoom per shot | shots with pan >15 px(576) | big moves (>10 % zoom or >0.1 H pan) |
|---|---|---|---|---|---|---|---|
| V1 | 59 % | 27 % | 14 % | 1.9 %/s | 3.9 % | 64 % | 7 of 22 |
| V2 | 71 % | 10 % | 19 % | 1.2 %/s | 3.1 % | 33 % | 6 of 48 |
| V3 | 76 % | 16 % | 8 % | 1.3 %/s | 2.3 % | 44 % | 7 of 25 |
| ours | 53 % | 12 % | **35 %** | 0.9 %/s | 3.3 % | **12 %** | 3 of 17 |

Continuous-time stats (1-s windows): reference zoom rate p25/p50/p75/p95 = ~0.3 / 1.0 / 2.0 / 4.4–5.2 %/s; ours 0.0 / 0.4 / 1.3 / 2.9 %/s. Reference has a pan >5 px/s(576) in 45–54 % of the time; ours in 7 %.

The move vocabulary (with measured parameters):
1. **Default drift push-in**: +1.0–2.0 %/s, total +2–5 % per shot. Not a bell curve: it comes in **steps** — bursts of ~+1.2 % per 0.5 s lasting 1–1.5 s, then near-holds (e.g. V2 50–54 s per 0.5 s: −0.04 −0.11 +0.12 **+1.23 +1.29 +0.95** +0.53 +0.34). The camera is still moving when the cut happens. Ours is one smoothstep per scene (0 → peak mid-scene → 0 at the cut, e.g. ours 4.7–10.8 s: 0.55 0.82 1.08 1.18 1.42 1.43 1.37 1.19 0.91 0.80 0.56 0.22 −0.07), so every shot visibly "settles" before every cut — reads as mechanical.
2. **Punch-in on an emphasis word**: +25–35 % in 12–15 frames (0.4–0.5 s), ease-in-out, peak ≈3.5 %/frame. V3 49.7–52.6 s per 3 frames: +1.5 +3.9 +8.1 +10.5 +9.0 → then a cut (`a08_v3_pushin_49.7s.jpg`). V3 80.8 s +7.5 % in 0.5 s. ≈1 per 30 s.
3. **Reveal pull-out**: −20 % to −40 % over 0.7–1.0 s, ease-in-out (V1 70–71 s per 3 frames: −2.7 −4.7 −4.6 −4.5 −3.6 −3.3 −1.4 −0.7 = −25 % in 24 frames; thought bubble → cave). V3 2.3–11.4 s: −18 %. V2 124.7 s: −26 %. ≈1 per 40 s.
4. **Tilt / vertical pan** to reveal another level: 0.13–0.40 H in 10–20 frames, ease-in-out (V1 29.0 s 0.40 H; V2 12.8 s 57 px(576)/10 frames; V2 18.3, 59.2, 83.4, 101.5 s: 93–146 px(576) = 0.09–0.14 H).
5. **Tracking pan** following a walking character at walking speed: V1 52.8–58 s −174 px(576) = −0.30 W in 5.6 s, then a short push to his head (`a08_pans.jpg` bottom row).
6. **Impact shake**: **only 1 per video** (V1 70.9 s "fights the war alone", V2 122.3 s guilt weight drops). Amplitude ±1.5–4 px(576) = **±3–7 px at 1080**, mostly vertical, 8–12 frames, decaying. Outside these, frame-to-frame jitter is 0.03–0.06 px — the camera is otherwise perfectly smooth (no handheld wobble).
7. **Parallax**: none measurable. The camera is a 2D transform of the finished composite: V3 f1180→1190 the top / mid / floor bands moved +13.1 / +13.3 / +13.5 px. The depth feel comes from blur and light, not from motion. Don't build multi-plane parallax.

Camera rotation: none (|θ| < 0.05° everywhere).

## 4. Framing / composition

| | figure height (median) | head top y | feet y (median) | x-centre p10–p50–p90 | 2-figure spread | figure clipped by frame edge | wide / medium / close |
|---|---|---|---|---|---|---|---|
| V1 | 0.19 H | 0.55 H | 0.73 H | 0.27–0.49–0.70 | 0.30 W | 0 % | 61 / 31 / 2 % (+6 % UI-only) |
| V2 | 0.21 H | 0.54 H | 0.74 H | 0.28–0.49–0.67 | 0.29 W | 1 % | 42 / 51 / 0 % (+7 %) |
| V3 | 0.17 H | 0.54 H | 0.72 H | 0.31–0.48–0.69 | 0.31 W | 1 % | 79 / 17 / 0 % (+4 %) |
| **ours** | **0.25 H** | **0.43 H** | **0.66 H** | **0.12**–0.49–**0.75** | **0.54 W** | **19 %** | 10 / 85 / 4 % |

(wide = figure <0.20 H, medium 0.20–0.35 H, close ≥0.35 H. At 1080x1920 the ref figure is ≈320–400 px tall, feet at y≈1385–1420 px; ours ≈470 px tall, feet at y≈1270 px.)

- Reference composition: small full-body figures (0.17–0.21 H) **standing on a floor line at 0.72–0.74 H**, the two characters **close together around the centre** (spread 0.30 W, i.e. x≈0.35 and 0.65), never cut by the frame edge. The top 54 % of the frame is "air": set dressing, lamp, title, UI card, thought bubble. Captions sit below the feet on the reflection (≈0.83 H).
- Close-ups are rare (2 % of V1: bust shots 48–53 s) and always used as a short 1.5–3 s insert.
- Ours: figures 25–45 % larger, 0.07 H higher, spread to the frame edges (0.54 W apart), 19 % of sampled frames have a character or chair cut by the frame edge (the café wide crop), so the composition looks cramped and less "cinematic".

## 5. Hook (first 2 s) — `a08_hook_first2s.jpg`, `a08_v2_hook_f1-16.jpg`

- Frame 1 is already a lit set with both characters **mid-action** (dancing, reaching). No black frame, no static first frame.
- **Title pops in at frame 4–5 (0.10–0.13 s)**, scale 0 → **1.12–1.18× overshoot at frame 9–10 (0.30 s)** → settles to 1.0 by frame 15 (0.50 s). Measured title widths (px@576) V1 f4..f16: 38, 158, 278, 347, 380, 400, 400, 383, 373, 372, 362, 356, 356. V3: 45, 146, 260, 339, 392, 415, 409, 402, 385, 370, 367, 361.
- **Camera starts zoomed in and pulls out**: V1 −3 %, V2 −8.6 %, V3 −4.7 % in the first 2 s, front-loaded: V2 −4.5 % in the first 3 frames, then ease-out to −8 % by 0.5 s, then the normal slow push-in resumes.
- First scene change at 2.2 s (V3), 3.2 s (V2), 5.6 s (V1).
- **Ours**: title fully drawn at frame 2 (no pop), camera +1.6 % push in 2 s (no pull-out), the first scene change at 4.45 s is to the same café.

## 6. Ending — `a08_endings_last2s.jpg`

- The last shot is held **2.9 s (V1), 3.9 s (V2), 6.9 s (V3)** with a slow push (+0.2 to +2.4 %/s). It is a resolution tableau (couple under the umbrella; girls under the moon) or a CTA comment box typing ("felt this", "my story: ↓").
- The final caption word is held 0.6–0.8 s after it is spoken. **No fade to black, no end card**: the creator's video hard-stops on a live frame (TikTok then appends its own logo outro, not the creator's).
- Ours: the last 8 s are the same café wide shot (64.4–72.2 s) with a −17 % / −3 % pull-out; acceptable in idea, but the same set again.

## 7. Rhythm of events inside shots

| | visual "events" (local MAD spikes: pops, swaps, flashes) | median gap | p90 gap | max gap | frames that are truly still (MAD < 0.6) |
|---|---|---|---|---|---|
| V1 | 0.98 /s | 0.80 s | 2.2 s | 3.0 s | 18 % |
| V2 | 1.03 /s | 0.83 s | 1.9 s | 4.6 s | 29 % |
| V3 | 0.92 /s | 0.70 s | 2.3 s | 3.6 s | 33 % |
| ours | **0.40 /s** | **1.75 s** | **4.0 s** | **5.9 s** | **7 %** |

The reference alternates **real holds** with sharp punctual events (about one per spoken phrase). Ours has fewer events but never holds still (constant low-level change in 93 % of frames: grain/idle sway/caption). Fix: about one visual event per 0.8 s, and less constant shimmer (ask the grain/idle agent whether our grain is re-randomised every 60 fps frame. The reference grain is far less active).

---

## GAP vs OUR VIDEO + EXACT FIXES

### Fix 1: transitions (`ep01.py render()`)
- Replace `XF = 0.12` + `ease()` with a **linear 0.10 s crossfade centred on the cut**: `XF = 0.05`, `u = clamp((t - (cut - XF)) / (2*XF))` (no smoothstep). At 60 fps that is 6 blended frames; at 30 fps 3 frames → `0.17, 0.5, 0.83`, matching the reference `0.17/0.58/0.89`.
- No dip to black or white, no whip, iris or zoom-through.
- **Never crossfade two framings of the same set with the characters in different places** (our current double-exposure ghost). If the next beat stays in the same set: either (a) keep the camera continuous and change only UI/props (no transition at all), or (b) cut to a **different set**, or (c) do a hard cut with a ≥30 % framing change (wide → close insert).
- Add a hard-cut option `XF=0` per scene (`SCENES` entry flag), used 1–2× per episode (chat re-layout, montage card cuts).
- Optional extras with exact timing: keyword flash = radial white glow, radius 0.12 W, alpha 0.9 at frame 0 → 0.5 → 0.2 → 0 over 3 frames@30 (6@60); bubble exit = scale 1 → 0.3 + alpha 1 → 0 over 0.1 s.

### Fix 2: more sets, more shots
- Target **21–24 shots for 72 s** (reference 0.26–0.36 shots/s), median 3.0 s, range 1.0–6 s; split every scene >5 s (ours: s02 6.4 s, s05 7.1 s, s11 5.45 s, s13 5.44 s, s14 5.2 s) into 2 shots, at least one of which is a different set or a UI insert.
- **≥8 different backgrounds per episode** (reference 12–16). Café is fine for at most 3 or 4 of the shots. The rest: void + spotlight, street/night window, bedroom, phone/UI full-screen insert, close-up bust on dark gradient, split screen.
- Put ≈15 % of shots as **full-screen UI inserts** (1–2.5 s).

### Fix 3: camera function (replace per-scene `keys(t,[(t0,z0),(t1,z1)])` smoothstep)
```python
def cam_zoom(t, t0, z0, rate=0.013, steps=()):
    # constant slow drift from the first frame of the shot, 0.25 s ease-in only, still moving at the cut
    d = t - t0
    z = z0 * math.exp(rate * (d - 0.125 * (1 - min(d / 0.25, 1)) ** 2 * (d < 0.25)))
    for (ts, amt, dur) in steps:              # beat moves, e.g. (t_word, 0.30, 0.45) punch-in
        z *= 1 + amt * ease((t - ts) / dur)   # ease = smoothstep, only inside the move
    return z
```
- Default `rate` 0.010–0.020 /s (1–2 %/s); pick it so each shot travels +2–5 %. 70 % of shots push in, 15 % pull out (−1 to −2 %/s), 15 % static (only UI inserts ≤1.3 s).
- Beat moves (all ease-in-out, start on the stressed syllable):
  - punch-in `+0.25…+0.35` over 0.40–0.50 s, ≤1 per 30 s, followed by a cut within 1–2 s;
  - reveal pull-out `−0.20…−0.40` over 0.7–1.0 s, ≤1 per 40 s;
  - tilt/vertical pan `0.13–0.40 H` (250–770 px at 1920) over 0.33–0.66 s (V1: 0.40 H in 10 frames@30, peak speed 0.07 H/frame);
  - tracking pan at the walking character's speed (≈0.05 W/s = 55 px/s at 1080).
- In ≥40 % of shots move the camera centre (`cx`, `cy`) as well: drift 10–40 px at 1080 per shot (reference pans >15 px(576) in 33–64 % of shots; ours 12 %).
- Impact shake: one per episode, on the heaviest beat: offset = A·noise(t)·(1 − p)², A = 6 px at 1080 (vertical ×1, horizontal ×0.5), 10 frames@30 = 0.33 s. Nothing else shakes.
- No rotation, no parallax layers.

### Fix 4: framing
- World→screen so that **figures are 0.17–0.21 H tall (325–400 px at 1920)**, **feet on y = 0.72–0.74 H (1385–1420 px)**, heads at ≈0.54 H. With our current `cam` values this means ~0.80× our current zoom (1.06 → ≈0.85) and shifting `cy` so the floor line drops by ≈0.07 H (≈135 px).
- Two characters **0.28–0.32 W apart (300–345 px)**, centred around x = 0.5 W; nothing important within 0.05 W of the left/right edges; no figure ever clipped by the frame edge (ours 19 % of frames).
- Use the top 0.10–0.50 H for title, UI cards, lamps and thought bubbles.
- Close-up bust: ≤2 short inserts per episode (1.5–3 s).

### Fix 5: hook (0–2 s)
- Frame 1: characters already moving, set fully lit.
- Camera: start at z0 × 1.08 and pull to z0 by 0.5 s with ease-out (`z = z0*(1 + 0.08*(1-ease_out(t/0.5)))`), then normal +1–2 %/s push-in.
- Title: invisible until 0.10 s, then `scale = back_out` 0 → 1.15 at 0.30 s → 1.0 at 0.50 s (our `pop()` with dur ≈0.40 s and overshoot ~15 %); not drawn at frame 1.
- First cut to a **different** set between 2.2 and 3.5 s (ours: 4.45 s, same set).

### Fix 6: ending
- The last shot is a held resolution tableau or CTA, 3–5 s, slow push +1 %/s. The last caption word stays 0.7 s after the voice ends, then hard stop on a live frame. No fade-out, no end card (`END = last_word + 0.7…1.35` is OK).

### Fix 7: internal rhythm
- About **1 visual event per 0.8 s** (prop pop, UI swap, expression change, pulse ring, flash) synced to words; max 3 s without an event (ours: 0.40/s, gaps up to 5.9 s).
- Allow genuine holds between events: idle sway amplitude ≤2 px and static or low-frequency grain, so 20–30 % of frames are nearly identical to the previous one (ours 7 %).

### Timeline template (72 s episode, 30 fps frame counts; ✕ = 0.10 s linear crossfade unless noted)
| # | t (s) | len | shot | set | camera |
|---|---|---|---|---|---|
| 1 | 0.0 | 2.5 | HOOK: both characters mid-action + title pop at 0.10 s | set A | start 1.08× → 1.0 by 0.5 s, then +1.5 %/s |
| 2 | 2.5 | 3.0 | Relatable beat 1 | set B | +1.5 %/s |
| 3 | 5.5 | 1.2 | UI insert (phone/card) | UI | static or +2 %/s |
| 4 | 6.7 | 3.0 | Relatable beat 2 | set C | +1 %/s + 20 px drift |
| 5 | 9.7 | 3.3 | "Most women think…" (her alone) | set D (spotlight void) | +2 %/s |
| 6 | 13.0 | 3.0 | TWIST "psychology says…" + keyword flash | set D | punch-in +30 % on the twist word |
| 7 | 16.0 | 3.5 | Explanation 1 | set A | +1.5 %/s |
| 8 | 19.5 | 1.5 | Close-up bust insert | void gradient | +3 %/s |
| 9 | 21.0 | 3.5 | Explanation 2 + science pill | set E | tilt 0.25 H reveal (0.5 s) then +1 %/s |
| 10 | 24.5 | 3.0 | Explanation 3 | set E | +1.5 %/s |
| 11 | 27.5 | 2.5 | UI insert (gauge/chart) | UI | +2 %/s |
| 12 | 30.0 | 3.5 | Example scene | set F | tracking pan with walking character |
| 13 | 33.5 | 3.0 | MID CTA (follow card), ≈45–52 % of the runtime | UI | +1.5 %/s |
| 14 | 36.5 | 3.0 | Open-loop payoff, close-up | void | +2 %/s |
| 15 | 39.5 | 3.5 | Inner voice / thought bubble | set G | bubble pops, +1 %/s |
| 16 | 43.0 | 3.0 | Metaphor (storm/cave/etc.) | set H | reveal pull-out −30 % (0.8 s) |
| 17 | 46.0 | 3.0 | Metaphor 2 + impact shake (only one) | set H | +1 %/s, shake 0.33 s |
| 18 | 49.0 | 3.0 | Test / "if he…" checklist | set A | +1.5 %/s |
| 19 | 52.0 | 1.2 | UI insert | UI | static |
| 20 | 53.2 | 3.5 | Answer / reframe | set B | punch-in +25 % on key word |
| 21 | 56.7 | 3.0 | Share CTA (send-to list) | UI | +1.5 %/s |
| 22 | 59.7 | 3.5 | Emotional core | set C | +1 %/s |
| 23 | 63.2 | 4.5 | Resolution tableau + comment-box CTA typing | set I (warmest light) | +1 %/s, hard stop on a live frame at the last word + 0.7 s |
(The cut points snap to the nearest word boundary in `words.json`. Use a hard cut instead of ✕ once or twice, e.g. 19→20.)

### Our ep01 scene-by-scene mapping
| ours | len | problem | change |
|---|---|---|---|
| s01 hook 0–4.45 | 4.45 | title static from frame 2, same café as next 8 scenes | add the pop + 1.08→1.0 pull-out; cut at ~2.5 s to a 2nd set |
| s02 4.45–10.85 | 6.4 | too long, same set | split: café 3 s + reaction close-up 1.5 s + café wide 2 s |
| s03, s04 | 3.75, 2.9 | OK length; s04 is static (−0.2 %) | s04 punch-in +30 % on "opposite" |
| s05 17.5–24.6 | 7.1 | too long, same café | split into a set change + the "LOCKED" beat |
| s06–s10 | 2.5–4.8 | s07 and s09 static (0 %) | give a +1.5 %/s drift; s07 pupils close-up is good (keep as an insert) |
| s11 41.8–47.2 | 5.45 | the only real pan (−211 px), good | keep; trim to ≤4 s |
| s12 47.2–50.6 | 3.4 | punch +28.5 %: matches the reference | keep |
| s13–s15 50.6–64.4 | 5.4/5.2/3.2 | all café, s15 static | change ≥2 of them to other sets/UI inserts |
| s16–s17 64.4–72.2 | 4.4+3.4 | café again; −17 % pull-out OK | end on a warmer different set, hard stop |

Images (all in `/tmp/claude-0/s/364516040362/scratchpad/analysis/img/`): a08_v2_xfade_28.7s.jpg, a08_v1_xfade_47.9s.jpg, a08_v1_soft_transitions.jpg, a08_ours_xfade_10.8s.jpg, a08_v1_pan_29.3s.jpg, a08_v1_hardcut_12.5s.jpg, a08_v3_hardcut_27.5s.jpg (keyword flash), a08_v3_46.5s.jpg, a08_v3_48.9s.jpg (card cut+flash), a08_v3_pushin_49.7s.jpg, a08_v1_zoomout_70s.jpg, a08_v1_shake_70.8s.jpg, a08_pans.jpg, a08_hook_first2s.jpg, a08_v2_hook_f1-16.jpg, a08_endings_last2s.jpg.
