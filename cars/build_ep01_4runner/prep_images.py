"""Cut out every car image (transparent / white / checkerboard backgrounds), trim, find both wheels.
Writes imgs/<name>.png (RGBA, trimmed) and imgs/wheels.json {name: [[cx, cy, r], [cx, cy, r]]} in image px,
plus a check sheet work/wheel_check.png (circles drawn on every car)."""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage.feature import canny
from skimage.transform import hough_circle, hough_circle_peaks

SRC, OUT = "src", "imgs"
os.makedirs(OUT, exist_ok=True)


def cut(path):
    rgba = np.asarray(Image.open(path).convert("RGBA")).copy()
    if rgba[..., 3].min() < 250:                         # real transparency
        alpha = rgba[..., 3]
    else:                                                # white or grey/white checkerboard
        rgb = rgba[..., :3].astype(np.int16)
        light = (rgb.min(2) > 212) & ((rgb.max(2) - rgb.min(2)) < 16)
        lab, _ = nd.label(light)
        edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); edge = edge[edge > 0]
        bg = np.isin(lab, edge)
        bg = nd.binary_opening(bg, iterations=1) | (bg & ~nd.binary_dilation(~bg, iterations=2))
        # soft anti-aliased edge: 2 px band on the car side gets alpha from how far it is from white,
        # then the colour is "un-mixed" from white so there is no light halo and no jagged edge
        fg = ~bg
        band = fg & ~nd.binary_erosion(fg, iterations=2)
        dark = 1.0 - rgb.min(2) / 255.0
        ref = np.maximum(nd.grey_erosion(np.where(fg, -dark, 0), size=7) * -1, 0.25)   # local car darkness
        af = np.where(fg, 1.0, 0.0)
        af[band] = np.clip(dark[band] / ref[band], 0.35, 1.0)
        rgbf = rgb.astype(np.float32)
        un = np.clip((rgbf - 255.0 * (1 - af[..., None])) / np.maximum(af[..., None], 1e-3), 0, 255)
        rgba[..., :3] = np.where(band[..., None], un, rgbf).astype(np.uint8)
        alpha = (af * 255 + 0.5).astype(np.uint8)
    # keep only the largest blob (+ anything big attached)
    lab, n = nd.label(alpha > 30)
    if n > 1:
        sizes = nd.sum(np.ones_like(lab), lab, range(1, n + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s > 0.02 * sizes.max()]
        alpha = np.where(np.isin(lab, keep), alpha, 0)
    rgba[..., 3] = alpha
    ys, xs = np.where(alpha > 30)
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def wheels(rgba):
    h, w = rgba.shape[:2]
    gray = rgba[..., :3].mean(2) / 255
    gray = np.where(rgba[..., 3] > 30, gray, 1.0)
    out = []
    for side in (0, 1):
        x0 = 0 if side == 0 else w // 2
        y0 = int(h * 0.35)
        crop = gray[y0:, x0:x0 + w // 2]
        k = 0.25                                         # work at quarter size
        small = np.asarray(Image.fromarray((crop * 255).astype(np.uint8)).resize(
            (int(crop.shape[1] * k), int(crop.shape[0] * k)), Image.BILINEAR)) / 255
        ed = canny(small, sigma=1.5)
        radii = np.arange(int(h * 0.17 * k), int(h * 0.36 * k))
        hs = hough_circle(ed, radii)
        acc, cx, cy, rr = hough_circle_peaks(hs, radii, total_num_peaks=12)
        # tyre = big circle whose bottom touches the image bottom
        best = None
        for a, X, Y, R in zip(acc, cx, cy, rr):
            bottom = (Y + R) / k + y0
            score = a - abs(bottom - h) / (h * 0.05) * 0.15
            if best is None or score > best[0]:
                best = (score, X / k + x0, Y / k + y0, R / k)
        _, X, Y, R = best
        # refine radius: tyre bottom sits on the image bottom
        R = max(R, (h - Y) * 0.98)
        out.append([round(float(X), 1), round(float(Y), 1), round(float(R), 1)])
    return out


if __name__ == "__main__":
    names = [f[:-4] for f in sorted(os.listdir(SRC)) if f.endswith(".png")]
    W = {}
    sheet = []
    for n in names:
        rgba = cut(f"{SRC}/{n}.png")
        Image.fromarray(rgba).save(f"{OUT}/{n}.png")
        if n in ("rear_hook", "hellcat_plane"):
            continue
        W[n] = wheels(rgba)
        im = Image.new("RGB", (rgba.shape[1], rgba.shape[0]), (255, 255, 255))
        im.paste(Image.fromarray(rgba), (0, 0), Image.fromarray(rgba))
        d = ImageDraw.Draw(im)
        for X, Y, R in W[n]:
            for rr, col in ((R, (255, 0, 255)), (R * 0.64, (0, 200, 255))):
                d.ellipse([X - rr, Y - rr, X + rr, Y + rr], outline=col, width=6)
            d.ellipse([X - 8, Y - 8, X + 8, Y + 8], fill=(255, 0, 0))
        d.text((20, 20), n, fill=(255, 0, 0))
        im.thumbnail((600, 300))
        sheet.append(im)
        print(n, rgba.shape, W[n], flush=True)
    json.dump(W, open(f"{OUT}/wheels.json", "w"), indent=1)
    cols = 4
    rows = (len(sheet) + cols - 1) // cols
    S = Image.new("RGB", (cols * 600, rows * 300), (235, 235, 235))
    for i, im in enumerate(sheet):
        S.paste(im, ((i % cols) * 600, (i // cols) * 300))
    os.makedirs("work", exist_ok=True)
    S.save("work/wheel_check.png")
