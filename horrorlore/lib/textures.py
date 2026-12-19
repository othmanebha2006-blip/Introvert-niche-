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
               stubble=False, size=1024, seed=1):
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
            x, y = P(sx * 0.52, -0.18); r = S * 0.075
            bd.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(235, 110, 120, 120))
        im = Image.alpha_composite(im, bl.filter(ImageFilter.GaussianBlur(S * 0.018)))
        d = ImageDraw.Draw(im)
    # freckles / stubble stipple
    n = int(freckles * 70)
    for _ in range(n):
        sx = rng.choice((-1, 1)); x = sx * rng.uniform(0.30, 0.68); y = rng.uniform(-0.36, -0.02)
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
    nx, ny = P(0.02, -0.12)
    d.line([nx - S * 0.004, ny - S * 0.03, nx - S * 0.012, ny + S * 0.012, nx + S * 0.018, ny + S * 0.016],
           fill=tuple(int(v * 0.72) for v in sk) + (255,), width=int(S * 0.006), joint='curve')
    # brows
    bw = int(S * 0.0085)
    for sx in (-1, 1):
        if brows == 'calm':
            pts = [P(sx * 0.12, 0.47), P(sx * 0.27, 0.52), P(sx * 0.43, 0.48)]
        elif brows == 'worried':
            pts = [P(sx * 0.12, 0.55), P(sx * 0.27, 0.52), P(sx * 0.43, 0.44)]
        elif brows == 'angry':
            pts = [P(sx * 0.12, 0.42), P(sx * 0.27, 0.48), P(sx * 0.43, 0.53)]
        elif brows == 'raised':
            pts = [P(sx * 0.12, 0.56), P(sx * 0.27, 0.62), P(sx * 0.43, 0.57)]
        else:
            pts = []
        if pts: d.line(pts, fill=line, width=bw, joint='curve')
    # mouth
    mw = int(S * 0.0085); my = -0.36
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
    c = S / 2; ir = S * 0.17
    d.ellipse([c - ir, c - ir, c + ir, c + ir], fill=_hex(iris))
    # radial darker ring
    d.ellipse([c - ir, c - ir, c + ir, c + ir], outline=tuple(int(v * 0.55) for v in _hex(iris)), width=int(S * 0.018))
    pr = S * 0.085; d.ellipse([c - pr, c - pr, c + pr, c + pr], fill=(12, 10, 10))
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
    elif pattern == 'dots':
        step = S // 10
        for gy in range(0, S, step):
            for gx in range(0, S, step):
                r = S * 0.012; d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=ac)
    if seams:  # dashed stitching lines
        sc = tuple(int(v * 0.6) for v in _hex(base))
        for y in (S * 0.25, S * 0.75):
            for x in range(0, S, 24): d.line([x, y, x + 12, y], fill=sc, width=3)
    return _save(im, name)


# ----------------------------------------------------------------------------- surfaces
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
    return _save(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), name)


def wallpaper(name, base='#5a4b3a', motif='#6d5c48', size=1024, seed=7, kind='damask'):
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
    return _save(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), name)


def plaster(name, base='#8a8478', size=1024, seed=9):
    S = size; b = np.array(_hex(base), np.float32)
    n = noise(S, S, 24, seed, 5)[..., None]; s = noise(S, S, 2, seed + 3, 3)[..., None]
    arr = b * (0.8 + 0.25 * n) * (0.85 + 0.2 * s)
    return _save(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), name)


def tiles(name, a='#d8d2c4', grout='#6d675d', n=8, size=1024, seed=11):
    S = size; im = Image.new('RGB', (S, S), _hex(grout)); d = ImageDraw.Draw(im); st = S // n; rng = random.Random(seed)
    for y in range(n):
        for x in range(n):
            t = rng.uniform(0.9, 1.05); c = tuple(int(v * t) for v in _hex(a))
            d.rectangle([x * st + 3, y * st + 3, (x + 1) * st - 3, (y + 1) * st - 3], fill=c)
    return _save(im, name)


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
