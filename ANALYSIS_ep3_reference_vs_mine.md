# Ep 3 "Man United 2008": reference video vs my version (visual reverse-engineering)

**Reference** = the video you sent (`…dc66btfog65ha1ungubg.mp4`): 576×1024, 30 fps, 68.6 s.
The last ~4 s are TikTok's end card, so the content is 64.6 s.
**Mine** = `videos/football_ep3_man_united_2008.mp4`: 1080×1920, 30 fps, 64.6 s, built procedurally with Python/PIL
(`production/football/vidkit.py` + `render_mu2008.py`).

Evidence images are in `review/ep3_vs_ref/` (side-by-side sheets, 2× character crops, 30 fps strips).

---

## 0. What I verified, and how (limits stated honestly)

- **Same audio, same timeline.** I cross-correlated the reference soundtrack with the voiceover you gave me: correlation 0.997,
  offset 0.025 s (less than one frame). So frame *N* of the reference matches frame *N* of mine. I used that for every side-by-side.
- **All 2,059 reference frames and all 1,938 of mine were extracted and measured numerically.** That covers the per-frame
  difference in three zones (caption / pill / stage), hard-cut detection, caption-change counts and colour sampling.
- **About 450 reference frames were inspected visually**, plus a similar number of mine:
  - a 1 fps sheet and an auto-detected event sheet;
  - 60 time-matched side-by-side pairs;
  - 2× close-ups of characters;
  - consecutive-frame strips at the full 30 fps for the run cycle, slip, post hit, keeper dive, teacups, soul, rating card,
    polaroids, idle stance and celebration.

  **I did not look at every one of the ~4,000 frames by eye.** Statements about motion between the strips I looked at
  come from the numeric data, not from viewing.
- **Measurements of proportions are estimates (±10%)** read from the clean 2× crops. My automatic pixel measurement was
  unreliable because rain, crowd and name tags overlapped the figures, so I am not quoting those numbers.
- **Marked "inferred"** = a conclusion about *how* something was produced (tools, rigs) that I can't confirm from pixels alone.

---

## 1. What I built last time (honest recap)

- **Characters**: one procedural `figure()` function. It draws a white circle head with a black outline, white ear circles, dot eyes
  with a highlight, a line brow, a smile/frown arc and pink blush. Hair is a polygon "cap" laid on top. The shirt is a wide
  polygon with a V-neck and an **Anton number with a black stroke**. Under it: **big white box shorts**, thin black legs, a sock band, black oval shoes and
  **white circle hands**. Only 6 poses (hips, up, down, kick, run, wide). Moods only change the brows and mouth.
- **Motion**: almost everything is a **scale pop** (5–8 frame overshoot) plus the global push-in. "Action" was done by sliding,
  rotating or arcing **whole rigid sprites**: Terry "slips" by rotating the full standing figure 70°, and Van der Sar "dives" by rotating his standing
  arms-up pose. **No limb animation, no walk or run cycles, no secondary motion.**
- **Staging**: ~45 headline beats, mostly one wide shot per beat. Characters stand big and centred, often on a **sunburst**.

---

## 2. The verdict in ten points (ranked by impact)

| # | Gap | Reference | Mine |
|---|---|---|---|
| 1 | **Character design system** | A refined, consistent puppet: skin-coloured ears, sclera eyes with pupils, hair-coloured brows, glossy hair with a highlight streak, narrow tall shirt with sleeve flaps and cel shading, tiny shorts, black ball hands, black boot-socks | A crude template: hair "hat", white ears, dot eyes, wide boxy shirt, oversized shorts, white ball hands |
| 2 | **Characters act** | Real limb animation: run cycles, kicks, falls, dives, throws, flinches, laughs | Rigid sprites that pop, slide or rotate |
| 3 | **Expression range** | ~12 distinct faces: smug, determined, shocked "o", laughing ^^, gritted teeth > <, crying, dizzy, sweating… | ~4 (smile, frown, shock, sad), and mouths often contradict the mood |
| 4 | **Every line gets a *literal visual idea*** | "Up front" → formation board with #7 lit up. "23-year-old Ronaldo" → player rating card. "Semi-final" → newspaper. "Messi, Xavi, Iniesta" → polaroids. "From outside the box" → tactics board. "Last time" → TV breaking news. "So be honest" → phone chat | Mostly the same stage (stadium or sunburst) with figures standing |
| 5 | **Shot density** | **38 hard cuts**, median shot 1.27 s. A sentence often gets 2 shots (e.g. "He slips" → side view, then a cut to the goal for "hits the post") | **18 cuts**, median shot 3.1 s |
| 6 | **Caption rhythm** | **118 caption-zone changes**. Headline = first 2–3 words, pill = the rest, each popping on its word | 71 changes; long headlines ("THE WARRIORS WON 73", "AND THAT WAS THE LAST TIME") sit too long |
| 7 | **Character scale and framing** | Figures ~35–40% of frame height, standing on a pitch line at ~y 790/1024, with lots of white air above | Figures larger, feet sometimes **cut off by the frame bottom** after the push-in (e.g. 21.8 s, 24.6 s) |
| 8 | **Secondary FX** | Breath puffs, sweat drops, dizzy stars, impact bursts with sound-word ("PING!"), slip "dust" dots, flying cups with arcs | Only impact stars and confetti |
| 9 | **Crowd strip** | Tiny people: heads with hair, varied skin tones, shoulders in team colours, overlapping rows | Polka dots (circles), which read as a pattern, not a crowd |
| 10 | **Shading** | Subtle cel shading: darker vertical band on shirts, soft grey shading on the head's lower right, soft blurred floor shadow | Completely flat, hard grey ellipse shadow |

---

## 3. Characters (highest priority)

### 3.1 Anatomy spec: reference vs mine

| Part | Reference (verified on 2× crops) | Mine | Fix |
|---|---|---|---|
| **Head** | Pure white circle, uniform black outline (~3 px at 576 w ≈ 6 px at 1080). **Soft grey shading** on the lower-right edge gives volume. About **35–40% of body height** incl. hair (estimate) | White circle, flat, ~32–40% | Keep the size, add a soft inner shade |
| **Ears** | **Skin-coloured** (peach, roughly #EBB48F) half-ovals with outline. The only skin on the face | White circles | Peach ears |
| **Hair** | Hand-shaped silhouette **hugging the skull**, with per-player shapes: Ronaldo slick swoosh, Tevez spikes, Rooney short brown cap, Ferguson grey thin hair, Vidić buzz, Scholes ginger crop. **Glossy white/grey highlight streak** on top. Hair colour also used for the **brows** | Polygon "cap/hat" floating on top of the head, flat colour, no highlight. Looks like a helmet (Ronaldo especially) | Draw hair as a skull-hugging path, add a highlight stroke, brows in hair colour |
| **Eyes** | **White sclera ovals with outline + big black pupil + white highlight**. Pupils move (look left/right). Eyelids for smug/half-closed. "^ ^" for laughing, "> <" for strain | Solid black dots + highlight. No sclera, no gaze direction, no lids | New eye system |
| **Brows** | Thick tapered strokes in **hair colour**, angled for emotion | Thin black line | Tapered hair-coloured brows |
| **Nose** | Small "ɔ" hook line, offset | Similar | OK |
| **Mouth** | Library: flat line (neutral/determined), smirk, small "o", open laugh with **pink tongue**, gritted teeth grid, wobbly frown | Arc smile/frown, black "o" | Mouth library with tongue/teeth |
| **Blush** | Soft, blurred low-opacity pink ovals | Hard-edged pink ovals | Blur the blush |
| **Torso / shirt** | **Narrow and tall**: torso ≈ half the head width, about 30% of height (estimate). **Sleeves are separate small flaps**. **No collar shape**, the head sits on the shirt. **Darker vertical shade band** on one side. **Number in a rounded bold sans, white, no stroke**, small | Wide trapezoid as wide as the head, V-neck, big Anton numbers with a black stroke | Rebuild the torso: narrow, shaded, small clean numbers |
| **Shorts** | A **tiny** white band (~3–4% of height) | Large box shorts (~10% of height) | Shrink |
| **Arms** | Thin black lines with real elbows. **Hands are small solid black dots** | Thin lines, **white circle hands** | Black dot hands |
| **Legs** | Long thin black lines (about 25–30% of height), real knees in action | Shorter, rigid | Longer legs with knee joints |
| **Socks/boots** | One **thick black boot-sock segment** on the lower shin, merging into the foot. Opponents can have coloured socks (Chelsea blue/white, the "you" player in blue) | Sock band + separate shoe ovals | Single thick lower-leg segment |
| **Floor shadow** | Soft blurred grey ellipse | Hard ellipse | Blur |
| **Manager (Ferguson)** | Whole body black: suit, thick black legs, arms folded behind the back. Grey hair with highlight, grey brows, determined face | Long coat polygon, white V-shirt, stiff | Simplify: black-suit silhouette, thick legs |
| **Keeper** | Same body, bright kit (orange David James, green Van der Sar), **no special gloves look** | Gloves as big coloured balls, a different body type | Use the same rig, different shirt colour |
| **Line quality** | Uniform-weight anti-aliased vector strokes everywhere | Mixed weights, hair/shirt outlines heavier than limbs | One stroke weight system |

### 3.2 Identity and consistency (verified across shots)
- The reference identifies each player by **3 constants**: hair silhouette + hair colour, shirt number, and a **personality face**
  (Rooney always determined or cross, Tevez spiky and manic, Ronaldo smug or determined). These are kept in every shot: wide, close-up, running, falling.
- The **head stays one rigid drawing** while the limbs change pose (see `06_ref_run_cycle…`, frames 619–648). The head
  outline, hair and number font never distort. *Inferred*: a 2D bone/puppet rig with swappable mouths and eyes (Moho,
  After Effects + Duik, or Character Animator style). Limb lengths stay constant through the cycle, which supports this.
- **Name tags are attached to the head** and move with the character (the "ROONEY"/"TEVEZ" tags ride on the heads in frames 613–618).
- My inconsistencies:
  - **The hair polygon changes shape with scale** and reads differently in each scene.
  - **Mood and mouth disagree**: Tevez "angry" but with a sad mouth at 21.8 s, and the "you" player at 7.2 s is smiling while being beaten.
  - **Keeper and outfield bodies differ** (different arm thickness).
  - **Ferguson's face tint changes** between scenes.
  - **Bodies get cropped at the bottom of the frame.**

### 3.3 Character animation (verified at 30 fps)
- **Run cycle** (`06_…`, 20.60–21.57 s): both lunatics run with a full stride cycle. The limb pose changes **every 1–2 frames**
  (frames 619–624 show contact, passing and push-off). The stride is about 8–10 frames long. Arms swing opposite to the legs, the body leans forward,
  and **breath puffs** (3 grey circles rising) and **sweat drops** loop above them.
- **Slip** (51.47–51.83 s): the run-up takes 2 frames, then the plant foot slides and the body tips back over **~5 frames** (rotation plus limb changes,
  not a rigid rotate). He lands flat with **dust dots** under his boots. A **"SLIP" stamp** pops in 2 steps (small → full) at frame 1549.
  Then a **hard cut to a goal close-up**, where the ball flies in, hits the post (**"PING!" sound-word + impact star**) and rebounds.
- **Dive save** (53.73–54.07 s): the keeper waits in a ready stance (arms out). There is a cut, then he **launches in an arc over ~8 frames**, his
  body rotating through the arc with limbs extended, and the ball is deflected. Anelka's face changes from neutral to dismayed.
- **Teacups** (33.97–34.73 s): Ferguson's arm **swings back and forth** on a loop, launching cups along arcs.
  The two players **flinch** (eyes squeeze shut on impact frames). Ferguson's mouth is open in a shout.
- **Entrances**: characters drop in with a **squash**: frame 565 shows Rooney larger and wider-legged, settling by frame 568.
  This is a landing, not just a uniform scale pop.
- **Idle**: standing characters are not frozen. Between frames there are small changes in stance and face (Rooney 568–595), but
  **Ferguson stays nearly still** (898–931). So idle motion is used selectively. *I didn't measure blink frequency; the eye regions I checked showed no blink in those windows.*
- **Celebration** (55.2 s): arms-up pose with "^^" eyes and an open laughing mouth. Static apart from the push-in, under a red sunburst.

---

## 4. Script line → scene: matched comparison

**Better**: R = reference clearly better, = = comparable, M = mine better.

| t (s) | Line | Reference | Mine | Better |
|---|---|---|---|---|
| 0–3 | Title + "Part 3" | Real club crests, grid, PART 3 pill | Generic shield cards (deliberate, to avoid trademarks) | R (visually), mine safer legally |
| 3.1 | "Man United 2008" | Big crest card | Small shield card | R |
| 5.2 | "Man United 2008" | Stadium, three players **leaning in as a group** (7 and 32 behind 10, overlapping) | Three figures stiffly side by side on a sunburst | R: grouping reads as a team |
| 6.8 | "didn't beat you" | "You" (blue) **sitting dazed with stars** next to a smug Rooney | Two figures standing + crossed-out tag | R: the emotion is shown, not labelled |
| 7.5 | "They took your soul" | Close-up of "you"; **ghost rises out of the head** over ~10 frames and hovers; caption "THEY TOOK" + pill "YOUR SOUL" | Small ghost drifting between two figures in a wide shot | R: close-up + literal |
| 8.5 | "Up front" | **Formation board** with #7 highlighted at striker | Ronaldo on a sunburst | R: the word "up front" is explained |
| 9.0 | "a 23-year-old Ronaldo" | **Gold player rating card** (99 RW, PAC/SHO/PHY) pops, tag AGE 23, pill "RONALDO" on the word | Ronaldo + AGE 23 tag | R |
| 10.7 | "42 goals in one season" | **42-ball tally grid** filling with a red counter | Gold count-up + 6 balls | R: you can see the quantity |
| 12.6 | "From the wing" | Ronaldo **dribbling past a blue defender** | Standing over the ball | R |
| 13.5 | "free kicks wobbled so much" | Ronaldo kicking **over a 3-man wall** into a goal | Kick pose + wobbly ball, no wall | R |
| 15.1 | "David James didn't even dive" | Close goal: keeper (orange) static, **"DIVE" with a red X**, ball passes | Keeper + NO DIVE stamp | = (both clear), R tighter framing |
| 16.7 | "just stood there and watched" | Keeper with a **"FROZEN" ice tag**, ball in the net | Ball rolls in | R |
| 18.6 | "Next to him, Rooney and Tevez" | **Rooney drops in**, then Tevez on his word, name tags on heads | Ronaldo, then two figures on a sunburst | R |
| 20.5 | "Two lunatics…brick wall" | **Full run cycle**, then a **close-up of Rooney bursting through the wall** (bricks flying, impact) | Static figures in front of a wall that breaks behind them | R (by far) |
| 22.6 | "for a loose ball" | Both **running after the ball** | Sprites sliding | R |
| 23.3 | "if you somehow got past them" | Rooney and Tevez **collide over the ball** (23.30 s). Cut: "you" (blue) **sweating nervously with the ball** in the foreground while the two sit **dazed with dizzy stars, drawn small in the background** (depth by scale) | "You" sliding past two standing players | R: shows the cost of getting past them, plus depth |
| 24.9 | "Rio, Vidić, Van der Sar" | One headline "RIO. VIDIC. VAN DER SAR." with three figures **popping in one by one** with name tags in **one shot** | 3 separate sunburst hero shots | R: faster and clearer |
| 27.2 | "Vidić headed balls" | Vidić heading, impact burst, then a **speech bubble "YOUR MUM?"** | Header + tag "HIS MUM" | R: the joke lands |
| 29.5 | "on the touchline, Sir Alex" | Ferguson in a black suit, **arms behind his back**, tag "SIR ALEX" | Coat figure + sparkles | R |
| 31.7 | "Lose at half time" | **Big black scoreboard card** "HALF TIME UTD 0-1" | Small scoreboard + angry Ferguson | = (mine adds the character), R cleaner |
| 32.6 | "teacups would be flying…" | **Cup close-up with steam**, then a red dressing room with **numbered lockers 7/10/32/15**, Ferguson throwing, players flinching | Grey lockers + cups flying | R |
| 34.9 | "In the semi-final they met Barcelona" | **Newspaper "THE DAILY FOOTY – UNITED v BARCA"** | Scoreboard + cards | R |
| 37.1 | "Messi, Xavi, Iniesta" | **Polaroids** dropping one per name | 3 sunburst hero shots | R |
| 38.9 | "Two games, Barcelona didn't score" | **GAME 1 0-0 / GAME 2 1-0** cards, then the Barça keeper with a giant **"0"** | 2 scoreboards + sad trio + stamp | R |
| 41.4 | "Scholes smashed one in" | **Kick animation**, ball trail past defenders | Kick sprite + ball arc | R |
| 42.6 | "from outside the box" | **Tactics board** with XXX defenders and the shot trajectory, tag "OUTSIDE THE BOX" | Tag over the action | R |
| 43.7 | "Done." | Barça crest with a **"DONE" stamp** | Celebrating trio | R (stronger beat) |
| 44.0 | "here's where it gets mad" | MAD starburst | MAD starburst | = |
| 45.3 | "The final in Moscow" | **Full stands** (red/blue/white fans) + trophy + tag MOSCOW | Flag + calendar | R |
| 46.5 | "Chelsea" | **Chelsea players VS United players** on the pitch | Chelsea trio on a sunburst | R |
| 47.1 | "Pouring rain" | Ronaldo and Terry **squinting/grimacing in rain** | Rain over an empty goal | R: rain is felt through faces |
| 47.9 | "Penalties" | Score UTD 1-1 CHELSEA PENS + goal + ball | Same idea | = |
| 48.6 | "John Terry steps up, one kick to win" | Terry close, **tense face**, then the goal with the **"1" and the trophy** inside it | Terry + keeper + trophy | R |
| 51.4 | "He slips, hits the post" | **Slip animation + SLIP stamp → cut → PING! post** | Rigid rotation | R (by far) |
| 52.8 | "Van der Sar saves from Anelka" | Ready stance → **dive arc** | Rotated sprite | R |
| 54.8 | "United are champions of Europe" | Trophy + 3 laughing players, red sunburst | Trophy + confetti + gold sunburst | = (mine has more energy, R more consistent) |
| 56.5 | "the last time anyone was scared" | **TV "BREAKING: NOBODY IS SCARED OF MAN UNITED ANYMORE"**, then **"HA HA" crowd of City/Chelsea players laughing at a sad United player** | Crest + LAST TIME stamp | R: tells the irony |
| 59.4 | "So be honest" | **Phone with chat messages** ("1999 was scarier" / "City treble >>>") | Ronaldo VS City player | R: matches the "comments" vibe |
| 60.2 | "was United 2008 scarier than City's treble team?" | Crest, then crest VS City crest, labels | Same structure | = |
| 63.5 | Follow / Part 4 | Mascot avatar, follow tap, Part 4 card | Same | = |

---

## 5. Motion, camera and transitions
- **Cuts**: the reference cuts **within** sentences when the action changes location (slip → post; keeper waiting → dive;
  cup close-up → dressing room). My cuts only happen on headline changes.
- **Camera**: always eye-level and front-on (both videos). The reference varies **framing distance**: close-up faces for emotion
  (soul, Terry, rain), mid shots for duos, wide shots for teams and stands. Mine is almost always mid/wide.
- **Push-in**: both use the slow zoom. The reference's zoom also resets on the in-sentence cuts.
- **Pops**: both use back-out pops. The reference adds **2-step stamp pops**, **landing squash** on character entrances, and **cards
  dropping in rotated** (polaroids).

## 6. Composition and backgrounds
- **Ground line**: the reference pitch starts around y ≈ 790/1024 (77%). Characters stand on it with ~25–30% white air above them,
  under the crowd strip. Captions never touch the characters.
- **Crowd strip**: 3–4 overlapping rows of mini people (hair, skin tones, shirt shoulders), mixing team colours with white,
  black and yellow. The rows are separated from the white area by a 3 px black rail.
- **Backgrounds** used: stadium (most), plain white (cards, props, close-ups), red sunburst (celebration only), full stands
  (Moscow), red dressing room. **The sunburst is rare** in the reference (celebration). I used it for every hero shot,
  which flattens the variety.
- **Props are "real objects"** (newspaper, polaroids, phone, TV, tactics board, rating card) with thick outlines, flat fills, slight drop
  shadow and a slight rotation.

## 7. Captions and pacing
- Chunking rule in the reference: **headline = first 2–3 words of the clause, pill = the remainder, popping exactly on its first word.**
  Example: "THEY TOOK" / *YOUR SOUL*; "23 YEAR OLD" / *RONALDO*; "HIS FREE KICKS" / *WOBBLED SO MUCH*; "VAN DER SAR SAVES" / *FROM ANELKA*.
  Lists are written with full stops: "RIO. VIDIC. VAN DER SAR."
- Result: 118 caption-zone changes vs my 71, so there is always something new to read.
- Headline colours in the reference: black by default; **club colour** for team names ("CHELSEA" blue, "JOHN TERRY" blue,
  "UNITED ARE CHAMPIONS" red). Same rule as mine.

## 8. Colours, lighting, shadows
- The palettes are nearly identical (I had sampled the same reds and greens): United red ≈ #DC2C1C, pitch stripes ≈ #7CCC6C / #6CBC5C.
- Lighting is flat. The only "light" is **subtle cel shading** on shirts and heads, plus **soft blurred shadows**. Mine has none.

---

## 9. Action plan for v2 (what to change in `vidkit.py` and the episode)

**A. Rebuild the character as a proper rig.** Separate layers for head, hair, ears, eyes, brows, mouth, torso,
sleeves, upper/lower arms, hands, thighs, shins and boots, with pivots at the neck, shoulders, elbows, hips and knees.
1. Proportions (targets): head ≈ 36% of height incl. hair, torso width ≈ 0.5× head, shirt ≈ 30% of height, shorts ≈ 4%,
   legs ≈ 30%, boot-sock = thick black lower 40% of the shin.
2. Face kit:
   - eyes: sclera, pupil with gaze offset, highlight, lids;
   - **brows in hair colour**;
   - mouths: line, smirk, o, laugh+tongue, teeth, frown;
   - blurred blush;
   - peach ears.
3. Hair as skull-hugging paths with a gloss streak. One fixed hair asset per player.
4. Shirt: narrow, with sleeve flaps, a shade band and a rounded-sans number with no stroke. Black dot hands.
5. Soft head shading and a soft floor shadow.

**B. Pose and motion library driven by joint angles** (not rigid rotation): idle, run cycle (8–10 frames), kick,
header, fall/slip, dive arc, celebrate, throw, flinch, sit dazed, arms folded behind back. Interpolate the angles per frame.

**C. Secondary FX**: breath puffs, sweat drops, dizzy stars, dust dots, steam, ice "FROZEN" tag, sound-words (PING!).

**D. One visual metaphor per line**: rating card, formation and tactics boards, newspaper, polaroids, TV, phone chat, numbered lockers.

**E. Staging and editing**:
- Figures at ~35–40% of frame height, on a ground line at 77% height, never cropped.
- Allow 2 shots per sentence.
- Use the sunburst only for celebrations.
- Rebuild the crowd strip as mini people.

**F. Caption chunking**: the 2–3 word headline + pill rule, about 1 change every 0.55 s.

**What I'd keep from mine**: the procedural pipeline (word-timed, reproducible), 1080×1920 output (the reference is 576×1024),
and the generic club cards. Those are a deliberate trade-off against using real crests.
