"""Ep2 sound design (same palette as ep1 v2) keyed to the Toyota trucks timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep14 as A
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
    for i in range(3):
        add(pop(700 + 140 * i), ph('Toyota', 1) + i * 0.22, 0.4)          # hook badges, on the word 'Toyota'
    for p, k in [('Tacoma', 1), ('midsize', 1), ('best selling', 1), ('two decades', 1), ('Tundra', 1), ('full size', 1), ('Texas', 1),
                 ('trims', 1), ('S R', 1), ('S R', 2), ('comfort', 1), ('features', 1), ('T R D means', 1), ('R', 3), ('D', 1),
                 ('Toyota', 3), ('Racing', 1), ('Development', 1), ('performance', 1), ('T R D Sport', 1), ('street look', 1),
                 ('T R D Off', 1), ('off road', 2), ('T R D Pre', 1), ('two wheel drive', 1), ('T R D Pro', 1), ('top', 1),
                 ('Trailhunter', 1), ('overlanding', 1), ('camping', 1), ('Limited', 1), ('Platinum', 1), ('luxury', 1), ('Capstone', 1),
                 ('i FORCE', 1), ('turbo', 1), ('i FORCE', 2), ('1794', 1), ('random', 1), ('San Antonio', 1), ('old ranch', 1),
                 ('1794', 2), ('oldest', 1), ('Spanish settler', 1), ('New Spain', 1), ('western', 1), ('Tundra', 3), ('1794', 3),
                 ('i FORCE', 3), ('Texas ranch', 1)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('top luxury'), 0.45); add(thud(), ph("Here's"), 0.5)
    add(rev(0.9, 70, 320), ph('desert racer'), 0.5); add(rev(0.9, 80, 340), ph('T R D Pro'), 0.45)
    add(zap(), ph('hybrid', 1), 0.35); add(zap(), ph('hybrid engine'), 0.35)
    add(ding(), ph('And if you'), 0.4)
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
