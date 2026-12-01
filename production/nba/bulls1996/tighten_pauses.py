import soundfile as sf, numpy as np, sys, json
a, sr = sf.read(sys.argv[1]); out = sys.argv[2]
w = int(sr * 0.01)
db = np.array([20 * np.log10(np.sqrt((a[k:k + w] ** 2).mean()) + 1e-9) for k in range(0, len(a) - w, w)])
q = db < -35; gaps = []; s = None
for i, v in enumerate(list(q) + [False]):
    if v and s is None: s = i
    if not v and s is not None:
        if i - s >= 12: gaps.append((s, i))
        s = None
KEEP = 6; MARG = 3; XF = int(sr * 0.01)
segs = []; cur = 0; removed = 0; tmap = []  # (orig_time, new_time) anchors
newt = 0.0
for s, e in gaps:
    if s == 0: cut0, cut1 = 0, e - MARG          # leading silence: keep only a short margin
    else: cut0, cut1 = s + MARG, e - MARG
    keep_frames = KEEP if s else 2
    c0 = cut0 * w + (keep_frames // 2) * w; c1 = cut1 * w - (keep_frames - keep_frames // 2) * w
    if c1 <= c0: continue
    segs.append((cur, c0)); cur = c1
segs.append((cur, len(a)))
y = []; t_new = 0
for i, (s0, s1) in enumerate(segs):
    seg = a[s0:s1].copy()
    if i > 0: seg[:XF] *= np.linspace(0, 1, XF)
    if i < len(segs) - 1: seg[-XF:] *= np.linspace(1, 0, XF)
    tmap.append((s0 / sr, t_new / sr)); y.append(seg); t_new += len(seg)
y = np.concatenate(y)
sf.write(out, y, sr)
json.dump(tmap, open(out + '.map.json', 'w'))
print(f'gaps compressed: {len(gaps)}  {len(a)/sr:.2f}s -> {len(y)/sr:.2f}s')
