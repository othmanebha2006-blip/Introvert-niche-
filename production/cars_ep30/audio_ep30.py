"""Ep30 sound design keyed to the Ford SUVs timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep30 as A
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
    add(whoosh(0.5), ph('Every'), 0.45)
    for i in range(len(A.GRID_KEYS)):
        add(pop(700 + 40 * i), A.T_SHRINK() + 0.04 + i * 0.05, 0.2)        # grid cars arriving
    for p, k in [('small', 1), ('huge', 1), ('names', 1), ('where', 1), ('The Bronco Sport', 1), ('small one', 1), ('bones', 1),
                 ('Escape', 1), ('compact', 1), ('daily', 1), ('The Explorer', 1), ('midsize', 1), ('three', 1), ('best', 1),
                 ('American', 1), ('The Expedition', 1), ('biggest', 1), ('Max', 1), ('longer', 1), ('cargo', 1), ('Then the Bronco', 1),
                 ('untamed', 1), ('first one', 1), ('1966', 1), ('1996', 1), ('chase', 1), ('came back', 1), ('2021', 1), ('trims', 1),
                 ('Big Bend', 1), ('Outer Banks', 1), ('Badlands', 1), ('real', 1), ('national', 1), ('Texas', 1), ('North Carolina', 1),
                 ('rocky', 1), ('South Dakota', 1), ('Wildtrak', 1), ('high', 1), ('Bronco Raptor', 1), ('desert', 1),
                 ('On the Explorer', 1), ('ST', 1), ('fast', 1), ('Ford Performance', 1), ('Timberline', 1), ('off', 2), ('The Edge', 1),
                 ('Mustang Mach-E', 1), ('electric', 1), ('borrowed', 1), ('Bronco Outer Banks', 1), ('wild horse', 2), ('comfy', 1),
                 ('North Carolina', 2)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('died'), 0.5); add(thud(), ph('gone'), 0.5)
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
