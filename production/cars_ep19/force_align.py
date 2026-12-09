"""Exact word timing by forced alignment (pocketsphinx, bundled English model). Writes words.json."""
import json, re, wave, sys
from pocketsphinx import Decoder

REP = {"Here's": "here's", "BMW's": "b m w's", 'BMW': 'b m w', 'M1': 'm one', 'M2': 'm two', 'M3': 'm three', 'M4': 'm four', 'M5': 'm five', 'M8': 'm eight',
       'X5': 'x five', 'X6': 'x six', 'X3': 'x three', 'X4': 'x four', 'XM': 'x m', 'V12': 'v twelve', 'V8': 'v eight', 'F1': 'f one', 'M50': 'm fifty',
       '340': 'three forty', '1972': 'nineteen seventy two', '1978': 'nineteen seventy eight', '717': 'seven hundred seventeen', 'SUVs': 's u v s', 'Motorsport': 'motor sport', 'supercar': 'super car', "b m w's": 'x'}


def main(wav, script, out):
    words = open(script).read().split()
    spoken, owner = [], []
    for i, w in enumerate(words):
        c = w.strip('.,')
        s = REP.get(c, c).lower()
        s = re.sub(r"[^a-z' ]", '', s)
        for t in s.split():
            spoken.append(t); owner.append(i)
    dec = Decoder(lm=None)
    for t in set(spoken):
        if dec.lookup_word(t) is None:
            print('not in dict:', t)
    with wave.open(wav) as f:
        assert f.getframerate() == 16000
        data = f.readframes(f.getnframes())
    dec.set_align_text(' '.join(spoken))
    dec.start_utt(); dec.process_raw(data, full_utt=True); dec.end_utt()
    segs = [s for s in dec.seg() if s.word not in ('<s>', '</s>', '<sil>', '[NOISE]') and not s.word.startswith('+')]
    print('aligned tokens', len(segs), 'expected', len(spoken))
    fr = 0.01
    tok_times = [(s.start_frame * fr, (s.end_frame + 1) * fr) for s in segs]
    res = []
    for i, w in enumerate(words):
        idx = [k for k, o in enumerate(owner) if o == i]
        res.append(dict(w=w, s=round(tok_times[idx[0]][0], 2), e=round(tok_times[idx[-1]][1], 2)))
    json.dump(dict(words=res, speech=[res[0]['s'], res[-1]['e']]), open(out, 'w'), indent=0)


if __name__ == '__main__':
    main(*sys.argv[1:4])
