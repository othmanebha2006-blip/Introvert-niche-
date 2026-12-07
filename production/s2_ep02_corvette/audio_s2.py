"""Style 2 ep1 sound design keyed to the Chevrolet Corvette generations timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_s2 as A
from compose2 import SEGS
from audio import SR, whoosh, pop, thud, ding, music
from audio2 import rev, screech, zap

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    A.build()
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'voiceover.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    voice = np.frombuffer(raw, np.float32).astype(np.float64)
    dur = C.END + 0.3; n = int(dur * SR)
    v = np.zeros(n); v[:min(n, len(voice))] = voice[:n]
    sfx = np.zeros(n)

    def add(snd, t, g=1.0):
        a = int(t * SR)
        if 0 <= a < n:
            m = min(n - a, len(snd)); sfx[a:a + m] += snd[:m] * g
    ph = A.ph
    for s in SEGS:
        if s['enter'] == 'left':
            add(whoosh(0.5), s['t_in'] - 0.05, 0.45)
        add(whoosh(0.4), s['t_out'] - 0.02, 0.35)
        for ts_, _ in s.get('swaps', []):
            add(thud(), ts_, 0.5); add(rev(0.6, 70, 280), ts_, 0.45)
    add(whoosh(0.6), ph('Every') + 0.05, 0.5)                 # hero slides in
    add(thud(), ph('Corvette', 1) + 0.15, 0.4)
    for i in range(8):
        add(pop(700 + 90 * i), ph('explained') + 0.08 + i * 0.1, 0.3)   # generation grid fills
    add(whoosh(0.5), ph('minute'), 0.4)
    for p, k in [('C1', 1), ('1953', 1), ('American', 1), ('fibreglass', 1), ('300', 1), ('hand', 1), ('six cylinder', 1), ('V8', 1),
                 ('1955', 1), ('C2', 1), ('1963', 1), ('Sting Ray', 1), ('split', 1), ('one year', 1), ('C3', 1), ('shark', 1), ('1968', 1),
                 ('1982', 1), ('weak', 1), ('Emissions', 1), ('seventies', 1), ('C4', 1), ('1984', 1), ('digital', 1), ('Z R 1', 1),
                 ('1990', 1), ('Lotus', 1), ('C5', 1), ('1997', 1), ('5.7', 1), ('gearbox', 1), ('rear', 2), ('C6', 1), ('2005', 1),
                 ('Z O 6', 1), ('2006', 1), ('7.0', 1), ('Z R 1', 2), ('2009', 1), ('C7', 1), ('2014', 1), ('Stingray', 1), ('Z R 1', 3),
                 ('2019', 1), ('C8', 1), ('2020', 1), ('67', 1), ('behind', 1), ('dual clutch', 1), ('manual', 1), ('C3', 2),
                 ('shark', 2), ('V8', 4), ('C8', 2), ('supercar', 1)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('Then the icon'), 0.45); add(thud(), ph('Then the weak'), 0.45); add(thud(), ph("Here's"), 0.5)
    for p in ['375', '505', '638', '755']:
        add(rev(0.9, 70, 300), ph(p), 0.4)
    add(rev(0.9, 80, 340), ph('the engine'), 0.45)
    # ---- house sound rule (Nov 2026): continuous bass-heavy bed ~12 dB under the voice, light ducking,
    #      sound effects soft and short so the voice always leads
    mus = music(dur)
    k = int(SR * 0.004)
    low = np.convolve(mus, np.ones(k) / k, 'same')          # crude low-pass for extra bass weight
    mus = mus + 1.2 * low
    frame = SR // 50
    m_env = np.array([np.sqrt(np.mean(v[i:i + frame] ** 2)) for i in range(0, n, frame)])
    voiced = 20 * np.log10(m_env + 1e-6) > -38
    vad = np.convolve(voiced.astype(float), np.ones(10) / 10, 'same')
    duck = np.repeat(1 - 0.25 * vad, frame)[:n]
    vv = v / (np.abs(v).max() + 1e-9) * 0.9
    v_rms = np.sqrt(np.mean(vv[np.repeat(voiced, frame)[:n]] ** 2))
    m_rms = np.sqrt(np.mean(mus ** 2)) + 1e-9
    mus = mus / m_rms * v_rms * 10 ** (-12 / 20) * duck
    mus = mus * 0.0   # rule (28 Nov 2026): no background music - voice + sound effects only
    s_peak = np.abs(sfx).max() + 1e-9
    sfx = sfx / s_peak * 0.12   # original effects, volume lowered (user, 27 Nov 2026)
    mix = vv + sfx + mus
    mix = mix / max(1.0, np.abs(mix).max() / 0.98)
    st = np.stack([mix + mus * 0.15, mix - mus * 0.15], 1)
    with wave.open(os.path.join(HERE, 'build', 'mix.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    print('mix written')


if __name__ == '__main__':
    main()
