"""Ep32 sound design keyed to the Rolls-Royce timeline."""
import os, wave, subprocess
import numpy as np
import compose as C
import compose_ep32 as A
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
    for p, k in [('Rolls-Royce is', 1), ('two men', 1), ('Charles', 1), ('sold', 1), ('Henry', 1), ('built', 1), ('almost', 1), ('ghost', 1), ('quiet', 1), ('started', 1), ('1907', 1), ('Silver Ghost', 1), ('best', 1), ('The Phantom', 1), ('biggest', 1), ('expensive', 1), ('around', 1), ('The Ghost', 1), ('smaller', 1), ('Black Badge', 1), ('darker', 1), ('powerful', 1), ('The Wraith', 1), ('fast coupe', 1), ('warns', 1), ('the Dawn', 1), ('convertible', 1), ('first light', 1), ('Both', 1), ('Then the Cullinan', 1), ('SUV', 1), ('diamond', 1), ('crown', 1), ('The Spectre', 1), ('electric', 1), ('haunts', 1), ('The lady', 1), ('Spirit', 1), ('hood', 1), ('back doors', 1), ('open', 1), ('coach', 1), ('The Boat Tail', 1), ('one of one', 1), ('twenty', 1), ('most expensive new', 1), ('Cullinan Black Badge', 1), ('diamond SUV', 1), ('dark', 1)]:
        add(pop(760 + (hash(p) % 5) * 90), ph(p, k), 0.3)
    add(thud(), ph('gone'), 0.5)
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
