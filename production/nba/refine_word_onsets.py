"""Snap aligner word times to the real acoustic onset of each word.
usage: refine_word_onsets.py <vo.wav> <words.json> <out.json>
Onset = the point where the short-time energy rises out of the inter-word dip, searched in [-0.16, +0.20] s."""
import json, sys, numpy as np, soundfile as sf
a, sr = sf.read(sys.argv[1]); a = a if a.ndim == 1 else a.mean(1)
hop = int(sr * 0.005); win = int(sr * 0.02)
e = np.array([np.sqrt((a[i:i + win] ** 2).mean()) for i in range(0, len(a) - win, hop)])
db = 20 * np.log10(e + 1e-6)
# spectral-flux style onset strength on 5 ms grid
flux = np.maximum(0, np.diff(db, prepend=db[0]))
words = json.load(open(sys.argv[2])); out = []
for w, t in words:
    k = int(t / 0.005); lo, hi = max(1, k - 32), min(len(db) - 2, k + 40)
    seg = db[lo:hi]
    # candidate onsets: local energy minimum followed by a rise of >= 6 dB within 40 ms
    best = None
    for j in range(lo, hi):
        if db[j] <= db[j - 1] and db[j] <= db[j + 1]:
            rise = db[min(len(db) - 1, j + 8)] - db[j]
            if rise >= 6:
                score = rise - 0.08 * abs(j - k)  # prefer strong rises close to the aligner time
                if best is None or score > best[0]: best = (score, j)
    tn = round((best[1] + 2) * 0.005, 3) if best else t
    out.append([w, tn, t])
json.dump(out, open(sys.argv[3], 'w'))
d = np.array([o[1] - o[2] for o in out]); print(f'{len(out)} words; shift median {np.median(d):+.3f}s  p10 {np.percentile(d,10):+.3f}  p90 {np.percentile(d,90):+.3f}; unchanged {np.mean(np.abs(d)<0.006):.0%}')
