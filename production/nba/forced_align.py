"""CTC forced alignment of a KNOWN script to the narration (NeMo conformer-CTC via onnxruntime).
usage: forced_align.py <model_dir> <vo_16k.wav> <script.txt> <out.json>
Output: [[word, start_s, end_s], ...] with ~40 ms resolution (subsampling 4 x 10 ms)."""
import sys, json, re, math, numpy as np, soundfile as sf, onnxruntime as ort
M, WAV, TXT, OUT = sys.argv[1:5]
a, sr = sf.read(WAV, dtype='float32'); assert sr == 16000
# ---- NeMo AudioToMelSpectrogramPreprocessor (80 mel, 25 ms / 10 ms, n_fft 512, preemph .97, log, per-feature norm)
x = np.append(a[0], a[1:] - 0.97 * a[:-1]).astype(np.float64)
n_fft, win, hop = 512, 400, 160
x = np.pad(x, (n_fft // 2, n_fft // 2), mode='constant')
w = np.hanning(win + 1)[:-1]; w = np.pad(w, ((n_fft - win) // 2, n_fft - win - (n_fft - win) // 2))
frames = np.lib.stride_tricks.sliding_window_view(x, n_fft)[::hop] * w
spec = np.abs(np.fft.rfft(frames, n_fft)) ** 2
def hz2mel(f):
    f = np.atleast_1d(np.asarray(f, float)); m = f / (200.0 / 3); lin = f >= 1000
    m[lin] = 15 + np.log(f[lin] / 1000) / (np.log(6.4) / 27); return m
def mel2hz(m):
    m = np.atleast_1d(np.asarray(m, float)); f = m * (200.0 / 3); lin = m >= 15
    f[lin] = 1000 * np.exp((np.log(6.4) / 27) * (m[lin] - 15)); return f
fr = np.linspace(0, sr / 2, n_fft // 2 + 1); mpts = mel2hz(np.linspace(hz2mel(0)[0], hz2mel(sr / 2)[0], 82))
fb = np.zeros((80, len(fr)))
for i in range(80):
    l, c, r = mpts[i], mpts[i + 1], mpts[i + 2]
    fb[i] = np.maximum(0, np.minimum((fr - l) / (c - l), (r - fr) / (r - c))) * 2.0 / (r - l)
mel = np.log(spec @ fb.T + 2 ** -24).T
mel = (mel - mel.mean(1, keepdims=True)) / (mel.std(1, keepdims=True) + 1e-5)
sess = ort.InferenceSession(f'{M}/model.int8.onnx')
lp = sess.run(None, {'audio_signal': mel[None].astype(np.float32), 'length': np.array([mel.shape[1]], np.int64)})[0][0]
T, V = lp.shape; blank = V - 1; stride = 0.04
# ---- tokenize the script with the model's sentencepiece pieces (greedy longest match)
pieces = {}
for line in open(f'{M}/tokens.txt', encoding='utf8'):
    p, i = line.rstrip('\n').rsplit(' ', 1); pieces[p] = int(i)
words = re.findall(r"[a-z']+", open(TXT).read().lower())
toks, owner = [], []
for wi, wd in enumerate(words):
    s = '▁' + wd; k = 0
    while k < len(s):
        for e in range(len(s), k, -1):
            if s[k:e] in pieces: toks.append(pieces[s[k:e]]); owner.append(wi); k = e; break
        else:
            k += 1
# ---- CTC Viterbi over the blank-interleaved sequence
S = [blank]
for tk in toks: S += [tk, blank]
L = len(S); NEG = -1e30
dp = np.full((T, L), NEG); bp = np.zeros((T, L), np.int32)
dp[0, 0] = lp[0, S[0]]; dp[0, 1] = lp[0, S[1]]
for t in range(1, T):
    prev = dp[t - 1]
    stay = prev; step = np.concatenate([[NEG], prev[:-1]])
    skip = np.concatenate([[NEG, NEG], prev[:-2]])
    allowskip = np.array([j >= 2 and S[j] != blank and S[j] != S[j - 2] for j in range(L)])
    skip = np.where(allowskip, skip, NEG)
    cand = np.stack([stay, step, skip]); arg = cand.argmax(0)
    dp[t] = cand.max(0) + lp[t, S]; bp[t] = arg
j = L - 1 if dp[-1, L - 1] > dp[-1, L - 2] else L - 2
path = [0] * T
for t in range(T - 1, -1, -1):
    path[t] = j; j -= bp[t, j]
# ---- token -> word timing
start = {}; end = {}
for t, j in enumerate(path):
    if S[j] != blank:
        wi = owner[(j - 1) // 2]
        start.setdefault(wi, t); end[wi] = t
out = [[words[i], round(start[i] * stride, 3), round((end[i] + 1) * stride, 3)] for i in range(len(words)) if i in start]
json.dump(out, open(OUT, 'w'))
print(f'aligned {len(out)}/{len(words)} words, {T} frames ({T * stride:.2f}s)')
