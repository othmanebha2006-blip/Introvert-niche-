"""Procedural texture generation (PIL/numpy) for the horror-lore toon style.
Every texture is cached in work/tex/ by name, so re-runs are fast."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, 'work', 'tex')
os.makedirs(TEX, exist_ok=True)


def _hex(c):
    if isinstance(c, str):
        c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c)


def _save(im, name):
    p = os.path.join(TEX, name + '.png'); im.save(p); return p


def noise(w, h, scale=8, seed=0, octaves=4):
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        s = max(1, int(scale * 2 ** o))
        g = rng.random((s + 1, s + 1)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(im, np.float32) / 255 * amp; tot += amp; amp *= 0.5
    return out / tot


# ----------------------------------------------------------------------------- faces
def face_decal(name, skin='#e8b48f', mouth='line', brows='calm', freckles=0.5, blush=True,
               stubble=False, size=1024, seed=1, eye=(0.37, 0.06, 0.31, 0.23)):
    """Decal (RGBA) projected on the front of the head (planar along -Y).
    Coordinates: image x -> head X (-1..1), image y -> head Z (+1..-1) of the head's bounding box.
    Eyes are separate 3D discs (so they can blink / look around); this holds brows, mouth, nose,
    blush, freckles. Returns path."""
    S = size; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    sk = _hex(skin); dark = tuple(int(v * 0.42) for v in sk) + (255,)
    line = (60, 34, 28, 255)
    cx = S / 2
    def P(x, y):  # head-normalised (-1..1, +1 top) -> px
        return (cx + x * S / 2, S / 2 - y * S / 2)
    # blush
    if blush:
        bl = Image.new('RGBA', (S, S), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
        for sx in (-1, 1):
            x, y = P(sx * 0.56, -0.24); r = S * 0.07
            bd.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(235, 110, 120, 120))
        im = Image.alpha_composite(im, bl.filter(ImageFilter.GaussianBlur(S * 0.018)))
        d = ImageDraw.Draw(im)
    # freckles / stubble stipple
    n = int(freckles * 70)
    for _ in range(n):
        sx = rng.choice((-1, 1)); x = sx * rng.uniform(0.32, 0.72); y = rng.uniform(-0.38, -0.16)
        px, py = P(x, y); r = rng.uniform(0.0035, 0.0075) * S
        d.ellipse([px - r, py - r, px + r, py + r], fill=dark[:3] + (rng.randint(110, 200),))
    if stubble:
        for _ in range(900):
            a = rng.uniform(math.pi * 1.05, math.pi * 1.95); rr = rng.uniform(0.55, 0.95)
            x = math.cos(a) * rr * 0.75; y = math.sin(a) * rr * 0.62 - 0.08
            if y > -0.25: continue
            px, py = P(x, y); r = rng.uniform(0.002, 0.0045) * S
            d.ellipse([px - r, py - r, px + r, py + r], fill=(70, 50, 45, rng.randint(90, 170)))
    # nose: small soft L
    nx, ny = P(0.02, -0.2)
    d.line([nx - S * 0.004, ny - S * 0.03, nx - S * 0.012, ny + S * 0.012, nx + S * 0.018, ny + S * 0.016],
           fill=tuple(int(v * 0.72) for v in sk) + (255,), width=int(S * 0.006), joint='curve')
    # brows: hand-drawn hatching (short strokes along a curve), placed from the eye layout
    EX, EY, RX, RY = eye
    by = EY + RY + 0.1
    shapes = {'calm': (0.0, 0.04, 0.0), 'worried': (0.07, 0.02, -0.06), 'angry': (-0.07, 0.0, 0.07),
              'raised': (0.07, 0.11, 0.07)}
    if brows in shapes:
        inner, mid, outer = shapes[brows]
        hd = ImageDraw.Draw(im)
        for sx in (-1, 1):
            for k in range(40):
                u = k / 39
                x = sx * (EX - RX * 1.05 + u * RX * 2.1)
                y = by + (inner * (1 - u) ** 2 + mid * 2 * u * (1 - u) + outer * u ** 2) + rng.uniform(-0.006, 0.006)
                thick = 0.035 * math.sin(math.pi * (0.15 + 0.85 * u)) + 0.012
                ang = math.radians(sx * (62 + rng.uniform(-10, 10)))
                x0, y0 = P(x - math.cos(ang) * thick * 0.5, y - math.sin(ang) * thick * 0.5 * 1.6)
                x1, y1 = P(x + math.cos(ang) * thick * 0.5, y + math.sin(ang) * thick * 0.5 * 1.6)
                hd.line([x0, y0, x1, y1], fill=(44, 26, 20, 235), width=max(2, int(S * 0.0062)))
        d = ImageDraw.Draw(im)
    # mouth
    mw = int(S * 0.0085); my = -0.47
    if mouth == 'line':
        d.line([P(-0.07, my), P(-0.025, my - 0.012), P(0.025, my - 0.004), P(0.07, my + 0.01)], fill=line, width=mw, joint='curve')
    elif mouth == 'wavy':
        pts = [P(-0.08 + i * 0.016, my + 0.012 * math.sin(i * 1.3)) for i in range(11)]
        d.line(pts, fill=line, width=mw, joint='curve')
    elif mouth == 'o':
        x0, y0 = P(-0.045, my + 0.045); x1, y1 = P(0.045, my - 0.06)
        d.ellipse([x0, y0, x1, y1], fill=(70, 24, 28, 255), outline=line, width=mw // 2)
    elif mouth == 'gasp':
        x0, y0 = P(-0.07, my + 0.07); x1, y1 = P(0.07, my - 0.1)
        d.ellipse([x0, y0, x1, y1], fill=(60, 18, 22, 255), outline=line, width=mw // 2)
        tx0, ty0 = P(-0.04, my - 0.04); tx1, ty1 = P(0.04, my - 0.1)
        d.ellipse([tx0, ty0, tx1, ty1], fill=(190, 80, 90, 255))
    elif mouth == 'smile':
        d.arc([*P(-0.13, my + 0.12), *P(0.13, my - 0.08)], 25, 155, fill=line, width=mw)
    elif mouth == 'grin':  # the creepy reflection grin: wide, teeth
        box = [*P(-0.45, my + 0.2), *P(0.45, my - 0.17)]
        mask = Image.new('L', (S, S), 0); md = ImageDraw.Draw(mask)
        md.chord(box, 15, 165, fill=255)
        teeth = Image.new('RGBA', (S, S), (242, 238, 220, 255)); td = ImageDraw.Draw(teeth)
        for i in range(-9, 10):
            x, _ = P(i * 0.05, 0); td.line([x, 0, x, S], fill=(150, 130, 115, 255), width=max(2, S // 400))
        yb = P(0, my - 0.02)[1]; td.line([0, yb, S, yb], fill=(150, 130, 115, 255), width=max(2, S // 300))
        im.paste(teeth, (0, 0), mask)
        d = ImageDraw.Draw(im); d.arc(box, 15, 165, fill=line, width=mw)
        d.line([P(-0.43, my + 0.04), P(0.43, my + 0.04)], fill=line, width=mw)
        for sx in (-1, 1):
            d.arc([*P(sx * 0.5 - 0.07, my + 0.12), *P(sx * 0.5 + 0.07, my - 0.02)], 200 if sx < 0 else -20, 340 if sx < 0 else 160, fill=line, width=mw // 2)
    return _save(im, name)


def eye_tex(name, iris='#4a6b8a', size=512):
    """Texture for the eye disc (front-projected): white sclera, dark rim, iris, pupil, catchlight.
    The iris is drawn small and centred; its position is moved in the shader for gaze."""
    S = size; im = Image.new('RGB', (S, S), (246, 244, 238)); d = ImageDraw.Draw(im)
    c = S / 2; ir = S * 0.21
    d.ellipse([c - ir, c - ir, c + ir, c + ir], fill=_hex(iris))
    # radial darker ring
    d.ellipse([c - ir, c - ir, c + ir, c + ir], outline=tuple(int(v * 0.55) for v in _hex(iris)), width=int(S * 0.018))
    pr = S * 0.1; d.ellipse([c - pr, c - pr, c + pr, c + pr], fill=(12, 10, 10))
    hr = S * 0.035; hx, hy = c + S * 0.055, c - S * 0.06
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(255, 255, 255))
    return _save(im, name)


# ----------------------------------------------------------------------------- fabrics
def fabric(name, base, pattern=None, accent='#ffffff', size=1024, seed=3, seams=True):
    """Clothing texture with weave noise, optional pattern (stars/stripes/plaid/dots) and stitching.
    Mapped by box/object projection in Blender, so it tiles in world space."""
    S = size; b = np.array(_hex(base), np.float32)
    n = noise(S, S, 64, seed, 3)[..., None]
    weave = (np.sin(np.arange(S) * 2 * math.pi / 6)[None, :] * np.sin(np.arange(S) * 2 * math.pi / 6)[:, None])[..., None]
    arr = b * (0.86 + 0.22 * n) + weave * 4
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    ac = _hex(accent); rng = random.Random(seed)
    if pattern == 'stars':
        step = S // 6
        for gy in range(0, S, step):
            for gx in range(0, S, step):
                ox = gx + (step // 2 if (gy // step) % 2 else 0) + rng.randint(-6, 6); oy = gy + rng.randint(-6, 6)
                r = S * 0.022; pts = []
                for k in range(10):
                    a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
                    pts.append(((ox + math.cos(a) * rr) % S, oy + math.sin(a) * rr))
                d.polygon(pts, fill=ac)
    elif pattern == 'stripes':
        step = S // 8
        for y in range(0, S, step): d.rectangle([0, y, S, y + step * 0.42], fill=ac)
    elif pattern == 'plaid':
        step = S // 6
        ov = Image.new('RGBA', (S, S), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for i in range(0, S, step):
            od.rectangle([i, 0, i + step * 0.3, S], fill=ac + (120,)); od.rectangle([0, i, S, i + step * 0.3], fill=ac + (120,))
            od.line([i + step * 0.62, 0, i + step * 0.62, S], fill=(20, 20, 20, 140), width=3)
            od.line([0, i + step * 0.62, S, i + step * 0.62], fill=(20, 20, 20, 140), width=3)
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
    elif pattern == 'pinstripe':
        step = S // 14
        for x in range(0, S, step): d.rectangle([x, 0, x + max(3, step * 0.09), S], fill=ac)
    elif pattern == 'dots':
        step = S // 10
        for gy in range(0, S, step):
            for gx in range(0, S, step):
                r = S * 0.012; d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=ac)
    if seams:  # dashed stitching lines
        sc = tuple(int(v * 0.6) for v in _hex(base))
        for y in (S * 0.25, S * 0.75):
            for x in range(0, S, 20): d.line([x, y, x + 9, y], fill=sc, width=2)
    return _save(im, name)


# ----------------------------------------------------------------------------- surfaces
def grime(im, seed=0, amount=1.0, drips=True, specks=True):
    """Lived-in dirt like the refs' sets: soft water stains with darker rims, vertical drips,
    hand-drawn dark specks and hairline scratches. Works on any RGB PIL image; returns RGB."""
    S = im.size[0]; H = im.size[1]; rng = random.Random(seed + 101)
    a = np.asarray(im.convert('RGB'), np.float32)
    # big blotchy stains (darker, slightly yellow-brown), with tide-mark rims
    n = noise(S, H, 3, seed + 31, 4); st = np.clip((n - 0.55) / 0.3, 0, 1)
    rim = np.clip(1 - np.abs(n - 0.56) / 0.025, 0, 1) * 0.35
    tint = np.array([0.92, 0.86, 0.72], np.float32)
    a = a * (1 - 0.28 * amount * st[..., None]) * (1 - (1 - tint) * 0.5 * amount * st[..., None]) * (1 - rim[..., None] * amount)
    # fine mottling
    f = noise(S, H, 40, seed + 7, 3)
    a = a * (0.9 + 0.14 * f[..., None])
    ov = Image.new('L', (S, H), 0); d = ImageDraw.Draw(ov)
    if drips:
        for _ in range(int(14 * amount)):
            x = rng.uniform(0, S); y = rng.uniform(0, H * 0.7); L = rng.uniform(0.08, 0.35) * H; w = rng.uniform(2, 7)
            for k in range(int(L / 4)):
                d.ellipse([x - w / 2, y + k * 4, x + w / 2, y + k * 4 + 6], fill=int(60 * (1 - k * 4 / L)))
                x += rng.uniform(-0.6, 0.6)
    ov = ov.filter(ImageFilter.GaussianBlur(2))
    a = a * (1 - np.asarray(ov, np.float32)[..., None] / 255 * 0.8)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(out)
    if specks:   # the refs' little drawn marks on walls
        for _ in range(int(160 * amount)):
            x = rng.uniform(0, S); y = rng.uniform(0, H); r = rng.uniform(0.8, 2.6)
            c = tuple(int(v * rng.uniform(0.35, 0.6)) for v in a[int(y) % H, int(x) % S])
            d.ellipse([x - r, y - r, x + r, y + r], fill=c)
        for _ in range(int(25 * amount)):
            x = rng.uniform(0, S); y = rng.uniform(0, H); L = rng.uniform(6, 30); ang = rng.uniform(0, math.pi)
            c = tuple(int(v * 0.5) for v in a[int(y) % H, int(x) % S])
            d.line([x, y, x + math.cos(ang) * L, y + math.sin(ang) * L], fill=c, width=1)
    return out


def wood_floor(name, base='#6b4a32', size=1024, seed=5, plank=8):
    S = size; rng = np.random.default_rng(seed); arr = np.zeros((S, S, 3), np.float32); b = np.array(_hex(base), np.float32)
    ph = S // plank
    grain = noise(S, S, 4, seed, 4)
    for i in range(plank):
        tint = rng.uniform(0.78, 1.12)
        g = np.sin((np.arange(S)[None, :] * 0.02 + grain[i * ph:(i + 1) * ph] * 18 + rng.random() * 9)) * 0.08
        arr[i * ph:(i + 1) * ph] = b * (tint + g[..., None])
        arr[i * ph:i * ph + 3] *= 0.45
        off = rng.integers(0, S); arr[i * ph:(i + 1) * ph, off:off + 3] *= 0.45
    return _save(grime(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), seed, 0.55, drips=False), name)


def wallpaper(name, base='#5a4b3a', motif='#6d5c48', size=1024, seed=7, kind='damask', grime_amt=1.0):
    S = size; b = np.array(_hex(base), np.float32); n = noise(S, S, 16, seed, 4)[..., None]
    im = Image.fromarray(np.clip(b * (0.88 + 0.2 * n), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    m = _hex(motif)
    if kind == 'stripes':
        for x in range(0, S, S // 8): d.rectangle([x, 0, x + S // 32, S], fill=m)
    elif kind == 'damask':
        step = S // 4
        for gy in range(0, S + step, step):
            for gx in range(0, S + step, step):
                ox = gx + (step // 2 if (gy // step) % 2 else 0)
                d.ellipse([ox - step * 0.12, gy - step * 0.2, ox + step * 0.12, gy + step * 0.2], outline=m, width=6)
                d.ellipse([ox - step * 0.04, gy - step * 0.07, ox + step * 0.04, gy + step * 0.07], fill=m)
    # water stains / grime
    stain = noise(S, S, 3, seed + 1, 3)
    arr = np.asarray(im, np.float32) * (0.82 + 0.18 * stain[..., None])
    return _save(grime(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), seed, grime_amt), name)


def plaster(name, base='#8a8478', size=1024, seed=9, grime_amt=1.0):
    S = size; b = np.array(_hex(base), np.float32)
    n = noise(S, S, 24, seed, 5)[..., None]; s = noise(S, S, 2, seed + 3, 3)[..., None]
    arr = b * (0.8 + 0.25 * n) * (0.85 + 0.2 * s)
    return _save(grime(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), seed, grime_amt), name)


def tiles(name, a='#d8d2c4', grout='#6d675d', n=8, size=1024, seed=11):
    S = size; im = Image.new('RGB', (S, S), _hex(grout)); d = ImageDraw.Draw(im); st = S // n; rng = random.Random(seed)
    for y in range(n):
        for x in range(n):
            t = rng.uniform(0.9, 1.05); c = tuple(int(v * t) for v in _hex(a))
            d.rectangle([x * st + 3, y * st + 3, (x + 1) * st - 3, (y + 1) * st - 3], fill=c)
    return _save(grime(im, seed, 0.7, drips=False), name)


def paper_note(name, text_lines, size=(512, 384), seed=2, strike=None, ink='#1a1410', red_drop=True):
    """Small paper slip with handwritten-ish text (Inter as fallback)."""
    from PIL import ImageFont
    W, H = size; b = np.array((226, 214, 186), np.float32); n = noise(W, H, 8, seed, 4)[..., None]
    im = Image.fromarray(np.clip(b * (0.85 + 0.2 * n), 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', int(H * 0.16))
    except Exception:
        f = ImageFont.load_default()
    y = H * 0.18
    for i, t in enumerate(text_lines):
        col = _hex(ink) if not isinstance(t, tuple) else _hex(t[1]); t = t if not isinstance(t, tuple) else t[0]
        d.text((W * 0.12, y), t, font=f, fill=col)
        if strike is not None and i == strike:
            bb = d.textbbox((W * 0.12, y), t, font=f)
            d.line([bb[0] - 8, (bb[1] + bb[3]) / 2 + 4, bb[2] + 8, (bb[1] + bb[3]) / 2 - 6], fill=(20, 10, 10), width=7)
        y += H * 0.3
    if red_drop:
        d.ellipse([W * 0.74, H * 0.62, W * 0.84, H * 0.76], fill=(120, 8, 12, 255))
    return _save(im.convert('RGB'), name)
