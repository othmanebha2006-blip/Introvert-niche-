"""Sub-pixel wheel centres by rotational self-similarity: a wheel rotated about its TRUE axle looks the same
on its round parts (tyre outline, rim lip), so we pick the centre (search +-6 px, 0.5 px steps) that minimises
the difference between the wheel and its rotated copy over the ring 0.7 rim .. 0.93 tyre.
Run after refine_wheels.py (needs [cx, cy, R, rim]). Usage (from an episode folder): python3 ../tools/center_wheels.py"""
import json, numpy as np
from PIL import Image
from scipy import ndimage as nd

W = json.load(open("imgs/wheels.json"))
for name, wheels in W.items():
    a = np.asarray(Image.open(f"imgs/{name}.png").convert("RGBA")).astype(np.float32)
    g = np.where(a[..., 3] > 30, a[..., :3].mean(2), 255.0)
    for wh in wheels:
        X, Y, R, rim = wh
        m = int(R * 1.2) + 8
        x0, y0 = int(X) - m, int(Y) - m
        crop = np.pad(g, m + 2, constant_values=255)[y0 + m + 2:y0 + 3 * m + 2, x0 + m + 2:x0 + 3 * m + 2]
        yy, xx = np.mgrid[0:crop.shape[0], 0:crop.shape[1]].astype(np.float32)
        best = None
        for dy in np.arange(-6, 6.01, 0.5):
            for dx in np.arange(-6, 6.01, 0.5):
                cx, cy = X + dx - x0, Y + dy - y0
                rr = np.hypot(xx - cx, yy - cy)
                ring = (rr > rim * 0.7) & (rr < R * 0.93)
                err = 0
                for ang in (0.35, 0.9):
                    c, s = np.cos(ang), np.sin(ang)
                    sx = cx + c * (xx - cx) - s * (yy - cy); sy = cy + s * (xx - cx) + c * (yy - cy)
                    rot = nd.map_coordinates(crop, [sy, sx], order=1, mode="nearest")
                    err += np.abs(rot - crop)[ring].mean()
                if best is None or err < best[0]: best = (err, X + dx, Y + dy)
        print(name, (X, Y), "->", (best[1], best[2]), round(best[0], 2), flush=True)
        wh[0], wh[1] = round(float(best[1]), 1), round(float(best[2]), 1)
json.dump(W, open("imgs/wheels.json", "w"), indent=1)
