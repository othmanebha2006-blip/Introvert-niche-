# NBA "Every Scariest Team In NBA Explained": approved production standard

Approved by the user on 2026-12-01 after `videos/nba_ep1_bulls_1996_v4.mp4`.
**These rules apply to every future NBA video. Change them only when the user explicitly asks.**
Reference implementation: `production/football/render_bulls1996_v3.py` + `rig.py` + `vidkit.py`.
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
