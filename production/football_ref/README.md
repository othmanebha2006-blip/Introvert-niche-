# Football "Every Scariest…" reference analysis data

- `V*_events.json`: [frame, kinds] for every visual event (C = headline change, P = pill, S = stage). Time = (frame-1)/30.
- `V*_transcript_segments.json`: Whisper small.en (sherpa-onnx) segments. Long runs were re-transcribed in 12 s windows; the full text is in the style bible §10.
- Scripts used: `diff.py` (per-zone frame differences), `bbox.py` (per-frame headline/pill/stage bounding boxes → pop and zoom curves), `events.py` (event sheets), `strip.py` (frame strips), `tr2.py` (transcription). The paths inside point at a session scratchpad: change `D`/paths before reusing them.
- V1 = Messi 2012, V2 = Barcelona 2011, V3 = Noodle Hair Ronaldo, V4 = Real Madrid 2017.
