"""Original, fully synthesised sound kit for the "Where do you wake up this time?" style.
No samples and no audio from the reference videos: numpy + scipy only.

* 48 kHz. Every function returns float32 stereo, shape (n, 2).
* Every sound comes out at its MIX LEVEL (gain 1.0 = right level against a voice whose speech RMS is
  about -19 dBFS / peaks -2 dBFS). So: place(track, sound, t) and go. Change gain by a few dB at most.
* `seed` gives variations: use another seed for every repeat (3 knocks = 3 seeds).
Run `python3 sfx.py out_dir` to render every sound plus a demo hook.
"""
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve

SR = 48000
NOTE = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11)


# ---------------------------------------------------------------- helpers
def db(x): return 10 ** (x / 20)
def _t(d): return np.arange(int(round(d * SR))) / SR
def _rng(s): return np.random.default_rng(s)
def _filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return _filt(x, 'lowpass', f, o)
def hp(x, f, o=2): return _filt(x, 'highpass', f, o)
def bp(x, a, b, o=2): return _filt(x, 'bandpass', [a, b], o)
def note(name, octave): return 440 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)

def _fade(x, a=.002, r=.01):
    x = np.array(x, float); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e = np.ones(len(x)); e[:na] *= np.linspace(0, 1, na) ** 2
    e[-nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
    return x * (e[:, None] if x.ndim == 2 else e)

def _st(x, width=0., seed=0):
    """mono -> stereo, width by a short decorrelated side signal (mono-safe)."""
    if x.ndim == 2: return x
    if width <= 0: return np.stack([x, x], 1)
    k = _rng(seed + 991).standard_normal(len(_t(.018))) * np.exp(-_t(.018) * 180)
    k /= np.sqrt((k ** 2).sum()); s = hp(fftconvolve(x, k)[:len(x)], 150) * width
    return np.stack([x + s, x - s], 1)

def _peak(x, dbfs): return (x * db(dbfs) / (np.abs(x).max() + 1e-12)).astype(np.float32)
def _rms(x, dbfs, a=0, b=None):
    s = x[int(a * SR):None if b is None else int(b * SR)]
    return (x * db(dbfs) / (np.sqrt((s.mean(1) ** 2).mean()) + 1e-12)).astype(np.float32)

def reverb(x, sec=1.2, mix=.25, dark=3500, pre=.012, seed=5, tail=True):
    """Synthetic noise-tail reverb, stereo."""
    x = _st(np.asarray(x, float)); r = _rng(seed); t = _t(sec); out = []
    for c in range(2):
        h = lp(r.standard_normal(len(t)), dark) * np.exp(-6.9 * t / sec); h[:int(pre * SR)] = 0
        out.append(fftconvolve(x[:, c], h / np.sqrt((h ** 2).sum())))
    w = np.stack(out, 1); d = np.zeros_like(w); d[:len(x)] = x
    y = d * (1 - mix) + w * mix
    return y if tail else y[:len(x)]

def _air(n, cut, rng, tilt=-.55):
    """noise whose low-pass opens over time: cut(v) in Hz for v = 0..1. RMS about 1 when fully open."""
    W = 2048; H = W // 4; w = np.hanning(W); out = np.zeros(n + 2 * W); f = np.fft.rfftfreq(W, 1 / SR); z = rng.standard_normal(n + 2 * W)
    for a in range(0, n + W, H):
        c = cut(min(1, a / n)); g = np.maximum(f, 200) ** tilt * 200 ** -tilt / (1 + (f / c) ** 4) * (f > 120)
        out[a:a + W] += np.fft.irfft(np.fft.rfft(z[a:a + W] * w) * g) * w
    return out[W // 2:W // 2 + n] / (out.std() + 1e-9)

def _chirp(f0, f1, tau, d, decay):
    """sine falling f0->f1 (time constant tau) with exponential decay (time constant decay)."""
    t = _t(d); f = f1 + (f0 - f1) * np.exp(-t / tau)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay)

def _slow(n, rate, rng):
    """smooth random curve, about -1..1, `rate` knots per second."""
    k = max(4, int(n / SR * rate) + 4); y = rng.uniform(-1, 1, k)
    x = np.linspace(0, k - 1.001, n); i = x.astype(int); u = x - i; u = u * u * (3 - 2 * u)
    return y[i] * (1 - u) + y[np.minimum(i + 1, k - 1)] * u


# ---------------------------------------------------------------- hook
def tick_times(dur=3.33):
    """Constant-deceleration wheel: ~30 ticks/s at the start, two lonely ticks at the end.
    Rotate the globe with ease-out p = 1-(1-t/T)**2, T = .945*dur, and it matches."""
    T = .945 * dur; N = 30 * T / 2
    n = np.arange(1, int(N) + 1); t = T * (1 - np.sqrt(1 - n / N))
    t = t[t < dur * .885]
    return np.concatenate([[.01], t, [dur]]) if len(t) else np.array([.01, dur])

def globe_spin(dur=3.33, seed=1):
    """Prize-wheel ratchet: dry clicks (wood/plastic, rings near 1.35 and 2.55 kHz) that slow down."""
    r = _rng(seed); out = np.zeros(int((dur + .12) * SR))
    for i, t0 in enumerate(tick_times(dur)):
        t = _t(.055); det = 1 + .006 * r.standard_normal()
        ring = (np.sin(2 * np.pi * 1350 * det * t) * np.exp(-t / .0075)
                + .55 * np.sin(2 * np.pi * 2550 * det * t + .4) * np.exp(-t / .006)
                + .30 * np.sin(2 * np.pi * 690 * det * t) * np.exp(-t / .010))
        nz = lp(hp(r.standard_normal(len(t)), 900), 11000) * np.exp(-t / .0028)
        c = _fade(ring + .85 * nz, .0004, .01) * (1 + .1 * r.standard_normal())
        a = int(t0 * SR); m = min(len(c), len(out) - a); out[a:a + m] += c[:m]
    return _peak(_st(out, .12, seed), -14.5)

def hook_drone(dur=4.2, key='A', seed=2):
    """Quiet sub hum (root octave 1) that breathes every ~1.35 s, under the globe."""
    f = note(key, 1); t = _t(dur); r = _rng(seed)
    am = .72 + .28 * np.sin(2 * np.pi * t / 1.35 - 1.2)
    x = np.sin(2 * np.pi * f * t) * am + .05 * np.sin(2 * np.pi * 2 * f * t) + .11 * np.sin(2 * np.pi * 2.99 * f * t) * am
    x += .05 * np.sin(2 * np.pi * 4.02 * f * t) + .02 * lp(r.standard_normal(len(t)), 900)
    return _rms(_st(_fade(x, .03, .02), .1, seed), -20.5)

def riser(dur=1.35, key='A', seed=3):
    """Soft air + three tones sliding up; stops dead. Leave ~0.18 s of TRUE silence after it."""
    t = _t(dur); u = t / dur; r = _rng(seed); y = np.stack([_air(len(t), lambda v: 350 * 2 ** (5.2 * v), r) for _ in range(2)], 1)
    y *= (u ** 1.3)[:, None]
    f = note(key, 3); tn = np.zeros(len(t))
    for m, a in ((1, .9), (1.335, .5), (1.90, .35), (3.17, .2)):
        ph = 2 * np.pi * np.cumsum(f * .94 * m * 2 ** (u ** 2 * 5 / 12)) / SR; tn += a * np.sin(ph)
    y = y * .62 + (tn * u ** 1.6 * .5)[:, None]
    return _peak(_fade(y, .02, .018), -14)

def knife_drop(seed=4):
    """Short falling steel 'shing' into air. OPTIONAL: the reference has no knife sound of its own."""
    d = .34; t = _t(d); r = _rng(seed); u = t / d
    air = np.zeros(len(t)); n = r.standard_normal(len(t))
    for lo, hi, c in ((2500, 6500, .3), (1200, 2600, .55), (500, 1200, .8)):
        air += bp(n, lo, hi) * np.exp(-((u - c) / .2) ** 2)
    st = sum(a * np.sin(2 * np.pi * f * (1 - .05 * u) * t) for f, a in ((2130, .5), (3370, .35), (4890, .16)))
    x = air + .28 * st * np.exp(-t / .10)
    return _peak(reverb(_fade(x, .015, .06), .5, .18, 5000, seed=seed), -17)

def stab_impact(key='A', dur=3.0, tail=True, seed=6):
    """The big hit: thunk + sub drop + dark bowed cluster that rings under the title.
    Transient on sample 0, flash frame goes on the same frame. Also used for the final sting."""
    r = _rng(seed); t = _t(dur); f = note(key, 1); n = len(t)
    thunk = np.zeros(n); k = _chirp(210, 62, .022, .30, .07); thunk[:len(k)] += k
    nz = r.standard_normal(n)
    crack = lp(hp(nz, 250), 2600) * np.exp(-t / .05) * .5 + lp(hp(nz, 2600), 9500) * np.exp(-t / .16) * .24
    sub = _chirp(78, 40, .09, dur, .42) + .30 * np.sin(2 * np.pi * f * t) * np.exp(-t / 1.6) + .30 * np.sin(4 * np.pi * f * t) * np.exp(-t / .5)
    if not tail: 
        x = 1.0 * sub * np.exp(-t / .35) + thunk + crack
        return _peak(reverb(_fade(np.tanh(1.1 * x), .001, .2), 1.2, .2, 2200, seed=seed), -4)
    cl = _strings(dur, [3 * f * 1.01, 4 * f * 1.06, 6 * f * .95, 8.4 * f, 12 * f * 1.06, 16.9 * f], r, slide=-.9, bright=9000, soft=2600)
    rumble = lp(r.standard_normal((n, 2)), 260) * np.exp(-t / .55)[:, None]
    x = _st(.80 * sub + .9 * thunk + .8 * crack, .15, seed) + 1.05 * cl * (np.exp(-t / 1.9) * (1 - .25 * np.exp(-t / .1)))[:, None] + 1.0 * rumble
    x = reverb(x, 1.9, .22, 3200, seed=seed, tail=False)
    return _peak(_fade(np.tanh(.9 * x), .0008, .35), -2.5)

def title_pop(kind='country', seed=7):
    """Tiny optional pop for text (country name / orange place name). Reference uses none: keep it low."""
    f0, f1 = (300, 620) if kind == 'country' else (420, 860)
    t = _t(.09); f = f0 + (f1 - f0) * (1 - np.exp(-t / .018))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .020)
    x += .12 * lp(hp(_rng(seed).standard_normal(len(t)), 800), 5000) * np.exp(-t / .004)
    return _peak(_st(_fade(x, .001, .02)), -17)


# ---------------------------------------------------------------- beds
def _strings(dur, freqs, r, slide=1., bright=5000, soft=1500):
    """Bowed-string-like cluster: detuned saw partial stacks with slow independent slides (semitones)."""
    n = int(round(dur * SR)); t = np.arange(n) / SR; out = np.zeros((n, 2)); u = t / dur
    for j, f in enumerate(freqs):
        for v in range(2):
            sem = slide * u * (1 if j % 2 else .6) + .22 * _slow(n, .5, r) + .05 * np.sin(2 * np.pi * r.uniform(4.6, 5.6) * t + r.uniform(0, 6)) + r.uniform(-.07, .07)
            ph = 2 * np.pi * np.cumsum(f * 2 ** (sem / 12)) / SR + r.uniform(0, 6)
            x = np.zeros(n)
            for h in range(1, 13):
                if f * h > bright: break
                x += np.sin(h * ph + r.uniform(0, 6)) / h ** 1.25 / (1 + (f * h / soft) ** 1.3)
            x *= .8 + .2 * _slow(n, 1.5, r); p = r.uniform(.15, .85)
            out += np.stack([x * np.sqrt(1 - p), x * np.sqrt(p)], 1) * (f / 200) ** -.45
    return out / np.sqrt(len(freqs) * 2)

def drone_bed(dur, key='A', build=True, lift_db=11, end_swell=1.5, seed=8):
    """Dark-episode bed: sub note that moves every ~6 s + sliding string cluster. Dry on top, no beat.
    build=True: flat for the first half, then climbs `lift_db` to the end with an air swell in the last
    `end_swell` s, then STOPS DEAD (place its end just before the twist line)."""
    r = _rng(seed); n = int(round(dur * SR)); t = np.arange(n) / SR; root = note(key, 1)
    seq = [0, -2, 2, 1, -3, 4, -1, 3, 5]; L = 6.0
    sem = np.zeros(n); sub = np.zeros(n)
    idx = np.minimum((t / L).astype(int), 10 ** 6); sem = np.array(seq)[idx % len(seq)].astype(float)
    k = int(.5 * SR); ker = np.hanning(k); ker /= ker.sum()
    sem = np.convolve(np.pad(sem, k, mode='edge'), ker, 'same')[k:-k]
    fs = root * 2 ** (sem / 12); fs = np.where(fs < 42, fs * 1.0, fs)
    ph = 2 * np.pi * np.cumsum(fs) / SR; am = .8 + .2 * _slow(n, .9, r)
    sub = (np.sin(ph) + .22 * np.sin(2 * ph) + .10 * np.sin(3 * ph)) * am
    cl = np.zeros((n, 2)); ov = 1.2; i = 0; a = 0.
    base = np.array([2.99, 4.24, 5.70, 8.05, 9.5])
    while a < dur:
        d = min(L + ov, dur - a)
        if d < .1: break
        shift = 2 ** (seq[(i * 2 + 1) % len(seq)] / 12) * (1 + .045 * i * (dur > 20))
        seg = _strings(d, root * base * shift, r, slide=(-1) ** i * r.uniform(.8, 2.2))
        e = np.ones(len(seg)); q = min(int(ov * SR), len(seg) // 2)
        if a > 0: e[:q] = np.sin(np.linspace(0, np.pi / 2, q))
        if a + d < dur - 1e-6: e[-q:] = np.cos(np.linspace(0, np.pi / 2, q))
        p = int(a * SR); m = min(len(seg), n - p); cl[p:p + m] += (seg * e[:, None])[:m]; a += L; i += 1
    air = lp(hp(r.standard_normal((n, 2)), 150), 1400) * .10
    x = _st(sub * 1.0) + 1.25 * cl + air; x = reverb(x, 1.6, .25, 2600, seed=seed, tail=False)
    x = _rms(x, -26.)
    if build:
        g = np.clip((t / dur - .45) / .55, 0, 1); x = x * db(lift_db * g ** 1.2)[:, None]
        s = min(end_swell, dur); u = np.clip((t - (dur - s)) / s, 0, 1)
        sw = r.standard_normal((n, 2)); sw = lp(hp(sw, 200), 3000) * .055 + lp(hp(sw, 3000), 9000) * .035
        x = x + sw * (u ** 2)[:, None]
    return _fade(x, .4, .03).astype(np.float32)

def comic_bed(dur, bpm=112, key='F', seed=9):
    """Sunny lounge loop for the comic episodes: four on the floor soft kick, off-beat shaker, jazzy
    electric-piano chords, round bass. Own progression (I maj7 - VI m7 - II m7 - V9)."""
    r = _rng(seed); n = int(round(dur * SR)); beat = 60 / bpm; out = np.zeros((n + SR, 2)); k0 = 48 + NOTE[key]
    if k0 > 55: k0 -= 12
    def put(x, t0, g=1.):
        a = int(t0 * SR)
        if a >= n: return
        x = _st(np.asarray(x)); m = min(len(x), len(out) - a); out[a:a + m] += x[:m] * g
    def ep(m, d):
        t = _t(d + .15); f = 440 * 2 ** ((m - 69) / 12); e = np.exp(-t / .55) * np.clip((d + .15 - t) / .12, 0, 1)
        return _fade((np.sin(2 * np.pi * f * t + (.35 + 1.5 * np.exp(-t / .22)) * np.sin(2 * np.pi * f * t)) + .22 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / .2) + .10 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .08)) * e, .004, .01)
    def bass(m, d):
        t = _t(d); f = 440 * 2 ** ((m - 69) / 12)
        return _fade((np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t) + .10 * np.sin(6 * np.pi * f * t)) * np.exp(-t / .5), .006, .04)
    prog = [(0, [4, 7, 11, 14]), (-3, [0, 4, 7, 12]), (2, [5, 9, 12, 16]), (-5, [2, 5, 9, 11])]
    mel = [[(0, 16), (1.5, 19), (2.5, 14)], [(.5, 12), (2, 16), (3.5, 14)], [(0, 17), (1.5, 21), (3, 19)], [(1, 14), (2.5, 11), (3.5, 14)]]
    kick = _chirp(150, 48, .028, .22, .075)
    for b in range(int(dur / beat / 4) + 1):
        T0 = b * 4 * beat; root, ch = prog[b % 4]
        for q in range(4):
            put(kick, T0 + q * beat, .55)
            for s8, g in ((.5, 1.), (.25, .28), (.75, .4)):
                t = _t(.05); put(_st(hp(r.standard_normal(len(t)), 3500) * np.exp(-t / .016), .3, b * 4 + q), T0 + (q + s8) * beat, .20 * g)
        for s8, d in ((.5, .35), (1.5, .3), (2.5, .35), (3.25, .5)):
            for m in ch: put(_st(ep(k0 + m, d * beat * 1.6), .35, m), T0 + s8 * beat, .062)
        t = _t(4 * beat); pad = sum(np.sin(2 * np.pi * 440 * 2 ** ((k0 + m - 69) / 12) * t * c) + .3 * np.sin(4 * np.pi * 440 * 2 ** ((k0 + m - 69) / 12) * t * c) for m in ch for c in (.9985, 1.0015))
        put(_st(_fade(pad, .06, .08), .5, b), T0, .016)
        for s8, m in ((0, root), (1.5, root + 7), (2, root), (3.5, root + (7 if root < 0 else -5))):
            put(bass(k0 - 12 + m, beat * .9), T0 + s8 * beat, .30)
        for s8, m in mel[b % 4]: put(_st(ep(k0 + 12 + m - 12, beat), .4, m), T0 + s8 * beat, .085)
    x = reverb(lp(out[:n], 11000), .7, .10, 5000, seed=seed, tail=False)
    return _fade(_rms(x, -19.5), .004, .012)

def room_tone(dur, seed=10):
    """Nearly inaudible air for the 'dry' lines, avoids digital black under speech."""
    x = bp(_rng(seed).standard_normal((int(round(dur * SR)), 2)), 120, 1500); return _rms(_fade(x, .05, .05), -58)


# ---------------------------------------------------------------- story SFX
def knock(kind='door', seed=11):
    """One knock (door) / gunshot-through-door (shot, 3 in 0.5 s) / rod or shovel in earth (ground)."""
    f0, f1, tau, dec, nd, lp_f, lev = dict(door=(185, 92, .030, .055, .010, 9000, -6), shot=(190, 72, .035, .075, .035, 9500, -5),
                                          ground=(260, 150, .040, .060, .022, 5500, -8.5))[kind]
    r = _rng(seed); v = 1 + .05 * r.uniform(-1, 1); x = _chirp(f0 * v, f1 * v, tau, .32, dec); t = _t(.32)
    nz = r.standard_normal(len(t))
    x += lp(hp(nz, 1800), lp_f) * np.exp(-t / nd) * (.42 if kind == 'shot' else .30) + bp(nz, 300, 900) * np.exp(-t / .018) * .45
    return _peak(reverb(_fade(x, .0006, .05), .35, .10, 3000, seed=seed), lev)

def chime(notes=(('E', 7), ('A', 7)), seed=12):
    """Comic 'ka-ching' twinkle: bright pings 70 ms apart, soft. Any two/three high notes of the bed key."""
    out = np.zeros(int(1.1 * SR))
    for i, (nm, o) in enumerate(notes):
        f = note(nm, o - 0); t = _t(.9); x = (np.sin(2 * np.pi * f * t) + .12 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / .03)) * np.exp(-t / .16)
        a = int(i * .075 * SR); out[a:a + len(x)] += _fade(x, .0015, .05)[:len(out) - a] * (.75 if i == 0 else 1)
    return _peak(_st(lp(out, 12000), .1, seed), -20)

def door_creak(dur=.55, seed=13):
    """Door handle squeak: thin wobbling tone 600->800 Hz with harmonics."""
    t = _t(dur); u = t / dur; r = _rng(seed)
    f = 590 + 190 * u + 38 * np.sin(2 * np.pi * 9.5 * t) + 14 * _slow(len(t), 14, r); ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(h * ph) / h ** 1.1 for h in range(1, 8)); x *= .55 + .45 * np.abs(np.sin(2 * np.pi * 19 * t))
    return _peak(reverb(_fade(lp(x, 4500), .03, .08), .5, .15, seed=seed), -21)

def heartbeat(dur, bpm=62, seed=14):
    """Lub-dub pulse. Sub plus a little 110 Hz so phones still hear it."""
    out = np.zeros(int(round(dur * SR)) + SR); a = 0.
    while a < dur:
        for off, g, f in ((0, 1, 95), (.27, .65, 80)):
            x = _chirp(f * 1.5, 52, .03, .28, .075) * g; x = np.tanh(1.8 * x) * .6 + .15 * _chirp(180, 110, .02, .28, .04) * g
            i = int((a + off) * SR)
            if i < dur * SR: out[i:i + len(x)] += _fade(x, .003, .05)
        a += 60 / bpm
    return _peak(_st(lp(out[:int(round(dur * SR))], 900)), -13)

def pulse(dur, rate=2.0, key='A', seed=15):
    """Muted ticking bass pulse for tension, one soft note per beat."""
    out = np.zeros(int(round(dur * SR)) + SR); f = note(key, 1)
    for i in range(int(dur * rate)):
        t = _t(.3); x = (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t)) * np.exp(-t / .09)
        a = int(i / rate * SR); out[a:a + len(x)] += _fade(x, .004, .05)
    return _peak(_st(out[:int(round(dur * SR))]), -16)

def whoosh(dur=.35, up=False, seed=16):
    """Soft air pass for a cut or push-in."""
    t = _t(dur); u = t / dur; n = _rng(seed).standard_normal((len(t), 2)); y = np.zeros_like(n); B = (250, 500, 1000, 2000, 4000, 7500)
    for i in range(5):
        c = .5 + (.18 if up else -.18) * (i - 2) / 2; y += bp(n, B[i], B[i + 1], 1) * (np.exp(-((u - c) / .17) ** 2) * .8 ** i)[:, None]
    return _peak(_fade(y, .02, .05), -19)

def paper(dur=.4, seed=17):
    """Letter / photo / envelope: crinkle grains."""
    r = _rng(seed); n = len(_t(dur)); g = np.zeros(n); k = r.integers(0, n, int(170 * dur)); g[k] = r.standard_normal(len(k)) * r.uniform(.2, 1, len(k))
    e = np.exp(-_t(.004) * 900) ; x = fftconvolve(g, e * _rng(seed + 1).standard_normal(len(e)))[:n]
    x = bp(x, 1200, 7000) + .10 * bp(r.standard_normal(n), 900, 5000) * (.5 + .5 * _slow(n, 25, r)); u = _t(dur)[:n] / dur
    return _peak(_st(_fade(x * np.sin(np.pi * u) ** .6, .01, .05), .2, seed), -22)

def cloth(dur=.3, seed=18):
    """Sleeve / sheet / hug rustle: dull version of paper."""
    r = _rng(seed); n = len(_t(dur)); u = np.arange(n) / n
    x = bp(r.standard_normal(n), 250, 2200, 1) * (.45 + .55 * np.abs(_slow(n, 18, r))) * np.sin(np.pi * u) ** 1.2
    return _peak(_st(_fade(x, .01, .05), .2, seed), -23)

def low_growl(dur=1.4, seed=19):
    """Animal / monster presence, felt more than heard."""
    r = _rng(seed); t = _t(dur); n = len(t); u = t / dur; f = 58 * (1 + .12 * np.sin(np.pi * u) + .05 * _slow(n, 9, r)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(h * ph + r.uniform(0, 6)) / h ** .7 for h in range(1, 16)); x *= .5 + .5 * np.sin(2 * np.pi * np.cumsum(24 + 5 * _slow(n, 5, r)) / SR)
    x = bp(x, 180, 420, 1) + .7 * lp(x, 160) + .4 * bp(x, 650, 950, 1) + .5 * bp(r.standard_normal(n), 150, 700) * (.4 + .3 * _slow(n, 20, r))
    return _peak(reverb(_fade(np.tanh(1.2 * x) * np.sin(np.pi * u ** .8) ** .8, .05, .2), .8, .15, 1500, seed=seed), -12)

def footsteps(n=4, gap=.5, surface='wood', stop=True, seed=20):
    """n heel-toe steps. stop=True: last step is a bit heavier, then nothing (great before a door shot)."""
    out = np.zeros((int((n * gap + .5) * SR), 2)); r = _rng(seed)
    for i in range(n):
        g = (.7 + .1 * i / n + (.2 if stop and i == n - 1 else 0)) * r.uniform(.92, 1.08); t = _t(.2); f = {'wood': 130, 'stone': 170, 'earth': 100}[surface]
        x = _chirp(f * 1.3, f * .62, .02, .2, .035) + .25 * bp(r.standard_normal(len(t)), 400, {'wood': 1800, 'stone': 4500, 'earth': 1200}[surface]) * np.exp(-t / .012)
        toe = np.zeros(len(t)); m = int(.075 * SR); toe[m:] = .35 * x[:-m]; x = _fade(x + toe, .001, .04) * g
        a = int((i * gap + r.uniform(-.012, .012) * (i > 0)) * SR); out[a:a + len(x)] += _st(x, .1, i)
    return _peak(reverb(out, .6, .15, 2200, seed=seed, tail=False), -15)

def water_ambience(dur, kind='sea', seed=21):
    """kind: sea (slow swells) | rain | wind."""
    r = _rng(seed); n = int(round(dur * SR)); w = r.standard_normal((n, 2)); s = _slow(n, .28, r)[:, None]
    if kind == 'sea': x = bp(w, 180, 900, 1) * (.55 + .45 * s) + .35 * bp(w, 900, 4500, 1) * np.clip(s, 0, 1) ** 1.5
    elif kind == 'rain':
        g = np.zeros((n, 2)); k = r.integers(0, n, int(320 * dur)); g[k, r.integers(0, 2, len(k))] = r.uniform(.3, 1, len(k))
        x = .30 * bp(w, 900, 6500, 1) + 3 * bp(g, 1800, 6000)
    else: x = bp(w, 160, 420, 1) * (.6 + .4 * s) + .5 * bp(w, 420, 1100, 1) * np.clip(s + .2, 0, 1)
    return _rms(_fade(x, min(.6, dur / 3), min(.6, dur / 3)), -36)


# ---------------------------------------------------------------- mixing
def place(track, x, t, gain_db=0.):
    """Add sound x into stereo track at t seconds (in place)."""
    a = int(round(t * SR)); s = max(0, -a); a = max(0, a); m = min(len(x) - s, len(track) - a)
    if m > 0: track[a:a + m] += x[s:s + m] * db(gain_db)
    return track

def duck(bed, voice, depth_db=3., attack=.03, release=.25):
    """Gentle ducking: bed down `depth_db` while the voice (mono) speaks."""
    n = len(bed); v = np.zeros(n); v[:min(n, len(voice))] = np.abs(voice[:n]); h = SR // 200
    m = v[:n // h * h].reshape(-1, h).max(1) > db(-38); g = np.zeros(len(m)); c = 0.
    for i, on in enumerate(m): c += ((1. if on else 0.) - c) * (1 - np.exp(-.005 / (attack if on else release))); g[i] = c
    g = np.interp(np.arange(n), np.arange(len(g)) * h, g) if len(g) else np.zeros(n)
    return bed * db(-depth_db * g)[:, None]

def limit(x, ceiling_db=-1.5, look=.004, rel=.08):
    """Look-ahead limiter on a 4x oversampled detector (true-peak safe)."""
    from scipy.signal import resample_poly
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    c = db(ceiling_db); up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1); p = up[:len(x) * 4].reshape(-1, 4).max(1)
    g = np.minimum(1, c / np.maximum(p, 1e-9)); k = int(look * SR) * 2 + 1
    g = minimum_filter1d(g, k); L = max(1, int(rel * SR / 4)); g = np.minimum(minimum_filter1d(g, L), g)
    g = uniform_filter1d(g, k)
    return (x * g[:, None]).astype(np.float32)

def hook(key='A', comic=False, dur=7.2):
    """Complete 7.2 s hook without voice. 0-3.33 ticks, 4.20-4.39 silence, hit at 4.40 (frame 132)."""
    tr = np.zeros((int(dur * SR), 2)); place(tr, hook_drone(4.2, key), 0); place(tr, globe_spin(3.33), 0); place(tr, riser(1.35, key), 2.85)
    if comic: place(tr, comic_bed(dur - 4.4), 4.4)
    else: place(tr, stab_impact(key, 2.8), 4.4)
    return tr.astype(np.float32)


if __name__ == '__main__':
    import sys, os, soundfile as sf
    out = sys.argv[1] if len(sys.argv) > 1 else 'sfx_out'; os.makedirs(out, exist_ok=True)
    R = dict(globe_spin=globe_spin(), hook_drone=hook_drone(), riser=riser(), knife_drop=knife_drop(), stab_impact=stab_impact(), stab_short=stab_impact(tail=False, dur=1.2),
             title_pop=title_pop(), drone_bed=drone_bed(30), comic_bed=comic_bed(17), room_tone=room_tone(2), knock_door=knock('door'), knock_shot=knock('shot'), knock_ground=knock('ground'),
             chime=chime(), door_creak=door_creak(), heartbeat=heartbeat(5), pulse=pulse(4), whoosh=whoosh(), paper=paper(), cloth=cloth(), low_growl=low_growl(), footsteps=footsteps(),
             sea=water_ambience(6), rain=water_ambience(6, 'rain'), wind=water_ambience(6, 'wind'), hook_dark=hook(), hook_comic=hook(comic=True))
    for k, x in R.items():
        assert np.isfinite(x).all() and np.abs(x).max() < .999, k
        sf.write(f'{out}/{k}.wav', x, SR, subtype='PCM_24')
        S = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
        print(f'{k:13s} {len(x)/SR:6.2f}s peak {20*np.log10(np.abs(x).max()):6.1f} rms {20*np.log10(x.std()+1e-12):6.1f}  2.5-5k share {10*np.log10(S[(f>2500)&(f<5000)].sum()/S.sum()+1e-12):6.1f} dB  >8k {10*np.log10(S[f>8000].sum()/S.sum()+1e-12):6.1f} dB')
