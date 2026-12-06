"""Ep2 sound design (same palette as ep1 v2) keyed to the Chevy Silverado timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep15 as A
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
        add(pop(700 + 140 * i), ph('Chevy', 1) + i * 0.22, 0.4)          # hook badges, on the word 'Chevy'
    for p, k in [('1500', 1), ('2500', 1), ('3500', 1), ('half ton', 1), ('towing', 1), ('hauling', 1), ('trims', 1), ('W T means', 1),
                 ('Work', 1), ('Truck', 1), ('basic', 1), ('Custom', 1), ('body color', 1), ('L T is', 1), ('mid level', 1), ('most people', 1),
                 ('R S T', 1), ('an L T', 1), ('street look', 1), ('L T Z', 1), ('leather', 1), ('luxury', 1), ('High Country', 1),
                 ('ones', 1), ('off road', 1), ('Trail Boss', 1), ('two inch', 1), ('off road', 2), ('tires', 1), ('Custom', 2),
                 ('L T Trail', 1), ('Z R 2', 1), ('factory', 1), ('roader', 1), ('Z71', 1), ('package', 1), ('option code', 1),
                 ('Turbo Max', 1), ('four cylinder', 1), ('Duramax', 1), ('diesel', 1), ('Silverado started', 1), ('1975', 1),
                 ('trim level', 1), ('1999', 1), ('GMC', 1), ('same truck', 1), ('different badge', 1), ('Mexico', 1), ('fancier', 1),
                 ('Cheyenne', 1), ('1500', 2), ('L T Trail', 2), ('Duramax', 2), ('everyday', 2), ('mid level', 2), ('lifted', 1)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('top luxury'), 0.45); add(thud(), ph("Here's"), 0.5); add(thud(), ph('fanciest'), 0.4)
    add(rev(0.9, 70, 300), ph('heavy duty', 2), 0.45); add(rev(0.9, 80, 340), ph('Z R 2'), 0.45)
    add(rev(0.8, 70, 260), ph('diesel', 1), 0.45); add(rev(0.8, 70, 260), ph('diesel engine'), 0.4)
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
