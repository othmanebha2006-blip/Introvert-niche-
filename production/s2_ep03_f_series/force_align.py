"""Exact word timing by forced alignment (pocketsphinx, bundled English model). Writes words.json."""
import json, re, wave, sys
from pocketsphinx import Decoder

REP = {"Here's": "here's", "Ford's": "fords", "America's": "americas", 'F-Series': 'f series', 'F-100': 'f one hundred', 'F-150': 'f one fifty',
       '1948': 'nineteen forty eight', '1953': 'nineteen fifty three', '1957': 'nineteen fifty seven', '1973': 'nineteen seventy three',
       '1974': 'nineteen seventy four', '1975': 'nineteen seventy five', '1977': 'nineteen seventy seven', '1982': 'nineteen eighty two',
       '1980': 'nineteen eighty', '1997': 'nineteen ninety seven', '1999': 'nineteen ninety nine', '2011': 'twenty eleven',
       '2015': 'twenty fifteen', '2021': 'twenty twenty one', '2022': 'twenty twenty two', 'SuperCab': 'super cab',
       'Styleside': 'style side', 'Dentside': 'dent side', 'Bricknose': 'brick nose', '7.3': 'seven point three', '3.5': 'three point five',
       'EcoBoost': 'eco boost', 'V6': 'v six', '365': 'three hundred sixty five', '700': 'seven hundred', 'PowerBoost': 'power boost',
       'litre': 'liter', 'aluminium': 'aluminum'}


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
