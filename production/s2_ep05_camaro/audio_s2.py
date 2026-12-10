"""Style 2 ep5 sound design keyed to the Chevrolet Camaro generations timeline."""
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
    add(thud(), ph('Camaro', 1) + 0.15, 0.4)
    for i in range(7):
        add(pop(700 + 60 * i), ph('generation') + 0.04 + i * 0.05, 0.3)   # generation grid fills
    add(whoosh(0.5), ph('1967', 1) - 0.05, 0.4)
    for p, k in [('1967', 1), ('original', 1), ('answer', 1), ('Mustang', 1), ('1970', 1), ('longer', 1), ('lower', 1), ('lasted', 1), ('1981', 1),
                 ('1982', 1), ('four', 1), ('cylinder', 1), ('IROC', 1), ('1985', 1), ('performance', 1), ('1993', 1), ('1998', 1), ('LS1', 1),
                 ('V8', 1), ('gap', 1), ('Production', 1), ('ended', 1), ('2002', 1), ('seven', 1), ('no', 1), ('2010', 1), ('retro', 1),
                 ('1969', 1), ('movie', 1), ('star', 1), ('Bumblebee', 1), ('Z L 1', 1), ('supercharged', 1), ('V8', 2), ('2016', 1),
                 ('200', 1), ('lighter', 1), ('same', 1), ('Cadillac', 1), ('Z L 1', 2), ('2017', 1), ('Camaro', 3), ('ended', 2), ('2024', 1),
                 ('Challenger', 1), ('died', 1), ('Mustang', 2), ('alone', 1), ('name', 1), ('joke', 1), ('Ford', 1), ('small', 1),
                 ('vicious', 1), ('animal', 1), ('eats', 1), ('Mustangs', 1), ('1967', 2), ('original', 2), ('Mustang', 3), ('2017', 2),
                 ('same', 3)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('Then the gap'), 0.5); add(thud(), ph("Here's"), 0.5); add(thud(), ph('The Camaro ended'), 0.5)
    add(screech(), ph('ended', 1), 0.35); add(screech(), ph('died'), 0.35)
    add(rev(0.9, 80, 340), ph('IROC'), 0.4); add(rev(0.9, 80, 340), ph('305'), 0.4); add(rev(0.9, 80, 340), ph('580'), 0.4)
    add(rev(0.9, 80, 340), ph('650', 1), 0.4); add(rev(0.9, 80, 340), ph('650', 2), 0.4)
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
