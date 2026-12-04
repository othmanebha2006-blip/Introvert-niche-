"""Synthesised SFX track (whoosh on shot changes, punch thump on camera kicks, impact on shakes).
usage: make_sfx.py <renderer.py> <duration_s> <out.wav>"""
import re, sys, numpy as np, soundfile as sf
src = open(sys.argv[1]).read(); dur = float(sys.argv[2]); out = sys.argv[3]; sr = 44100; SYNC = 0.033
def grab(name):
    i = src.index(name + ' = ['); j = src.index(']', src.index('\n', i) if name == 'SHAKE' else i)
    block = src[i:src.index('\n\n', i) if name != 'SHAKE' else src.index('\n', i)]
    return block
shots = [float(x) for x in re.findall(r"\((\d+\.\d+), '", src[src.index('SHOTS = ['):src.index('CAPS = [')])][1:]
punch = [float(m) for m in re.findall(r"\((\d+\.\d+), \.\d+,", grab('PUNCH'))]
shake = [float(x) for x in re.findall(r"(\d+\.\d+)", grab('SHAKE'))]
rng = np.random.RandomState(7); y = np.zeros(int(dur * sr))
def add(t, sig, gain):
    i = int((t + SYNC) * sr); j = min(len(y), i + len(sig))
    if 0 <= i < len(y): y[i:j] += gain * sig[:j - i]
def whoosh():
    n = int(0.28 * sr); t = np.arange(n) / sr; noise = rng.randn(n)
    # band-pass sweep via moving filter: cheap = differentiate + smooth with varying window
    env = np.sin(np.pi * t / t[-1]) ** 2
    lp = np.convolve(noise, np.ones(18) / 18, mode='same'); hp = noise - lp
    mix = (hp * (t / t[-1]) + lp * (1 - t / t[-1])) * env
    return mix / (np.abs(mix).max() + 1e-9)
def thump():
    n = int(0.22 * sr); t = np.arange(n) / sr
    f = 95 * np.exp(-t * 9) + 45; ph = 2 * np.pi * np.cumsum(f) / sr
    s = np.sin(ph) * np.exp(-t * 16); click = rng.randn(n) * np.exp(-t * 180) * 0.35
    s = s + click; return s / np.abs(s).max()
def impact():
    n = int(0.45 * sr); t = np.arange(n) / sr
    boom = np.sin(2 * np.pi * (60 * np.exp(-t * 5) + 32) * t) * np.exp(-t * 7)
    crack = np.convolve(rng.randn(n), np.ones(4) / 4, mode='same') * np.exp(-t * 28)
    s = boom + 0.6 * crack; return s / np.abs(s).max()
for t in shots: add(t - 0.10, whoosh(), 0.22)
for t in punch: add(t, thump(), 0.32)
for t in shake: add(t, impact(), 0.45)
y = np.clip(y, -1, 1)
sf.write(out, np.stack([y, y], 1).astype(np.float32), sr)
print(f'sfx: {len(shots)} whooshes, {len(punch)} thumps, {len(shake)} impacts -> {out}')
