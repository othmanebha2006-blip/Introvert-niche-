"""Ep19 sound design keyed to the BMW M timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep24 as A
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
    for p, k in [('Ram', 2), ('full', 1), ('everyday', 1), ('V6', 1), ('Hemi', 1), ('twin', 1), ('RHO', 1), ('desert', 1), ('540', 1),
                 ('twin', 2), ('SRT', 1), ('super', 1), ('supercharged', 1), ('777', 1), ('most', 1), ('Rumble', 1), ('street', 1),
                 ('fast', 1), ('Ram 2500', 1), ('heavy', 1), ('towing', 1), ('Power', 1), ('2500', 2), ('serious', 1), ('4500', 1),
                 ('5500', 1), ('chassis', 1), ('dump', 1), ('tow', 1), ('ProMaster', 1), ('big', 3), ('ProMaster City', 1), ('small', 1),
                 ('coming', 1), ('REV', 1), ('electric', 1), ('range', 1), ('gas', 1), ('Dakota', 1), ('midsize', 1), ('coming', 2),
                 ('2011', 1), ('Hemi', 2), ('efficiency', 1), ('Buyers', 1), ('hated', 1), ('boss', 1), ('screwed', 1),
                 ('Hemi', 4), ('back', 3), ('Symbol', 1), ('TRX', 2), ('SRT', 2), ('fastest', 1), ('most', 2), ('buy', 1)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph("Here's"), 0.5); add(thud(), ph('Hemi', 2) + 0.2, 0.5)
    add(rev(0.9, 60, 260), ph('supercharged'), 0.45); add(rev(0.9, 70, 280), ph('Hemi', 4), 0.45)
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
