"""Voice pipeline (spec section 5): align the exact script to the voice, refine onsets, tighten pauses with a
time map, clarity chain.  Writes work/words.json (script tokens with tightened times), work/timemap.json,
work/voice_tight.wav, work/voice_clear.wav."""
import json, re, difflib, subprocess, numpy as np, soundfile as sf

SCRIPT = open("script.txt").read()
SR = 48000


def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


# ---- 1. script tokens ------------------------------------------------------------------------------
toks = SCRIPT.split()
# ---- 2. whisper words, hyphen-split -----------------------------------------------------------------
W = []
for w in json.load(open("work/whisper.json")):
    parts = [p for p in re.split(r"-", w["w"]) if p]
    if norm(w["w"]) in {norm(t) for t in SCRIPT.split()}: parts = [w["w"]]
    d = (w["e"] - w["s"]) / max(1, len(parts))
    for i, p in enumerate(parts):
        W.append(dict(w=p, s=w["s"] + i * d, e=w["s"] + (i + 1) * d))
a = [norm(t) for t in toks]
b = [norm(w["w"]) for w in W]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
S = [None] * len(toks); E = [None] * len(toks)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        S[blk.a + k] = W[blk.b + k]["s"]; E[blk.a + k] = W[blk.b + k]["e"]
# fill unmatched by interpolation between neighbours
i = 0
while i < len(toks):
    if S[i] is None:
        j = i
        while j < len(toks) and S[j] is None: j += 1
        t0 = E[i - 1] if i > 0 else 0.0
        t1 = S[j] if j < len(toks) else t0 + 0.4 * (j - i)
        n = j - i
        for k in range(n):
            S[i + k] = t0 + (t1 - t0) * k / n; E[i + k] = t0 + (t1 - t0) * (k + 1) / n
        print("interpolated:", toks[i:j])
        i = j
    else:
        i += 1

# ---- 3. audio + energy, onset refinement --------------------------------------------------------------
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "work/voice48.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).copy()
hop = SR // 200                                   # 5 ms
db = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same")[::hop]) + 1e-9)
peak = np.percentile(db, 99)
thr = peak - 38
for i in range(len(toks)):
    lo, hi = int((S[i] - 0.12) * 200), int((S[i] + 0.10) * 200)
    lo = max(lo, 0); hi = min(hi, len(db) - 1)
    seg = db[lo:hi] > thr
    # last silent->sound transition before hi
    on = None
    for k in range(1, len(seg)):
        if seg[k] and not seg[k - 1]:
            on = (lo + k) / 200
            if on >= S[i] - 0.02: break
    if on is not None and abs(on - S[i]) < 0.12:
        S[i] = on
    if i and S[i] < S[i - 1] + 0.03: S[i] = S[i - 1] + 0.03

# ---- 4. tighten silences --------------------------------------------------------------------------------
quiet = db < peak - 30                 # user 2026-12-19: cut pauses harder
SPEED = 1.05                           # user 2026-12-19: 1.12 was too fast; light tempo-up, pitch kept
gaps = []; k = 0
while k < len(quiet):
    if quiet[k]:
        j = k
        while j < len(quiet) and quiet[j]: j += 1
        gaps.append((k / 200, j / 200)); k = j
    else:
        k += 1
dur = len(x) / SR
segs = []; pos = 0.0
for g0, g1 in gaps:
    L = g1 - g0
    if g0 <= 0.001:                    # leading silence -> 0.03
        pos = max(0.0, g1 - 0.03); continue
    if g1 >= dur - 0.01:               # trailing
        segs.append((pos, min(dur, g0 + 0.25))); pos = None; break
    # sentence end? (token ending . ? ! before the gap)
    prev = [t for t, s in zip(toks, S) if s < g0]
    end_sent = bool(prev) and prev[-1][-1] in ".?!"
    target = 0.10 if end_sent else 0.04
    if L >= 0.08 and L > target:
        mid = g0 + target / 2
        segs.append((pos, mid)); pos = g1 - target / 2
if pos is not None: segs.append((pos, dur))
# time map: list of [src0, src1, dst0]
TM = []; d = 0.0
for s0, s1 in segs:
    TM.append([round(s0, 4), round(s1, 4), round(d, 4)]); d += s1 - s0


def s2d(t):
    for s0, s1, d0 in TM:
        if t < s0: return d0
        if t <= s1: return d0 + t - s0
    return TM[-1][2] + TM[-1][1] - TM[-1][0]


xf = int(0.006 * SR)
out = np.zeros(0, np.float32)
for s0, s1, _ in TM:
    p = x[int(s0 * SR):int(s1 * SR)].copy()
    if len(out) > xf and len(p) > xf:
        f = np.linspace(0, 1, xf, dtype=np.float32)
        out = np.concatenate([out[:-xf], out[-xf:] * (1 - f) + p[:xf] * f, p[xf:]])
    else:
        out = np.concatenate([out, p])
# keep the dst map consistent with the crossfades: rebuild dst0 by actual lengths
d = 0.0
for k, (s0, s1, _) in enumerate(TM):
    TM[k][2] = round(d, 4); d += (s1 - s0) - (xf / SR if k < len(TM) - 1 else 0)
sf.write("work/voice_tight1.wav", out, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/voice_tight1.wav", "-af", f"atempo={SPEED}", "-ar", str(SR), "work/voice_tight.wav"], check=True)
words = [dict(w=t, s=round(s2d(s) / SPEED, 3), e=round(s2d(e) / SPEED, 3)) for t, s, e in zip(toks, S, E)]
for k in range(len(TM)): TM[k] = [TM[k][0], TM[k][1], round(TM[k][2] / SPEED, 4), SPEED]
json.dump(words, open("work/words.json", "w"), indent=0)
json.dump(TM, open("work/timemap.json", "w"))
print(f"{dur:.2f}s -> {len(out)/SR/SPEED:.2f}s, {len(TM)} segments")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/voice_tight.wav", "-af",
                "highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=2500:t=q:w=1:g=2.5,deesser,"
                "acompressor=ratio=2:threshold=-18dB:attack=5:release=80,alimiter=limit=0.95",
                "-ar", str(SR), "work/voice_clear.wav"], check=True)
