"""Exact wheel centres so the spinning rim turns on its own axle (no wobble / "dancing" car).
For every wheel in imgs/wheels.json: full-resolution Hough search, in a window around the rough centre,
for the tyre outline (0.8-1.15 R) and the rim lip (0.5-0.8 R); the centre is where both agree best.
Writes imgs/wheels.json as [cx, cy, R, rim_r] and work/wheel_refine.png (crosses + circles, zoomed).
Usage (from an episode folder): python3 ../tools/refine_wheels.py"""
import json, numpy as np
from PIL import Image, ImageDraw
from skimage.feature import canny
from skimage.transform import hough_circle, hough_circle_peaks

W = json.load(open("imgs/wheels.json"))
out, tiles = {}, []
for name, wheels in W.items():
    rgba = np.asarray(Image.open(f"imgs/{name}.png").convert("RGBA")).astype(np.float32)
    gray = np.where(rgba[..., 3] > 30, rgba[..., :3].mean(2), 255.0) / 255
    new = []
    for wh in wheels:
        X, Y, R = wh[:3]
        m = int(R * 1.35)
        x0, y0 = int(max(0, X - m)), int(max(0, Y - m))
        x1, y1 = int(min(gray.shape[1], X + m)), int(min(gray.shape[0], Y + m))
        crop = gray[y0:y1, x0:x1]
        ed = canny(crop, sigma=2.0)
        best = None
        for lo, hi, wgt in ((0.80, 1.15, 1.0), (0.50, 0.80, 1.0)):
            radii = np.arange(int(R * lo), int(R * hi) + 1, 2)
            hs = hough_circle(ed, radii)
            acc, cx, cy, rr = hough_circle_peaks(hs, radii, total_num_peaks=6)
            for a, cxx, cyy, r in zip(acc, cx, cy, rr):
                gx, gy = cxx + x0, cyy + y0
                d = np.hypot(gx - X, gy - Y)
                if d > R * 0.25: continue
                sc = a * wgt - d / R * 0.3
                if lo > 0.7:
                    tyre = (sc, gx, gy, r)
                    best = best or {}
                    if "t" not in best or sc > best["t"][0]: best["t"] = tyre
                else:
                    best = best or {}
                    if "r" not in best or sc > best["r"][0]: best["r"] = (sc, gx, gy, r)
        best = best or {}
        pts = [v for v in best.values()]
        if pts:
            # weighted centre of the tyre and rim circles
            ws = np.array([max(p[0], 1e-3) for p in pts])
            cxn = float((ws * np.array([p[1] for p in pts])).sum() / ws.sum())
            cyn = float((ws * np.array([p[2] for p in pts])).sum() / ws.sum())
        else:
            cxn, cyn = X, Y
        rim = float(best["r"][3]) if "r" in best else R * 0.64
        Rt = float(best["t"][3]) if "t" in best else R
        new.append([round(cxn, 1), round(cyn, 1), round(Rt, 1), round(rim, 1)])
        # check tile
        im = Image.fromarray(rgba.astype(np.uint8)).crop((x0, y0, x1, y1)).convert("RGB")
        d = ImageDraw.Draw(im); ox, oy = cxn - x0, cyn - y0
        for r_, col in ((Rt, (255, 0, 255)), (rim, (0, 220, 255))):
            d.ellipse([ox - r_, oy - r_, ox + r_, oy + r_], outline=col, width=2)
        d.line([ox - 12, oy, ox + 12, oy], fill=(255, 0, 0), width=2); d.line([ox, oy - 12, ox, oy + 12], fill=(255, 0, 0), width=2)
        tiles.append(im.resize((260, 260)))
        print(name, [round(v, 1) for v in wh[:3]], "->", new[-1], flush=True)
    out[name] = new
json.dump(out, open("imgs/wheels.json", "w"), indent=1)
cols = 8; rows = (len(tiles) + cols - 1) // cols
S = Image.new("RGB", (cols * 260, rows * 260), (235, 235, 235))
for i, t in enumerate(tiles): S.paste(t, ((i % cols) * 260, (i // cols) * 260))
S.save("work/wheel_refine.png")
