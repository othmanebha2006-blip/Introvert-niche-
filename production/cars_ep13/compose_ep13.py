"""Episode 13: "Every Dodge Hellcat name explained in one minute" (60 fps).
First episode with the standard REAR-VIEW BADGE HOOK (rules section 4a), the plain #E6E6E3 background,
no header, and the character played exactly as supplied.

usage: python3 compose_ep6.py [--frames t,t,...]
"""
import math, os, random, subprocess, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import compose as C
import compose2 as V
from compose import (W, H, FPS, ease_out, ease_back, font, FONT_BLACK, INK, YEL, WHITE, RED, keycap, tag, stamp, icon, paste_clip, pop,
                     CAR_META, draw_caption, draw_character, make_background, B, END)
from compose2 import (battery_anim, bar, draw_car, seg as _seg, SEGS, seg_state, draw_cars, speed_lines, ground_line, hill, city, sun_rays, drop,
                      ellipse_draw, arrow_draw, gauge, engine_anim, battery_anim, energy_flow, sparks, bar, lerp, clamp01, ease_in,
                      draw_puffs, mountains_road, race_track, SHAKES, shake_offset, counter_key)
from compose_audi import flash, car_of

HERE = os.path.dirname(os.path.abspath(__file__))
V.GY = GY = 820
V.CX = CX = 540
SC = V.SC = 0.178
BAR_Y = 300


def ph(p, k=1):
    return C.at(p, k)


def seg(key, t_in, t_out, swaps=None, **kw):
    _seg(key, t_in, t_out, **kw)
    if swaps:
        SEGS[-1]['swaps'] = swaps


def rear_aligned(key, t0, y, sc, rear=150):
    return [(t0, rear + CAR_META[key]['L'] * sc / 2, y, sc)]


# ======================================================================= HOOK (rules 4a)
HOOK_W = 640
HOOK_TOP = 400
HOOK_ZOOM = 0.45
HOOK_ZOOM_ANCHOR = (540, 920)
HOOK_BADGES = [  # label, colours, origin on the tailgate (source px), row  -- drawn badges + plate kept (user rule, 2 Dec 2026)
    ('DURANGO', ((70, 74, 82), (30, 32, 36)), (500, 590), 0),
    ('SRT', ((235, 50, 45), (160, 20, 20)), (1040, 590), 0),
    ('HELLCAT', ((235, 50, 45), (160, 20, 20)), (1110, 595), 1),
    ('JAILBREAK', ((250, 150, 40), (190, 90, 10)), (770, 490), 1),
]
TAIL_LIGHTS = [(305, 430), (1230, 430)]


@functools.lru_cache(None)
def hook_car():
    from import_cars import remove_bg
    im = remove_bg(Image.open(os.path.join(HERE, 'cars_src', 'HOOK_REAR.png'))).convert('RGBA')
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 25, 0, a[..., 3])
    lum = a[..., :3].astype(int).mean(2)
    below = np.zeros(lum.shape, bool); below[905:] = True          # ground showing between the rear tyres
    a[..., 3] = np.where(below & (lum > 200), 0, a[..., 3])
    im = Image.fromarray(a)
    bb = im.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox()
    im = im.crop(bb)
    k = HOOK_W / im.width
    return im.resize((HOOK_W, int(im.height * k)), Image.LANCZOS), bb, k


def src_to_screen(p, x0=None, y0=HOOK_TOP):
    im, bb, k = hook_car()
    x0 = W / 2 - im.width / 2 if x0 is None else x0
    return x0 + (p[0] - bb[0]) * k, y0 + (p[1] - bb[1]) * k


@functools.lru_cache(None)
def hook_key(label, top, bot, size=74):
    """Reference-style badge key: coloured rounded tile, thick black outline, chrome 3D lettering."""
    f = font(FONT_BLACK, size)
    tw = f.getbbox(label)[2] - f.getbbox(label)[0]
    w, h = tw + 46, int(size * 1.35)
    S = 2
    im = Image.new('RGBA', ((w + 16) * S, (h + 18) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8 * S, 12 * S, (w + 8) * S, (h + 12) * S), radius=16 * S, fill=(0, 0, 0, 80))
    d.rounded_rectangle((4 * S, 4 * S, (w + 4) * S, (h + 4) * S), radius=16 * S, fill=bot, outline=INK, width=5 * S)
    d.rounded_rectangle((4 * S, 4 * S, (w + 4) * S, (h - 2) * S), radius=16 * S, fill=top, outline=INK, width=5 * S)
    # chrome letters: dark outline + vertical silver gradient
    fs = font(FONT_BLACK, size * S)
    cx, cy = (w / 2 + 4) * S, (h / 2 + 1) * S
    d.text((cx, cy), label, font=fs, fill=(40, 42, 46), anchor='mm', stroke_width=4 * S, stroke_fill=(40, 42, 46))
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).text((cx, cy), label, font=fs, fill=255, anchor='mm')
    g = np.zeros((im.height, im.width, 4), np.uint8)
    ys = np.linspace(0, 1, im.height)[:, None]
    shade = np.clip(255 - 150 * np.abs(ys - 0.48) * 2.2, 110, 255)
    shade = np.where(ys > 0.5, shade * 0.82, shade)
    g[..., 0] = g[..., 1] = shade.astype(np.uint8)
    g[..., 2] = np.clip(shade + 8, 0, 255).astype(np.uint8)
    g[..., 3] = np.asarray(mask)
    im.alpha_composite(Image.fromarray(g))
    return im.resize((w + 16, h + 18), Image.LANCZOS)


def burst(L, x, y, t_rel, col, dur=0.35, n=9):
    if not 0 <= t_rel < dur:
        return
    p = t_rel / dur
    d = ImageDraw.Draw(L)
    for i in range(n):
        a = -math.pi * 0.95 + i * math.pi * 0.9 / (n - 1)
        r0, r1 = 16 + 50 * p, 30 + 80 * p
        d.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], fill=col, width=6)


def glow(L, x, y, r, a):
    over = Image.new('RGBA', (int(r * 2), int(r * 2)), (0, 0, 0, 0))
    ImageDraw.Draw(over).ellipse((0, 0, r * 2 - 1, r * 2 - 1), fill=(255, 30, 20, int(150 * a)))
    over = over.filter(ImageFilter.GaussianBlur(r * 0.35))
    paste_clip(L, over, int(x - r), int(y - r))


def hook_zoom(t):
    p = clamp01(t / ph('S R T', 1))
    return 1 + HOOK_ZOOM * (p * p * (3 - 2 * p) * 0.35 + p * 0.65)     # slow, almost linear, eased at both ends




# ======================================================================= episode 13 body
from compose_audi import pump
from compose_amg import person
import compose2 as _V

# Sync rule: every visual starts exactly when its word starts (onsets snapped by refine_onsets.py).


def between(t, a, b):
    return a <= t < b


@functools.lru_cache(None)
def src_img(name, w):
    from import_cars import remove_bg
    im = remove_bg(Image.open(os.path.join(HERE, 'cars_src', name))).convert('RGBA')
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 25, 0, a[..., 3])
    im = Image.fromarray(a)
    bb = im.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox()
    im = im.crop(bb)
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


@functools.lru_cache(None)
def word_lbl(text, size=30, col=INK):
    f = font(FONT_BLACK, size)
    bb = f.getbbox(text)
    im = Image.new('RGBA', (bb[2] - bb[0] + 12, bb[3] - bb[1] + 14), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((6, 6 - bb[1]), text, font=f, fill=col)
    return im


@functools.lru_cache(None)
def stairs(level, w=190):
    """Three-step ladder; the step `level` (0..2) is lit."""
    S = 3
    h = int(w * 0.62)
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw = w / 3
    for i in range(3):
        top = h - (i + 1) * h / 3
        col = YEL if i == level else (200, 202, 206)
        d.rectangle(((5 + i * sw) * S, (5 + top) * S, (5 + (i + 1) * sw) * S, (5 + h) * S), fill=col, outline=INK, width=5 * S)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


@functools.lru_cache(None)
def mic(size=140):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((s * 0.5, s * 0.55, s * 0.5, s * 0.85), fill=INK, width=8 * S)
    d.line((s * 0.32, s * 0.9, s * 0.68, s * 0.9), fill=INK, width=8 * S)
    d.arc((s * 0.28, s * 0.25, s * 0.72, s * 0.68), 0, 180, fill=INK, width=6 * S)
    d.rounded_rectangle((s * 0.36, s * 0.06, s * 0.64, s * 0.58), radius=s * 0.14, fill=(170, 174, 180), outline=INK, width=6 * S)
    for k in range(4):
        y = s * (0.16 + 0.08 * k)
        d.line((s * 0.4, y, s * 0.6, y), fill=(110, 114, 120), width=3 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def cube(size=130):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = s * 0.25
    front = [(s * 0.08, o + s * 0.1), (s * 0.08 + s * 0.6, o + s * 0.1), (s * 0.68, s * 0.92), (s * 0.08, s * 0.92)]
    top = [(s * 0.08, o + s * 0.1), (s * 0.08 + o, s * 0.1), (s * 0.68 + o, s * 0.1), (s * 0.68, o + s * 0.1)]
    side = [(s * 0.68, o + s * 0.1), (s * 0.68 + o, s * 0.1), (s * 0.68 + o, s * 0.92 - o), (s * 0.68, s * 0.92)]
    d.polygon(front, fill=(110, 170, 255), outline=INK, width=6 * S)
    d.polygon(top, fill=(170, 210, 255), outline=INK, width=6 * S)
    d.polygon(side, fill=(70, 120, 210), outline=INK, width=6 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def red_eye(w=180):
    """Dark badge with a glowing red eye (the Redeye tell)."""
    S = 3
    h = int(w * 0.6)
    im = Image.new('RGBA', ((w + 40) * S, (h + 40) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20 * S, 20 * S, (w + 20) * S, (h + 20) * S), radius=22 * S, fill=(34, 36, 40), outline=INK, width=6 * S)
    cx, cy = (w / 2 + 20) * S, (h / 2 + 20) * S
    ew, eh = w * 0.62 * S, h * 0.5 * S
    glow_ = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow_).ellipse((cx - ew * 0.7, cy - eh * 0.9, cx + ew * 0.7, cy + eh * 0.9), fill=(255, 30, 20, 170))
    im.alpha_composite(glow_.filter(ImageFilter.GaussianBlur(14 * S)))
    pts = []
    for k in range(41):
        a_ = math.pi * k / 40
        pts.append((cx - ew / 2 * math.cos(a_), cy - eh / 2 * math.sin(a_)))
    for k in range(41):
        a_ = math.pi * k / 40
        pts.append((cx + ew / 2 * math.cos(a_), cy + eh / 2 * math.sin(a_)))
    d = ImageDraw.Draw(im)
    d.polygon(pts, fill=(230, 30, 25), outline=(255, 120, 100))
    d.ellipse((cx - eh * 0.12, cy - eh * 0.42, cx + eh * 0.12, cy + eh * 0.42), fill=(20, 0, 0))
    return im.resize((w + 40, h + 40), Image.LANCZOS)


@functools.lru_cache(None)
def drag_tree(size=150, lit=3):
    """Drag-strip starting lights: amber, amber, amber, green."""
    S = 3
    w, h = int(size * 0.45) * S, size * S
    im = Image.new('RGBA', (w + 8 * S, h + 8 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * S, 4 * S, w + 4 * S, h + 4 * S), radius=12 * S, fill=(40, 42, 46), outline=INK, width=5 * S)
    for i in range(4):
        on = i <= lit
        col = (60, 220, 90) if i == 3 else (255, 180, 30)
        col = col if on else (80, 82, 86)
        cy = (0.16 + 0.22 * i) * h + 4 * S
        r = w * 0.3
        d.ellipse((w / 2 + 4 * S - r, cy - r, w / 2 + 4 * S + r, cy + r), fill=col, outline=INK, width=3 * S)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


@functools.lru_cache(None)
def padlock(open_=False, size=130):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lift = s * 0.14 if open_ else 0
    d.arc((s * 0.28, s * 0.08 - lift, s * 0.72, s * 0.6 - lift), 180, 360, fill=INK, width=12 * S)
    d.line((s * 0.28 + 6 * S, s * 0.34 - lift, s * 0.28 + 6 * S, s * 0.5 - (lift * 2 if open_ else 0)), fill=INK, width=12 * S)
    if not open_:
        d.line((s * 0.72 - 6 * S, s * 0.34, s * 0.72 - 6 * S, s * 0.5), fill=INK, width=12 * S)
    d.rounded_rectangle((s * 0.18, s * 0.44, s * 0.82, s * 0.92), radius=s * 0.08, fill=(250, 150, 40), outline=INK, width=6 * S)
    d.ellipse((s * 0.45, s * 0.6, s * 0.55, s * 0.7), fill=INK)
    d.rectangle((s * 0.48, s * 0.66, s * 0.52, s * 0.8), fill=INK)
    return im.resize((size, size), Image.LANCZOS)


SWATCH = [(235, 50, 45), (250, 150, 40), (130, 220, 40), (40, 110, 230), (140, 60, 200), (30, 30, 34), (220, 222, 226)]


def swatches(L, t, t0, cx, cy, r=26):
    """Paint-chip dots popping one by one (mix any options)."""
    n = len(SWATCH)
    for i, col in enumerate(SWATCH):
        tr = t - t0 - i * 0.07
        if tr < 0:
            continue
        p = ease_back(clamp01(tr / 0.3))
        x = cx + (i - (n - 1) / 2) * (2 * r + 10)
        rr = r * p
        ImageDraw.Draw(L).ellipse((x - rr, cy - rr, x + rr, cy + rr), fill=col, outline=INK, width=5)


def plane_fly(L, t, t0, t1, y=470, w=430):
    """The WW2 fighter glides in from the left, hovers, then exits right."""
    if not t0 <= t < t1 + 0.6:
        return
    im = src_img('PLANE.png', w)
    if t < t0 + 0.7:
        x = lerp(-w, 540, ease_out((t - t0) / 0.7))
    elif t < t1:
        x = 540
    else:
        x = lerp(540, W + w, ease_in((t - t1) / 0.6))
    yy = y + 10 * math.sin((t - t0) * 3)
    paste_clip(L, im, int(x - im.width / 2), int(yy - im.height / 2))

@functools.lru_cache(None)
def cylinders(n, v=False, size=46):
    """Row of pistons; a V8 is drawn as two banks of four in a V."""
    S = 3
    pw, ph_ = size * S, int(size * 1.35) * S
    def piston():
        im = Image.new('RGBA', (pw + 8 * S, ph_ + 8 * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((pw * 0.38, ph_ * 0.45, pw * 0.62, ph_ + 2 * S), fill=(120, 124, 130), outline=INK, width=3 * S)
        d.rounded_rectangle((4 * S, 4 * S, pw, ph_ * 0.62), radius=8 * S, fill=(196, 200, 206), outline=INK, width=4 * S)
        for k in range(2):
            y = ph_ * (0.16 + 0.1 * k)
            d.line((10 * S, y, pw - 6 * S, y), fill=INK, width=2 * S)
        return im
    p = piston()
    gap = 10 * S
    if v:
        half = n // 2
        bank = Image.new('RGBA', (half * (p.width + gap), p.height), (0, 0, 0, 0))
        for i in range(half):
            bank.alpha_composite(p, (i * (p.width + gap), 0))
        l = bank.rotate(-18, expand=True, resample=Image.BICUBIC)
        r = bank.rotate(18, expand=True, resample=Image.BICUBIC)
        ov = int(bank.width * 0.08)
        out = Image.new('RGBA', (l.width + r.width - ov, max(l.height, r.height)), (0, 0, 0, 0))
        out.alpha_composite(l, (0, 0))
        out.alpha_composite(r, (l.width - ov, 0))
    else:
        out = Image.new('RGBA', (n * (p.width + gap), p.height), (0, 0, 0, 0))
        for i in range(n):
            out.alpha_composite(p, (i * (p.width + gap), 0))
    return out.resize((out.width // S, out.height // S), Image.LANCZOS)


def hook(L, t):
    t_brand = ph('Dodge', 1)
    t_out = ph('S R T', 1)
    im, bb, k = hook_car()
    z = hook_zoom(min(t, t_out))
    ax, ay = HOOK_ZOOM_ANCHOR
    zim = im.resize((int(im.width * z), int(im.height * z)), Image.BICUBIC) if z > 1.001 else im
    slide = ease_in(clamp01((t - t_out) / 0.4))
    bx0 = W / 2 - im.width / 2
    X = lambda x: ax + (x - ax) * z - slide * (W + 400)
    Y = lambda y: ay + (y - ay) * z
    paste_clip(L, zim, int(X(bx0)), int(Y(HOOK_TOP)))

    def scr(p):
        x, y = src_to_screen(p, bx0)
        return X(x), Y(y)
    for p in TAIL_LIGHTS:
        x, y = scr(p)
        glow(L, x, y, 30 * z, 0.75 + 0.25 * math.sin(t * 5))
    keys = [hook_key(lbl, tp, bt, size=50) for lbl, (tp, bt), _, _ in HOOK_BADGES]
    rows = {}
    for i, (_, _, _, r) in enumerate(HOOK_BADGES):
        rows.setdefault(r, []).append(i)
    target = {}
    for r, idx in rows.items():
        total = sum(keys[i].width for i in idx) + 14 * (len(idx) - 1)
        x = W / 2 - total / 2
        for i in idx:
            target[i] = (x + keys[i].width / 2, 96 + r * 80)
            x += keys[i].width + 14
    fade = 1 - clamp01((t - t_out) / 0.35)
    for i, ((lbl, (tp, bt), org, r), kk) in enumerate(zip(HOOK_BADGES, keys)):
        ta = t_brand + i * 0.22                       # first badge exactly on 'Dodge'
        if t < ta:
            continue
        ox, oy = scr(org)
        burst(L, ox, oy, t - ta, tp)
        p = ease_back(clamp01((t - ta) / 0.45))
        sc = lerp(0.25, 1.0, p)
        cx, cy = lerp(ox, target[i][0], ease_out(clamp01((t - ta) / 0.45))), lerp(oy, target[i][1], p)
        kim = kk if abs(sc - 1) < 0.01 else kk.resize((max(1, int(kk.width * sc)), max(1, int(kk.height * sc))), Image.BILINEAR)
        if fade < 1:
            a = np.asarray(kim).copy(); a[..., 3] = (a[..., 3] * fade).astype(np.uint8); kim = Image.fromarray(a)
        if fade > 0:
            paste_clip(L, kim, int(cx - kim.width / 2), int(cy - kim.height / 2))



# ======================================================================= helpers
def feat_xy(info, key, sc, fx, fy):
    im = _V.car_base(key, sc)
    f = sc / C.PX_MM_RENDER
    pad = 80 * f
    return info['x0'] + pad + fx * (im.width - 2 * pad), info['y0'] + pad + fy * (im.height - 2 * pad), im.width - 2 * pad, im.height - 2 * pad


def circle_on(L, t, t0, cars, key, fx, fy, rx, ry, col=YEL):
    c = car_of(cars, key)
    if not c or t < t0:
        return
    _, st, info = c
    x, y, w, h = feat_xy(info, key, st['sc'], fx, fy)
    ellipse_draw(L, x, y, rx * w, ry * h, t - t0, col=col)


def red_x(L, x, y, s, tr, width=14):
    if tr < 0:
        return
    d = ImageDraw.Draw(L)
    p = ease_out(clamp01(tr / 0.25))
    d.line([(x - s, y - s), (x - s + 2 * s * p, y - s + 2 * s * p)], fill=RED, width=width)
    if tr > 0.12:
        q = ease_out(clamp01((tr - 0.12) / 0.25))
        d.line([(x + s, y - s), (x + s - 2 * s * q, y - s + 2 * s * q)], fill=RED, width=width)


def name_key(L, t, label, t0, style='yellow', size=84, hi_t=None):
    boxes = bar(L, t, [(label, style, size)], y=BAR_Y, t0=t0)
    if hi_t is not None:
        bx = boxes[0]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 26, bx[3] / 2 + 22, t - hi_t)
    return boxes


def keys_row(L, t, items, t0, size=74, gap=16, y=None):
    keys = [(l, s if t >= ton else 'ghost', size) for l, s, ton in items]
    return bar(L, t, keys, y=BAR_Y if y is None else y, t0=t0, gap=gap)


def circle_key(L, t, boxes, i, t0):
    if t >= t0:
        bx = boxes[i]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 22, bx[3] / 2 + 18, t - t0)


def ghost_behind(L, key, front_key, align='rear'):
    Lf = CAR_META[front_key]['L'] * SC
    Lg = CAR_META[key]['L'] * SC
    cx = CX - Lf / 2 + Lg / 2 if align == 'rear' else CX + Lf / 2 - Lg / 2
    draw_car(L, key, cx, GY, SC, ghost=True)




# ======================================================================= timeline
def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('PURPLE', a('S R T', 1), a('R T means'))
    seg('RT', a('R T means'), a('Scat'))
    seg('SCATPACK', a('Scat'), a('392'))
    seg('SRT392', a('392'), a('Then the'))
    seg('HELLCAT', a('Then the'), a('Redeye'))
    seg('REDEYE', a('Redeye'), a('Demon', 1))
    seg('DEMON170', a('Demon', 1), a('Jailbreak', 1), burnout=True)
    seg('REDEYE', a('Jailbreak', 1), a("Here's"))
    seg('CHARGER_HELLCAT', a('The Hellcat', 2), a('The new'), swaps=[(a('Challenger'), 'HELLCAT')])
    seg('CHARGER_SIXPACK', a('The new'), a('Today'))
    seg('DURANGO', a('Today'), a('So a'))
    seg('DURANGO', a('So a'), a('And if you'))


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('S R T', 1) + 0.45:
        hook(L, t)
    road = between(t, a('So a'), a('And if you'))
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('S R T', 1):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not road:
            ground_line(L, t, GY)
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def word_under(L, t, boxes, i, text, t0, col=INK):
    if t >= t0:
        bx = boxes[i]
        pop(L, word_lbl(text, 40, col), bx[0], bx[1] + bx[3] / 2 + 40, t - t0)


def hp_seq(top, n=28, plus=''):
    return [f'{int(top * k / n):,} HP' for k in range(n)] + [f'{top:,}{plus} HP']


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 470
    # ---- SRT = Street and Racing Technology, Dodge's performance division
    if between(t, a('S R T', 1), a('R T means')):
        boxes = keys_row(L, t, [('S', 'red', a('S R T', 1)), ('R', 'red', a('R', 1)), ('T', 'red', a('T', 1))], a('S R T', 1), size=96, gap=90)
        word_under(L, t, boxes, 0, 'STREET', a('Street'))
        word_under(L, t, boxes, 1, 'RACING', a('Racing'))
        word_under(L, t, boxes, 2, 'TECHNOLOGY', a('Technology'))
        if t >= a('performance'):
            pop(L, icon('gauge', 120), RX, IY + 10, t - a('performance'))
    # ---- R/T = Road and Track, the entry muscle trim
    if between(t, a('R T means'), a('Scat')):
        boxes = keys_row(L, t, [('R', 'orange', a('R T means')), ('T', 'orange', a('T', 2))], a('R T means'), size=96, gap=120)
        word_under(L, t, boxes, 0, 'ROAD', a('Road'))
        word_under(L, t, boxes, 1, 'TRACK', a('Track'))
        if t >= a('entry'):
            pop(L, stairs(0), RX, IY, t - a('entry'))
    # ---- Scat Pack: next step up; from the sixties, a play on Sinatra's Rat Pack
    if between(t, a('Scat'), a('392')):
        name_key(L, t, 'SCAT PACK', a('Scat'), 'blue', 84, hi_t=a('Scat'))
        if between(t, a('next step'), a('The name')):
            pop(L, stairs(1), RX, IY, t - a('next step'))
        if between(t, a('sixties'), a('Rat Pack')):
            pop(L, keycap('1960s', 'gold', 54, pad=14), RX, IY, t - a('sixties'))
        if t >= a("Sinatra's"):
            pop(L, mic(130), LX, IY, t - a("Sinatra's"))
        if t >= a('Rat Pack'):
            pop(L, keycap('RAT PACK', 'dark', 46, pad=14), RX - 20, IY, t - a('Rat Pack'))
    # ---- 392 = cubic inches = 6.4 litre Hemi V8
    if between(t, a('392'), a('Then the')):
        name_key(L, t, '392', a('392'), 'green', 96, hi_t=a('392'))
        if t >= a('cubic inches'):
            pop(L, cube(120), LX, IY, t - a('cubic inches'))
        if between(t, a('6.4'), a('Hemi')):
            pop(L, keycap('6.4 L', 'dark', 56, pad=14), RX, IY, t - a('6.4'))
        if t >= a('Hemi'):
            pop(L, keycap('HEMI V8', 'orange', 50, pad=14), RX - 20, IY, t - a('Hemi'))
    # ---- Hellcat: WW2 Grumman F6F fighter; supercharger; 6.2 litres, 700+ hp
    if between(t, a('Then the'), a('Redeye')):
        boxes = keys_row(L, t, [('HELLCAT', 'red', a('Hellcat', 2)), ('F6F', 'blue', a('F6F'))], a('Hellcat', 2), size=84, gap=20)
        circle_key(L, t, boxes, 1 if t >= a('F6F') else 0, a('F6F') if t >= a('F6F') else a('Hellcat', 2))
        plane_fly(L, t, a('World'), a('supercharger') - 0.6)      # gone before the engine pops on 'supercharger'
        if t >= a('supercharger'):
            pop(L, src_img('ENGINE_SC.png', 270), 540, 450, t - a('supercharger'))
        if t >= a('6.2'):
            pop(L, keycap('6.2 L', 'dark', 52, pad=14), LX, IY, t - a('6.2'))
        if t >= a('700'):
            counter_key(L, t, RX, IY, hp_seq(700, plus='+'), a('700'), step=0.024, style='red', size=46)
    # ---- Redeye: more power, red eye on the badge
    if between(t, a('Redeye'), a('Demon', 1)):
        name_key(L, t, 'REDEYE', a('Redeye'), 'red', 90, hi_t=a('Redeye'))
        if t >= a('more power'):
            pop(L, icon('gauge', 120), LX, IY + 10, t - a('more power'))
        if t >= a('red eye'):
            pop(L, red_eye(170), RX, IY, t - a('red eye'))
    # ---- Demon: drag strip monster; Demon 170, 1,025 hp, E85
    if between(t, a('Demon', 1), a('Jailbreak', 1)):
        if t < a('170', 1):
            name_key(L, t, 'DEMON', a('Demon', 1), 'dark', 90, hi_t=a('Demon', 1))
        else:
            name_key(L, t, 'DEMON 170', a('170', 1), 'dark', 84, hi_t=a('170', 1))
        if between(t, a('drag strip'), a('170', 2)):
            lit = min(3, int((t - a('drag strip')) / 0.18))
            pop(L, drag_tree(150, lit), LX, IY, t - a('drag strip'))
        if between(t, a('1,025'), a('E85')):
            counter_key(L, t, RX, IY, hp_seq(1025), a('1,025'), step=0.024, style='red', size=46)
        if t >= a('170', 2):
            pop(L, keycap('170', 'gold', 56, pad=14), LX, IY, t - a('170', 2))
        if t >= a('E85'):
            pop(L, pump((60, 170, 60), 'E85', 150), RX, IY + 10, t - a('E85'))
    # ---- Jailbreak: break the ordering rules, mix any options
    if between(t, a('Jailbreak', 1), a("Here's")):
        name_key(L, t, 'JAILBREAK', a('Jailbreak', 1), 'orange', 84, hi_t=a('Jailbreak', 1))
        if t >= a('means', 2):
            pop(L, padlock(t >= a('break'), 130), LX, IY, t - a('means', 2))
        if t >= a('mix'):
            swatches(L, t, a('mix'), 670, IY)
    # ---- the twist
    if between(t, a("Here's"), a('The Hellcat', 2)):
        pop(L, icon('question', 150), 540, 560, t - a("Here's"))
    # ---- Hellcat Charger and Challenger died in 2023
    if between(t, a('The Hellcat', 2), a('The new')):
        boxes = keys_row(L, t, [('CHARGER', 'dark', a('Charger', 1)), ('CHALLENGER', 'dark', a('Challenger'))], a('The Hellcat', 2), size=64, gap=20)
        circle_key(L, t, boxes, 1 if t >= a('Challenger') else 0, a('Challenger') if t >= a('Challenger') else a('Charger', 1))
        c = car_of(cars, 'HELLCAT') or car_of(cars, 'CHARGER_HELLCAT')
        if c and t >= a('died'):
            _, st, info = c
            red_x(L, st['cx'], GY - 150, 140, t - a('died'), width=18)
        if t >= a('2023'):
            pop(L, keycap('2023', 'dark', 56, pad=14), RX, IY - 20, t - a('2023'))
    # ---- new Charger: Sixpack six cylinder, or fully electric Daytona
    if between(t, a('The new'), a('Today')):
        boxes = keys_row(L, t, [('SIXPACK', 'blue', a('Sixpack')), ('DAYTONA', 'teal', a('Daytona'))], a('The new'), size=72, gap=20)
        if t >= a('Sixpack'):
            circle_key(L, t, boxes, 1 if t >= a('Daytona') else 0, a('Daytona') if t >= a('Daytona') else a('Sixpack'))
        if t >= a('six cylinder'):
            pop(L, cylinders(6, size=40), LX + 40, IY, t - a('six cylinder'))
        if t >= a('fully electric'):
            pop(L, icon('bolt', 120), RX, IY, t - a('fully electric'))
    # ---- the Hellcat lives on in the Durango, a family SUV with 710 hp
    if between(t, a('Today'), a('So a')):
        boxes = keys_row(L, t, [('HELLCAT', 'red', a('Hellcat', 6)), ('DURANGO', 'dark', a('Durango', 1))], a('Today'), size=72, gap=20)
        if t >= a('Durango', 1):
            circle_key(L, t, boxes, 1, a('Durango', 1))
        if t >= a('family SUV', 1):
            for j in range(4):
                pp = person('f%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110), (170, 120, 60)][j]).resize((66, 76) if j < 2 else (50, 58))
                pop(L, pp, 110 + j * 66, IY + (0 if j < 2 else 8), t - a('family SUV', 1) - j * 0.06)
        if t >= a('710'):
            counter_key(L, t, RX, IY, hp_seq(710), a('710'), step=0.024, style='red', size=46)
    # ---- recap: Durango SRT Hellcat Jailbreak
    if between(t, a('So a'), a('And if you')):
        items = [('DURANGO', 'dark', a('Durango', 2)), ('SRT', 'red', a('S R T', 2)), ('HELLCAT', 'red', a('Hellcat', 7)),
                 ('JAILBREAK', 'orange', a('Jailbreak', 2))]
        boxes = keys_row(L, t, items, a('So a'), size=40, gap=8)
        cur = None
        for tt, i in [(a('three row'), 0), (a('supercharged'), 2), (a('options', 2), 3)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('three row'), a('supercharged')):
            for j in range(4):
                pp = person('f%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110), (170, 120, 60)][j]).resize((66, 76) if j < 2 else (50, 58))
                pop(L, pp, 110 + j * 66, IY + (0 if j < 2 else 8), t - a('three row') - j * 0.06)
            pop(L, keycap('3 ROWS', 'dark', 46, pad=12), RX, IY, t - a('three row'))
        if between(t, a('supercharged'), a('options', 2)):
            pop(L, src_img('ENGINE_SC.png', 250), RX - 20, IY - 10, t - a('supercharged'))
        if t >= a('options', 2):
            swatches(L, t, a('options', 2), 540, IY)
    if a('And if you') <= t < END - 0.25:
        C.cheat_sheet(L, t - a('And if you'))



BG = None


def render(t, fi):
    global BG
    if BG is None:
        BG = make_background().convert('RGBA')
        build()
    fr = BG.copy()
    tt = t if t < END - 0.25 else 0.02
    L = scene_layer(tt)
    ox, oy = shake_offset(tt)
    fr.alpha_composite(L, (ox, oy))
    draw_caption(fr, t)
    draw_character(fr, t, fi)
    return fr.convert('RGB')


def main():
    args = sys.argv[1:]
    if args and args[0] == '--frames':
        os.makedirs(os.path.join(B, 'frames'), exist_ok=True)
        for s in args[1].split(','):
            t = float(s)
            render(t, int(t * FPS)).save(os.path.join(B, 'frames', f'f_{t:06.2f}.png'))
        return
    n_all = int(END * FPS)
    rng = range(n_all)
    out = os.path.join(B, 'video_noaudio.mp4')
    if args and args[0] == '--chunk':            # parallel render: --chunk i n  -> build/part_i.mp4
        i, n = int(args[1]), int(args[2])
        a0, a1 = n_all * i // n, n_all * (i + 1) // n
        rng = range(a0, a1)
        out = os.path.join(B, f'part_{i}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fi in rng:
        p.stdin.write(render(fi / FPS, fi).tobytes())
        if fi % 300 == 0:
            print('frame', fi, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out)


if __name__ == '__main__':
    main()

