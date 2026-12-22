"""Exact word timing by forced alignment (pocketsphinx, bundled English model). Writes words.json."""
import json, re, wave, sys
from pocketsphinx import Decoder

REP = {"you're": "you're", "it's": "it's", 'SUV': 's u v', 'SUVs': 's u vs', 'Bronco': 'bronco', 'bronco': 'bronco', 'Max': 'max',
       '1966': 'nineteen sixty six', '1996': 'nineteen ninety six', '2021': 'twenty twenty one', 'Wildtrak': 'wild track',
       'Raptor': 'raptor', 'ST': 's t', 'Timberline': 'timberline', 'Mach-E': 'mach e', 'Badlands': 'bad lands',
       'Expedition': 'expedition', 'Explorer': 'explorer', 'Escape': 'escape', 'Edge': 'edge', 'Dakota': 'dakota',
       'Carolina': 'carolina', 'Texas': 'texas', 'Bend': 'bend', 'Banks': 'banks', 'midsize': 'mid size', 'comfy': 'comfy', 'untamed': 'un tamed'}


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
