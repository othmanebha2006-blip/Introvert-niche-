import soundfile as sf, numpy as np, sys
a, sr = sf.read(sys.argv[1]); need = float(sys.argv[2]); out = sys.argv[3]
a = a[:int(64.0 * sr)]
def spec(x):
    w = 4096; fr = [np.abs(np.fft.rfft(x[i:i + w].mean(1) * np.hanning(w)))[:400] for i in range(0, len(x) - w, w // 2)]
    v = np.log1p(np.array(fr)).ravel(); return (v - v.mean()) / (v.std() + 1e-9)
splice = 62.0; L = 2.0
ref = spec(a[int((splice - L) * sr):int(splice * sr)])
best = (-9, None)
for x in np.arange(8.0, 50.0, 0.01):
    c = spec(a[int((x - L) * sr):int(x * sr)])
    sc = float((ref * c).mean())
    if sc > best[0]: best = (sc, x)
sc, x = best; print('splice at %.2fs -> jump back to %.2fs (similarity %.2f)' % (splice, x, sc))
xf = int(0.25 * sr); i0 = int(splice * sr); j0 = int(x * sr)
head = a[:i0 + xf].copy(); tail = a[j0:].copy()
ramp = np.linspace(0, 1, xf)[:, None]
head[-xf:] = head[-xf:] * (1 - ramp) + tail[:xf] * ramp
y = np.concatenate([head, tail[xf:]])
while len(y) < need * sr: y = np.concatenate([y, tail[xf:]])
sf.write(out, y[:int(need * sr)], sr); print('extended to %.2fs' % (len(y[:int(need * sr)]) / sr))
