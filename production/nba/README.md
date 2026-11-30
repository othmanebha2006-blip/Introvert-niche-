# NBA "Every Scariest Team" episodes

Built to the spec in `STYLE_BIBLE_football_scariest_series.md`.

Pipeline (ep1, 20 s test):
1. `ep1_phrases.json`: the script, one entry per caption beat.
2. `make_vo.py <workdir> 16 1.3` → `vo.wav` + `vo_times.json`. This uses Kokoro v1.0 (sherpa-onnx), voice 16 = `am_michael`, at speed 1.3.
   Each phrase is synthesized on its own, so the caption timing is exact. Names missing from Kokoro's lexicon are in
   `lexicon_extra.txt` (NBA, Shaq, Kevin, Durant, Celtics, Warriors…). Add new names there, or the model **silently skips them**.
   Expected paths: `<workdir>/models/kokoro-multi-lang-v1_0/` and `<workdir>/nba/{phrases.json,lex-extra.txt}`.
3. `render_nba_ep1.py vo_times.json Anton-Regular.ttf out.mp4`: draws every frame at 1080×1920 / 30 fps.
4. `music_bed.py 20.93 bed.wav` (synthesized, royalty-free). Mix with the bed at −30.4 dB (≈20 LU under the voice), then loudnorm to −13 LUFS.

Facts used: 1995-96 Bulls 72-10; 2000-01 Lakers 15-1 in the playoffs; 1985-86 Celtics 40-1 at home;
2015-16 Warriors 73-9, then signed Kevin Durant; 2017 Warriors 16-1 in the playoffs.
