"""Procedural SFX + soft music bed for EP01, mixed under the voice."""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(__file__))
EP = os.environ.get('EP_DIR', '/tmp/claude-0/s/364516040362/scratchpad/ep1')
SR = 44100
rng = np.random.default_rng(3)

def env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4)); return e
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, f1, f2): return sosfilt(butter(2, [f1, f2], 'band', fs=SR, output='sos'), x)
def sine(f, d, ph=0):
    t = np.arange(int(d * SR)) / SR
    if callable(f): return np.sin(2 * np.pi * np.cumsum(f(t)) / SR)
    return np.sin(2 * np.pi * f * t + ph)

def pop(pitch=700):
    d = 0.09; f = lambda t: pitch * (1 + 0.6 * np.exp(-t * 60))
    return sine(f, d) * env(int(d * SR), 0.002, 0.03) * 0.5
def tick(): d = 0.03; return hp(rng.normal(0, 1, int(d * SR)), 2500) * env(int(d * SR), 0.001, 0.006) * 0.35
def whoosh(d=0.35, f0=400, f1=2500, amp=0.35):
    n = int(d * SR); x = rng.normal(0, 1, n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        u = i / n; fc = f0 * (f1 / f0) ** u
        out[i:i + seg] = bp(x[max(0, i - 2048):i + seg], fc * 0.7, min(fc * 1.4, 20000))[-len(x[i:i + seg]):]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5 * amp
def chime(base=1320, amp=0.22):
    d = 0.9; return (sine(base, d) + 0.6 * sine(base * 1.5, d) + 0.3 * sine(base * 2, d)) * env(int(d * SR), 0.003, 0.25) * amp
def thud(amp=0.8):
    d = 0.35; f = lambda t: 55 + 80 * np.exp(-t * 25)
    return (sine(f, d) * env(int(d * SR), 0.002, 0.09) + lp(rng.normal(0, 1, int(d * SR)), 900) * env(int(d * SR), 0.001, 0.03) * 0.6) * amp
def lock():
    a = tick() * 2; b = np.concatenate([np.zeros(int(0.07 * SR)), pop(1100) * 0.8]); n = max(len(a), len(b))
    return np.pad(a, (0, n - len(a))) + np.pad(b, (0, n - len(b)))
def rise(d=0.6, f0=300, f1=900, amp=0.18):
    f = lambda t: f0 + (f1 - f0) * (t / d) ** 1.5
    return sine(f, d) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) * amp
def heartbeat(amp=0.5):
    one = thud(0.5)[:int(0.25 * SR)]; x = np.zeros(int(0.9 * SR)); x[:len(one)] += one; x[int(0.22 * SR):int(0.22 * SR) + len(one)] += one * 0.7
    return lp(x, 160) * amp * 2.5
def rewind(d=0.7):
    n = int(d * SR); x = rng.normal(0, 1, n); f = lambda t: 900 + 700 * np.sin(t * 40)
    return bp(x, 600, 3000) * 0.18 + sine(f, d) * 0.06 * env(n, 0.01, 0.5)
def step(): d = 0.08; return lp(rng.normal(0, 1, int(d * SR)), 500) * env(int(d * SR), 0.002, 0.02) * 0.5
def buzz(d=0.6): return np.sign(sine(110, d)) * env(int(d * SR), 0.01, 0.25) * 0.06
def type_clicks(d, rate=14):
    n = int(d * SR); out = np.zeros(n)
    for k in range(int(d * rate)):
        i = int(k / rate * SR + rng.uniform(0, 0.02) * SR); c = tick() * rng.uniform(0.4, 0.8)
        out[i:i + len(c)] += c[:max(0, n - i)]
    return out

def music(dur):
    """warm lo-fi pad + soft keys, 72 bpm, Fmaj7 - Em7 - Dm7 - Cmaj7"""
    n = int(dur * SR); out = np.zeros(n); bar = 60 / 72 * 4
    chords = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
    mid = lambda m: 440 * 2 ** ((m - 69) / 12)
    t_all = np.arange(n) / SR
    k = 0; tt = 0.0
    while tt < dur:
        ch = chords[k % 4]; i0 = int(tt * SR); L = int((bar + 1.5) * SR); i1 = min(n, i0 + L); m = i1 - i0
        t = np.arange(m) / SR
        pad = np.zeros(m)
        for note in ch:
            for det in (-0.12, 0.12):
                f = mid(note) * 2 ** (det / 12); pad += 2 * ((t * f) % 1) - 1
        pad = lp(pad, 900) * 0.05
        e = np.minimum(1, t / 0.8) * np.clip((bar + 1.5 - t) / 1.5, 0, 1)
        out[i0:i1] += pad * e
        # keys: arpeggio
        for j, note in enumerate(ch + [ch[2] + 12, ch[1] + 12]):
            s = int((tt + j * bar / 6) * SR)
            if s >= n: break
            d = 1.6; ln = min(int(d * SR), n - s); tk = np.arange(ln) / SR
            key = (np.sin(2 * np.pi * mid(note + 12) * tk) + 0.25 * np.sin(4 * np.pi * mid(note + 12) * tk)) * np.exp(-tk * 2.5) * np.minimum(1, tk / 0.004)
            out[s:s + ln] += key * 0.028
        # bass
        ln = min(int(bar * SR), n - i0); tb = np.arange(ln) / SR
        out[i0:i0 + ln] += np.sin(2 * np.pi * mid(ch[0] - 12) * tb) * np.exp(-tb * 0.9) * 0.07
        tt += bar; k += 1
    crackle = np.zeros(n); idx = rng.integers(0, n, int(dur * 6)); crackle[idx] = rng.uniform(-0.25, 0.25, len(idx))
    out += lp(crackle, 3000) * 0.12
    fade = np.ones(n); fi = int(1.2 * SR); fade[:fi] = np.linspace(0, 1, fi); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
    return out * fade

def build():
    import ep01
    T = ep01.T; END = ep01.END
    voice, sr = sf.read(f'{EP}/voice.wav'); assert sr == SR
    n = int((END + 0.2) * SR); sfx = np.zeros(n)
    def at(t, clip, g=1.0):
        i = int(t * SR); m = min(len(clip), n - i)
        if m > 0: sfx[i:i + m] += clip[:m] * g
    ta = T('looks')
    at(0.0, thud(0.45)); at(0.02, whoosh(0.5, 300, 1800, 0.25)); at(0.4, chime(1568, 0.08)); at(1.2, chime(1760, 0.06))
    at(ta - 0.05, whoosh(0.25, 800, 4000, 0.3)); at(ta + 0.35, pop(900)); at(ta + 0.1, pop(1300), 0.5)
    at(4.45, whoosh(0.3, 500, 2000, 0.15))
    at(T('once'), pop(700)); at(T('twice'), pop(820)); at(T('random') - 0.1, whoosh(0.2, 600, 1500, 0.12))
    at(T('overthinking'), type_clicks(0.7, 22) * 0.6)
    for w in ('every', 'single', 'glance'): at(T(w), pop(1000 + 150 * ('every', 'single', 'glance').index(w)), 0.6)
    at(11.0, pop(600)); at(T('judging'), pop(750), 0.8); at(T('bored'), pop(650), 0.8)
    at(14.6, whoosh(0.35, 400, 2200, 0.2)); at(T('psychology') + 0.4, whoosh(0.2, 1500, 4000, 0.12))
    at(T('opposite') - 0.2, whoosh(0.3, 1200, 300, 0.25)); at(T('opposite'), chime(1320, 0.2))
    at(17.7, whoosh(0.5, 300, 900, 0.1)); at(T('locks') - 0.25, rise(0.3, 600, 1200, 0.1)); at(T('locks'), lock())
    at(T('without') + 0.1, pop(1200), 0.6); at(T('without') + 0.8, pop(1100), 0.5)
    at(T('attentional') - 0.1, pop(640)); at(T('attentional') - 0.1, whoosh(0.25, 800, 2500, 0.12))
    at(24.6, whoosh(0.5, 2000, 300, 0.15))
    for i in range(4): at(T('face') + 0.15 + i * 0.2, tick(), 1.2)
    at(T('important') - 0.1, pop(880)); at(T('important'), chime(1175, 0.1))
    at(27.42, whoosh(0.35, 400, 2400, 0.2)); at(T('pupils') - 0.05, pop(600))
    for k in range(5): at(27.6 + k * 0.95, heartbeat(0.35 + 0.1 * k))
    at(T('bigger') - 0.1, rise(0.6, 300, 1000, 0.14)); at(T("can't"), buzz(0.9))
    at(32.17, rewind(0.75))
    at(34.73, whoosh(0.4, 300, 1500, 0.15)); at(T('caught') - 0.05, thud(0.35)); at(T('caught'), tick(), 2)
    at(T('exposed') - 0.06, whoosh(0.12, 2000, 400, 0.2)); at(T('exposed') + 0.14, thud(0.9))
    for w, k in (("don't", 0), ('what', 0), ('just', 0)):
        tt = T(w, k); at(tt - 0.05, pop(720)); at(tt, type_clicks(0.5, 18) * 0.5)
    at(T('just') + 0.4, chime(1760, 0.08))
    at(41.77, whoosh(0.35, 400, 2000, 0.18)); at(T('hide') - 0.4, pop(700))
    at(T('either') - 0.15, whoosh(0.4, 300, 3000, 0.25)); at(T('gaze') - 0.2, pop(800)); at(T('ignores') - 0.2, pop(760))
    at(47.22, whoosh(0.35, 400, 2000, 0.15)); at(T('away', 2), whoosh(0.18, 900, 4500, 0.3))
    at(T('protect') - 0.25, chime(988, 0.16)); at(T('protect') - 0.1, heartbeat(0.6))
    at(T('test') - 0.2, pop(680)); at(T("don't", 1), rise(0.5, 400, 700, 0.07))
    at(T('smile'), chime(1568, 0.08))
    for k in range(3): at(T('two') - 0.1 + k * 0.42, tick(), 2.0)
    at(T('two') + 0.8, chime(1320, 0.14))
    at(56.02, pop(640))
    for w in ('smiles', 'awkward', 'reason'): at(T(w), pop(980), 0.8); at(T(w) + 0.02, tick(), 1.5)
    ws = T('suddenly') + 0.1; we = T('talk') + 0.35; k = 0
    while ws + k * 0.3 < we: at(ws + k * 0.3, step()); k += 1
    at(T('answer'), chime(1320, 0.2)); at(T('answer') + 0.1, chime(1760, 0.1))
    at(61.25, pop(640)); at(T('friend'), tick(), 2); at(T('friend') + 0.55, whoosh(0.4, 600, 3500, 0.22))
    at(T('but', 2) - 0.1, pop(760)); at(T('but', 2), type_clicks(0.5, 18) * 0.5)
    at(64.4, whoosh(0.5, 300, 1200, 0.15)); at(T('sure') - 0.1, chime(1046, 0.22)); at(T('sure'), chime(1568, 0.12))
    at(T('comment') - 0.1, pop(700)); at(T('caught', 1) - 0.05, type_clicks(0.6, 16) * 0.7)
    at(T('caught', 1) + 0.75, whoosh(0.3, 800, 4000, 0.2))
    for i in range(5): at(T('caught', 1) + 0.85 + i * 0.28, pop(900 + i * 80), 0.6)
    sfx = hp(sfx, 60)
    mus = music(n / SR); mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]
    v = np.zeros(n); v[:min(n, len(voice))] = voice[:n]
    # duck music under voice
    envv = np.abs(v); k = int(0.2 * SR); sm = np.convolve(envv, np.ones(k) / k, 'same'); duck = 1 - 0.35 * np.clip(sm / (sm.max() * 0.25), 0, 1)
    mix_full = v + sfx * 0.55 + mus * duck * 0.55
    mix_nomusic = v + sfx * 0.55
    for name, m in (('mix', mix_full), ('mix_nomusic', mix_nomusic)):
        m = m / max(1.0, np.abs(m).max() / 0.95); sf.write(f'{EP}/{name}_pre.wav', m.astype(np.float32), SR)
    sf.write(f'{EP}/sfx_only.wav', (sfx * 0.55).astype(np.float32), SR); sf.write(f'{EP}/music_only.wav', (mus * 0.55).astype(np.float32), SR)
    print('audio ok', n / SR)

if __name__ == '__main__':
    build()
