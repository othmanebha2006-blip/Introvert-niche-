EP01 "The Face That Never Blinks" (76.5 s, style 2 Ink Storybook)
- ep1.html = finished page (engine from style2.html + scenes in ep1.js). Run it from a folder that also holds geo.js, world.js and fonts/ (one level up).
- Frames: `node range.js ep1.html frames 2296 4`, then ffmpeg with mix_v3.wav.
- hook.py builds hook48.wav from the reference audio (hook voice, wheel clicks, riser, hit).
- times.py turns the word timings into captions; mix_ep1.py makes the mix (voice: gain only; needs ../sfx.py and voice.mp3 as 48 kHz mono voice_in.wav).
- Timing (final): hook line ends 1.7 s, globe stops dead 3.33 s and the knife starts falling at once, hit 3.73 s (0.40 s after the stop; 0.80 felt late to the user), place name 4.05 s.
- cut_hook.py takes 20 frames out of the riser for that timing (hook48_v3.wav, mix_v3.wav). Reuse hook48_v3.wav, not hook48.wav. ep1.js applies the same 20-frame shift, so the video has 2296 frames (76.53 s).
