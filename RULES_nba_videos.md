# NBA "Every Scariest Team In NBA Explained": approved production standard

> **2026-12-01: the user confirmed the v4 style is the standard. Keep it EXACTLY.**
> The v6/v7 "premium finish" experiments (sections 10 and 11 below) were **rejected** by the user ("not good at all; v4 is much better").
> Do not apply sections 10 and 11. Their code is parked in `production/football/*_v7_rejected.py`, `render_bulls1996_v6.py` and `finish.py`
> for reference only. Build every new episode with `render_bulls1996_v3.py` + `rig.py` + `vidkit.py` as restored at commit d9f2bbd.
>
> **2026-12-01 (Part 2, Warriors 2017), user rules:**
> 1. Cut **only the pauses** in the narration, so the voice is smooth (`tighten_pauses.py`). Never cut or alter words.
> 2. **Export at 60 fps.** Animation curves stay defined in 30 fps units; only the output frame rate changes (`OFPS = 60`).
>    Template for new episodes: `production/football/render_warriors2017.py`, which uses the same v4 code with new scenes.
>
> **2026-12-03, user rule on expressions:** characters must not look cold or calm. They start **confident and energetic**
> (half-closed eyes + smirk + angry brows, hands on hips), and their expression and pose **swap on the spoken word** that
> changes the mood: pumped (^^ eyes, laugh, arms up), shocked ("o" mouth), scared (squeeze + teeth + sweat), shouting.
> Use `beat(t, [(word_time, face), ...])` as in `render_bulls1996_s2.py`. Hard swaps only; no talking animation.
>
> **2026-12-03, characters are the #1 priority (user).** Draw them with `rig_ref.py`. It follows the reference style's construction:
> sclera eyes with the pupil touching the rim on the gaze side, a small grey ">" nose, the mouth high on the face, hair-coloured brows
> always visible below the hairline, and angry brows as a "V". Behaviour measured frame by frame in the reference:
> - **Expressions and gaze swap in exactly ONE frame**, with no in-between drawings (V2 f1549, R3 f826).
> - **Blinks:** eyes become down-arcs for exactly 3 frames (V1 f1225, V3 f651).
> - **Standing characters do not move:** no breathing or swaying (≤ 1 px).
> - **Entrances:** a scale pop about the body centre (0.06, 0.48, 0.76, 0.95, 1.04, 1.04, 1.05, 1.04, 1.01, 1.0); no drop, no squash.
> - **Poses** come only from the reference set: stand, hands on hips, hands at chest, arms up (celebrate), arms behind,
>   push, run, jump/shoot, sit dazed. Only the kit, skin (ears), and hair colour and shape change per player.
>
> **2026-12-03, hand-drawn character style (user spec; implemented as `head3` in `rig_ref.py`):**
> - **Hair:** organic shapes that follow the skull, with an uneven fringe above the brows and soft natural tufts.
>   No helmets, crowns or geometric spikes. One simple flat highlight stroke.
> - **Eyes:** medium, simple; white with a black pupil and ONE small highlight. The outline is slightly irregular.
> - **Brows:** black hand-drawn strokes with pressure taper.
> - **Nose:** a tiny, slightly imperfect hand-drawn hook. **Mouth:** simple black hand-drawn lines; laugh and shout are simple filled shapes.
> - **Ears:** small, rounded, with no inner detail.
> - **Hand-drawn feel:** every facial line is a pen stroke with subtle wobble and pressure. The imperfections are seeded per
>   character and feature, never per frame, so the lines never jitter. The head outline stays bold and clean.
>   No glossy effects or extra gradients beyond the subtle head shade.
>
> **2026-12-04, character acting standard (supersedes the hand-drawn wobble above):**
> - **Face:** `rig_ref.head4`, with clean, designed strokes and no random wobble. Eye shape is driven by eyelids
>   (angry, focus, sad, smug, tired), shock has big whites and tiny pupils, and brows are dynamic (cocky and skeptical are asymmetric).
>   The mouth library is flat, tight, smile, smirk, frown, wavy, side, o, gasp, grin, laugh, shout, grimace and cry.
>   FX: anger vein, tears.
> - **Use named expressions only**, via `rig.X(...)`: neutral, confident, smug, determined, angry, furious, happy, ecstatic,
>   shocked, scared, pain, sad, defeated, skeptical, surprised, mocking.
> - **Body language from `rig.POSES`:** crossed, fistpump, headgrab, shrug, pointL/pointR, flex, slump, lean, push, celebrate,
>   hips, chest, run, jump, sit-dazed.
> - **Before building any episode, write a DIRECTION SHEET**: for every sentence, the character, the emotion arc, the face and the
>   body, and the exact word each change happens on (see `production/nba/bulls1996_s2/DIRECTION_SHEET.md`).
>
> **2026-12-04, exact sync (user: "things must appear at the same time as the words, no earlier, no later"):**
> - Word times come from **CTC forced alignment of the known script** (`production/nba/forced_align.py`, NeMo conformer-CTC via
>   onnxruntime, ~40 ms resolution). Words that follow a pause are then snapped to the real acoustic onset (±60 ms).
>   Do not use the old zipformer timestamps for visuals: they run ~45 ms early with a ±150 ms spread.
> - Every element is triggered on the word it shows (e.g. the bomb on "explode", not "said"). Show nothing that is not spoken.
> - `SYNC = 0.017`: visuals land at most 1 frame (60 fps) after the word.
> - Verify with 60 fps strips around ~9 keywords: the element must be absent at −1 and present at 0 or +1.
>
> **2026-12-04, energy pass: REJECTED by the user ("the video before is better"). Do NOT use it.** The approved Bulls 1996 is
> `videos/nba_ep1_bulls_1996_directed_60fps.mp4` (directed characters, no punch-ins, shake, hops or SFX). Kept for reference only:
> - **Camera punch-ins** (`PUNCH`): a fast kick of +6 to +17 % zoom toward the action on the strongest words (stats, names, reactions),
>   rising over 2 frames and decaying with τ 0.42 s.
> - **Screen shake** (`SHAKE`): about 0.3 s, up to 22 px decaying, on impacts (hits, explosions, blocks, CRAZY, big numbers).
> - **Hype hops** (`HOPS`): the character jumps 70 px over 0.3 s on its celebration beat.
> - **SFX** (`production/nba/make_sfx.py`, synthesised): a whoosh on every shot change, a thump on every punch-in, an impact on every
>   shake. Mix: music −2.2 dB (louder than before), SFX −3 dB, master −14 LUFS. Always re-check that the narration transcribes cleanly.

Approved by the user on 2026-12-01 after `videos/nba_ep1_bulls_1996_v4.mp4`.
**These rules apply to every future NBA video. Change them only when the user explicitly asks.**
Reference implementation: `production/football/render_bulls1996_v3.py` + `rig.py` + `vidkit.py` (the approved v4 look; `videos/nba_ep1_bulls_1996_v4.mp4`, with the new voice in `nba_ep1_bulls_1996_v5_newvoice.mp4`).
Background analysis: `STYLE_BIBLE_football_scariest_series.md`, `ANALYSIS_ep3_reference_vs_mine.md`.

---

## 1. Inputs the user provides (use them as given)
- **Narration MP3** (their "Sports Narrator" voice) and the **script text**. Never change the wording or order of the script.
- **Title grid image** ("Every Scariest Team In NBA Explained" + 4 team cards) and a **team name card** (e.g. "BULLS 1996").
  Use them **exactly as supplied**: no redrawing, no added labels, no animating parts of them.

## 2. Audio
1. **Remove pauses** in the narration: every silence of 0.12 s or more (below −35 dB) is compressed to 0.06 s,
   with 10 ms crossfades (`production/nba/bulls1996/tighten_pauses.py`).
   Then check with a transcription that no word was clipped.
2. **Background music = the music from the reference video**
   (`production/nba/bulls1996/reference_music_from_barca2011_video.mp3`, separated with UVR-MDX via `production/nba/separate_music.py`).
   - Mix it **9.4 LU below the voice**, the reference's balance (music gain ≈ −4.5 dB when the voice track is about −21.8 LUFS).
   - Fade it out over the last 0.8 s.
3. Master the final mix to **about −14 LUFS**, true peak −1 dB. Verify the narration still transcribes cleanly over the music.
4. If the video runs longer than the music, extend the music seamlessly (`production/nba/extend_music.py`).
   It jumps back to the most similar-sounding earlier point, with a 0.25 s crossfade. Never let the music stop before the video ends.
5. If the user sends a **new recording of the same script**, keep every visual. Re-time it with word anchors
   between the old and new takes (`WARP=anchors.json`; `production/nba/bulls1996/warp_newvoice.json` is an example).
   Then re-run the 30 fps keyword sync check.

## 3. Opening and ending
- **0 s → team name:** the user's grid image is shown **static**, with only a smooth slow linear zoom-in (+3.5 %/s).
- **On the team name word** (e.g. "Bulls"), use the reference transition: the grid fades out over 7 frames while the name card pops in
  (≈50 % → 108 % → 100 %, mask the white so only the card and text pop). The name card then keeps a gentle zoom.
- **Ending:** the final question uses the two team cards cropped from the user's grid (A VS B, each card on its own word),
  then a ~1 s follow outro (mascot avatar, FOLLOW → FOLLOWING tap, next-part card).

## 4. Narration ↔ visual synchronization (absolute priority)
- Word times come from forced alignment of the **tightened** narration (zipformer, `align_words.py`).
- **Every visual appears on the word that names it**: player, team, number, season, stat, event. Never before it, never after the sentence.
- Visuals render **1 frame after** the aligned word time (`SYNC = 0.033`), because the aligner runs about 40 ms early.
  Landing a frame late is acceptable; early is not.
- **Captions reveal word by word, exactly as spoken:**
  - The headline is the first 2–4 words of the clause.
  - The coloured pill carries the rest. Its box grows with its words.
  - The line stays centred and glides wider (0.16 s ease) as each word arrives.
  - Font: Anton. Headline safe width is 840 px, pill 800 px, so the camera zoom never clips them.
- Never keep a visual of a subject the narration has left. Never show a player, team or logo before it is named.
- Counters show only numbers that have been spoken. Example: the "87" counter starts on "eighty-seven".
- **Verify every video:** build a 30 fps strip of frames around several keywords. Each element must be absent at −1 frame and present by +1 to +3 frames.

## 5. Pacing and retention
- **No dead time:** something new and meaningful happens at least every ~0.5 s, and nothing sits unchanged for more than about 0.8 s.
  Check this with the local-change scan of the final video.
- Every sentence gets a **literal visual idea**: scoreboards, calendars, counters, tile grids, bar charts, stamps, tags, props, speech bubbles that fill in word by word.
- Use 2 shots per sentence when the action changes. Use close-ups for emotion and wides for teams.
- **"Here's where it gets mad"** always gets the MAD starburst. The ending question ("So be honest…") always ends on the VS cards.

## 6. Smoothness and continuity
- **Continuous camera per location.** Shots in the same location share one eased push-in (≤ 12 %), so the zoom never snaps back on a cut.
- **Location changes** use a 5-frame dissolve with a slight push on the outgoing shot. No hard jumps between locations.
- **Characters already on screen stay** across shots; they do not re-pop.
- **Entrances:** a soft 6-frame eased drop + a 5-frame squash. Pops use back-out (≈108 % overshoot, 4–8 frames). Stamps slam in at 135 % → 100 % over 4 frames.

## 7. Characters (`rig.py`, reference-accurate puppet)
- **Head:** white with soft lower-right shading, a uniform black outline, about 36 % of body height including hair.
- **Ears:** skin-toned; darker tones for players with darker skin.
- **Hair:** shaped to the skull with a gloss streak, a fixed shape per player. Eyebrows in the hair colour.
- **Eyes:** whites with pupils (gaze follows the action), plus lids, ^^ for laughing and >< for strain.
- **Mouths:** line, smirk, smile, o, laugh with tongue, teeth, frown, shout. Blush is soft and blurred.
- **Basketball kit:** a narrow tank top with neck and armhole trim, a shade band, and a small clean number with no outline.
  Long shorts with a side stripe, white socks, sneakers. Stick limbs with real elbows and knees, black dot hands.
- **Identity:**
  - Every player is identified by hair + kit colour + number, and stays identical in every shot.
  - Name tags ride on the head when the name is spoken.
  - The current cast: Jordan (bald, #23 / #45), Pippen #33, Rodman #91 (green spiky), Anderson Magic #25,
    Payton Sonics #20, Curry Warriors #30, plus the generic "you" in grey #4.
- **Life:**
  - Standing characters breathe and blink.
  - Actions are animated by joint angles: run cycle, dribble, jump, rebound, shot, kick, slip, sit dazed.
  - Never rotate a rigid sprite to fake an action.
- **Secondary effects:** sweat drops, breath puffs, dizzy stars, impact bursts, anger marks, crowns, badges.

## 8. Look and layout
- **Canvas:** 1080×1920, 30 fps.
- **Layout:** headline centred at y ≈ 290, pill at y ≈ 452. The ground/floor line sits at y ≈ 1480 (77 %) and the feet at ≈ 1560.
  Characters are 30–40 % of frame height and never cropped by the zoom.
- **Backgrounds:**
  - Arena: a crowd strip of mini people in the home team's colours, plus a hardwood floor.
  - Plain white for stats and props.
  - Full stands for big moments.
  - Sunbursts only for celebrations.
- **Colours:** white background, ink #121212, accent red #E10519, stat gold #EBC34B, team colours on headlines for names.
- **Leave out** the TikTok watermark and end card.

## 9. Facts
- Check every stat in the script before building visuals. If an added visual detail goes beyond the script
  (e.g. showing the Finals losses), it must be accurate, and you must tell the user.

## 10. REJECTED, do not apply: premium finish (v6)
- **No global grade.** The reference has pure #FFFFFF, no grain, vignette, sharpening or depth blur. Never add these.
  The premium look comes from **colour design, shapes and line weights**.
- **Colours:** calmer primaries, never fully saturated.
  - Red text (212,28,46); Bulls (212,36,58); Magic (30,100,190); ink (20,20,20).
  - Avoid all-warm frames: warm kits need a contrasting ground.
- **Crowd:** `finish.Crowd` exactly.
  - 7 overlapping rows, head centres at y 481–702, column pitch growing from 27.5 to 35.2 px from back to front.
  - Tombstone bodies and round heads, with a warm brown outline (30,20,16) of 2.7 px.
  - Shirts in team-colour clumps with white. The skin and hair palettes are measured.
  - A white gap, then a 7 px rail at y 759–766. Every fan bobs on its own sine (period 1.4 s, ±1.2–2.2 px).
- **Floor:** flat two-tone vertical stripes, 90 px wide, with no planks or texture. Wood is (236,186,124)/(222,170,106); grass is #6DBF5D/#7CCC6B.
  A 7 px black line at y 1480. Feet stand on the line (GROUND = 1500).
- **Shadows:** a flat, sharp ellipse, black at about 17 % opacity, 240×28 × scale. No blur.
- **Characters (`rig.py` v6, measured):**
  - Head: a perfect circle with a radial grey ramp, `L = 255 − 72·max(0, |p − (−0.30, −0.35)| − 0.80)`. Outline 0.043 D (8.6 px).
  - Body outlines 6.6 px; limbs 6 px.
  - Total height 2.6 D, legs 0.71 D (THIGH 85, SHIN 85). Shirt 69 px wide with a 25 % shade band at 0.85×. Both sleeves in the base colour.
  - Eyes ±29, size 11×14.5, the pupil touching the rim on the gaze side. Mouth at +36. A grey chevron nose. Small, slightly soft blush.
  - Hair highlight: a flat bar mixed 47 % toward white. Brows hair-coloured with round ends.
  - The face shifts toward the gaze in 3/4 views.
- **Props and UI:**
  - Every prop has one ~9 px near-black outline and flat fills. The only shading is a single white highlight stroke.
  - Pills: heavy sans (Inter ExtraBold), a 9 px black outline, radius 0.24 h. The box takes the full width of spoken words at once.
  - Tags: a luggage tag with a punched hole, an outline and a tilt.
- **Motion:**
  - Large props pop over 12 frames (peak 1.08). Headline words pop fast.
  - The MAD starburst slams 1.33→1.0 in 2 frames, then pulses ±5 % every 12 frames.
  - Camera: an ~8 % push per location, eased in and out over 1.5 s, then hold. No motion blur or shake.
- **Liveliness:** speech beats must animate. Bubble words pop in one by one and the speaker's mouth and body move.
  Re-run the dead-time scan: no stretch over 0.8 s except the final word.

## 11. REJECTED, do not apply: character rules from v7
**Never add anything that is not in the reference videos.**

**Behaviour (verified frame by frame):**
- **Characters never "speak".** The speaker stays completely still: no mouth or body animation, while the speech bubble pops in
  (about 3 frames) already containing the **full quote**. Never reveal a quote word by word.
- **No idle motion.** Standing characters do not breathe, sway or blink. Measured over long holds, they move ≤ 1 px
  and never blink. The only motion is the camera push, and actions when the script calls for them.
- **Entrance:** a scale pop about the body centre, with no drop and no squash. Per-frame scale:
  0.06, 0.48, 0.76, 0.95, 1.04, 1.04, 1.05, 1.04, 1.01, 1.0 (measured on V2 f400–409 and R3 f562–571).
- **Expressions** change only by a hard swap at a narrated beat.

**Design (from `review/finish_v6/agent_char_design.md`):**
- **Identity** comes from 5 things only: hair template + colour (brows = hair colour), ear colour, kit + number,
  a default expression per personality (star: half-closed eyes + smirk; hard man: V brows + frown; manic: open laugh;
  manager: round eyes + flat mouth; "you": "o" mouth + sweat), and a red name tag on the head.
- **Hair** comes from 7 templates in natural colours only: spiky, noodle, quiff, cap, side-part swoop,
  bald + side tufts (Jordan uses this), and none for fans. No dyed colours and no facial hair.
- **Faces** are always white with blush. Skin shows only on the ears: light (231,211,198), tan (201,167,135),
  dark (105,86,70), ruddy (228,186,176).
- **Kits** are flat with a ×0.85 shade band on the right. Plain centred numbers. **No trim, logos or wordmarks.**
  The basketball tank top is the reference torso without sleeve flaps.
- **The generic "you"** is spiky dark brown, light ears, blue (48,111,216) #4.
