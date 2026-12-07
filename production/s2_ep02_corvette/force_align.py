"""Exact word timing by forced alignment (pocketsphinx, bundled English model). Writes words.json."""
import json, re, wave, sys
from pocketsphinx import Decoder

REP = {"Here's": "here's", "it's": "it's", 'C1': 'c one', 'C2': 'c two', 'C3': 'c three', 'C4': 'c four', 'C5': 'c five',
       'C6': 'c six', 'C7': 'c seven', 'C8': 'c eight', '1953': 'nineteen fifty three', '300': 'three hundred', '1955': 'nineteen fifty five',
       '1963': 'nineteen sixty three', '1968': 'nineteen sixty eight', '1982': 'nineteen eighty two', '1984': 'nineteen eighty four',
       '1990': 'nineteen ninety', '375': 'three hundred seventy five', '1997': 'nineteen ninety seven', '5.7': 'five point seven',
       'V8': 'v eight', '2005': 'two thousand five', '2006': 'two thousand six', '7.0': 'seven point oh', '505': 'five hundred five',
       '2009': 'two thousand nine', '638': 'six hundred thirty eight', '2014': 'twenty fourteen', '2019': 'twenty nineteen',
       '755': 'seven hundred fifty five', '2020': 'twenty twenty', '67': 'sixty seven', 'Z': 'z', 'R': 'r', 'O': 'o', '1': 'one', '6': 'six', 'supercar': 'super car',
       'fibreglass': 'fiberglass', 'Stingray': 'sting ray', 'litre': 'liter', 'Lotus': 'lotus', 'Corvette': 'corvette'}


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
