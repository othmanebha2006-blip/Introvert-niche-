# How the reference designs each character, and an NBA Bulls 1996 cast sheet built the same way

Sources: V1 (Messi 2012), V2 (Barcelona 2011), V3 (Noodle Hair Ronaldo), V4 (Real Madrid 2017), R3 (Man United 2008).
- Frames are 1-based, 576×1024; t = (n−1)/30.
- About 40 reference characters were cropped and zoomed between 1.4× and 3.5×.
- Colours were measured with numpy, as medians of the region.
- Our side: `videos/nba_ep1_bulls_1996_v6.mp4` (frames at 5–55 s), `rig.py` (the HAIR table, SKIN) and `render_bulls1996_v6.py` (LOOK, DARK and MID).

**Evidence files** (all in `scratchpad/finish/chars/`):
- `contact_heads.jpg`: 41 reference heads, labelled with video and frame. This is the main sheet.
- `contact_kits.jpg`: 20 reference bodies, kits, keepers, coaches, medics, the shirtless figure, the 5'7" scene and the name tag.
- `t1.jpg`–`t7.jpg`: half-size full frames used to locate the shots. `z1.jpg`–`z17.jpg`: zoomed crops.
- `grid390.png`: V1 f395 with a 50 px grid, used for the 5'7" measurement.
- `ours_sheet.jpg` and `ours_zoom.jpg`: our v6 cast.
- `g.py`, `sheet.py`, `heads.py`, `bodies.py`, `ear3.py`: the crop and measurement tools. To rebuild the sheets, run `python3 heads.py` or `python3 bodies.py` in that folder.

`[V]` marks a finding that is VERIFIED: seen on two or more characters, or measured. `[U]` marks one that is UNCERTAIN: a single sighting, an inference, or not covered by the reference.

---

## 1. What carries a character's identity in the reference

The reference gives a player an identity through exactly five channels. Nothing else varies between players.

1. **Hair**: one template from a small library (§2), plus a flat colour, plus a highlight. Brows always match the hair colour.
2. **Ear colour**: this is the only place skin tone appears (§3).
3. **Kit and number**: club colours, number and number colour (§5).
4. **Expression set**: the default eyes and mouth for the character's personality (§4).
5. **The headline or pill naming them**, plus an optional name tag riding on the head (§6).

Everything else is identical for every player:
- the white shaded round head;
- the face kit: nose chevron, blush, eye geometry;
- the body build and proportions;
- the stick limbs and dot hands.

### Templates are reused heavily [V]

The same dark-brown SPIKY template is worn by many characters:
- Messi (V2 f410), Xavi (V2 f430), Giggs (V2 f1300) and Neymar (V2 f1640);
- Kaká (V2 f750), John Terry (R3 f1530) and Buffon (V3 f1255);
- the "you" player (R3 f230, V4 f280), the Juve player (V3 f825), the tall blue #9 (V1 f390) and the Juve fans (V3 f1530).

Messi and Xavi are pixel-identical apart from the kit number (`z1.jpg`). **The reference does not try to draw likenesses.** It relies on the name pill and the kit.

### No facial hair anywhere [V]

There are no beards, moustaches or stubble on any of the ~40 characters inspected. That includes Messi, whose photo card has a beard (V1 f100), and Ferguson and Mourinho.

### Skin is never shown on the face [V]

Every face is the same white shaded disc, whatever the player's skin tone. Skin appears only:
- on the ears;
- on a bare torso (shirtless Ronaldo, V4 f1640: tan torso (217,166,119), shaded darker on the right).

The arms stay black sticks even when the torso is bare.

---

## 2. Hair template library (construction)

All hair follows the same rules:
- It hugs the skull and has the same black outline as the head.
- It is a flat fill, with no gradient.
- It has a **highlight**: a flat, opaque, lighter bar with round ends on the upper-left of the crown, following the head curve.
  - On black hair the bar is about (138,138,138) [V: Rio, Ronaldo, Tevez, Benzema].
  - On brown hair it is a lighter brown-grey.
  - On blond hair it is pale blond.
  - On spiky hair it is a thin arc *inside the crown, behind the spikes* (Messi f410, Modric f575).
- **Brows are hair-coloured** [V: Messi dark brown, Ronaldo black, Noodle Ronaldo brown, Modric and Van der Sar blond, Mourinho grey, Ferguson very light grey, Scholes ginger].

| # | Template | Construction | Worn by (evidence) |
|---|---|---|---|
| T1 | **SPIKY (messy)** | A zig-zag fringe of about 5–6 triangular points across the forehead, ending about 0.12 D above the brows. Two or three short spikes stick up above the head outline at the crown. Spiky flares sit at both temples just above the ears. The highlight is a thin arc across the crown. | Messi, Xavi, Giggs, Neymar, Kaká, Terry, Buffon, "you", Tevez (black), Scholes (ginger), Modric and Kroos (blond), Mourinho (grey), tall blue #9, Juve fans |
| T2 | **NOODLE** | T1 scaled up: about 12 long, sharp spikes radiating all round the top and sides, the crown roughly 0.35 D above the head. Thin black curl strokes (the "noodles") sit on top of the crown (V3 f1610). | Noodle Ronaldo only (V3 f375, f1340, f1610, f1790; V4 f1640) |
| T3 | **QUIFF / SWOOSH** | A smooth mass rising to a rounded peak above and to one side of the head, with close sides down to the ear. Long highlight bar. | Ronaldo, before the noodles (V2 f735, f850, f910; V3 f280, f340; R3 f200) |
| T4 | **SMOOTH CAP** (short crop) | A domed cap hugging the top of the skull. Its lower edge is a gentle curve at about 0.3 D below the top (well above the brows); at the sides it comes down to the top of the ear. Short highlight bar near the top. | Rio, Benzema, David James, the Benfica and Brazil keepers, tall red #9 (black); Rooney, Vidić, Ramos, the medics, Atlético (brown); Van der Sar (blond) |
| T4b | thin cap ("receding") | T4, but thinner, covering only the top of the skull. | Iniesta (light brown), Florentino (grey), Ferguson (near-white, with a grey shading band on the right) |
| T4c | long cap | T4 with sides down over the top of the ears. | Ramos (V4 f340) |
| T5 | **SIDE-PART SWOOP** | A cap with a curved parting line and a fringe swept to one side; long highlight. | Gerd Müller (V1 f175), Bale (V4 f535) |
| T6 | **BALD + SIDE TUFTS** | No hair on top, so the white head shading shows. Two rounded vertical tufts sit at the sides over or above the ears, with the ear peeking out below. | Guardiola (grey, V2 f910), Anelka (black, R3 f1610). **No fully bald head (without tufts) appears in any inspected frame** [V for what was inspected] |
| T7 | **NONE** (fans in full stands) | A white head with no hair and no ears; two short vertical line eyes and a small smile. | Bernabéu, Wembley and Camp Nou stands (V2 f940) |

### Hair colours (measured medians) [V]

| Colour | RGB |
|---|---|
| Black | (22–27, 22–26, 26–31) |
| Dark brown | about (54,42,30); dark parts (43,33,23) |
| Mid brown (Rooney cap, noodle) | about (102,78,54) |
| Ginger | (198,102,42) |
| Blond | about (216,186,108) |
| Grey | Mourinho mid-grey with a lighter band [U on exact value] |
| Near-white | Ferguson (234,234,234) |

There are no unnatural colours, no two-tone hair and no patterns anywhere.

### Hair changes [V]

- Hair is constant per character within an episode.
- It changes **only as a story beat**: Ronaldo's black quiff pops into brown noodles on "so he grows the noodle hair" (V3 f375). His **brows change from black to brown** at the same moment.

---

## 3. Skin tone: ears only, three tones plus ruddy [V]

Ear colours were measured with `ear3.py` (medians of ear components):

| Tone | Ear RGB | Characters |
|---|---|---|
| light | about **(231,211,198)** (range 224–236, 203–215, 187–202) | Messi, Xavi, Giggs, Modric, "you", tall blue #9, Rooney, Mourinho, Florentino |
| tan | about **(201,167,135)** (range 196–207, 164–171, 130–141) | Ronaldo, **Neymar**, Tevez, Ramos, **Benzema**, Benfica keeper |
| dark | about **(105,86,70)** (range 98–115, 78–89, 60–74) | **Rio Ferdinand** (R3 f760), **Anelka** (R3 f1610), tall red #9 (V1 f390), Brazil keeper (V1 f1000) |
| ruddy (old manager) | about (228,186,176) | Ferguson (V2 f1320, R3 f900) |

Other rules:
- Blush stays on every face, including dark-eared ones (Rio, f760).
- Ears are a plain D shape with no inner line (`z8.jpg`).

**Our values are off:**
- rig `SKIN` (238,184,148) is too orange; it should be (231,211,198).
- v6 `DARK` (122,82,56) is too red and saturated; it should be (105,86,70).
- v6 `MID` (176,120,82) is too dark and orange; it should be (201,167,135).

---

## 4. Eyes, mouths and expressions (default per personality) [V]

**Eyes:**

| Eye type | Look | Used for |
|---|---|---|
| **Half-lidded** | A thick black upper lid line across the top of the eye, with the pupil under it | The hero or star, smug and confident. Messi, Xavi, Iniesta, Kaká, Ronaldo (hero pop), Bale, Modric, Florentino, the tall #9s |
| **Round open** | A white oval with a black pupil and a highlight | Neutral or determined: Giggs, Ferguson, Mourinho, Benzema, Kroos, Buffon, "you" |
| **Happy** | Arcs (^ ^) | Celebrating (Gerd Müller, the "you" team at V4 f280, the Brazil keeper, the laughing Noodle) |
| **Squeezed** | > < | Pain or flinch (Messi on the stretcher, V1 f1260) |

**Brows:**
- Thick, uniform and hair-coloured.
- Flat or slightly arched for neutral or smug.
- **V-shaped (inner ends down)** for angry or determined: Rooney, Rio, Vidić, Ramos, Ronaldo angry, Atlético, Anelka, Giggs.
- Raised for worried.

**Mouths:**
- smirk (an off-centre upward arc, the star default);
- flat line (determined or neutral);
- frown (an inverted arc, the defenders' default);
- small "o" (shock, the "you" default);
- open D-laugh with a pink tongue (Tevez, Gerd Müller);
- wavy (nervous: Terry, V3/R3 f1530).

**Personality defaults:**

| Personality | Brows | Eyes | Mouth | Examples |
|---|---|---|---|---|
| Star, hero intro | flat | half-lid | smirk | Messi, Ronaldo, Bale, Modric, Neymar |
| Hard man, defender | V | round | frown | Rooney, Rio, Vidić, Ramos, Atlético |
| Manic | V | round | open laugh | Tevez |
| Manager | flat or V | round | flat line | Ferguson, Mourinho |
| Victim "you" | raised | round | "o"; sweat drops when chased (V2 f300) | |
| Keeper beaten | | round | "o" | David James, Buffon |

**Clones:** a defensive wall uses four identical clones with the same face (Atlético, V3 f700).

---

## 5. Body, kit and clothing construction [V unless marked]

### Builds

- **One build for everyone**: stars, keepers, defenders and the tall #9s all share the same proportions. The earlier agent measured these at about 2.6 D total height.
- **Height is never shown** by changing a player's build, except when the script calls for it.

**"5 foot 7 kid"** (V1 f395, `grid390.png`) [V for that one frame]:
- The two "tall" strikers are normal-build figures with head D about 185 px.
- Messi stands on the same ground line with:
  - head D about 88 px (×0.47);
  - shirt height about 90 px against about 150 (×0.6);
  - torso width about the same as theirs;
  - **legs about the same length (about 140 px)**.
- So "short" is drawn by shrinking the head and torso, not by uniform scaling. A height tag ("5'7"", black pill) is added.

### Shirt

- **Shape:** a narrow rectangle torso with no visible collar (the head covers the neckline). Short **sleeve flaps** are rectangles angled down and out from the shoulders, each with its own black outline.
- **Shading:** flat kit colour, with a **shaded vertical band on the right roughly 20–25 % of the width**, at about ×0.84–0.86 of the base colour. Measured examples:
  - United red (218,40,28) → shade (183,34,24);
  - white (255) → shade (218).
- **Stripes:** vertical, about 5 across the torso, in equal widths:
  - Barça: crimson (161,2,68) and blue (2,78,154); the sleeves are solid crimson.
  - Atlético: red and white, with white sleeves.
  - Juve: black and white.
  - Argentina: white and sky blue.
- **No trim, no crests, no sponsors, no wordmarks** on any shirt.
- **Number:** heavy rounded sans, centred on the chest, plain fill with **no outline**. Number colours:
  - gold on Barça (255,198,106) and on Real (198,171,66);
  - white on red, blue or black (United, Chelsea, "you", Benfica keeper);
  - black on white or yellow (Santos, Juve keeper).

### Shorts, socks, boots

- **Shorts:** as wide as the torso, short, with a centre notch line at the bottom. Their colour is chosen per club: Barça navy, United white, Juve and Argentina black, Atlético blue, Chelsea blue.
- **Socks:** one thick segment on the lower shin in the club sock colour: Barça navy, United black, Santos and Real white, Atlético red, "you" blue.
- **Boots:** small black feet.

### Keepers

- The keeper's shirt has **long sleeves**: the whole arm is a thick tube in kit colour.
  - Buffon: orange with a black #1.
  - Van der Sar: green.
  - David James: orange.
  - Benfica: all black with a white #1.
- No separate gloves are drawn; the hand is a dot in kit colour or black.

### Non-players

These figures use **thick tube limbs in a single garment colour**, with no shirt/shorts split:

| Figure | Clothing |
|---|---|
| Ferguson | all black suit (V2 f1320) |
| Mourinho | dark navy coat with arms folded (V2 f780) |
| Florentino | white suit (V2 f690) |
| Medics | red shirts with no number and dark grey thick trousers (V1 f1260) |

### Fans

- **Full stands:** head-only figures with no hair or ears, in club-colour shirt blocks (V2 f940).
- **Away fans as players:** Juve fans are drawn as full player figures in the striped kit, mixing T1 and T4 hair (V3 f1530).

### Name tags

- A red rounded rectangle with white bold capitals and a white bullet dot on the left.
- Tilted a few degrees, sitting above the head and riding with it (ROONEY R3 f568, TEVEZ f610, RIO f760, VIDIC f790).
- Other pill colours seen: black (5'7", +4 DAYS) and red (AGE 19, SIR ALEX).
- [U] Whether tag colour follows the club colour cannot be told: every player tag inspected was on a United player, and United's colour is red.

### Constant per character across shots [V]

The following stay the same in wide, close and action shots: hair template, colour, ears, brows, kit, number and the expression family.
- **Rooney**: brown cap, #10, V brows in f568, f600 and f700.
- **Ronaldo**: tan ears and #7, and only the hair-change beat alters him.
- **Messi**: same face in Argentina and Barça kits (V1 f1000 / f1430).

---

## 6. General design rules (a), to apply to every new character

1. Use the same head, face kit and body for everyone. **Never draw skin on the face.** Skin is carried by the ears only: light (231,211,198), tan (201,167,135), dark (105,86,70), or ruddy (228,186,176) for old men. A bare torso takes the ear colour.
2. Choose hair from templates T1–T7. Use a **natural flat colour** with an opaque lighter highlight bar or arc on the upper left, and brows in the hair colour. Draw no facial hair, accessories, headbands, tattoos or jewellery. None appear in the reference.
3. Reuse templates freely. Separate characters by **kit + number + ear tone + expression + name pill**, not by likeness.
4. Pick a default expression from the personality table (§4) and keep it as the character's family in every shot. Change it only for story beats (pain, shock, celebration).
5. **Kit:**
   - a flat shirt with a right-side shade band at ×0.85;
   - optional vertical stripes and an optional contrasting sleeve colour;
   - a plain chest number in a club colour, with no outline;
   - no trim, logos or text;
   - shorts and socks in club colours, black feet.
6. Use the same build for all players. Show "small" only when the script says so: head ×0.47 and torso ×0.6, with the same legs and baseline, plus a height tag.
7. Draw coaches and staff as one-colour thick-limbed suits. Draw fans in stands as hairless white heads above colour blocks.
8. Identity never changes inside an episode except as an explicit narrated beat. When it does, change the hair and brows together.

---

## 7. NBA Bulls 1996 cast sheet (b)

### General notes

**Ear values:** use the reference values in place of our current ones (LIGHT (231,211,198), TAN (201,167,135), DARK (105,86,70)).

**Kit numbers:** plain fill, no outline, centred on the chest.

**Basketball construction**, staying inside the reference's vocabulary:

- **Tank top** [U: a new garment, built only from reference parts]. Use the reference torso rectangle with its shade band and **no sleeve flaps**.
  - The arms (black sticks) start at the top corners of the torso, exactly as on the shirtless Ronaldo (V4 f1640), which is the reference's only sleeveless torso.
  - Show the neckline as nothing, because the head covers it, as on every reference shirt.
  - **Trim:** the reference never draws trim, so the strictest reading is no trim.
  - If the team must read as "Bulls", the only reference-legal device is a **contrasting shorts colour or sock colour**. A thin armhole or neck band is not reference construction; treat it as UNCERTAIN, and if used keep it at or below the outline width, in a single colour.
- **Longer shorts** [U]. Keep the reference shorts construction (torso width, black outline, centre notch line, flat colour with the same right shade band) but make them about 2× taller (about 0.30 D instead of 0.15 D) and flare them by about 10 %. Keep the legs and baseline unchanged so the figures stay the same height as football figures; shorten the visible thigh, not the shin.
- **Socks and shoes:** white socks (the Santos and Real precedent) as the thick lower-shin segment, with black feet.
- **No headbands, wristbands, arm sleeves or tattoos.** None of these exist in the reference.

### Teams

| Team | Shirt (base / shade ×0.85) | Number | Shorts | Socks |
|---|---|---|---|---|
| **Bulls 1995-96 road** | red (206,17,65) / (175,14,55) | **white** (black outline omitted: the reference never outlines numbers) | red, the same as the shirt. [U alternative: black shorts, to carry the black trim the way Juve and Argentina use black shorts] | white |
| **Orlando Magic** (1995 road) | blue (0,119,192) / (0,101,163), solid. [U: the real pinstripes have no reference construction, because reference stripes are wide. Do not draw them] | white | blue | white |
| **Seattle SuperSonics** (as specified by the user) | green (0,101,58) / (0,86,49) | yellow (255,194,0), like the gold-number precedent | green | white |
| **Golden State Warriors** | royal blue (29,66,138) / (25,56,117) | gold (255,199,44) | blue | white |
| **"you" (generic opponent)** | **blue (48,111,216)** / (41,94,184) (the R3 f230 and V4 f280 measurement) | white **#4** | blue | blue (R3 f230) |

The reference "you" is always #4 in a plain kit: blue in R3 and V4, white in V2. Our current v6 "kid" wears grey with white trim; it should be the reference blue #4.

### Characters

| Character | Hair template / colour / highlight | Ears | Brows | Default expression | Kit |
|---|---|---|---|---|---|
| **Michael Jordan** | **T6 bald + side tufts in black** (the Anelka precedent, R3 f1610). The top shows the white head shading with no highlight bar, as on Guardiola and Anelka. [U: a fully bald disc has no precedent. The tufts are the reference's only way of drawing a shaved or bald head, and the Anelka tufts sit on a player who wore a near-shaved head. If tufts are used, keep them small: a short rounded black tab over each ear, with the dark ear peeking out below] | DARK | black, thick | Star: half-lid + smirk on the hero pop. Determined (V brows, flat mouth) in game action | Bulls road red. **#45** in the comeback/1995 scenes, **#23** from then on. Same hair, ears and face in both, with only the number changing, as Messi's kit changes while his face stays |
| **Scottie Pippen** | T4 smooth cap, black, grey (138) highlight bar. No moustache | DARK | black | Sidekick: round eyes, flat mouth (the Giggs/Benzema family) | Bulls red **#33** white |
| **Dennis Rodman** | T4 cap (short crop) or T1 spiky (spiky gives more energy, the Tevez family). **Colour:** the reference only allows a single flat natural colour, so the reference-legal "dyed" read is **blond (216,186,108)**, with a pale blond highlight and **blond brows** (the Van der Sar/Modric precedent). [U: a single flat non-natural colour such as green or red has no precedent. If the user wants the iconic dye, it must stay one flat fill with the same highlight rule and hair-coloured brows. Never use multicolour, patterns, logos, piercings or tattoos.] Our current neon green (70,200,90) is outside the reference | DARK | = hair colour | Manic: V brows plus open laugh (the Tevez family) | Bulls red **#91** white |
| **Nick Anderson** | T4 cap, black | DARK | black | Story-dependent: smug (half-lid smirk) on "stole the ball"; frown or "o" when beaten | Magic blue **#25** white |
| **Gary Payton** | T4 cap, black (very short, so T4 rather than T6) | DARK | black | Hard man / trash talker: V brows plus frown, or open shout | Sonics green **#20** yellow |
| **Stephen Curry** | T4 cap, dark brown (54,42,30). Spiky T1 also fits, but would clash with the "you" template | TAN | dark brown | Star: half-lid plus smirk | Warriors royal **#30** gold |
| **"you"** | T1 spiky, dark brown (54,42,30), thin arc highlight | LIGHT | dark brown | Victim: raised brows, round eyes, "o" mouth; sweat drops when running; dazed stars when sat down (R3 f200–240) | blue **#4** white |
| **Fans, full stands** | T7: no hair, no ears | none | none | vertical line eyes plus small smile | Shirt blocks in Bulls red, black and white (home), or the opponent's colours (away) |
| **Fans, crowd strip** | See `agent_crowd.md` | | | | |

**Sizes:** all NBA players use the one standard build. The reference does not encode real heights. Use the "small" variant (head ×0.47, torso ×0.6, same legs, plus a height pill) only if the narration contrasts height.

**Name tags:**
- Use the reference red pill with a white bullet and white capitals, riding on the head.
- v6 uses a blue tag for ANDERSON. The reference only shows red or black tags, so that blue is [U], with a blue precedent only for the "FROM ARGENTINA" pill.

---

## 8. Differences in our v6 cast (seen in `ours_sheet.jpg` and `ours_zoom.jpg`; not edited)

- Jordan is drawn as a pure white bald disc (no reference precedent), with grey brows (60,60,60). The reference would give him black tufts and black brows.
- Rodman's hair is neon green spiky, outside the reference palette.
- The skin constants are off (see §3).
- The "kid"/"you" kit is grey with trim; the reference is blue #4 with no trim.
- Shirts have a V-neck trim colour; the reference never draws trim or a collar.
- Pippen, Anderson and Payton already use the black T4 cap with dark ears, which is correct in approach; only the ear colour value needs to change.

## 9. UNCERTAIN list (summary)

- How to draw a fully bald player (Jordan): the tufts are the precedent, a plain disc is not.
- Whether Rodman may wear a non-natural dye colour.
- Whether a tank-top trim band or longer shorts count as reference style. Both are extrapolations built from reference parts.
- Whether name-tag colour follows the team.
- The exact grey of Mourinho's hair.
- The Sonics and Magic shades. These were taken from the user's brief and the real kits, not from the reference.
- The 5'7" proportions, which come from a single frame (V1 f395), with Messi's head partly hidden by the tag.
