"""Soft synthesized music bed (Am-F-C-G pad + pluck arpeggio + sub bass), royalty-free.
usage: music_bed.py <seconds> <out.wav>"""
import sys, numpy as np, soundfile as sf
dur = float(sys.argv[1]); sr = 44100
t = np.arange(int(dur * sr)) / sr
def hz(m): return 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
bass = [45, 41, 36, 43]
L = 2.4  # seconds per chord (100 bpm, 4 beats)
out = np.zeros_like(t)
for i in range(int(dur / L) + 1):
    c = chords[i % 4]; t0 = i * L
    m = (t >= t0) & (t < t0 + L + 0.4); tt = t[m] - t0
    env = np.minimum(1, tt / 0.35) * np.exp(-np.maximum(0, tt - L) * 8)
    pad = sum(np.sin(2 * np.pi * hz(n) * tt) + 0.5 * np.sin(2 * np.pi * hz(n) * 1.003 * tt) for n in c)
    out[m] += 0.10 * env * pad
    out[m] += 0.22 * env * np.sin(2 * np.pi * hz(bass[i % 4]) * tt)
    for k in range(8):  # eighth-note pluck arpeggio
        ts = t0 + k * L / 8; mm = (t >= ts) & (t < ts + 0.5); q = t[mm] - ts
        n = c[[0, 1, 2, 1][k % 4]] + 12
        out[mm] += 0.12 * np.exp(-q * 9) * (np.sin(2 * np.pi * hz(n) * q) + 0.3 * np.sin(4 * np.pi * hz(n) * q))
fade = np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.6)
out = out * fade; out /= np.abs(out).max()
sf.write(sys.argv[2], np.stack([out, out], 1).astype(np.float32), sr)
