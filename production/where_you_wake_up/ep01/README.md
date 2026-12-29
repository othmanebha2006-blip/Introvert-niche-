EP01 "The Face That Never Blinks" (77.2 s, style 2 Ink Storybook)
- ep1.html = finished page (engine from style2.html + scenes in ep1.js). Run it from a folder that also holds geo.js, world.js and fonts/ (one level up).
- Frames: `node range.js ep1.html frames 2316 4`, then ffmpeg with mix.wav.
- hook.py builds hook48.wav from the reference audio (hook voice, wheel clicks, riser, hit). Reuse hook48.wav in every episode.
- times.py turns the word timings into captions; mix_ep1.py makes the mix (voice: gain only; needs ../sfx.py and voice.mp3 as 48 kHz mono voice_in.wav).
- Timing: hook line ends 1.7 s, wheel stops about 3.3 s, silence 4.22-4.39, hit 4.39, place name 4.72.
