# Motion + backgrounds (measured, frames 216 to end card)

Units: 1080x1920 px, 30 fps, t = seconds since the cut unless noted. `f` = frames. Rotation in degrees.
How: optical flow + similarity fit on ~50 shots, sine / easing fits, template matching, pixel sampling, and strips read by eye.
Tags: **[M]** measured by fit, **[E]** estimated by eye from strips. Shot references are `v:startframe`.

## 0. The five rules that make it feel right
1. It is a clean vector render. Everything is a rigid flat part moved by simple maths. Nothing is redrawn.
2. **Almost every shot has a perfectly linear push-in from the exact centre (540,960)**, about 5-11 %/s, no easing, no pan, no handheld.
3. Heads are **dead still** in most shots. Only some rotate, on a pure sine. Bodies, ears and hair do not breathe.
4. One 4-frame blink per shot at about 1.1-1.8 s. Pupils stay fixed.
5. Hard cuts. Energy comes from props popping (easeOutBack) and from cutting every 1-3 s.

## 1. Animation rate
- **Every frame changes (full 30 fps, "on ones")** [M]. Camera, heads, mouths, tears and rain all move each frame.
- Not stepped, with ONE exception: the jump-scare shake (3:1959) holds each random pose exactly 4 f (7.5 Hz) while the zoom continues each frame.
- **No line boil** [M]: head tracks repeat to about 0.2 px once the zoom is removed. **No motion blur** [E]: fast parts have hard edges.
- The slightly larger pixel change every 4th frame is video compression (it follows the file's frame number, not the shot). Do not copy it.

## 2. Camera
`scale(t) = 1 + rate*t`, origin (540,960). Linear beats exponential in 4/4 shots tested (error 0.0002-0.0016). Fixed point measured at 540±10, 960±10. Starts at full speed on frame 1 and is cut off mid-move.

| Shot type | rate per second | examples |
|---|---|---|
| Search-phone end screen, statistic groups | 0.03 | 1:2106, 2:2019, 3:2275, 2:1767 |
| Default: scenes, dialogue, bust shots | **0.047-0.059** | 1:242, 1:539, 1:843, 2:241, 3:239, 3:884 |
| Emotional / object focus | 0.065-0.080 | 1:606, 1:667, 1:789, 2:964, 3:1687 |
| Menace, reveal, whisper | 0.085-0.10 | 1:984, 3:437, 3:1748, 3:1850 |
| Maximum tension close-up | **0.11-0.12** | 1:1515, 1:1570, 2:561, 2:894, 2:1289, 3:562, 3:1135 |
| Jump scare | ~0.21, plus stepped shake | 3:1959 |

Special moves [M]:
- **Pull-out reveal** (barn of shoes 1:1307; shadow 3:1393): scale 1 -> 0.755 (barn) or 0.874 (shadow) relative to the first frame, **smoothstep over 2.0 s, then a full stop**. In practice draw from 1.32 -> 1.0 or 1.14 -> 1.0.
- **Punch-in settle on a joke/joy reveal** (2:857, 2:1111, 2:1685): starts 11-15 % too big (last one 3 %), easeOutCubic to normal in 0.4 s, on top of the normal linear zoom. Tan dad, frames 0-10, scale relative to settled: 1.14 1.10 1.07 1.05 1.035 1.02 1.01 1.005 1.0.
- **Pan** (rows of shoes 1:1449): no zoom, `dx = -164*sin(PI*t/2.2)` px, so it goes out and comes back in one shot. The only pan found.
- **Knock shake** (3:1637-1658): 3 knocks, 9 f apart. First knock offset per frame (x,y): (-10,17) (11,12) (-9,9) (1,4) (-1,3) (-3,2). Decays in ~5 f; knocks 2-3 are about 60 % as strong.
- **Jump-scare shake**: new random pose every 4 f: rotation -4..+8, x ±20, y ±25 px.
- No handheld drift anywhere: after removing zoom, background residual is < 0.5 px.

## 3. Characters
### Head tilt [M]
Whole head (face, hair, ears, glasses) is one rigid group, **rotated about the centre of the head**, not the neck. Neck and body stay still, so the chin swings over the neck. Always begins at 0 on the cut.

| Mood | rotation | period | shots |
|---|---|---|---|
| Talking parent | `2.0*sin(3*t)` | 2.1 s | 1:242, 3:239 |
| Shrugging policeman | `4.0*sin(2*t)` | 3.1 s | 1:707 |
| Old man, sad and slow | `2.0*sin(2*t)` | 3.1 s | 3:1687 |
| Opening "You're 7" | slow lean 0 -> 2.4 over 0.8 s | (first part of a slow sine) | 1:216, 3:216 |
| Happy, sunglasses | `2.8*sin(8*t)` | 0.78 s | 2:935, 2:1201 |
| Laughing / tan dad | `3.9*sin(7*t)` | 0.9 s | 2:1111 |
| Party / "worst part" | about `7*sin(6*t)` | 1.0 s | 2:1685 |
| Listening, sad, scared, watching, crying | **0** (< 0.3) | - | 37 of the 48 heads measured |

- In two-person shots only the speaker moves; the listener is frozen (3:239 boy 0.16 total).
- **Breathing: none found.** Head scale and height vary < 0.5 px. Shoulder tracks were noisier (about ±1.5 px source), with no repeating rhythm.
- **Parallax: none.** Background, body and head all scale by the same camera. The only depth is drawing order.

### Blink [M]
4 frames: `half, closed, closed, half` (bench boy: half, closed, half, 3/4). Closed = skin-shadow coloured lid + one dark curved line.
Time after cut: 1.13, 1.30, 1.50, 1.53, 1.70, 1.83 s. One per shot; none in shots under ~1.1 s. A 3 s shot shows at most one. Both eyes together. Vary the first blink per character.

### Pupils
Locked relative to the head [M]. No darts or jitter in the 11 shots checked. They are *posed* per shot (at the other person, up at the stars, at the camera). Two exceptions:
- Bench wait (1:539): a slow slide, about 11 px in 2.2 s, nearly linear.
- Realisation (1:1218): in the last ~8 f brows rise ~11 px and eyes open wider. End scene of video 2: eyes get larger as shots progress.

### Mouth [M]
- Talking = same teeth mouth, height scaled by **`abs(sin(12*T))` with T = global video time** (minima every 7.85 f, at the same moments in videos 1 and 3). When the value falls below ~0.12, show the closed-lips drawing for that frame. Width stays constant.
- Not lip sync. It stops on closed lips when the speaker's line ends (3:303).
- Other mouths are static. Expression changes are swaps in one frame (1:329 grin -> 1:330 closed).

### Hands, arms, walking
- Hands are mostly still while the prop moves. Raised finger (3:239): bobs about ±16 px, period ~0.93 s [E].
- Arms opening (3:1748): both arms rotate up and out in ~10 f, ease-out, then hold [E].
- **Walk away from camera** [M]: `rot = 1.5*sin(w*t)`, `y = -41*t - 9.6*abs(cos(w*t))` px. Child w=7, tired adult w=5. Legs alternate by shortening one leg at a time. The scene still zooms in, but the figure itself does not shrink.
- Characters do not slide in. They are present on frame 0 of the shot.

## 4. Props and effects
### Pop-ins: easeOutBack (overshoot 1.70158) [M]
| Item | per-frame values | formula |
|---|---|---|
| Message bubble 1:462 (scale) | .47 .83 1.01 **1.085 1.083** 1.04 1.00 .995 1 | scale easeOutBack, **0.25 s**, starts ~1 f before the cut |
| Phone rise 1:426 (y offset) | 56 30 13 2 **-4 -6** -4 -2 0 | `56*(1-easeOutBack(t/0.30))` |
| Gift box 1:329 (y) | ~130 68 34 9 -2 -9 **-13** -8 -6 -2 0 | `131*(1-easeOutBack(t/0.33))` |
| Big number "0%" 2:1886 (scale) | 1.09 1.15 1.12 1.07 1.02 1.01 1 | arrives already overshooting, settles in 6 f |
| Crosshair 3:801 (scale) | ~1.3 1.12 .985 .97 .985 1 | shrinks onto the face in 5 f; jumps to the next face every 25 f |
| Phone notification 1:437 | appears in 1 f | no animation, 11 f after the cut |
| Crown + sunglasses 2:1816 | drop in over 4-5 f | small fall, no visible bounce [E] |

### Slow prop moves
- Letter rises 2:1342: y +476 -> 0 px, **smoothstep, 0.57 s**. Paper leaves envelope 2:1450: 460 px, smoothstep, 1.45 s.
- Door handle 2:812: waits ~0.25 s, then 0 -> ~35 deg over ~0.65 s, ease in-out, holds [E].
- Yacht: constant 210 px/s sideways plus a small bob. Helicopters: tilt between 0 and -4 deg, bob about ±15 px, each with its own phase.
- Shovel digging 1:1042: `x = -22*sin(4*t)`, `y = 43*sin(4*t)` px with a matching tilt; period 1.57 s.
- Metal rod 1:915: still for 1.2 s, then two pushes of ~75 px, 2-3 f each, 0.4 s apart. Hands go with it.
- Trembling paper 2:1495: `rot = 0.82*sin(46*t)`, y ±15 px, x ±4 px, all in phase. Reads as a nervous flutter.

### Liquids and weather
- **Tears**: white tapered strip, dark outline, hanging from the lower lid. Length grows linearly: 95 -> 250 px in 1.3 s (sad), 125 -> past the chin in ~1 s (sobbing). Width ~24-30 px. No falling drops.
- **Sweat**: small outlined white drops (~12x20 px) sliding from the hairline at ~170 px/s, 2-4 at different phases, wrapping round. The head shows no added shaking.
- **Rain** [M]: ~20 streaks, each about 24x90 px leaning (top to the right), 3 px wide, pale grey at ~20 % opacity. Falls **straight down at ~2360 px/s** (79 px/f).
- **Steam**: 3 wavy vertical lines, ~11 px wide, beige ~35 % opacity, the wave travels upward continuously.
- **Blood drips on book** 3:636: 9 rounded bars start one after another over ~1 s and reach full length in ~1.5 s, easing out.
- **Confetti / banknotes**: constant fall with rotation, no easing.

### Light
- **Sparkle on shoes**: 4-point star, size `abs(sin(3*t+phase))`; each star has its own phase.
- **Glowing phone in pocket**: off for 28 f, on over ~4 f, then `0.5+0.5*sin(20*t)`; low point is ~80 % of the peak brightness.
- **Light rays through bullet holes** 3:1200: beams from each hole fade in linearly over ~1 s; cream to transparent, widening down-left.
- **Bullet shots** 3:1176: white overlay ~75 % for 1-2 f, no fade, at 2, 9, 16, 23 f. The hole appears on the flash frame.
- **Flicker (ending, video 2)** [M]: whole picture x0.5, on/off with no fade. Dark spans: 9, 2, 3, 2, 2 f, then 3 and 2 f later. Red room and watching eyes appear during the dark spans.

### Counter
1:1904: shows 0 for ~0.4 s, then `total*smoothstep(p)` over 2.3 s, rounded to thousands. 6k 18k 34k 53k 73k 92k 109k 121k 128k 130k every 7 f. Posters appear in step with the number. In 3:2071 cells light up one by one with the count.

### Silhouettes
Solid near-black (`#151318`), no inner lines, only white eyes and one identifying item (white cap). They do not move; the camera does. The dark-hall figure (2:690) grows in steps with a walk bob. Door reveal 2:1053: the light gap opens from the centre in ~0.6 s, ease-out.

## 5. Transitions
- **Hard cut, one frame, in over 90 % of cuts.** No crossfade, wipe, whip or cut-zoom.
- First 6 frames of a normal cut: brightness stays within ~1-3 % of its final value and the zoom is already at full speed. No hidden flash or dip.
- Special cuts:
  | Type | measured overlay opacity by frame | use |
  |---|---|---|
  | White flash | .75 .50 .24 0 (2:1591); .62 .46 .30 .15 0 (2:857) | joyful punchline |
  | Pale-yellow flash, held | ~.7 for 4 f then off (3:782) | gunshot memory |
  | Red flash, held | ~.7 for 3 f then off (3:1959) | jump scare |
  | Fade up from black | brightness .27 -> 1, linear, 9-10 f (1:1792, 2:1634) | quiet memory, "And the worst part?" |
  | Slow fade up | .27 -> 1, ~24 f (3:2002) | after a jump scare |
  | Black hold | 12 f fully black (3:1990) | silence after the gun |
- Time/weather jumps (3:600-636): same framing, 9 f each, hard cuts: grey day, night, rainy brown dusk, rainy night.

## 6. Backgrounds
### Shared construction
- Flat fills + one lit/shaded split per object (shade ≈ base x0.65, hard edge). Soft gradients only in skies, walls and vignettes.
- Outline `#120f14` (near-black, slightly purple). Widths [M]: close-up character **17-18 px**; mountains, horizon, houses **8-9 px**; door frame ~13 px; door planks' seams 6-7 px, dark brown; brick and crack lines **2-3 px**, 30-50 % opacity.
- Lines are straight with mitred or slightly round corners; no wobble or brush texture.
- Ground detail repeated everywhere: grey stones (5-6 sided, outlined, 30-50 px), short dark dashes (40-70 px, 4 px wide), 3-blade grass tufts (~60 px, 40 % opacity).
- **Grain: effectively none.** Fine noise in flat areas is 0.2-0.5 levels out of 255 and static. Do not add film grain. A very soft light/dark mottling is mostly compression.

### Scenes (y in 1080x1920, colours as seen in the middle, before the vignette)
**Home interior**: wall `#c69b66` (top half) / rail line at y≈950, 30 px band `#8a6a45` with outline top and bottom / lower wall `#6d8577` -> `#38544f` -> `#172120` at the bottom. 2-4 short crack lines. Sad version: wall `#584a3f`, lower `#434538`.
**Stone house interior**: whole wall in bricks `#685849`, each ~190x100 px, slightly bulging, lines 2-3 px. Barred window at top right with the grey village behind it.
**Village / mountains**: sky `#444547` top -> `#727272` near the peaks, 3-4 long flat cloud slivers at ~10 % white. Peaks: 1 centre (tip y≈155) and 4 lower, body `#707477`, shaded right side `#55595c`, zigzag snow cap `#dadada`. Horizon y≈865. Two tower houses: wall `#867e73`, shade `#585550`, roof `#5a4d44`, 4 windows `#140f15`, arched door `#48362c`, 15-20 loose brick outlines. Ground `#706050` -> `#3e352c`.
**Mexican town**: sky `#6d7b7b` -> `#b6b09d`; orange `#da8a55` and yellow `#e9b84c` [E] houses, blue doors `#486b7e`, tile roofs `#a96b52`; bunting teal `#58af9a`, pink `#e680b5`, yellow; ground `#b68a5d`.
**Sunset desert**: sky `#7f5945` (top, vignetted) -> `#d09664` -> `#eead6d` at the horizon; cloud slivers `#ca886e`; sun disc `#f5f4bb`, 240 px wide, no outline, no glow. Mesas `#945b48`, shade `#603a31`. Horizon y≈860. Sand `#c0884d` -> `#6c4b2d`. Two cacti `#577a55`, shade `#4c603b`.
**Night village**: same drawing recoloured. Sky `#14151a` -> `#222534`, ~40 white dots of 4-10 px; mountains `#1b1e26`; snow stays bright `#ccccce`; ground `#433832` -> `#171719`. Lit windows `#f8c655` with a radial glow ~190 px wide.
**Door**: 5 planks `#5d4332`, seams `#351f12`, 2 bands `#3d2b21` (90 px high) with 8 rivets `#9e9081`; stone jambs `#7d796e`; 3 bolts `#b9b7bc` with dark rails `#49474e`; floor `#0d0d0d`.
**Bus station**: vertical boards `#394344` / `#404b4d`, seam every ~240 px; ceiling `#1f2326`; floor `#222325`; yellow line `#937b46` 15 px; bench `#6a858e`; sign `#1b211f` with `#bb9b56` text.
**Barn**: boards `#5d5141`, door light `#f9e9ad` with halo, floor `#75604b`, light wedge on the floor.
**Dinner table**: wall glow `#b68d5a` -> `#5f4e3c` radial under a lamp `#c89752`; table edge `#9a6a46`, front `#34271e`.
**Monaco day**: sky `#61b8d3` -> `#8cddee`, sharp white cloud wedges, sun `#e5e6be` with a soft glow; hills `#9acf7f`; buildings white, cream `#f9f5d3`, pink `#f6ece5` with a yellow shaded strip, windows `#5ea9d1`; promenade `#f8f7d8`; sea `#29b3e2` with thin wavy lines `#8fe6f5` [E].
**Void (letters, tension)**: flat `#1e1d22`.

### Vignette [M]
Brightness compared with the centre (includes the drawing's own gradient):
| Place | Dark/sad shot (1:1660) | Neutral/happy (2:820) |
|---|---|---|
| Side middle | .84 | .96 |
| Top middle | .72 | .90 |
| Top corners | .48 | .82 |
| Bottom middle | .50 | .80 |
| Bottom corners | .30 | .71 |

It is black, oval, and heavier at the bottom. It appears fixed to the screen (it does not grow with the zoom) [E].

### Mood palette
| Emotion | main colours | vignette |
|---|---|---|
| Warm normal life | `#c69b66` `#6d8577` `#da8a55` | medium |
| Hope lost / sadness | `#584a3f` `#434538` `#394344` | strong |
| Cold threat outside | `#707477` `#706050` `#444547` | strong |
| Search, passing years | `#eead6d` `#945b48` `#c0884d` | medium |
| Fear at night | `#14151a` `#222534` + `#f8c655` | strong |
| Danger / target | red-brown `#753b2f` -> `#42352c` -> `#171614` | strong |
| Memory of the past | sepia `#826b42` `#5d4f35` `#4d3e27` | strong |
| Growing up / shadow | brown wall with orange from below `#5c3925` | strong |
| Jump scare | `#0b090a` -> `#59190f` / brighter red near the face | very strong |
| Luxury / comedy | `#61b8d3` `#29b3e2` `#f7f7bb` `#d83a53` | weak |
| Call to action | black phone on a red edge glow `#491c17` (or gold `#4a391b`) | strong |

## 7. Formulas (JS)
```js
// t = seconds in shot, T = seconds in whole video, 1080x1920
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=p=>{p=clamp(p);return p*p*(3-2*p)};
const outCubic=p=>1-Math.pow(1-clamp(p),3);
const outBack=p=>{p=clamp(p);const c=1.70158;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)};
const rnd=n=>{const s=Math.sin(n*127.1)*43758.5453;return s-Math.floor(s)};

// CAMERA: translate(540,960) scale(s) rotate(r) translate(-540+x,-960+y)
const RATE={cta:.03,normal:.05,emotional:.07,menace:.09,tension:.115,scare:.21};
const zoom=(t,rate=RATE.normal)=>1+rate*t;
const punchZoom=(t,rate=.05,extra=.14)=>(1+extra*(1-outCubic(t/.4)))*(1+rate*t);
const pullOut=(t,from=1.32)=>from+(1-from)*smooth(t/2);      // shadow scene: from=1.14
const panSweep=(t,dur=2.2,a=164)=>-a*Math.sin(Math.PI*t/dur);
const knock=(t,hits=[0,.3,.6])=>{let x=0,y=0;hits.forEach((h,i)=>{const f=Math.floor((t-h)*30);
  if(f>=0&&f<7){const k=(i?.6:1)*Math.pow(.68,f);x+=(f%2?11:-10)*k*1.2;y+=17*k}});return{x,y}};
const scareShake=t=>{const n=Math.floor(t*7.5);return{r:-4+12*rnd(n),x:-20+40*rnd(n+50),y:-25+50*rnd(n+90)}};

// CHARACTER: rotate the head group about the HEAD CENTRE (degrees)
const TILT={still:[0,0],talk:[2,3],shrug:[4,2],sad:[2,2],happy:[2.8,8],laugh:[3.9,7],party:[7,6]};
const bob=(t,m='still')=>TILT[m][0]*Math.sin(TILT[m][1]*t);
const blink=(t,first=1.5)=>{const f=Math.floor((t-first)*30+1e-6);return f<0||f>3?1:[.45,0,0,.45][f]}; // eye openness
const mouth=T=>{const o=Math.abs(Math.sin(12*T));return o<.12?0:o};   // 0 = draw closed lips
const walk=(t,w=7)=>({r:1.5*Math.sin(w*t),y:-41*t-9.6*(Math.abs(Math.cos(w*t))-1)});

// PROPS
const popIn=(t,d=.25)=>outBack((t+.03)/d);                    // scale
const riseIn=(t,dist=56,d=.30)=>dist*(1-outBack(t/d));        // y offset; box: 131,.33
const slideSmooth=(t,dist=476,d=.57)=>dist*(1-smooth(t/d));   // letter
const targetIn=t=>1+.45*(1-outBack((t+.02)/.17));              // crosshair
const tremble=t=>{const s=Math.sin(46*t);return{r:.82*s,x:-4*s,y:15*s}};
const dig=t=>({x:-22*Math.sin(4*t),y:43*Math.sin(4*t)});
const tearLen=(t,a=95,v=120)=>a+v*t;                          // sob: a=125,v=300
const dropY=(t,i,span=240)=>(170*t+i*span/3)%span;
const rainY=(t,i)=>(2360*t+rnd(i)*2100)%2100-100;             // x fixed per streak
const sparkle=(t,ph=0)=>Math.abs(Math.sin(3*t+ph));
const phoneGlow=t=>clamp((t-.93)/.13)*(.8+.2*(.5+.5*Math.sin(20*t)));
const raysAlpha=t=>clamp(t/1);
const counter=(t,total,step=1000)=>Math.round(total*smooth((t-.4)/2.3)/step)*step;

// TRANSITIONS: overlay alpha
const whiteFlash=t=>clamp(.75-t*7.5);          // 4 frames
const holdFlash=(t,n=3)=>t<n/30?.7:0;          // red '#ff2a18' [E], shots: white, n=2
const fadeUpBlack=(t,d=.33)=>.73*(1-clamp(t/d)); // slow version d=.8
const flicker=(f,dark)=>dark.some(([a,n])=>f>=a&&f<a+n)?.5:1; // multiply brightness

// VIGNETTE: draw last, in screen space. k: happy .35, normal .65, sad 1
function vignette(c,k=.65){
  c.save();c.translate(540,900);c.scale(1.15,1.6);
  let g=c.createRadialGradient(0,0,280,0,0,820);
  g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${.55*k})`);
  c.fillStyle=g;c.fillRect(-480,-570,960,1220);c.restore();
  g=c.createLinearGradient(0,1500,0,1920);
  g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${.4*k})`);
  c.fillStyle=g;c.fillRect(0,1500,1080,420);
}
```
Notes: `knock`, `scareShake`, `tearLen`, `dropY`, `phoneGlow`, `targetIn` and `vignette` are close approximations of the measured values, not exact fits. Compare the vignette with the table above before locking it.

## 8. Limits of this analysis
- Close-to-the-edge colours include the vignette; the hex values above were picked near the middle where possible.
- The party shot (2:1591) and the gun (3:1984+) lost tracking part-way; their numbers come from the opening frames.
- Head counts are for the 48 heads that could be tracked. The first 216 frames, text and TikTok end card were not analysed.
