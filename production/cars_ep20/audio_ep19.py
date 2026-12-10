"""Ep19 sound design keyed to the BMW M timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep19 as A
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
        add(pop(700 + 140 * i), ph('BMW', 1) + i * 0.22, 0.4)          # hook badges
    for p, k in [('M stands', 1), ('Motorsport', 1), ('racing', 1), ('1972', 1), ('badge', 1), ('M1', 1), ('supercar', 1), ('1978', 1),
                 ('V12', 1), ('legendary', 1), ('McLaren', 1), ('M plus', 1), ('plus', 1), ('number', 1), ('full', 1), ('The M2', 1), ('small', 1),
                 ('best', 1), ('The M3', 1), ('saloon', 1), ('the M4', 1), ('coupe', 2), ('convertible', 1), ('Touring', 1), ('estate', 1),
                 ('The M5', 1), ('plug', 1), ('hybrid', 1), ('The X5', 1), ('X6', 1), ('V8', 1), ('super', 1), ('The M8', 1), ('X3 M and', 1), ('X4', 1),
                 ('The XM', 1), ('only', 1), ('without', 1), ('Competition', 1), ('more power', 1), ('New M', 1), ('standard', 1), ('C S', 1),
                 ('lighter', 1), ('faster', 1), ('Performance', 1), ('M 340', 1), ('X3 M50', 1), ('fast', 1), ('not', 1), ('And M Sport', 1), ('trim', 1),
                 ('The next', 1), ('electric', 1), ('four motors', 1), ('every wheel', 1), ('petrol', 1), ('So an', 1), ('x Drive', 1), ('smallest', 1),
                 ('four wheel', 1), ('first time', 1)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('gone'), 0.5); add(thud(), ph('killing'), 0.45); add(thud(), ph("Here's"), 0.5); add(thud(), ph('most'), 0.4)
    add(rev(0.9, 70, 300), ph('V12'), 0.45); add(rev(0.9, 80, 340), ph('V8'), 0.45); add(rev(0.9, 80, 340), ph('faster'), 0.4)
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
