"""Ep2 sound design (same palette as ep1 v2) keyed to the AMG timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep11 as A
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
    for i in range(4):
        add(pop(700 + 140 * i), ph('AMG', 1) + i * 0.22, 0.4)          # hook badges, on the word 'AMG'
    add(whoosh(0.4), ph('AMG is'), 0.4)
    for p, k in [('A M G', 1), ('M', 1), ('G', 1), ('Aufrecht', 1), ('Melcher', 1), ('founders', 1), ('Grossaspach', 1), ('village', 1),
                 ('35', 1), ('four cylinder', 1), ('43', 1), ('45', 1), ('A45', 1), ('four cylinders', 1), ('53', 1), ('six cylinder', 1),
                 ('63', 1), ('V8', 1), ('engine size', 1), ('6.3', 1), ('V8', 2), ('1960s', 1), ('300', 1), ('4', 1), ('S', 2),
                 ('E Performance', 1), ('plug in', 1), ('Fourmatic', 1), ('one man', 1), ('one engine', 1), ('plaque', 1), ('AMG Line', 1),
                 ('Bigger wheels', 1), ('sportier bumpers', 1), ('Black Series', 1), ('track focused', 1), ('V8', 3), ('hybrid', 2),
                 ('Fans', 1), ('confirmed', 1), ('six cylinders', 1), ('C63', 2), ('S', 3), ('E Performance', 2), ('midsize', 1),
                 ('top number', 1), ('plug in', 2)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('top dog'), 0.45); add(thud(), ph('no extra'), 0.45); add(thud(), ph('hated'), 0.5); add(thud(), ph('twist'), 0.5)
    add(rev(0.8), ph('fast'), 0.45); add(rev(0.9, 60, 300), ph('more power'), 0.45); add(rev(1.0, 70, 360), ph('extreme'), 0.55)
    add(screech(), ph('Black Series'), 0.4); add(rev(0.9, 80, 340), ph('extra power'), 0.5)
    add(zap(), ph('plug in', 1), 0.35); add(zap(), ph('plug in', 2), 0.35)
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
