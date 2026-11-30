# "Every Scariest … In Football Explained": Style Bible

A frame-by-frame breakdown of the 4 reference videos (analysed at the full 30 fps: 8,187 frames)
and a spec for making new episodes that match them exactly.

| # | Title | Series | Length | Next-part teaser |
|---|---|---|---|---|
| V1 | Messi 2012 | *Every Scariest **Prime*** · Part 2 | 68.0 s | Part 3 → R9 2002 |
| V2 | Barcelona 2011 | *Every Scariest **Team*** · Part 1 | 68.5 s | Part 2 → Real Madrid 2017 |
| V3 | Noodle Hair Ronaldo (2017) | *Every Scariest **Prime*** · Part 1 | 68.7 s | Part 2 → Messi 2012 |
| V4 | Real Madrid 2017 | *Every Scariest **Team*** · Part 2 | 67.7 s | Part 3 → Man United 2008 |

All four files: **576×1024 (9:16), 30 fps constant, H.264; AAC stereo 44.1 kHz at 128 kb/s.**
The last ~4 s of every file (from about 64.0 s) is **TikTok's own end card** (black screen, TikTok logo, `@sportyrobs`
search bar). There is also a faint TikTok watermark that moves between corners. Neither is part of the
video itself, so don't copy them. **The real video is about 64 s long.**

Review images: `review/football_ref_V1_events.jpg` … `V4` (one tile per visual event, with frame number
and time), `review/football_ref_motion.jpg` (animations frame by frame), `review/football_ref_V*_1fps.jpg`.

---

## 1. The format in one sentence

A fast, punchy **male narrator** tells the story of one football legend's peak ("prime") or one legendary
team, as a chain of **stat → escalation → "here's where it gets mad" → record broken → "so be honest…?"**.
It plays over **flat cartoon stick-figure explainer graphics** on a **pure white background**. A **big
condensed all-caps headline** at the top changes every 1–2 s, with a **coloured pill sub-caption** under it
that finishes the sentence.

---

## 2. Screen layout (576×1024 px; scale ×1.875 for 1080×1920)

| Zone | y range (576×1024) | What lives there |
|---|---|---|
| Top margin | 0–85 | empty white |
| **Headline** | ~95–200 | 1 line, centred, all caps, black (names in club colour) |
| **Pill sub-caption** | ~205–275 | rounded rectangle centred under the headline, white all-caps text |
| **Stage** | ~280–880 | the cartoon scene / graphic, centred |
| Bottom safe zone | 880–1024 | always empty (TikTok UI covers it) |

- Everything is **centred horizontally**. Side margins are about 40 px.
- The headline is **one line only**. Long phrases are shrunk to fit the width (e.g. "HERE'S WHERE IT GETS MAD" and
  "THE CHAMPIONS LEAGUE FINAL" are small; "1972" and "MESSI" are huge). Cap height runs from about 30 px (long lines)
  to about 70 px (1–2 words).

---

## 3. Typography

| Element | Font look | Colour |
|---|---|---|
| Headline | Ultra-condensed heavy grotesque, all caps (closest free match: **Anton**; alternatives Bebas Neue Bold / Oswald 700) | `#121212` black |
| Headline for a **player/club name** on its own intro | same font | club colour: Barça crimson `#A5054B`, Real/Xavi navy `#054B9B`, Man Utd red `#D7051E` |
| Pill text | same condensed font (or a bold sans), white, all caps, small (~14–18 px) | white on pill |
| Big stat numbers | same condensed font, very large (~150–200 px tall) | gold `#EBC34B`, or red `#D7051E` for counters |
| Title card text | **Bold geometric sans in sentence case** ("Every Scariest Prime / In Football Explained"), like Inter/Roboto Bold | black |
| Labels on graphics (R9 2002, 2016, JUVE…) | bold sans, small | black |

**Pill colours** (rounded rectangle, ~6 px radius, thin darker border):
- **Black** `#121212`: neutral extra info ("IN ONE YEAR", "GERD MULLER", "HE'S ON 84")
- **Red** `#E10519`: drama or emphasis ("vs BAYER LEVERKUSEN", "2 TO BREAK IT", "HE'S BACK", the final question)
- **Blue** `#2E6FD8` / navy `#1E2F6B`: Madrid or Argentina context ("FROM ARGENTINA", "HUNDREDS OF MILLIONS", "PRESS CONFERENCE")
- **Gold** `#EBC34B`: glory ("ON EARTH THAT YEAR", "IN A ROW" for Ballon d'Or, "FIVE TROPHIES")
- **Green**: rare ("ON BRAZIL")

**Stamps** (a separate element type): a red outlined rubber stamp with red condensed text, **tilted about 8°**, slammed over
a graphic: "DO NOT TOUCH", "FIRST EVER", "RECORD GONE", "SPANISH RECORD", "RECORD", "NOBODY", "DIDN'T MATTER",
"EVERY GAME", "STATUE", "3 IN A ROW".
**Tags**: a small black or red tilted label with a dot, stuck onto a character or object ("·5'7"", "+4 DAYS", "AGE 19",
"·TOO OLD", "·TOO SLOW", "·THE BERNABEU", "·WEMBLEY", "·BICYCLE KICK", "MEANEST DEFENCE", "0 TOUCHES").

---

## 4. Palette

| Element | Hex |
|---|---|
| Background | `#FFFFFF` pure white, always |
| Text black / outlines | `#121212` |
| Stat gold | `#EBC34B` |
| Accent red | `#E10519` |
| Barça crimson | `#A5054B` · Barça kit = crimson/navy vertical stripes |
| Real Madrid navy | `#054B9B` |
| Pitch | two-tone mowed stripes `#72BA5A` / `#7ED266` |
| Sunburst rays | very pale tint of the club colour (Barça pink `#FFDEEA`, Madrid pale blue, neutral pale yellow/grey) on white |

---

## 5. Art style (the cartoon kit)

- **Stick-figure footballers**: big round white head (~40% of figure height) with a thick black outline; dot eyes with
  small white highlights; simple curved brows; small mouth; pink blush cheeks; tiny "c" nose. The body is a short
  **kit-coloured T-shirt with a number**, then shorts, **thin black stick limbs**, socks and boots in kit colours, and a
  soft grey oval floor shadow. Each player is told apart **only by hair** (Messi messy brown, Ronaldo slick black, then
  "noodle" twists, Iniesta bald with a ring of hair, Mourinho grey) and **kit + number**.
- **Default pose**: standing, hands on hips or at the chest. Other poses: arms up celebrating, running, kicking, lying down,
  bicycle kick (upside-down), sweating/exhausted, angry.
- **Photo cards**: a real photo cut-out of the player or crest in a **rounded square with a thick black border** and a
  flat colour fill (Ronaldo yellow, Messi light blue, R9 green, Ronaldinho orange, crests on club colour). Used **only**
  on the title card, the name card at second ~3, and the final question.
- **Icon library** (flat, thick black outline, simple shading): calendar page (red header "APR"/"DEC", big year),
  scoreboard bar (`TEAM 0-0 TEAM` in team colours + small yellow tag "CL"/"QF"/"SEMI"/"FINAL"/"FT"/"90'"), football,
  goal with net, stadium crowd strip (a band of tiny coloured heads in the home colours), glass trophy case with a dark
  plinth, Champions League trophy (silver), golden Ballon d'Or, golden boot, podium 2-1-3, leaderboard panel (dark),
  number bars (grey "NOW", blue "TIE", red "BREAK"), ball-tick grid (empty circles filling with balls), match-tile grid
  (G1…G12, green = scored), clock, burning lungs, money stacks, house ("SAME ACADEMY"), UEFA press desk with mics,
  speech bubble (black text, key words red), globe with sad face, yellow **"MAD" starburst**, yellow star with red number,
  crime-scene tape, newspaper ("NEWS OF THE WORLD / HE'S FINISHED"), Italian flag, stretcher, yellow card, height ruler.
- **Stage backgrounds** (all on white):
  1. **Plain white**: stats, icons, numbers.
  2. **Stadium**: crowd strip across the top of the stage + mowed green pitch across the bottom, with figures standing on the
     pitch. The crowd colours match the home team (Barça red/blue, Juve black/white/yellow, Betis green, Benfica red).
  3. **Sunburst**: thin pale rays radiating from the centre. Used for a **hero intro of one player or team**, and for
     triumphant beats ("4 DAYS LATER", "A SPANISH RECORD", "REAL MADRID DID IT").
  4. **Full stands**: rows of cartoon fans filling the whole stage (Wembley, Bernabéu, Camp Nou, Juventus fans
     standing and clapping).
  5. **Night sky** (rare): navy with moon and stars ("IN ONE NIGHT").

---

## 6. Motion: exact frame timings (at 30 fps)

All measured from frame bounding boxes.

**A. Every new beat is a hard cut.** No crossfades, wipes or slides between beats. The headline, pill and stage change on
the same frame (the only exception is the intro, see F).

**B. Headline pop-in (every caption):**
| Frame | Scale |
|---|---|
| 0 | ~25–50 % |
| +1 | ~95 % |
| +2 | ~105–109 % (overshoot) |
| +3 | ~103 % |
| +4/+5 | 100 % |
Centred on its own middle. Easing is a fast "back-out". The pill pops the same way, usually **0–2 frames after** the
headline, or later on its own when the voice reaches those words (it's a separate event in ~40 % of beats).

**C. Constant slow push-in.** From the moment a beat appears, the **whole frame (headline + stage)** slowly scales up by
about **+0.12–0.2 % per frame (~4–6 % per second)**. It resets to 100 % on the next cut. Example: the "1972" headline width goes
247 → 267 px over 50 frames, and the title card height goes 622 → 684 px over 90 frames. **Nothing is ever fully still.**

**D. Elements pop in** (characters, icons, stamps, numbers): the same back-out pop, 4–8 frames (characters ~8 frames, with
a small bounce). Inside a beat, new elements are added **on the word they illustrate**: tag "5'7"" appears on "5'7"", the
red bar "86 BREAK" appears on "two to break it", and the "WHY? WHY? WHY?" bubbles stack one per spoken "why".

**E. In-beat animations used:**
- **Number count-up**: a gold number ticking up fast to the stat (47→85, 0→50, 87→91, 0→16, 0→10). About 1 s, no easing at the end.
- **Ball tally**: rows of empty circles fill with balls one by one, with a red counter below.
- **Goals going in**: balls drop into the net one at a time, with a gold counter above (1…5).
- **Stamp slam**: the stamp pops in from ~130 % down to 100 % with its tilt, in 3–4 frames.
- **Crack/shatter**: cracks spread over the glass case ("decided to touch it"), then it bursts into triangles ("86").
- **List reorder**: the leaderboard row slides up to #1 ("all-time top scorer").
- **Score change**: the digits swap (0-0 → 2-0 → 5-0).
- **Cross-out**: a red X draws over a figure ("NOT BARCELONA", "NOT MESSI").
- Sparkle stars `✧` twinkle around hero figures and photo cards.

**F. Intro (0.00–3.30 s):**
- f1–f90: title card. Headline in sentence case + 2×2 grid of photo cards with captions. The whole card does the slow
  push-in (~10 % over 3 s).
- f71 (2.33 s): the red pill **"PART 2"** pops onto the top centre of the grid, exactly as the voice says "Part 2".
- f91–f98: the grid **fades out** (~7 frames) while the **name card** (the chosen photo card alone, bigger) pops in at
  centre from ~50 %, overshoots and settles by f100. The name headline ("MESSI 2012", in the club colour) pops at the same time.
- f126 (4.2 s): first hard cut into the story.

**G. Outro (~63.0–64.0 s), the same every time:**
1. Cut to white: a circular avatar of the channel's cartoon mascot (blue ring) + a red **FOLLOW** button.
2. A cartoon pointing hand slides in from the right (~4 frames) and taps.
3. The button turns orange **"FOLLOWING ✓"** with a ring pulse + a confetti sprinkle.
4. The **next-part card** (photo card with red "PART 3" tag + label) pops in under it.
5. The video ends about 1 s after the voice says "Follow for part N".

---

## 7. Pacing numbers

| Metric | V1 | V2 | V3 | V4 |
|---|---|---|---|---|
| Voice runs | 0.1–64.1 s | 0.1–64.5 s | 0.2–64.8 s | 0.1–63.4 s |
| Visual events (cuts + in-beat pops) | 55 | 40 | 47 | 47 |
| Average time between events | ~1.1 s | ~1.5 s | ~1.3 s | ~1.3 s |

- **Something new appears every 0.6–1.5 s, never more than ~2.5 s without a change.**
- The voice speaks **continuously** with almost no pauses (gaps are under 0.15 s), at about **180–190 words per minute**.
- One headline = **1–4 words**, taken directly from the voiceover (usually the first words of the clause). The pill
  carries the **rest of the clause or the key fact** ("FOR 40 YEARS" + "THE RECORD NOBODY WOULD TOUCH").

---

## 8. Audio

- **Narrator**: a male voice (median pitch ~130–140 Hz), energetic, storytelling and slightly conspiratorial. Fast, with
  punchy emphasis on numbers. The script is in **British English** ("defence", "metres", "nil"). It sounds like an AI
  voiceover (ElevenLabs-style) with no breaths.
- **Music bed**: a quiet background track runs under the whole video. Its tonal notes (~80, ~360, ~730 Hz) show in every
  gap, **about 20 dB under the voice**. It is barely noticeable.
- **SFX**: no consistent sound effect on each pop was found; the cuts are carried by the voice.
- **Loudness**: V1/V3 −10 LUFS integrated, V2/V4 −16 LUFS (LRA ~2 LU, so heavily compressed). Target **−12 to −14 LUFS**.

---

## 9. Script formula (all four follow it)

```
[0–3 s]   "Every scariest {prime|team} in football explained. Part N — {Subject}."
[3–8 s]   HOOK: a bold claim or a historic setup
          ("In 1972, Gerd Müller scored 85 goals in one year. For 40 years it was the record nobody would ever touch.")
          ("Barcelona 2011 didn't beat you. They took the ball off you and never gave it back.")
          ("2017, Cristiano is 32 and everyone's saying he's finished.")
[8–45 s]  ESCALATION: a chain of short stat beats, each one bigger than the last.
          Date → opponent → number → "Nobody had ever…" → record.
          Use second person ("you'd chase it…") and vivid verbs ("drops a hat-trick", "starts committing crimes").
[~45 s]   "And here's where it gets mad." (always this exact line, with the MAD starburst)
[45–58 s] THE TWIST / PEAK MOMENT (comeback from injury, rival fans applauding, the rival manager admitting it…)
          then the final stat stack ("Three in a row. Top scorer six seasons running. Two Ballon d'Ors.")
          + one punchline ("Defenders were scared of a haircut.")
[58–63 s] "So be honest, {has anyone ever been scarier than X | was X the scariest … ever}?"
[63–64 s] "Follow for part N+1."
```

---

## 10. Full timed scripts and shot lists

Time = the frame the beat appears. **Headline** / *pill* / visual. Transcribed with Whisper, then checked against the
on-screen captions.

### V1: Messi 2012 (Prime, Part 2)
| t (s) | Headline / *pill* | Visual | Voiceover |
|---|---|---|---|
| 0.00 | Title card "Every Scariest Prime In Football Explained" | 2×2: Noodle Hair Ronaldo (yellow), Messi 2012 (light blue), R9 2002 (green), Ronaldinho 2005 (orange); *PART 2* pops at 2.33 | Every scariest prime in football explained. Part 2, |
| 2.97 | **MESSI 2012** (red) | Messi photo card, light-blue fill | Messi 2012. |
| 4.17 | **1972** | white | In 1972, |
| 5.47 | *GERD MULLER* | figure in white kit #13, arms up | Gerd Müller |
| 6.10 | **85 GOALS** | gold count-up → 85 | scored 85 goals |
| 7.50 | *IN ONE YEAR* | 85 | in one year. |
| 8.17 | **FOR 40 YEARS** | "85 GOALS" in a glass trophy case | For 40 years |
| 9.47 | *THE RECORD NOBODY WOULD TOUCH* | | it was the record nobody would ever touch. |
| 10.40 | | stamp DO NOT TOUCH | |
| 11.33 | **A 5 FOOT 7 KID** | small Barça #10 between two tall #9s (blue, red) | Then a 5'7" kid |
| 12.70 | *FROM ARGENTINA* (blue) | tag "5'7"" | from Argentina |
| 13.63 | **DECIDED TO TOUCH IT** | Messi touches the case, cracks spread | decided to touch it. |
| 14.70 | **MARCH 2012** | scoreboard BARCA 0-0 BAYER, tag CL, ball | March 2012, |
| 16.60 | *vs BAYER LEVERKUSEN* (red) | | Champions League against Bayer Leverkusen. |
| 17.83 | **MESSI SCORES FIVE** | stadium; balls into the net, counter 1→5 | Messi scores five in one game. |
| 19.77 | **NOBODY HAD EVER** | trophy + stamp FIRST EVER | Nobody had ever |
| 20.70 | *DONE THAT IN THE CL* | | done that in the Champions League. |
| 21.97 | **2 WEEKS LATER** | ALL-TIME TOP SCORERS board (César, Messi, Kubala, Samitier) | Two weeks later, |
| 24.40 | *BARCA'S ALL-TIME TOP SCORER* | Messi row slides to #1, tag AGED 24 | at 24 years old, he becomes Barcelona's all-time top scorer. |
| 26.60 | **50 LEAGUE GOALS** | gold count-up → 50 | He scores 50 league goals |
| 28.20 | *IN ONE SEASON* | | in one season. 50. |
| 29.10 | **MOST STRIKERS WOULD KILL** | gold 50 over 3 strikers (blue/red/orange) | Most strikers would kill |
| 30.80 | *FOR FIFTY IN THREE SEASONS* | | for 50 in three seasons. |
| 32.30 | **HE DROPS A HAT-TRICK** + *ON BRAZIL* (green) | stadium, Messi in Argentina kit vs yellow keeper, 3 balls | In the summer, he drops a hat-trick on Brazil |
| 34.57 | **JUST FOR FUN** | Messi (Argentina) waving | just for fun. |
| 36.10 | **DECEMBER** + *HE'S ON 84* | calendar DEC 2012, gold 84 | Then December, he's on 84. |
| 37.17 | **1 MORE TO TIE** | bars 84 NOW / 85 TIE | One more to tie the record, |
| 38.43 | *2 TO BREAK IT* (red) | bar 86 BREAK | two to break it. |
| 39.30 | **VS BENFICA** | stadium (red crowd), Messi fouled by black-kit player | And against Benfica, he goes down |
| 41.40 | **CARRIED OFF** + *ON A STRETCHER* (red) | 2 medics carry Messi on a stretcher | and gets carried off on a stretcher holding his knee. |
| 44.37 | **THE WHOLE WORLD** + *THINKS IT'S OVER* | sad globe | The whole world thinks it's over. |
| 45.13 | **HERE'S WHERE IT GETS MAD** | MAD starburst | And here's where it gets mad. |
| 46.70 | **4 DAYS LATER** + *HE'S BACK* (red) | yellow sunburst, Messi arms up, tag +4 DAYS | Four days later, he's back. |
| 47.70 | **2 GOALS vs BETIS** | green-crowd stadium, 2 balls | Two goals against Betis. |
| 49.03 | **86** + *40-YEAR RECORD* (49.60) | glass case shatters, stamp RECORD GONE (50.73) | 86. 40-year record gone. |
| 51.13 | **AND HE DOESN'T STOP** | Messi dribbling | And he doesn't even stop there. |
| 53.00 | **91 GOALS IN A YEAR** + *IN 69 GAMES* (red) | count-up 87→91 | He finishes the year on 91 goals in 69 games. |
| 55.87 | **4TH BALLON D'OR** + *IN A ROW* (gold) | 4 golden balls 2009/2010/2011/2012 pop in one by one | Then they hand him his fourth Ballon d'Or in a row. |
| 58.13 | **NOBODY HAD EVER** + *WON FOUR* (red, 58.97) | yellow star with a red "4" | Nobody had ever won four. |
| 59.57 | **HAS ANYONE BEEN SCARIER** + *THAN MESSI 2012?* (red, 61.90) | Messi photo card + sparkles | So be honest, has anyone ever been scarier than Messi 2012? |
| 63.03 | Outro | FOLLOW → FOLLOWING, next card PART 3 "R9 2002" | Follow for part 3. |

### V2: Barcelona 2011 (Team, Part 1)
| t (s) | Headline / *pill* | Visual | Voiceover |
|---|---|---|---|
| 0.00 | Title "Every Scariest Team In Football Explained" | 2×2 crests: Barcelona 2011, Real Madrid 2017, Man United 2008, Man City 2023; *PART 1* | Every scariest team in football explained. Part 1, |
| 2.97 | **BARCELONA 2011** (crimson) | Barça crest card | Barcelona 2011. |
| 4.47 | **BARCELONA 2011** | 3 Barça players, pink sunburst | Barcelona 2011 |
| 5.80 | **THEY DIDN'T BEAT YOU** | stadium; you (white) vs Barça; tag "BEAT YOU" crossed out | didn't beat you. |
| ~7 | **THEY TOOK THE BALL** + *OFF YOU* | ball taken | They took the ball off you |
| ~8 | **AND NEVER** + *GAVE IT BACK* | passing among Barça players | and never gave it back. |
| ~9 | **YOU'D CHASE IT** | clock 1:00, sweating runner | You'd chase it for one minute, |
| ~10 | **TWO MINUTES** (red) | clock 2:00 | two minutes, |
| ~11 | **YOUR LUNGS** | burning lungs | your lungs would burn |
| ~12 | **YOU STILL HADN'T** + *TOUCHED IT* | you lying flat, tag 0 TOUCHES | and you still hadn't touched it. |
| 13.30 | **MESSI** (crimson) | Messi, pink sunburst | Messi, |
| 13.93 | **XAVI** (navy) | Xavi #6, blue sunburst | Xavi, |
| 14.60 | **INIESTA** (crimson) | Iniesta | Iniesta, |
| 15.30 | **THE 3 BEST PLAYERS** + *ON EARTH THAT YEAR* (gold) | podium 2-1-3, yellow sunburst | the three best players on earth that year. |
| 17.27 | **ALL THREE FROM** + *THE SAME ACADEMY* (red) | house "SAME ACADEMY", 3 kids | All three from the same academy. |
| 18.77 | **THEY WON 16** + *LEAGUE GAMES IN A ROW* (red) | 16 circles fill with balls, red counter → 16 | They won 16 league games in a row. |
| 20.87 | **A SPANISH RECORD** | gold 16 + stamp SPANISH RECORD, yellow sunburst | A Spanish record. |
| 21.80 | **REAL MADRID SPENT** + *HUNDREDS OF MILLIONS* (navy) | Madrid president + growing money stacks | Real Madrid spent hundreds of millions to stop them. |
| ~24 | **RONALDO** / **KAKA** / **MOURINHO** | one hero per name, grey sunburst | Ronaldo, Kaká, Mourinho. |
| ~27 | **BARCELONA BEAT THEM** + *FIVE NIL* (red) | stadium, BARCA 0-0 REAL → 5-0, balls in net | Barcelona beat them 5-0. |
| ~28 | **RONALDO GOT** | angry Ronaldo, steam | Ronaldo got so frustrated |
| ~30 | **HE SHOVED** + *BARCELONA'S MANAGER* (red) | shove impact star, yellow card | he shoved Barcelona's manager. |
| ~31 | **THEN AT THE BERNABEU** | full white stands, tag ·THE BERNABEU | Then at the Bernabéu, |
| ~33 | **MESSI DRIBBLED THROUGH** + *HALF OF REAL MADRID* | Messi weaving through white players | Messi dribbled through half of Real Madrid, |
| ~34.3 | **MOURINHO SAT IN HIS** + *PRESS CONFERENCE* (navy, 35.27) | UEFA desk with mics | and Mourinho sat in his press conference |
| 36.67 | **ASKING…** | red "WHY?" bubbles stack ×3 on each word | asking, "Why? Why? Why?" |
| ~38.4 | **HERE'S WHERE IT GETS MAD** | MAD starburst | And here's where it gets mad. |
| ~39.5 | **THE CHAMPIONS LEAGUE FINAL** | Wembley arch, stands, trophy, tag ·WEMBLEY | The Champions League final at Wembley. |
| 41.10 | **MANCHESTER UNITED** (red) | 4 United players on pitch | Manchester United, |
| 42.0 / 42.8 / 43.37 | **ROONEY** / **GIGGS** / **SIR ALEX FERGUSON** (red) | one hero each, red sunburst | Rooney, Giggs, Sir Alex Ferguson. |
| 44.43 | **BARCELONA PASSED** | passing web on pitch | Barcelona passed them to death. |
| ~46 | **THREE ONE** | BARCA 3-1 UTD FT, celebrating | 3-1, |
| 47.60 | **AND FERGUSON** + *THE GREATEST MANAGER EVER* (red) | Ferguson + sparkles, yellow sunburst | and Ferguson, the greatest manager ever, |
| 48.90 | **ADMITTED IT** | Ferguson at a red UEFA desk | admitted it. |
| 50.40 | **THE BEST TEAM I'VE** + *EVER FACED* (red) | speech bubble | "The best team I've ever faced. |
| 51.13 | **NOBODY HAS EVER** | stamp NOBODY | Nobody has ever |
| 52.57 | **GIVEN US** + *A HIDING LIKE THAT* | bubble with "A HIDING" in red | given us a hiding like that." |
| 53.43 | **MONTHS LATER** | calendar "MONTHS LATER" | Months later, |
| 55.03 | **19 YEAR OLD** + *NEYMAR* | Neymar #11 (white), tag AGE 19 | 19-year-old Neymar |
| 55.53 | **PLAYED THEM** + *IN A FINAL* | BARCA 0-0 SANTOS FINAL | played them in the final. |
| ~57 | **THEY BEAT HIM** + *FOUR NIL* (red) | 0-0 → 4-0, balls in net | They beat him 4-0. |
| 58.33 | **HE SAID** + *THEY TAUGHT US HOW TO PLAY* | bubble, "PLAY FOOTBALL" in red | He said, "They taught us how to play football." |
| 59.60 | **SO BE HONEST** | Barça squad in stadium | So be honest, |
| ~60.5 | **WAS BARCELONA 2011 THE** + *SCARIEST TEAM EVER?* | crest card + sparkles | was Barcelona 2011 the scariest team |
| 62.13 | **THAT EVER LIVED?** | red "?" over 3 players | that ever lived? |
| 62.87 | Outro | next card PART 2 "Real Madrid 2017" | Follow for part 2. |

### V3: Noodle Hair Ronaldo (Prime, Part 1)
| t (s) | Headline / *pill* | Visual | Voiceover |
|---|---|---|---|
| 0.00 | Title "Every Scariest Prime…" + *PART 1* | 2×2 photo grid | Every scariest prime in football explained. Part 1, |
| 3.10 | **NOODLE HAIR RONALDO** (red) | Ronaldo photo, yellow | Noodle Hair Ronaldo. |
| 4.37 | **2017** + *CRISTIANO IS 32* (red) | calendar APR 2017 | 2017, Cristiano is 32 |
| 7.10 | **EVERYONE'S SAYING** | newspaper "NEWS OF THE WORLD – HE'S FINISHED" | and everyone's saying he's finished. |
| 8.70 | **TOO OLD. TOO SLOW.** | sad Ronaldo, tags ·TOO OLD then ·TOO SLOW | Too old, too slow, |
| 10.07 | **JUST A TAP-IN** | stadium, Ronaldo tapping in | just a tap-in merchant now. |
| 11.90 | **SO HE GROWS** + *THE NOODLE HAIR* (brown) | hair pops into noodles, sparkles | So he grows the noodle hair |
| 12.73 | **AND STARTS COMMITTING** | crime-scene tape slides across | and starts committing crimes. |
| 14.13 | **CHAMPIONS LEAGUE** + *QUARTER FINAL vs BAYERN* (red) | REAL 0-0 BAYERN, QF | Champions League quarter-final against Bayern Munich. |
| 16.67 | **2 GOALS** + *IN THE FIRST LEG* | stadium, Ronaldo arms up, 2 balls | Two goals in the first leg, |
| ~18.5 | **A HAT-TRICK** | "THREE" in red, 3 balls | a hat-trick in the second. |
| 19.70 | **5 GOALS** + *vs THE CHAMPIONS OF GERMANY* (red) | gold 5 + 5 balls | Five goals against the champions of Germany. |
| 21.33 | **SEMI FINAL: ATLETICO** + *THE MEANEST DEFENCE IN EUROPE* (red) | 4 Atlético defenders in a wall | Semi-final against Atlético, the meanest defence in Europe. |
| 24.67 | **ANOTHER ONE** | defenders knocked over, stamp HAT-TRICK | Another hat-trick. |
| 26.23 | **THE FINAL: JUVENTUS** + *TWO MORE* | Ronaldo vs Juve player, REAL 4-1 JUVE FT | The final against Juventus. Two more. |
| 27.70 | **REAL MADRID** + *FIRST TEAM EVER* | yellow star "1ST" | Real Madrid become the first team ever |
| 29.70 | **TO WIN THE CL** + *BACK TO BACK* (red) | trophies 2016, 2017 | to win the Champions League back-to-back. |
| 31.57 | **NEXT SEASON** + *EVERY SINGLE GROUP GAME* | tiles G1–G6 turn green with balls | Next season he scores in every single group game. |
| 34.17 | **NOBODY HAD EVER** + *DONE THAT* | stamp FIRST EVER over the tiles | Nobody had ever done that. |
| 35.40 | **SCORES IN 11 CL GAMES** + *IN A ROW* (red) | 11 circles fill, red counter 0→11 | Then he scores in 11 Champions League games in a row. |
| 38.27 | **ANOTHER RECORD** | gold 11 + stamp RECORD | Another record. |
| 40.20 | **AND THEN… TURIN** | Italian flag + calendar APR 2018 | And then… Turin. April 2018, |
| 41.40 | **JUVENTUS** + *BUFFON IN GOAL* (orange) | Juve-crowd stadium, Buffon in orange | Juventus, with Buffon in goal. |
| 43.20 | **THE CROSS COMES IN** | ball curving in | The cross comes in, |
| ~44 | **RONALDO JUMPS** + *OVER 2 METRES* (red) | Ronaldo rising beside a height ruler | Ronaldo jumps over 2 metres in the air |
| 46.43 | **AND SMASHES A** + *BICYCLE KICK* (tag) | upside-down bicycle kick, ball past Buffon | and smashes a bicycle kick past him. |
| 48.30 | **HERE'S WHERE IT GETS MAD** | MAD starburst | And here's where it gets mad. |
| 49.3 | **THE JUVENTUS FANS** + *STAND UP AND CLAP HIM* (51.43) | grid of Juve fans standing, clapping | The Juventus fans, the home fans, stand up and clap him. |
| 53.50 | **3 MONTHS LATER** + *HE SIGNS FOR THEM* | Ronaldo in a Juve shirt holding a contract | Three months later, he signs for them. |
| 54.33 | **3 CHAMPIONS LEAGUES** + *IN A ROW* (red) | trophies 2016, 2017, 2018 | Three Champions Leagues in a row. |
| 56.67 | **TOP SCORER** + *6 SEASONS RUNNING* | golden boot, "X6" | Top scorer, six seasons running. |
| 58.63 | **2 BALLON D'ORS** | 2 golden balls | Two Ballon d'Ors. |
| ~59.4 | **DEFENDERS WERE SCARED** | scared defenders around Ronaldo | Defenders were scared of a haircut. |
| ~60.2 | **WAS NOODLE HAIR RONALDO** + *THE SCARIEST PLAYER EVER?* (red, 62.50) | Ronaldo photo card + sparkles | So be honest, was Noodle Hair Ronaldo the scariest player ever? |
| 63.73 | Outro | next card PART 2 "Messi 2012" | Follow for part 2. |

### V4: Real Madrid 2017 (Team, Part 2)
| t (s) | Headline / *pill* | Visual | Voiceover |
|---|---|---|---|
| 0.00 | Title "Every Scariest Team…" + *PART 2* | 2×2 crest grid | Every scariest team in football explained. Part 2, |
| 3.03 | **REAL MADRID 2017** (navy) | Madrid crest card | Real Madrid 2017. |
| 4.97 | **REAL MADRID 2017** | 3 Madrid players, yellow sunburst | Real Madrid 2017 |
| 6.57 | **THEY DIDN'T NEED** + *TO PLAY WELL* | 2 players; tag PLAY WELL crossed out | didn't need to play well to destroy you. |
| 8.80 | **YOU COULD BE WINNING** + *IN THE 90TH MINUTE* (blue) | YOU 1-0 REAL, 90', blue team celebrating | You could be winning in the 90th minute, |
| 10.20 | **DIDN'T MATTER** | clock + stamp DIDN'T MATTER | didn't matter. |
| ~11 | **SERGIO RAMOS** (navy) | Ramos #4, grey sunburst | Sergio Ramos |
| 11.77 | **WOULD RISE UP** | Ramos heading it in | would rise up and head it in. |
| 14.27 | **FOR A WHOLE SEASON** | calendar "WHOLE SEASON" | For a whole season, |
| 14.67 | **NOT ONE TEAM** + *STOPPED THEM SCORING* | 8 goals fill with balls | not one team stopped them scoring. |
| ~16 | **NOT ONE GAME** | ball grid fills + stamp EVERY GAME | Not one game. |
| 17.50–20.3 | **RONALDO** / **BALE** / **BENZEMA** / **MODRIC** / **KROOS** (navy) | one hero each, grey sunburst | Ronaldo, Bale, Benzema, Modrić, Kroos. |
| 20.30 | **EVERY SINGLE PLAYER** | squad line-up, red sunburst | Every single player was a nightmare. |
| 21.40 | **BAYERN MUNICH TOOK THEM** + *(EXTRA TIME)* | REAL 2-2 BAYERN EXTRA TIME | Bayern Munich took them to extra time. |
| 23.20 | **RONALDO SCORED** + *FIVE GOALS AGAINST THEM* (navy) | Ronaldo vs keeper, counter 1→5 | Ronaldo scored five goals against them. |
| 25.27 | **FIVE** (red) | gold 5, yellow sunburst | Five. |
| 26.63 | **THEN ATLETICO** + *THE MEANEST DEFENCE IN SPAIN* (red) | Atlético wall, tag MEANEST DEFENCE | Then Atlético, the meanest defence in Spain. |
| 28.13 | **HAT TRICK** (red) | REAL 3-0 ATLETI SEMI, balls in net | Hat-trick. |
| ~29.5 | **HERE'S WHERE IT GETS MAD** | MAD starburst | And here's where it gets mad. |
| 31.67 | **JUVENTUS** | Juve stadium, keeper | The final. Juventus, |
| 32.40 | **THE BEST DEFENCE** + *IN EUROPE* | Juve shield + tag BEST DEFENCE | the best defence in Europe. |
| 33.43 | **IN 12 GAMES** + *THEY'D LET IN THREE GOALS* | tiles G1–G12 (green 0, 3 red with balls), "3 GOALS" | In 12 games they'd let in three goals. |
| 34.57 | **REAL MADRID SCORED** | JUVE 1-0 REAL FINAL | Real Madrid scored four |
| ~35.8 | **IN ONE NIGHT** | night sky, moon, JUVE 1-4 REAL FT | in one night. |
| 36.60 | **RONALDO SCORED TEN** + *IN THE KNOCKOUTS ALONE* (navy, 38.27) | 10 circles fill, gold counter → 10 | Ronaldo scored 10 goals in the knockouts alone. |
| 39.23 | **NOBODY COULD** | Ronaldo past Atlético defenders | Nobody could stop him. |
| ~40.3 | **NOBODY HAD EVER WON** + *THE CHAMPIONS LEAGUE TWICE* (42.10) | 2 trophies, stamp TWICE IN A ROW? (42.63) | Nobody had ever won the Champions League twice in a row. |
| 43.17 | **NOT BARCELONA** (crimson) | Barça player crossed out | Not Barcelona, |
| 44.23 | **NOT MESSI** (crimson) | Messi crossed out | not Messi, |
| 45.03 | **NOBODY** (red) | empty podium "?" on 1 | nobody. |
| 45.57 | **REAL MADRID** + *DID IT* (navy) | 3 players under trophies, yellow sunburst | Real Madrid did it. |
| 46.53 | **THEN THEY DID IT** + *AGAIN* (red, 47.00) | 2 → 3 trophies | Then they did it again. |
| 47.60 | **THREE IN A ROW** | trophies 2016/17/18 + stamp 3 IN A ROW | Three in a row. |
| 49.30 | **THAT YEAR THEY WON** + *FIVE TROPHIES* (gold) | 5 trophies pop in one by one | That year they won five trophies. |
| 50.13 | **THEY WENT TO THE CAMP NOU** | full Barça stands, tag ·THE CAMP NOU | And that summer they went to the Camp Nou |
| 52.03 | **AND SMASHED** | BARCA 1-3 REAL FT | and smashed Barcelona. |
| 53.37 | **RONALDO SCORED** | Ronaldo shooting | Ronaldo scored, |
| ~54.3 | **RIPPED HIS SHIRT OFF** | shirtless Ronaldo, shirt flying | ripped his shirt off, |
| 56.00 | **AND STOOD THERE** + *LIKE A STATUE* | Ronaldo on a plinth, stamp STATUE | and stood there like a statue |
| 56.87 | **IN FRONT OF** | Ronaldo in front of the Barça stands | in front of the whole stadium. |
| 58.20 | **SO BE HONEST** | Madrid player VS Barça player | So be honest, |
| ~59.0 | **WAS REAL MADRID 2017** → **SCARIER THAN** (60.60) + *BARCELONA 2011?* (red) | crest card, then Madrid crest VS Barça crest | was Real Madrid 2017 scarier than Barcelona 2011? |
| 62.67 | Outro | next card PART 3 "Man United 2008" | Follow for part 3. |

"~" = time read from the 1 fps sheet (accurate to ±0.5 s); all other times are exact to the frame.

---

## 11. Recipe for a new episode

1. **Pick a subject.** Series "Prime" = one player's peak year; series "Team" = one season's team. Keep the
   **Part N** chain going: each video ends teasing the next one, and the title card shows the same 4-subject grid.
2. **Write ~185–200 words** with the formula in §9 (target 62–64 s of voice). Each beat is one clause of 3–8 words.
   Every beat needs **one number, name or date**. Include "And here's where it gets mad." about 70 % of the way in.
3. **Voiceover**: an energetic male AI voice, fast (~185 wpm), no pauses. Get word timings by forced alignment.
4. **Beat sheet**: for each clause, set the headline (its first 1–4 words), the pill (the rest, if it adds info), the stage type
   (§5) and the visual (§5 icon library). Make visuals **literal** (say "lungs" → show burning lungs).
5. **Animate** with the rules in §6: hard cut + back-out pop (4–5 frames, 105–109 % overshoot) on the headline's first word,
   pill pop on its word, a constant ~5 %/s push-in, and in-beat pops synced to words.
6. **Audio**: voice + a quiet music bed about 20 dB below; master to about −12 LUFS.
7. **Export** 1080×1920 at 30 fps (the references are 576×1024 only because TikTok re-encoded them).

**Things to watch:** the references use **real photos of players and club crests**. That's normal on
football TikTok, but crests are trademarks and photos are often copyrighted. Cartoon figures in kit colours carry the
whole video, so photos are only needed on the title card, the name card and the final question.
