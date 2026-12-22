"""Snap every word start to the first voiced 10 ms frame inside the word (rule: visuals never before the voice).
Forced alignment sometimes gives the pause before a word to that word; this moves the start to where the sound begins."""
import json, sys, wave
import numpy as np

TH = -40.0


def main(wav, words_path):
    w = wave.open(wav)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    sr = w.getframerate(); hop = sr // 100
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    d = json.load(open(words_path))
    moved = []
    for x in d['words']:
        i0, i1 = int(round(x['s'] * 100)), int(round(x['e'] * 100))
        k = next((i for i in range(i0, max(i0 + 1, i1)) if i < n and db[i] > TH), None)
        if k is not None and k > i0:
            new = round(max(k - 1, i0) / 100, 2)      # 10 ms before the first loud frame (the attack)
            moved.append((x['w'], x['s'], new))
            x['s'] = new
    json.dump(d, open(words_path, 'w'), indent=0)
    print(f'{len(moved)} word starts moved to the real voice onset:', [(w_, f'{a_:.2f}->{b_:.2f}') for w_, a_, b_ in moved if b_ - a_ > 0.04])


if __name__ == '__main__':
    main(*sys.argv[1:3])
