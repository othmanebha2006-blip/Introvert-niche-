"""Procedural music + SFX + voice processing + final mix.
python3 tools/sound.py <episode_dir>  -> work/<ep>/mix.wav (44.1 kHz stereo, ~-14 LUFS)
Measured from the refs: hook = dark trap beat w/ heavy sub; 4.57 s boom + sub drone under the title;
story = continuous low drone bed (never silent) + spot SFX; ending = flash hit + sting.
SFX cues are keyed by shot id (see CUES); unknown ids just get the bed."""
import sys, os, json, math, subprocess, importlib.util
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 44100
rng = np.random.default_rng(11)


def T(sec): return np.arange(int(sec * SR)) / SR


def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))


def lp(x, fc):
    """2x one-pole low-pass"""
    from scipy.signal import lfilter
    a = math.exp(-2 * math.pi * fc / SR)
    return lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], x)).astype(np.float32)


def hp(x, fc):
    return x - lp(x, fc)


def bp(x, f1, f2): return hp(lp(x, f2), f1)


def noise(sec): return rng.standard_normal(int(sec * SR)).astype(np.float32)


def place(buf, x, t, gain=1.0, pan=0.0):
    s = int(t * SR)
    if s >= len(buf) or s + len(x) <= 0: return
    if s < 0: x = x[-s:]; s = 0
    e = min(len(buf), s + len(x)); x = x[:e - s] * gain
    l = math.cos((pan + 1) * math.pi / 4); r = math.sin((pan + 1) * math.pi / 4)
    buf[s:e, 0] += x * l * 1.41; buf[s:e, 1] += x * r * 1.41


def reverb_ir(sec=1.6, decay=0.45, bright=4000):
    n = int(sec * SR); ir = rng.standard_normal((n, 2)).astype(np.float32) * np.exp(-np.arange(n) / (decay * SR))[:, None]
    ir[:, 0] = lp(ir[:, 0], bright); ir[:, 1] = lp(ir[:, 1], bright)
    ir[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]
    return ir / np.sqrt((ir ** 2).sum(0, keepdims=True))


def convolve(x, ir):
    from scipy.signal import fftconvolve
    out = np.zeros((len(x) + len(ir) - 1, 2), np.float32)
    for c in range(2): out[:, c] = fftconvolve(x[:, c] if x.ndim == 2 else x, ir[:, c])
    return out[:len(x)]


# ---------------------------------------------------------------- instruments
def kick808(dur=0.9, f0=110, f1=42):
    t = T(dur); f = f1 + (f0 - f1) * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 3.2)
    x = np.tanh(x * 2.2) * 0.8
    x[:200] += noise(200 / SR) * np.linspace(0.4, 0, 200)
    return x


def hat(dur=0.05, bright=1.0):
    x = hp(noise(dur), 7000) * env_exp(int(dur * SR), 0.012) * bright; return x


def clap():
    x = bp(noise(0.25), 900, 4000) * env_exp(int(0.25 * SR), 0.05)
    for d in (0.008, 0.016): x[int(d * SR):] += x[:len(x) - int(d * SR)] * 0.5
    return x * 0.6


def stab(freqs, dur=0.6):
    t = T(dur); x = sum(np.sign(np.sin(2 * np.pi * f * t + i)) * 0.3 + np.sin(2 * np.pi * f * 2.01 * t) * 0.2 for i, f in enumerate(freqs))
    return lp(x * np.exp(-t * 4), 2200) * 0.5


def siren(dur):
    t = T(dur); f = 620 + 240 * np.sin(2 * np.pi * 0.9 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * t + 1))


def whoosh(dur=0.35, f1=600, f2=4000):
    n = int(dur * SR); x = noise(dur); e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return bp(x, f1, f2) * e


def riser(dur=1.2):
    t = T(dur); x = bp(noise(dur), 1500, 9000) * (t / dur) ** 2.5
    tone = np.sin(2 * np.pi * np.cumsum(200 + 1400 * (t / dur) ** 2) / SR) * (t / dur) ** 3 * 0.25
    return x * 0.6 + tone


def boom(dur=3.2):
    t = T(dur); f = 32 + 60 * np.exp(-t * 6)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.1)
    crack = lp(noise(dur), 3500) * np.exp(-t * 9) * 0.7
    return np.tanh((sub * 1.4 + crack) * 1.6) * 0.9


def drone(dur, root=55.0, bright=420, wob=0.07):
    t = T(dur)
    x = np.zeros_like(t)
    for k, (m, a) in enumerate(((1, 0.5), (1.5, 0.22), (2, 0.25), (2.38, 0.12), (3, 0.08))):
        for det in (-0.12, 0.13):
            f = root * m * (1 + det / 100)
            x += a * (2 * ((f * t + k * 0.3) % 1) - 1) * 0.5
    x = lp(x, bright) * (0.8 + 0.2 * np.sin(2 * np.pi * wob * t))
    air = lp(noise(dur), 900) * 0.05
    return (x + air).astype(np.float32)


def tick(): x = hp(noise(0.03), 2500) * env_exp(int(0.03 * SR), 0.004); return x * 0.9


def tock(): t = T(0.06); return (np.sin(2 * np.pi * 900 * t) * np.exp(-t * 90) + hp(noise(0.06), 1500) * np.exp(-t * 120) * 0.5) * 0.7


def bell(f=196, dur=4.0):
    t = T(dur); x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in ((0.5, 0.5, 0.6), (1, 1, 0.9), (1.19, 0.5, 1.2), (1.56, 0.4, 1.5), (2.0, 0.35, 1.8), (2.66, 0.25, 2.5), (3.0, 0.2, 3.0)))
    x[:300] += noise(300 / SR) * np.linspace(0.6, 0, 300)
    return x * 0.25


def knock_snd():
    t = T(0.18)
    body = np.sin(2 * np.pi * 150 * t) * np.exp(-t * 40) + np.sin(2 * np.pi * 330 * t) * np.exp(-t * 60) * 0.5
    click = bp(noise(0.18), 800, 5000) * np.exp(-t * 160)
    return (body + click * 0.9) * 0.8


def creak(dur=1.2, f0=260, f1=420):
    t = T(dur); f = f0 + (f1 - f0) * (t / dur) + 30 * np.sin(2 * np.pi * 7 * t) * rng.random()
    jitter = (rng.random(len(t)) < 0.02) * 1.0
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.04 * np.sin(2 * np.pi * 31 * t))) / SR
    x = (2 * ((ph / (2 * np.pi)) % 1) - 1)
    x = bp(x, 300, 2600) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 3 * t))) * np.sin(np.linspace(0, np.pi, len(t)))
    return x * 0.35


def puff(dur=0.45): return bp(noise(dur), 200, 1800) * np.sin(np.linspace(0, np.pi, int(dur * SR))) ** 1.5 * 0.6


def strike(dur=0.35):
    x = bp(noise(dur), 1800, 8000) * env_exp(int(dur * SR), 0.12)
    x *= (0.5 + 0.5 * (rng.random(len(x)) > 0.6)); return x * 0.6


def ignite(dur=0.8):
    t = T(dur); x = bp(noise(dur), 300, 3500) * (1 - np.exp(-t * 30)) * np.exp(-t * 3.0); return x * 0.8


def whisper_snd(dur=1.4):
    t = T(dur); x = bp(noise(dur), 1800, 6500)
    am = np.clip(np.sin(2 * np.pi * 4.2 * t) + 0.3 * np.sin(2 * np.pi * 9 * t), 0, None)
    return x * am * np.sin(np.linspace(0, np.pi, len(t))) * 0.5


def heartbeat(n=3, bpm=72):
    per = 60 / bpm; out = np.zeros(int(n * per * SR) + SR)
    for i in range(n):
        for d, a in ((0, 1.0), (0.22, 0.7)):
            t = T(0.25); b = np.sin(2 * np.pi * 52 * t) * np.exp(-t * 18) * a
            s = int((i * per + d) * SR); out[s:s + len(b)] += b
    return np.tanh(out * 1.5) * 0.9


def step():
    t = T(0.3); return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 22) + lp(noise(0.3), 600) * np.exp(-t * 30) * 0.4) * 0.8


def stinger(dur=2.5):
    t = T(dur); fs = (110, 116.5, 155.6, 233.1, 246.9)
    x = sum(np.sin(2 * np.pi * f * t + rng.random()) for f in fs) / len(fs)
    x = x * np.exp(-t * 1.0) * (1 - np.exp(-t * 60))
    hit = lp(noise(dur), 2000) * np.exp(-t * 12) * 0.5
    return (x + hit) * 0.9


def reverse_swell(dur=1.0):
    x = bp(noise(dur), 400, 7000) * np.linspace(0, 1, int(dur * SR)) ** 3; return x * 0.7


def salt_hiss(dur=1.0): return hp(noise(dur), 3000) * (0.4 + 0.6 * rng.random(int(dur * SR))) * np.sin(np.linspace(0, np.pi, int(dur * SR))) * 0.35


def birds(dur=1.2):
    out = np.zeros(int(dur * SR))
    for i in range(5):
        t = T(0.12); f = 3200 + 1200 * np.sin(np.linspace(0, np.pi, len(t))) + rng.random() * 600
        c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, len(t))) * 0.25
        s = int(rng.uniform(0, dur - 0.15) * SR); out[s:s + len(c)] += c
    return out


# ---------------------------------------------------------------- cue sheet (shot id -> list of (offset_s or 'end', fn, gain, pan))
def CUES(sid, dur):
    c = []
    if sid.startswith('clock'):
        for i in range(int(dur / 0.5) + 1): c.append((i * 0.5, tick if i % 2 == 0 else tock, 0.35, 0.3))
        if sid == 'clock_1200': c.append((0.35, lambda: bell(130.8, 4.5), 0.9, 0.0))
        if sid == 'clock_333': c.append((0.2, stinger, 0.35, 0))
    elif sid == 'ext_house': c.append((0, lambda: lp(noise(dur + 1), 500) * 0.25, 0.8, 0))
    elif sid == 'write_name': c.append((0.1, lambda: bp(noise(1.6), 2000, 7000) * (rng.random(int(1.6 * SR)) > 0.4) * 0.15, 0.7, 0.2))
    elif sid == 'blood_drop': c.append((0.45, lambda: (np.sin(2 * np.pi * np.cumsum(np.linspace(1200, 500, 4000)) / SR) * env_exp(4000, 0.02)), 0.5, 0))
    elif sid == 'paper_door': c.append((0.2, lambda: bp(noise(0.3), 1500, 6000) * env_exp(int(0.3 * SR), 0.08), 0.5, -0.2))
    elif sid == 'candle_floor': c.append((0.0, ignite, 0.5, 0))
    elif sid == 'knock':
        for i in range(22): c.append((0.05 + i * (dur - 0.15) / 22, knock_snd, 0.75, -0.1))
    elif sid == 'door_open': c += [(0.0, lambda: creak(1.3), 0.9, -0.2), (0.0, lambda: lp(noise(2.0), 700) * np.linspace(0, 0.6, int(2.0 * SR)), 0.7, 0)]
    elif sid == 'blow_out': c.append((dur * 0.45, puff, 0.9, 0))
    elif sid == 'relight': c += [(0.05, strike, 0.9, 0.1), (dur * 0.4, ignite, 0.9, 0.1)]
    elif sid == 'doorway_dark': c += [(0.0, lambda: creak(1.6, 400, 230), 0.8, -0.3), (dur * 0.9, lambda: kick808(1.2, 70, 35), 0.5, 0)]
    elif sid == 'hall_walk' or sid == 'mm_circle_low' or sid == 'mm_circle_top':
        for i in range(int(dur / 0.55) + 1): c.append((0.1 + i * 0.55, step, 0.5, 0.2 * (-1) ** i))
    elif sid == 'breath': c.append((0.1, lambda: bp(noise(1.2), 300, 3000) * np.sin(np.linspace(0, np.pi, int(1.2 * SR))) * 0.5, 0.6, 0))
    elif sid == 'whisper': c += [(0.05, lambda: whisper_snd(1.8), 0.9, 0.85), (0.0, reverse_swell, 0.3, 0)]
    elif sid == 'flicker': c.append((0, lambda: lp(noise(dur), 400) * (rng.random(int(dur * SR)) > 0.5) * 0.4, 0.6, 0))
    elif sid == 'dies': c += [(0.15, puff, 0.6, 0), (0.25, lambda: kick808(1.5, 60, 30), 0.6, 0)]
    elif sid == 'dark_face': c.append((0, lambda: heartbeat(3, 96), 0.7, 0))
    elif sid in ('hands_match', 'match_fail'):
        c += [(0.15, strike, 0.8, 0.1), (0.6, strike, 0.8, 0.1)]
    elif sid == 'match_lit': c.append((0.0, ignite, 1.0, 0.1))
    elif sid == 'hall_mm': c.append((0.0, lambda: drone(3.0, 41.2, 300) * np.linspace(0, 1, int(3 * SR)), 0.5, 0))
    elif sid == 'mm_full': c.append((0.0, lambda: reverse_swell(1.2), 0.4, 0))
    elif sid == 'mm_face': c.append((0.0, stinger, 0.9, 0))
    elif sid == 'face_scared': c.append((0, lambda: heartbeat(2, 110), 0.7, 0))
    elif sid == 'salt_pour': c.append((0.0, lambda: salt_hiss(1.1), 0.9, 0.2))
    elif sid == 'morning': c.append((0.1, birds, 0.5, 0.4))
    elif sid == 'paper_new': c.append((dur - 1.0, reverse_swell, 0.7, 0))
    elif sid == 'ending': c += [(0.0, boom, 0.9, 0), (0.0, stinger, 0.6, 0)]
    return c


# ---------------------------------------------------------------- music-bed dynamics (shot id -> (from, to) as fraction of the shot, level)
# Refs drop the bed out around scares and in the "relief" beat; a constant bed sounds flat.
DIPS = {'dies': (0.25, 1.0, 0.06), 'dark_face': (0.0, 1.0, 0.1), 'mm_full': (0.7, 1.0, 0.08),
        'clock_333': (0.0, 0.5, 0.2), 'hall_empty': (0.0, 1.0, 0.25), 'morning': (0.0, 1.0, 0.3),
        'face_relief': (0.0, 1.0, 0.35), 'door_morning': (0.0, 1.0, 0.45), 'paper_cross': (0.55, 1.0, 0.2),
        'match_fail': (0.0, 1.0, 0.4), 'whisper': (0.0, 0.8, 0.3)}


def bed_envelope(tl, N, ramp=0.12):
    g = np.ones(N, np.float32)
    for s in tl['shots']:
        if s['id'] not in DIPS: continue
        a, b, lev = DIPS[s['id']]; d = s['t1'] - s['t0']
        i0 = int((s['t0'] + a * d) * SR); i1 = int((s['t0'] + b * d) * SR); g[i0:i1] = np.minimum(g[i0:i1], lev)
    if tl.get('end_flash'):
        i0 = int((tl['end_flash'] - 0.4) * SR); i1 = int(tl['end_flash'] * SR); g[i0:i1] = 0.0
    k = int(ramp * SR); w = np.ones(k) / k
    return np.convolve(g, w, 'same').astype(np.float32)


def load_script(ep):
    spec = importlib.util.spec_from_file_location('script', os.path.join(ep, 'script.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def main(ep):
    name = os.path.basename(ep.rstrip('/')); wk = os.path.join(ROOT, 'work', name)
    tl = json.load(open(os.path.join(wk, 'timeline.json'))); total = tl['total']
    if tl.get('voice') == 'track':          # finished soundtrack from tools/align.py: it already has music + SFX
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(wk, 'track.wav'), '-af', 'loudnorm=I=-15:TP=-1.0:LRA=11',
                        '-ar', '44100', '-ac', '2', os.path.join(wk, 'mix.wav')], check=True)
        print('mix = track.wav (loudness -15 LUFS)'); return
    N = int(total * SR) + SR
    mus = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)
    flash = tl['title_flash']; story = tl['story_start']; endf = tl.get('end_flash') or total
    # ---------------- hook beat (140 bpm, half-time feel), 0 .. flash
    bpm = 140; beat = 60 / bpm
    for i in range(int(flash / (beat / 2)) + 1):
        tt = i * beat / 2
        if tt >= flash - 0.05: break
        if i % 8 in (0, 3, 6): place(mus, kick808(), tt, 0.95)
        if i % 8 == 4: place(mus, clap(), tt, 0.55)
        place(mus, hat(0.04, 1.0 if i % 2 else 0.6), tt, 0.25, 0.3)
        if i % 2: place(mus, hat(0.03, 0.5), tt + beat / 4, 0.18, -0.3)
    for i, tt in enumerate(np.arange(0, flash - 0.3, beat * 2)):
        place(mus, stab((110, 130.8, 155.6) if i % 2 == 0 else (103.8, 123.5, 155.6), 0.9), tt, 0.45)
    place(mus, siren(flash), 0, 0.35)
    # whooshes as tubes pass (cubic ease-out, 10.5 tubes, land at 4.03 s)
    land = 4.03; n_tr = 10.5
    prev = 0
    for k in range(1, 400):
        tt = k / 400 * land; e = 1 - (1 - tt / land) ** 3.2; passed = int(e * n_tr)
        if passed > prev: place(sfx, whoosh(0.22 + 0.25 * tt / land, 500, 5000), tt, 0.35 * (0.5 + tt / land), 0.6); prev = passed
    place(sfx, knock_snd(), land, 0.9); place(sfx, kick808(0.6, 90, 40), land, 0.6)    # mechanical lock-in
    place(sfx, riser(1.2), flash - 1.2, 0.55)
    # ---------------- title: boom + sub drone
    place(sfx, boom(), flash, 1.0)
    place(sfx, stinger(3.0), flash, 0.45)
    td = drone(story - flash + 1.0, 36.7, 260) * 0.9
    place(mus, td * np.minimum(1, np.linspace(0, 6, len(td))), flash, 0.9)
    # ---------------- story bed
    bed = drone(endf - story + 0.5, 55.0, 380)
    fade = np.minimum(1, np.minimum(np.arange(len(bed)) / (0.4 * SR), (len(bed) - np.arange(len(bed))) / (0.3 * SR)))
    place(mus, bed * fade, story - 0.1, 0.24)
    # a second, higher layer that swells in the second half
    sw = drone(endf - story, 82.4, 800, 0.11) * np.linspace(0, 1, int((endf - story) * SR)) ** 2
    place(mus, sw, story, 0.16)
    # spot SFX per shot
    for s in tl['shots']:
        d = s['t1'] - s['t0']
        for off, fn, g, pan in CUES(s['id'], d):
            place(sfx, fn().astype(np.float32), s['t0'] + off, g, pan)
    # ending: flash hit already in 'ending' cue; reverse swell into flash
    if tl.get('end_flash'):
        place(sfx, reverse_swell(1.2), tl['end_flash'] - 1.2, 0.6)
        tail = drone(total - tl['end_flash'] + 0.5, 32.7, 250)
        place(mus, tail, tl['end_flash'], 0.7)
    # ---------------- voice chain (ffmpeg): EQ + compression + small room
    vin = os.path.join(wk, 'voice.wav'); vout = os.path.join(wk, 'voice_fx.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vin, '-af',
                    'highpass=f=60,lowshelf=g=3:f=140,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=320:t=q:w=1.5:g=-2,'
                    'acompressor=threshold=-20dB:ratio=3.5:attack=5:release=120:makeup=3,aresample=44100', '-ac', '2', vout], check=True)
    v, _ = sf.read(vout, dtype='float32')
    vb = np.zeros((N, 2), np.float32); vb[:min(N, len(v))] = v[:N]
    vr = convolve(vb, reverb_ir(0.9, 0.18, 5000)) * 0.12
    voice = vb + vr
    # sidechain-ish duck of music under voice
    envv = np.convolve(np.abs(vb[:, 0]), np.ones(2205) / 2205, 'same')
    duck = 1 - 0.5 * np.clip(envv / 0.05, 0, 1)
    benv = bed_envelope(tl, N); si = int(story * SR) - int(0.1 * SR)
    duck[si:] *= benv[si:]                       # bed dynamics only after the title
    sfx_r = sfx + convolve(sfx, reverb_ir(1.8, 0.5, 5000)) * 0.25
    mix = voice * 1.0 + mus * duck[:, None] * 0.55 + sfx_r * 0.6
    mix = mix[:int(total * SR)]
    pre = os.path.join(wk, 'mix_pre.wav'); sf.write(pre, mix / max(1e-6, np.abs(mix).max()) * 0.9, SR)
    out = os.path.join(wk, 'mix.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', 'loudnorm=I=-15:TP=-1.0:LRA=11', '-ar', '44100', out], check=True)
    print('wrote', out)


if __name__ == '__main__':
    main(sys.argv[1])
