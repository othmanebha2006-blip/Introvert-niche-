# 07: Character animation and motion, frame by frame at 30 fps

Sources: v1, v2 and v3 (576×1024, 30 fps; every frame was extracted). Ours: ep01_mix.mp4, resampled to 30 fps and 576×1024 into `mot/ours/` so the two can be compared directly.
Method: I read 1-frame strips by eye. I then measured with numpy/cv2: white-mask tracking of head top and centre, leg spread, and ponytail principal-axis angle. The per-frame "energy" is the count of pixels inside the character's area that changed by more than 40 levels, and its curve over time acts as a velocity profile.
Tools: `analysis/tools07/*.py` (strip.py, energy.py, legs.py, pony.py, hp.py, grid.py, diff.py).
Units: "ref px" are on the 576×1024 frame; ×1.875 converts to our 1080×1920 canvas. A standing reference character is about 230 ref px tall (22.5 % of frame height H), which is 431 px on our canvas.

---

## 0. Global findings

| Property | Reference | Ours |
|---|---|---|
| Drawing rate | **On 1s.** Every body frame is unique. Exact duplicate frames occur only on the last ~4 s end-card of each video, which runs at a lower rate. | 60 fps on 1s |
| Frames where more than 1 % of pixels change (whole frame, 144×256 grid) | v1 78 %, v2 68 %, v3 57 % | **31 %** |
| Median share of changed pixels per frame | 2.1 % / 1.5 % / 1.2 % | **0.49 %** |
| Animation style | Pose-to-pose. Fast moves (2–12 f) are followed by **moving holds** of 8–31 f. Holds are not frozen: they keep a slow drift, a head bob or secondary motion. | Smooth tweens, then **fully frozen holds**. Inside a hold the only per-frame change is film grain (energy 0–30 px, against 100–1000 in the reference). |
| Squash & stretch | **None.** Limb lengths stay constant. Weight comes from lean, overshoot and timing. | None (correct) |

---

## 1. Motion moments analysed (16)

### M1: v1 f1–73, couple dancing (cyclic)
Images: `img/a07_v1_dance_1s.jpg`, `img/a07_v1_ponytail_1s.jpg`
- His arm "pump" reaches full extension at f11, 23, 35, 48 and 60, so the **period is 12.2 f (0.41 s)**. His leg kick has the same period, phase-shifted.
- Head bob (head blob top y): about **±2–3 ref px** (±4–6 px ours, about 1 % of character height) at the same 11–12 f period.
- Her head-centre y has highs (smallest y) at f9, 19, 32 and 43 and lows at f14, 25 and 36: **period 11 f, amplitude ±2–3 ref px**.
- **Ponytail (secondary motion), measured as the angle of its principal axis from vertical:**
  - f1 24.6° → f6 4.8° (min) → f11 27.5° (max) → f16 8.6° → f22 38.7° → f27 22.0° → f33 44.8° → f39 20.0° → f44 36.3° → f48 11.6°.
  - So it behaves as a **pendulum with an 11 f period (2.7 Hz) and ±10–12° amplitude around a 25–30° rest angle** (it points back and down). Peaks reach 45°.
  - Its maxima follow her head's highest point by **2 frames** (head top f9 → pony max f11; f19–20 → f22; f32 → f33). That is classic follow-through lag.
- Camera: a continuous slow zoom-out runs underneath the whole time.

### M2: v1 f74–83, he stops dancing and lifts his phone (snap gesture)
Image: `img/a07_v1_phone_push_1s.jpg`
- f74–77: the arm drops from dance to his side (4 f).
- f77 → f79: the phone appears at his face in **2 frames** (hand at hip → at ear), with no visible in-between.
- The expression swaps on f78, the same frame the move starts.
- The motion settles by f81–83 (energy 3783 → 2529 → 611 → 213 → 71).
- Then a **hold of 10 f (f83–92) with energy of only 26–90 px**. This hold is close to still.

### M3: v1 f94–129, "I need to be alone" stop/push hand
- f94–95: the phone comes down in **2 f**, and the brows switch to angry on f95.
- f96–98: hold, 3 f.
- f99–105: the arm shoots out. Velocity profile (changed px): **2107, 3599, 2167, 1640, 1219, 922, 566**.
  - The peak is on frame 2 of 7, followed by an exponential tail. That is **ease-out-expo: about 3 f of travel and 4 f of settle**.
  - The forearm bends at the elbow on f101–102, after the upper arm has stopped (overlap).
- f106–125: **20 f moving hold**. Energy rises slowly from 84 to 1831 because the camera starts drifting down (head top 531 → 547 over 14 f) toward the next beat.
- f126–129: the arm drops in **3 f**.

### M4: v1 f396–451, her wave "it's like I don't exist" (repeated gesture)
Image: `img/a07_v1_wave_1s.jpg`
- She walks in with 2 steps (f396–403) and her arm rises during the walk (overlapping actions).
- Wave: energy maxima at f408, 412.5, 417, 422 and 427. That is **4.75 f per half-swing, so a full forearm oscillation of about 9.5 f (3.2 Hz)**, about ±20–25° around the elbow, for 3 cycles.
- f434–438: the arm sinks, the head droops, there is a **2-frame blink (f435–436)**, and the expression changes to sad on f437.
- f440–448: hold. f448–451: **4-frame crossfade** to the next shot.

### M5: v2 f1–97, she touches his arm and he pushes her away
Image: `img/a07_v2_open_strip.jpg`
- f9–11: she hops (leg kick, 3 f).
- f17–24: hold.
- f25–38: he turns and extends his arm (≈13 f), with the camera pushing in.
- f39–59: **moving hold** with the arm extended (energy 3000–5000 from the camera push plus slow arm drift).
- f60–70: the arm drops. Profile: **4262, 6450, 8774, 9035, 7521, 6097, 4210, 3183, 1871, 1261, 471**. The peak is on frame 4 of 11, so this is a slightly front-loaded **ease-in-out over 11 f** (a "sad" slow drop).
- f71–97: **hold of 27 f** (energy 88–494). During it her brows and mouth change but her body does not move.
- f98–100: **3-frame dissolve** to the next shot.

### M6: v2 f130–160, he walks into a lit doorway (exit)
Image: `img/a07_v2_exit_wake.jpg`
- He walks toward a blue lightbox door.
- From f142 he is seen from the back: a **blank head with no face**, shown as a silhouette against the door glow.
- He walks "into" it, and the shot ends with a 2–3 f crossfade (f158–160).
- **Characters never pop out of the frame. They walk off an edge or into a door, or the shot dissolves.**

### M7: v2 f173–200, waking up with a stretch (big symmetric arm move)
Image: `img/a07_v2_wake_1s.jpg`
- Arm angle measured from hanging-down = 0° (from the 1-frame strip):

| f | 173 | 174 | 175 | 176 | 177 | 178 | 179 | 180 | 181 |
|---|---|---|---|---|---|---|---|---|---|
| angle | 10 | 12 | 25 | 55 | 88 | 110 | 140 | 160 | 165 (elbows bend in) |

  - Per-frame steps: 2, 13, 30, 33, 22, 30, 20, 5.
  - So the move is **7 f, almost linear in the middle (about 28°/f), with only one eased frame at each end** (easeInOutSine squeezed hard). The forearms bend about 20° one frame after the upper arms stop (overlap).
- The mouth opens into a yawn on f177, mid-move.
- **Hold 181–189 (9 f)**.
- Arms down: 160 → 130 → 92 → 65 → 35 → 12 → 8 over f189–195, so **6 f**, again near-linear.
- Hold 195–198. Then a hand-to-head "scratch" on f198–207. Profile: 1361, 2863, 3618, 3511, 5363, 6450, 4215, 2528, 1846, 1292, which is **ease-in-out over about 10 f**.

### M8: v2 f256–310, pacing walk with hand on chin, stop, blink, instant turn
Images: `img/a07_v2_idle_strip.jpg`, `img/a07_v2_turn_1s.jpg`
- **Walk speed is constant at 6.3 ref px/f** (head x 337.6 → 413.4 over f266–278).
  - There is no slow-in. He enters already at full speed.
  - That is 0.027 character-heights per frame (0.82 heights/s).
- Leg spread (white extent at y 750–795): the trailing foot is at its farthest back on f266 and f275, so a **step is 9 f and a full stride cycle is 18 f (0.6 s)**.
- **Step length is about 57 ref px, i.e. 0.25 × character height.**
- **Head bob: ±1 ref px.** It is barely visible.
- He holds his arm across his chest (thinking pose) the whole time, so there is no arm swing.
- He stops dead on f278. There is no slowdown frame.
- **Hold of 9 f (f278–286).** Head x drifts only 0.6 px.
- **Blink on f284–286 (3 frames closed).**
- f286 → f287: **he mirrors instantly**. Head x jumps 22.7 px in one frame, there is no turnaround animation, and he walks left from the very next frame at about 8 px/f.
- At the end he simply **walks out past the frame edge** (f303–310). The frame stays empty for about 22 f, then he walks back in from the left (f332).

### M9: v3 f1–56, running in with flowers (entry, stop, overshoot)
Image: `img/a07_v3_runin.jpg`
- He enters from the left frame edge **already running, with the torso leaning forward about 25–30°**.
- His head x advances in surges at f6–10, 18–25 and 32–37, roughly **one surge every 13 f**, with a hop-like bounce.
- He stops at f37 (head x 135.6). The **head then rocks back about 9 ref px (4 % of height) over 7 f (f37–44)**: the overshoot settles as the lean comes upright.
- Hold.
- At the same time the camera pushes in and pans: her static head drifts 359 → 335 px and its radius grows 21.3 → 23.4 px (+10 %) over 55 f, eased.

### M10: v3 f146–226, hallway: point at the door, turn, walk off, relieved sigh
Image: `img/a07_v3_hall_strip.jpg`
- f146–148: crossfade in (3 f).
- Arm held out toward door 48 (f148–158), drops in about 4 f (f158–162), then he walks right.
- Leg spread is 61 ↔ 77 px, peaking at f167, 176 and 184, so a **step is 8.5 f and a stride cycle 17 f (0.57 s)**.
- **Head bob: 2–3 ref px peak-to-peak** (head top 529 ↔ 522–524), at the step period.
- **The camera follows the walk with lag.** On screen his head x goes 321 → 382 while walking. After he stops (f188) the camera keeps catching up: head x eases 382 → 334 over **≈30 f with ease-out**.
- f203–208: **relief shrug/sigh.** Head top rises 6 px in 2 f (525 → 519), then sinks back to 529 over 5 f. A small "~" breath mark appears beside him.
- f222–226: crossfade out (4 f).

### M11: v3 f296–347, "pure freedom" arms up (big celebratory move)
Image: `img/a07_v3_armsup_1s.jpg`
- The move runs **f302–313 (12 f)**, with arms horizontal on f307.
- Profile: **1888, 2461, 3401, 4753, 5662, 5855, 5063, 3791, 2425, 1431, 631, 115**. That is a near-perfectly symmetric bell: **ease-in-out (sine/cubic) over 12 f**.
- The expression changes to closed happy eyes on f303, one frame after the move starts.
- I saw no anticipation dip and no measurable overshoot.
- Then a **31 f hold (f313–343)**. Energy is 5–230, i.e. a tiny drift.
- Crossfade f344–347 (4 f).

### M12: v2 f404–450, seated couple listening (idle while seated)
- **Her head (top y): 715 → 723 (f423–427) → 716 (f446).** A smooth sine of **±4 ref px (±7.5 px ours) with about a 42–46 f period (1.4–1.5 s)**. This is a listening nod/bob. Her head also tilts slightly, which shows as a change in white-pixel count.
- **His head: top 700 → 713 in a linear drift (0.28 px/f) over 46 f.** He leans in slowly. His head x also drifts +7 px. This is a "moving hold".
- Background energy is about 500–1300/frame through the whole hold, so **the shot is never still**.

### M13: head tilt and facing (stills)
Image: `img/a07_heads_tilt.jpg`
- **Held head tilt is typically 5–15°**:
  - thinking (v2 284): ~10°
  - angry (v1 115): ~10°
  - smug (v3 212): ~10°
  - joyful, head back (v3 320): ~15°
  - listening (v2 420 her): ~5°
- Facing is shown by **moving the face features inside the circle by about 0.25–0.35 R** toward the look direction (3/4 view). For a back view the face is blank.

### M14: blinks
- Observed blinks last **3 f** (v2 284–286) and **2 f** (v1 435–436).
- They are placed on beats: during holds, just before a turn, or as part of an expression change. They are not on a fixed timer.

### M15: shot transitions that involve characters
- Crossfades measured: v2 98–100 (3 f), v2 158–160 (3 f), v3 146–148 (3 f), v3 222–226 (4 f), v3 344–347 (4 f), v1 448–451 (4 f).
- **Characters cross-dissolve with the set. They never scale-pop in.**

### M16: ours, the same kind of gestures (for comparison)
Images: `img/a07_ours_lookaway_1s.jpg`, `img/a07_ours_walk.jpg`
- **Arm-raise "look-away" (ours, frames 113–120 at 30 fps):**
  - Profile: 671, 2635, 3457, 3585, 3319, 3050, 2245, 630. That is a 7–8 f smoothstep, which is fine for duration.
  - **Before (f101–112) and after (f121–132) the energy is 5–34 px (grain only).** The character is completely frozen.
  - Every joint moves on the identical curve: no overlap, no settle, no lag.
- **Our walk (frames 1755–1795):**
  - Step 7.5–8 f, which is OK.
  - Speed starts at 0.2 px/f and ramps up because of `hx = lerp(905, 640, ease(u))`. Peak is about 6 px/f on our 285 ref-px-tall character, so **0.021 H/f at peak, averaging 0.014 H/f, roughly half the reference's 0.027 H/f**.
  - **Head bob 7 ref px = 2.5 % of character height, against 0.8–1.5 % in the reference**, so it looks bouncy.
  - The speed eases out, so he glides to a stop instead of stopping on a step.

---

## 2. Parameter sheet for our animation system
Values are given in seconds and frames at 30 fps; at 60 fps, multiply frames by 2. Pixel values are for our 1080×1920 canvas, with a standing character height of `CH` (reference CH = 431 px, i.e. 22.5 % of H; ours is currently about 534 px).

### 2.1 Timing classes (pose-to-pose)
| Class | Use | Duration | Curve | Settle / overshoot |
|---|---|---|---|---|
| SNAP | phone to ear, point, push, hand up, drop arm after a line | **2–3 f travel + 3–4 f settle (total 5–7 f, 0.17–0.23 s)** | ease-out-expo: `1-2**(-10u)` | overshoot 5–8° on the arm angle, then settle to the target over 3–4 f (or easeOutBack, s=1.2) |
| BROAD | arms up/down, stretch, shrug, reach | **6–7 f (0.2–0.23 s)** | easeInOutSine | none; forearm follow-through (2.3) |
| EXPRESSIVE | celebration, sad arm drop, hand-to-head | **10–12 f (0.33–0.4 s)** | easeInOutCubic (symmetric bell) | none |
| BODY SHIFT | turn torso, lean in/out, stand up | 8–15 f | easeInOutSine | 4 % CH head overshoot on stopping from a run |
| TURN (facing flip) | change of walking direction | **1 frame (instant mirror)** | step | hide with a blink (3 f) or an expression change on the same frame |
| EXPRESSION swap | brows, mouth, eyes | **instant (0–1 f)**, on the first frame of the body move, or 1 f before | step | none |

### 2.2 Holds
- Hold length between moves: **8–31 f** (measured: 8, 9, 9, 10, 15, 20, 25, 27, 31). Default 12–24 f.
- Holds must never be frozen. Add one or more of these, every frame:
  - **moving-hold drift**: the pose lerps 2–4 % further toward the same target over the whole hold, linear. Head travel is about **0.5 px/f ours** (ref 0.28 ref px/f), e.g. 13 ref px = 24 px over 46 f.
  - **listening/talking head bob**: sine, **amp ±7 px (0.4 % H), period 42–46 f (1.4–1.5 s)**, plus a tilt of ±2°.
  - camera drift (handled by the camera spec): push-in of about 10 % over 55 f, ease-in-out.
- Standing breath: **the reference shows none measurable (<1 ref px)**. Don't rely on breathing. Use drift and bob instead.

### 2.3 Secondary motion and overlap
- **Forearm/hand lag:** the forearm angle follows the upper arm with a **1–2 f delay**. At the end of a BROAD or SNAP move, the elbow bends a further **15–25°** and relaxes over 3 f.
- **Ponytail / bun** as a damped spring on its angle θ (from vertical, pointing back):
  - rest **θ₀ = 27°**
  - natural period **11 f → ω = 2π·30/11 = 17.1 rad/s**
  - damping ratio **ζ ≈ 0.15**
  - driven by head vertical and horizontal acceleration, with gain chosen so that a ±5 px (ours) head bob gives **±10–12°**
  - clamp at 5°–50°
  - expected lag behind the head is about **2 f**
  - `θ'' = -ω²(θ-θ₀) - 2ζω θ' + K·(head_ax·cosθ + head_ay·sinθ)`
- Arm-pump/dance cycles: **12 f period**; head bob ±4–6 px in phase with the pump.

### 2.4 Walk / run cycle
| Parameter | Walk (calm) | Hurried / run-in |
|---|---|---|
| step (half cycle) | **8.5–9 f** | 6–7 f |
| stride cycle | **17–18 f (0.57–0.6 s)** | 13 f |
| ground speed | **0.027 CH/f → 11.6 px/f ours at CH 431 (5.8 px/f at 60 fps)** | ~0.03–0.04 CH/f in surges |
| step length | **0.25 CH** | 0.3 CH |
| head/hip bob | **0.8–1.3 % CH peak-to-peak (3.5–5.5 px)**, once per step | 2 % CH |
| torso lean | 4–6° forward | **25–30° forward** |
| arm swing | **often none** (arms in a held pose: phone, chin, flowers); when free, ±15–20° | ±30° |
| start | full speed within **≤3 f** (no slow-in over the whole walk) | enters already running |
| stop | on a step, abrupt; 0–2 f slowdown | stop + **head overshoot 4 % CH, settles in 7 f** |
| knee | back leg bent 25–35° at push-off, front leg straight | |
- Use a **constant** speed `hx = x0 + v·(t-t0)` and derive the leg phase from distance: `phase = dist/(2·0.25·CH)`.

### 2.5 Head
- Held tilt **5–15°** (thinking/angry ~10°, listening ~5°, joy/head back ~15°).
- Tilts change with an easeInOutSine over 6–10 f.
- Facing: shift the face features by **0.25–0.35 R** toward the look direction. A back view has no features.
- Nod (sigh/relief): up **1.4 % CH in 2 f**, down over 5 f.

### 2.6 Blinks
- **2–3 frames closed**, every 2–4 s at random (Poisson), plus forced blinks on turns and at expression changes.

### 2.7 Enter / exit
- Enter by walking or running in from beyond the frame edge at full speed (the camera does not pre-frame them), or already in place under a 3–4 f crossfade.
- Exit by walking off the frame edge (the camera does not follow; the frame can sit empty for 15–25 f), by walking into a lit doorway as a back-view silhouette, or with the shot crossfade.
- **No scale pop for characters.** (Pops are for UI and props only.)

### 2.8 Camera, as coupled to character motion
- On walks the camera follows with lag. Once the character stops, the camera recentres with **ease-out over ~30 f**.
- In holds, the push-in is 1.0 → 1.1 over 1.8 s (easeInOut).

---

## GAP vs OUR VIDEO + EXACT FIXES

1. **Frozen holds.** In ours only 31 % of frames have more than 1 % of pixels changing, against 57–78 % in the reference, and inside holds our characters do not change at all (5–34 px, grain only).
   - Fix in `Char.joints()`: add `self.drift` (a dict of joint deltas applied as `pose[k] += drift[k] * clamp((t - hold_t0) / hold_len)`) with default |Δ| of 3–6° on `tor`/`ht`/`nu`.
   - Add `self.listen = amp`: head offset `y += 7*s*sin(2π t / 1.45)` and `ht += 2*sin(2π t / 1.45 + 0.8)`.
   - Remove the reliance on `breath` (0.8 px at 3.4 s is invisible), or raise it to 2 px and keep it only as a backup.

2. **One easing for everything.** `keys(..., fn=ease)` uses smoothstep for every move. Add three curves to engine.py and use them by gesture type:
   - `snap(u) = 1-2**(-10u)`, plus an overshoot variant `back_out(u, s=1.2)`, for 6 f moves;
   - `sine_io(u) = 0.5-0.5*cos(πu)` for 7 f broad moves;
   - `cubic_io` for 12 f expressive moves.
   - Make the default durations 0.2 s (snap), 0.23 s (broad) and 0.4 s (expressive). Ours currently ranges 0.15–0.45 s at random.

3. **No overlap.** All joints in one pose dict interpolate on the same u.
   - Fix: in `keys()` for dict values, apply a per-joint delay, `u_k = fn((t - t0 - lag[k]) / (t1 - t0))`, with `lag = {tor: 0, ht: 0.033, nu/fu: 0, nf/ff: 0.05}` s. Head and forearms then trail by 1–2 f.
   - Add an elbow settle: `nf += 18*exp(-(t - t_end)/0.06)*sin(...)` for 0.1 s after a move ends.

4. **Hair has no secondary motion.** Her bun/ponytail is drawn statically in `hair_back`. Add the spring from §2.3:
   - store θ and θ' per character;
   - integrate it per frame from head acceleration (keep the previous two head positions on `self`);
   - rotate the ponytail/bun path by θ about its attachment point at (-0.55R·f, -0.98R).
   - Expected result: ±10–12° swings with a 2 f lag during bobs and walks.

5. **Walk timing is wrong.**
   - `hx = lerp(905, 640, ease(u))` gives a slow-in/slow-out glide at half the reference speed. Replace it with constant speed:
     - `v = 0.027*CH` px per 30 fps frame (= 0.81 CH/s);
     - `hx = x0 + dir*v*30*(t - t0)`, clamped at the target;
     - stop abruptly, then apply `tor += 6*exp(-(t - t_stop)/0.08)*cos(...)` for a 7 f settle.
   - Reduce the bob from `-7*s` to `-3*s` (1 % CH).
   - Keep the step at 8.5 f (`walk` cycles per px = 1/(0.5·CH)).
   - Add a 4–6° forward `tor` lean while walking.
   - Allow arms to keep a held pose (cups, phone) with no swing. We already do this with coffees, which is correct.

6. **Turns.** Our look changes tween `look` over 0.15–0.25 s, which reads as a squashed face slide.
   - Fix: when the direction of travel or facing reverses, flip `d` and `look` on one frame, and fire a forced 3 f blink on the same frame (`expr['closed'] = 1` for 0.1 s).

7. **Blink timer is periodic.** It is `(t + seed) % 3.7 < 0.10`. Replace it with a seeded random schedule: intervals of 2–4.5 s, closed duration 0.067–0.1 s, plus forced blinks on turns and expression swaps.

8. **Expression timing.** Swap expressions on the first frame of the body move (or 1 f before it), never mid-tween or after it. Use `expr = A if t < t_move0 else B`.

9. **Hold lengths.** Make sure that **something changes on each character at least every 10–30 f** (a gesture, a drift reversal, a blink, an expression change). The reference never goes more than 31 f without a beat. Some of ours are frozen for 1–3 s, e.g. the seated cafe shots.

10. **Camera–character coupling.** While a character walks, set the camera x target to the character's x with a 1st-order lag (τ ≈ 0.35 s). After the stop, let it settle over about 1 s (ease-out).

11. **Entries and exits.** Bring characters in and out by walking across the frame edge or by a 3–4 f shot crossfade. Never use pop/scale on characters. Exits through doors: draw a back view (blank head, `look` = 0 with no features) against the light.
