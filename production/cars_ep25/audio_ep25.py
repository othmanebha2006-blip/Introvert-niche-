"""Ep19 sound design keyed to the BMW M timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep25 as A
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
    for i in range(len(A.HOOK_BADGES)):
        add(pop(700 + 140 * i), A.HOOK_T0 + i * A.HOOK_GAP, 0.4)          # hook badges
    for p, k in [('Volvo', 2), ('Latin', 1), ('I', 1), ('ball', 1), ('iron', 1), ('symbol', 1), ('code', 1), ('X C', 1), ('Cross', 1),
                 ('engine', 1), ('E X', 1), ('fully', 1), ('size', 1), ('40', 1), ('small', 1), ('midsize', 1), ('big', 1), ('XC40', 1),
                 ('EX40', 1), ('same', 1), ('gas', 1), ('electric', 2), ('twins', 1), ('badge', 1), ('B5', 1), ('B6', 1), ('mild', 1),
                 ('bigger', 1), ('more', 1), ('T8', 1), ('plug', 1), ('charge', 1), ('Recharge', 1), ('trims', 1), ('Core', 1), ('base', 1),
                 ('more', 2), ('fully', 2), ('Dark', 1), ('Bright', 1), ('black', 1), ('chrome', 1), ('Black Edition', 1), ('paint', 1),
                 ('badges', 1), ('Cross', 2), ('rugged', 1), ('ground', 1), ('wagons', 1), ('famous', 1), ('America', 1), ('only', 1),
                 ('sedans', 1), ('wagons', 2), ('all', 1), ('XC90', 1), ('B6', 2), ('Ultra', 2), ('Dark', 2), ('big', 2), ('mild', 2),
                 ('fully', 3), ('black', 5)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph("here's"), 0.5); add(thud(), ph('dropped'), 0.45); add(thud(), ph('gone'), 0.5)
    add(rev(0.9, 70, 280), ph('engine'), 0.4); add(rev(0.9, 60, 260), ph('B6', 1), 0.35)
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
