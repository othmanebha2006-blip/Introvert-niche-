"""Ep18 sound design keyed to the Kia names timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep18 as A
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
    for i in range(2):
        add(pop(700 + 140 * i), ph('Kia', 1) + i * 0.22, 0.4)          # hook badges, on the word 'Kia'
    for p, k in [('Kia', 2), ('rising', 1), ('Asia', 1), ('Ki', 1), ('rise', 1), ('A stands', 1), ('Asia', 2), ('And no', 1), ('K', 1),
                 ('confused', 1), ('people', 1), ('month', 1), ('googled', 1), ('K', 2), ('car', 1), ('dealers', 1), ('web', 1),
                 ('what', 1), ('car', 2), ('models', 1), ('K4', 1), ('K5', 1), ('sedans', 1), ('Seltos', 1), ('Sportage', 1), ('small', 1),
                 ('Sorento', 1), ('midsize', 1), ('Sorrento', 1), ('Italy', 1), ('Telluride', 1), ('three row', 1), ('ski', 1), ('Colorado', 1),
                 ('Carnival', 1), ('minivan', 1), ('multi', 1), ('E V means', 1), ('electric', 1), ('E V 6', 1), ('E V 9', 1), ('trims', 1),
                 ('L X', 1), ('base', 1), ('S adds', 1), ('more features', 1), ('E X adds', 1), ('comfort', 1), ('S X is', 1), ('fully', 1),
                 ('and S X', 1), ('X Line', 1), ('rugged', 1), ('all wheel', 1), ('X Pro adds', 1), ('tires', 1), ('off', 1), ('towing', 1),
                 ('G T Line', 1), ('looks', 1), ('only', 1), ('while G T', 1), ('actually', 1), ('sporty', 2), ('The Telluride is', 1),
                 ('built', 1), ('Georgia', 1), ('2020', 1), ('World', 1), ('Year', 1), ('first', 1), ('Korean', 1), ('Super', 1), ('ad', 1),
                 ('small', 2), ('Georgia', 2), ('So a', 1), ('Telluride', 3), ('X Pro is', 1), ('biggest', 1), ('fully', 2), ('off', 2)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('N', 1) + 0.1, 0.5); add(thud(), ph('top'), 0.45); add(thud(), ph("Here's"), 0.5)
    add(rev(0.9, 70, 300), ph('actually'), 0.45); add(rev(0.9, 80, 340), ph('off', 2), 0.4)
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
