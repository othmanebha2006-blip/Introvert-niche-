"""Ep2 sound design (same palette as ep1 v2) keyed to the AMG timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep10 as A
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
        add(pop(700 + 140 * i), ph('Land', 1) + i * 0.26, 0.4)          # hook badges, on the word 'Land'
    add(whoosh(0.4), ph('Land Rover', 2), 0.4)
    for p, k in [("isn't", 1), ('three', 1), ('Range Rover', 1), ('Defender', 1), ('Discovery', 1), ('flagship', 1), ('Sport', 1),
                 ('sportier', 1), ('middle', 1), ('secret', 1), ('1969', 1), ('hide', 1), ('velare', 1), ('to veil', 1),
                 ('90', 1), ('110', 1), ('130', 1), ('wheelbase', 1), ('three doors', 1), ('five doors', 1), ('longer back', 1),
                 ('eight seats', 1), ('seven seat', 1), ('family car', 1), ('Sport', 2), ('back', 2), ('petrol', 1), ('diesel', 1),
                 ('plug in', 1), ('the power', 1), ('S E', 1), ('H S E', 1), ('Autobiography', 1), ('S V', 1), ('special', 1),
                 ('Freelander', 1), ('separate', 1), ('electric', 1), ('Chinese', 1), ('Chery', 1), ('sporty Range', 1),
                 ('plug in', 2), ('power level', 1), ('fully loaded', 1)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('nothing'), 0.5); add(thud(), ph('Then the badge'), 0.45)
    add(rev(0.8), ph('sportier'), 0.45); add(rev(0.9, 60, 300), ph('the power'), 0.45); add(rev(0.9, 80, 340), ph('power level'), 0.5)
    add(zap(), ph('electric'), 0.35)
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
