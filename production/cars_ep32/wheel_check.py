"""Wheel spin check + fix (rule: wheels must roll straight and smooth).

For each wheel the spinning patch is rotated by several angles; if the rotation centre is right, the rim's
outer ring looks the same at every angle. 'wobble' = mean pixel change in that ring (lower = smoother).
If the wobble is high, the centre is searched on a 1-px grid to minimise it, and meta.json is updated.

usage: python3 wheel_check.py [--fix] KEY [KEY ...]
"""
import sys, os, json
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
META = os.path.join(HERE, 'build', 'svg', 'meta.json')
ANGLES = (23, 47, 71, 113)


def wobble(g, cx, cy, r):
    """Angular non-uniformity of the tyre + rim-lip band (0.55r..1.0r): the tyre and the rim edge are circles,
    so around the true hub every ring of that band has ~one colour. Lower = better centred."""
    n_a, n_r = 180, 24
    ang = np.linspace(0, 2 * np.pi, n_a, endpoint=False)
    rad = np.linspace(0.55 * r, 0.98 * r, n_r)
    xs = cx + rad[:, None] * np.cos(ang)[None, :]
    ys = cy + rad[:, None] * np.sin(ang)[None, :]
    ok = (xs >= 0) & (ys >= 0) & (xs < g.shape[1] - 1) & (ys < g.shape[0] - 1)
    if not ok.all():
        return 1e9
    v = g[ys.astype(int), xs.astype(int)]
    lower = np.sin(ang) < 0.6            # ignore the bottom of the tyre (flat contact / shadow)
    return float(v[:, lower].std(axis=1).mean())


def main(args):
    fix = '--fix' in args
    keys = [a for a in args if not a.startswith('--')]
    meta = json.load(open(META))
    for k in keys:
        g = np.asarray(Image.open(os.path.join(HERE, 'build', 'png', f'{k}.png')).convert('L')).astype(np.float32)
        m = meta[k]
        r = m['wheel_r'] * 2
        out = []
        for i, (wx, wy) in enumerate(m['wheels']):
            cx, cy = wx * 2, wy * 2
            w0 = wobble(g, cx, cy, r)
            best = (w0, cx, cy)
            if fix:
                for s, rng in ((2, 24), (1, 3)):
                    bx, by = best[1], best[2]
                    for dy in range(-rng, rng + 1, s):
                        for dx in range(-rng, rng + 1, s):
                            w = wobble(g, bx + dx, by + dy, r)
                            if w < best[0]:
                                best = (w, bx + dx, by + dy)
                m['wheels'][i] = [best[1] / 2, best[2] / 2]
            out.append(f'{w0:5.1f}->{best[0]:5.1f} (moved {best[1] - cx:+.0f},{best[2] - cy:+.0f})')
        print(f'{k:13s}', ' | '.join(out), flush=True)
    if fix:
        json.dump(meta, open(META, 'w'), indent=1)


if __name__ == '__main__' and '--rims' not in sys.argv:
    main(sys.argv[1:])


def rim_radius(g, cx, cy, r):
    """Radius where the bright rim meets the dark tyre (largest drop of the radial mean, upper half)."""
    ang = np.linspace(np.pi * 1.05, np.pi * 1.95, 90)
    rad = np.arange(int(0.4 * r), int(1.05 * r))
    xs = (cx + rad[:, None] * np.cos(ang)[None, :]).astype(int)
    ys = (cy + rad[:, None] * np.sin(ang)[None, :]).astype(int)
    prof = g[ys.clip(0, g.shape[0] - 1), xs.clip(0, g.shape[1] - 1)].mean(1)
    prof = np.convolve(prof, np.ones(5) / 5, 'same')
    drop = prof[:-6] - prof[6:]
    return float(rad[int(np.argmax(drop[3:-3])) + 3 + 3])


def fit_rims(keys):
    meta = json.load(open(META))
    for k in keys:
        g = np.asarray(Image.open(os.path.join(HERE, 'build', 'png', f'{k}.png')).convert('L')).astype(np.float32)
        m = meta[k]
        r = m['wheel_r'] * 2
        rims = [rim_radius(g, wx * 2, wy * 2, r) for wx, wy in m['wheels']]
        rim = float(np.mean(rims))
        m['wheel_r'] = rim * 1.04 / 0.72 / 2      # compose spins a disc of 0.72 * wheel_r -> just covers the rim lip
        print(f'{k:13s} rim {rims[0]:.0f}/{rims[1]:.0f}px  (was spin radius {0.72 * r:.0f}, now {rim * 1.04:.0f})')
    json.dump(meta, open(META, 'w'), indent=1)


if __name__ == '__main__' and '--rims' in sys.argv:
    fit_rims([a for a in sys.argv[1:] if not a.startswith('--')])
