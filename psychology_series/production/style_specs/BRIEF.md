# Shared brief for all analysis agents

GOAL: We make animated TikTok relationship-psychology explainers modelled on TikTok @unknown_myths0.
The user says our current render looks "cheap" next to the reference, which looks premium:
high contrast, near-black moody sets, flat white characters with thick dark outlines,
targeted colours, warm pools of light, blurred depth, glossy floor reflections, good motion.
We are rebuilding our renderer to match the reference style as closely as possible.
(We keep our own accent colour AMBER #FFB547 instead of their red, and our own scripts/captions,
but everything else about rendering quality should match or beat the reference.)

REFERENCE VIDEOS (576x1024, 30 fps):
- /tmp/claude-0/s/364516040362/scratchpad/v1/v1.mp4  (85.7 s)  every frame extracted: v1/frames/f0001.jpg ... (frame N = time (N-1)/30)
- /tmp/claude-0/s/364516040362/scratchpad/v2/v2.mp4  (136.4 s) v2/frames/...
- /tmp/claude-0/s/364516040362/scratchpad/v3/v3.mp4  (89.2 s)  v3/frames/...
- Contact sheets: v*/sheets/*.jpg ; some hi-res stills: v*/hi/*.png
- Existing shot-by-shot breakdowns: /home/user/Introvert-niche-/psychology_series/V1_he_goes_cold_breakdown.md, V2_5_signs_losing_feelings_breakdown.md, V3_moment_he_realizes_breakdown.md

OUR CURRENT VIDEO (the "cheap" one): /tmp/claude-0/s/364516040362/scratchpad/ep1/ep01_mix.mp4 (1080x1920, 60 fps, 72 s)
Contact sheet: /tmp/claude-0/s/364516040362/scratchpad/ep1/chk/all.jpg
Side-by-side example (top row reference, bottom row ours): /tmp/claude-0/s/364516040362/scratchpad/cmp/side.jpg
Our renderer source (pycairo + PIL + numpy/cv2): /home/user/Introvert-niche-/psychology_series/production/
  engine.py (palette, easing, Char class = characters, props), sets.py (backgrounds), comp.py (compositing, reflection, vignette, grain), ui.py (cards, captions), ep01.py (the episode's scenes)

TOOLS: ffmpeg, python3 with numpy, PIL, cv2 available. Use ffmpeg to crop/scale regions (e.g. -vf "crop=w:h:x:y,scale=iw*3:ih*3:flags=lanczos") and the Read tool to LOOK at images. Measure with numpy where possible (pixel colours, widths, luminance).
Scale all measurements to OUR canvas 1080x1920 (multiply reference px by 1.875) and also give them as a fraction of frame height.

RULES:
- Do NOT modify anything under /home/user/Introvert-niche-. Read-only on the repo.
- Write your findings to /tmp/claude-0/s/364516040362/scratchpad/analysis/<your file name>.md
- Save useful reference crops (and any comparison crops) to /tmp/claude-0/s/364516040362/scratchpad/analysis/img/<yourprefix>_*.png and reference them in your md.
- Be concrete and numeric: hex colours, px sizes, ratios, durations in frames, blur radii, opacities. No vague adjectives without numbers.
- End your file with a section "GAP vs OUR VIDEO + EXACT FIXES" listing what our render does differently in your area and precisely how to change it (in terms of drawing operations / parameters someone could implement in pycairo/numpy).
- Look at MANY frames across all 3 reference videos (not just one), sample densely (every few frames where motion matters - they are 30 fps).
- Your final reply to me should be a short summary (<= 15 lines) of the most important findings; the details go in the md file.
