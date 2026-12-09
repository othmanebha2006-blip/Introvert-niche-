"""Exact word timing by forced alignment (pocketsphinx, bundled English model). Writes words.json."""
import json, re, wave, sys
from pocketsphinx import Decoder

REP = {"Here's": "here's", "today's": "todays", 'BMW': 'b m w', 'E21': 'e twenty one', 'E30': 'e thirty', 'E36': 'e thirty six',
       'E46': 'e forty six', 'E90': 'e ninety', 'F30': 'f thirty', 'G20': 'g twenty', '02': 'oh two', '335i': 'three thirty five i',
       '1975': 'nineteen seventy five', '1977': 'nineteen seventy seven', '1982': 'nineteen eighty two', '1990': 'nineteen ninety',
       '1994': 'nineteen ninety four', '1998': 'nineteen ninety eight', '2005': 'two thousand five', '2006': 'two thousand six',
       '2012': 'twenty twelve', '2019': 'twenty nineteen', '2013': 'twenty thirteen', '300': 'three hundred', '382': 'three hundred eighty two',
       '2.0': 'two point oh', '340': 'three forty', 'litre': 'liter', 'M': 'm', 'i': 'i', '3': 'three', '4': 'four'}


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
