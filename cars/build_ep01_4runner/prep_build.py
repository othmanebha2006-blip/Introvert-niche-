"""Build-series prep: cut every stage image, crop ALL stages to the same union box (so the stages stay
pixel-aligned and can swap in place), find the wheels per stage. Writes imgs/<name>.png + imgs/wheels.json."""
import json, os, numpy as np
from PIL import Image
import prep_images as P

names = [f[:-4] for f in sorted(os.listdir("src")) if f.endswith(".png")]
full = {}
orig_cut = P.cut
for n in names:
    rgba = np.asarray(Image.open(f"src/{n}.png").convert("RGBA")).copy()
    # run the standard cut on a copy padded so the trim offset can be recovered
    c = orig_cut(f"src/{n}.png")
    a = rgba[..., 3]
    # locate the trimmed crop inside the source by matching its alpha bbox
    full[n] = c
boxes = {}
for n in names:
    c = full[n]
    src = np.asarray(Image.open(f"src/{n}.png").convert("RGB")).astype(int)
    # the crop's top-left: search by template on a row of the image (cheap: use non-white bbox of source)
    m = src.min(2) < 230
    ys, xs = np.where(m)
    boxes[n] = (xs.min(), ys.min())
os.makedirs("imgs", exist_ok=True)
H = max(boxes[n][1] + full[n].shape[0] for n in names) - min(boxes[n][1] for n in names)
X0 = min(boxes[n][0] for n in names); Y0 = min(boxes[n][1] for n in names)
X1 = max(boxes[n][0] + full[n].shape[1] for n in names); Y1 = max(boxes[n][1] + full[n].shape[0] for n in names)
Wd = {}
for n in names:
    c = full[n]; x, y = boxes[n]
    canvas = np.zeros((Y1 - Y0, X1 - X0, 4), np.uint8)
    canvas[y - Y0:y - Y0 + c.shape[0], x - X0:x - X0 + c.shape[1]] = c
    Image.fromarray(canvas).save(f"imgs/{n}.png")
    wh = P.wheels(c)
    Wd[n] = [[w[0] + x - X0, w[1] + y - Y0, w[2]] for w in wh]
    print(n, (x, y), c.shape, Wd[n])
json.dump(Wd, open("imgs/wheels.json", "w"), indent=1)
print("canvas", X1 - X0, Y1 - Y0)
