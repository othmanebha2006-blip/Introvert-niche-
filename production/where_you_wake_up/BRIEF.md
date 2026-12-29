# Shared brief: three 10-second style samples (same story, different look)
Canvas 1080x1920, exactly 10.0 s. Series format: "Where do you wake up this time?" (globe + falling blade picks a country, then a child's life there).
Goal: a TikTok viewer finds it striking in the first second; the user picks ONE style "to work on forever". Must be simple, clean, professional, repeatable. It must look hand-designed, not "made by code": confident organic curves, thick-thin variation where apt, correct layering, no floating parts, no clipping mistakes, readable at phone size.

## Voice + timing (build/timing.json has word times; build/voice.wav)
0.05-1.45 "Where do you wake up this time?" | 2.50-3.91 "India. The Sundarbans." | 4.10-7.90 "You're seven, and your mom asks you to tie a face to the back of your dad's head." | 8.08-9.96 "Because the tiger attacks from behind."
## Shots (hard cuts, picture changes ON or 0.1 s before the word; EVERY picture shows literally what the voice says)
A 0.00-2.25 globe spinning, blade hovering above it. Title text on top "Where do you wake up" / "this time?" (2nd line accent colour). Spin decelerates, blade drops, hits India's Sundarbans (88.9E, 21.9N) at 2.25.
B 2.25-4.00 impact: flash, colour mood change, pulse rings, India highlighted, titles "INDIA" (pop at 2.5) then "The Sundarbans" (at 3.02).
C 4.00-5.95 (cut 4.0) child (7, boy, original design, Bengali village family) beside mum (sari, bindi, plait/bun), mangrove village hut behind. Mum's mouth moves on her words; both blink/look at each other.
D 5.95-6.76 the FACE: a painted papier-mache human mask (pale, big staring eyes, moustache, red lips, string ties) held up by the child's two hands, pops in on "face" (6.38) or just before.
E 6.76-8.00 back of dad's head and shoulders (hair, neck, gamcha scarf on shoulders), the child's hands bring the mask in and it is tied on: it lands on the back of his head about 7.3, string pulls tight. The viewer must understand "mask on the BACK of the head" (ears, neck, shoulders seen from behind).
F 8.00-9.10 the tiger: dusk mangrove, a tiger's face emerges from dark leaves, eyes light up on "tiger" (8.38).
G 9.10-10.00 wide or medium: dad walks away from us through the reeds, mask staring back at us; tiger's silhouette big in the near foreground, stopped, looking at the mask. On "behind" (9.4) the mask's eyes seem to look at us. No blood, no attack shown.
Slow push-in on every shot (~5-6 %/s), one clear motion event per shot, plus small life (blink, breathing, leaf sway).
Captions from 4.0 s on: 1-4 word chunks, white, about 60% of height, never over a face's eyes: "You're seven" | "and your mom" | "asks you to" | "tie a face" | "to the back of" | "your dad's head" | "Because the tiger" | "attacks" | "from behind". Keep important things out of the bottom 17% and the right 12% (TikTok buttons).
No watermark, no logo, no names from the reference videos. Characters and drawings must be original.

## Tech
Make one self-contained page build/<style>.html with <canvas id="c" width=1080 height=1920>, `window.ready=async()=>{}` (load fonts through FontFace from relative URLs under build/fonts/, prerender textures) and deterministic `window.draw(t)` (no Math.random without a seed, no Date).
`geo.js` gives global d3 (geoOrthographic, geoPath, geoGraticule) + topojson; `world.js` gives window.WORLD (topojson countries-50m; India id "356"). It is heavy: cache projected paths or use simplified land if slow.
Stills: `node render.js style.html stills_x/ 0.5,1.2` ; video: `node render.js style.html x.mp4 30 10 1` (one worker, the CPU is shared). For motion checks render tile strips. Target < 250 ms per frame.
Fonts: fetch from https://raw.githubusercontent.com/google/fonts/main/ofl/<name>/<File>.ttf
LOOK at your frames with the Read tool, critique honestly like an art director, and fix. At least 6 rounds. Check every shot's first and last frame, and every 0.1 s around events.

## DIRECTOR'S CHANGE (overrides shots E and G above; applies to all three styles)
Problem seen in a first version: the mask reads as dad's own face. The viewer must get "face on the BACK of the head" with no doubt.
E 6.76-8.00: start with the BARE back of dad's head for at least 0.35 s (hair whorl, both ears from behind, nape hairline, neck groove, scarf). Then the hands bring the mask in, clearly a thin object with an edge/thickness and strings, smaller than the head (hair visible all round it, below it too), slightly tilted, lands ~7.35, string pulled tight round the ears.
G 9.05-10.00: SIDE VIEW. Dad in clear profile (waist up, standing in or rowing a small wooden boat, or wading through reeds), real face looking LEFT (nose, brow, eye, calm, unaware), and the mask strapped to the back of his head looking RIGHT, its profile/three-quarter face clearly sticking out behind, string running round over the ear. On the right, the big tiger low in the reeds behind him, creeping in, eyes on the mask. On "behind" (9.4) the tiger freezes, and the mask's pupil seems to look at it. Nothing else happens. Keep the faces clear of the caption and the right 12%.
