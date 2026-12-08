"""Episode 18: "Every Kia name explained in one minute" (Style 1, 60 fps).
Rear-view badge hook (rules 4a), OLD graph-paper grid background (user test, 8 Dec 2026), no header, character played exactly as supplied.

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
SC = V.SC = 0.155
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
HOOK_TOP = 330
HOOK_ZOOM = 0.3
HOOK_ZOOM_ANCHOR = (540, 960)
HOOK_BADGES = [  # label, colours, origin on the tailgate (source px), row
    ('KIA', ((230, 60, 52), (165, 28, 22)), (770, 410), 0),
    ('SPORTAGE', ((70, 74, 82), (30, 32, 36)), (768, 480), 1),
]
TAIL_LIGHTS = [(400, 395), (1140, 395)]
LOGO_BOX = (680, 380, 862, 442)


@functools.lru_cache(None)
def hook_car():
    from import_cars import remove_bg
    im = remove_bg(Image.open(os.path.join(HERE, 'cars_src', 'HOOK_REAR.png'))).convert('RGBA')
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 25, 0, a[..., 3])
    lum = a[..., :3].astype(int).mean(2)
    below = np.zeros(lum.shape, bool); below[1150:] = True         # ground showing between the rear tyres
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


def T_OUT():
    return ph('Kia', 2)


def hook_zoom(t):
    p = clamp01(t / T_OUT())
    return 1 + HOOK_ZOOM * (p * p * (3 - 2 * p) * 0.35 + p * 0.65)     # slow, almost linear, eased at both ends




# ======================================================================= episode 15 body
from compose_audi import pump
from compose_amg import person
import compose2 as _V

# Sync rule: every visual starts exactly when its word starts (onsets snapped by refine_onsets.py).


def between(t, a, b):
    return a <= t < b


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
def leather(col=(120, 70, 35), w=150):
    S = 3
    im = Image.new('RGBA', (w * S, int(w * 0.75) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W_, H_ = im.size
    d.rounded_rectangle((6 * S, 6 * S, W_ - 6 * S, H_ - 6 * S), radius=22 * S, fill=col, outline=INK, width=5 * S)
    m = 20 * S
    for x in range(m, W_ - m, 16 * S):
        d.line((x, m, x + 8 * S, m), fill=(240, 220, 190), width=3 * S)
        d.line((x, H_ - m, x + 8 * S, H_ - m), fill=(240, 220, 190), width=3 * S)
    for k in range(3):
        y = H_ * (0.35 + 0.15 * k)
        d.line((m + 10 * S, y, W_ - m - 10 * S, y), fill=tuple(max(0, c - 30) for c in col), width=3 * S)
    return im.resize((w, int(w * 0.75)), Image.LANCZOS)


@functools.lru_cache(None)
def turbo_icon(size=150):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((s * 0.55, s * 0.12, s * 0.95, s * 0.36), fill=(170, 174, 180), outline=INK, width=5 * S)
    d.ellipse((s * 0.08, s * 0.18, s * 0.82, s * 0.92), fill=(196, 200, 206), outline=INK, width=6 * S)
    d.ellipse((s * 0.28, s * 0.38, s * 0.62, s * 0.72), fill=(120, 124, 130), outline=INK, width=5 * S)
    for k in range(6):
        ang = k * math.pi / 3
        d.line((s * 0.45, s * 0.55, s * 0.45 + s * 0.15 * math.cos(ang), s * 0.55 + s * 0.15 * math.sin(ang)), fill=INK, width=4 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def factory(size=160):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((s * 0.72, s * 0.12, s * 0.84, s * 0.5), fill=(150, 154, 160), outline=INK, width=5 * S)
    pts = [(s * 0.06, s * 0.9), (s * 0.06, s * 0.5), (s * 0.3, s * 0.34), (s * 0.3, s * 0.5), (s * 0.54, s * 0.34), (s * 0.54, s * 0.5),
           (s * 0.94, s * 0.5), (s * 0.94, s * 0.9)]
    d.polygon(pts, fill=(200, 204, 210), outline=INK, width=6 * S)
    for k in range(3):
        x = s * (0.16 + 0.26 * k)
        d.rectangle((x, s * 0.62, x + s * 0.14, s * 0.76), fill=(120, 180, 240), outline=INK, width=4 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def cylinders(n, size=46):
    """Row of pistons."""
    S = 3
    pw, ph_ = size * S, int(size * 1.35) * S
    p = Image.new('RGBA', (pw + 8 * S, ph_ + 8 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rectangle((pw * 0.38, ph_ * 0.45, pw * 0.62, ph_ + 2 * S), fill=(120, 124, 130), outline=INK, width=3 * S)
    d.rounded_rectangle((4 * S, 4 * S, pw, ph_ * 0.62), radius=8 * S, fill=(196, 200, 206), outline=INK, width=4 * S)
    for k in range(2):
        y = ph_ * (0.16 + 0.1 * k)
        d.line((10 * S, y, pw - 6 * S, y), fill=INK, width=2 * S)
    gap = 10 * S
    out = Image.new('RGBA', (n * (p.width + gap), p.height), (0, 0, 0, 0))
    for i in range(n):
        out.alpha_composite(p, (i * (p.width + gap), 0))
    return out.resize((out.width // S, out.height // S), Image.LANCZOS)


@functools.lru_cache(None)
def trailer(w=200):
    """Small boat-less flat trailer with a box load and a tow bar (towing)."""
    S = 3
    h = int(w * 0.6)
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    X = lambda v: (5 + v * w) * S
    Y = lambda v: (5 + v * h) * S
    d.rectangle((X(0.22), Y(0.08), X(0.95), Y(0.6)), fill=(250, 150, 40), outline=INK, width=5 * S)
    d.line((X(0.22), Y(0.34), X(0.95), Y(0.34)), fill=INK, width=3 * S)
    d.rectangle((X(0.15), Y(0.6), X(1.0), Y(0.72)), fill=(90, 94, 100), outline=INK, width=4 * S)
    d.line((X(0.0), Y(0.66), X(0.15), Y(0.66)), fill=INK, width=6 * S)
    d.ellipse((X(0.0) - 4 * S, Y(0.66) - 8 * S, X(0.0) + 12 * S, Y(0.66) + 8 * S), fill=(170, 174, 180), outline=INK, width=3 * S)
    d.ellipse((X(0.5), Y(0.62), X(0.72), Y(0.98)), fill=(40, 42, 46), outline=INK, width=4 * S)
    d.ellipse((X(0.57), Y(0.73), X(0.65), Y(0.87)), fill=(170, 174, 180))
    return im.resize((w + 10, h + 10), Image.LANCZOS)


@functools.lru_cache(None)
def crate(size=140):
    """Stacked cargo boxes (hauling)."""
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (x0, y0, x1, y1) in [(0.06, 0.46, 0.5, 0.94), (0.5, 0.46, 0.94, 0.94), (0.28, 0.06, 0.72, 0.46)]:
        d.rectangle((s * x0, s * y0, s * x1, s * y1), fill=(214, 168, 110), outline=INK, width=5 * S)
        d.line((s * (x0 + x1) / 2, s * y0, s * (x0 + x1) / 2, s * (y0 + 0.14)), fill=(150, 100, 50), width=6 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def checklist(size=150, code='Z71'):
    """Order sheet with a ticked option code (internal option code)."""
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, int(s * 1.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * 0.08, s * 0.04, s * 0.92, s * 1.16), radius=12 * S, fill=WHITE, outline=INK, width=5 * S)
    f = font(FONT_BLACK, int(s * 0.17))
    for i in range(3):
        y = s * (0.22 + 0.3 * i)
        d.rectangle((s * 0.16, y - s * 0.07, s * 0.3, y + s * 0.07), outline=INK, width=4 * S)
        if i == 1:
            d.line((s * 0.17, y, s * 0.22, y + s * 0.06, s * 0.33, y - s * 0.1), fill=(40, 170, 80), width=7 * S)
            d.text((s * 0.38, y), code, font=f, fill=INK, anchor='lm')
        else:
            d.line((s * 0.38, y, s * 0.82, y), fill=(180, 184, 190), width=8 * S)
    return im.resize((size, int(size * 1.2)), Image.LANCZOS)


@functools.lru_cache(None)
def mexico_flag(w=150):
    h = int(w * 0.6)
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, 5 + w / 3, h + 5), fill=(0, 104, 71))
    d.rectangle((5 + w / 3, 5, 5 + 2 * w / 3, h + 5), fill=WHITE)
    d.rectangle((5 + 2 * w / 3, 5, w + 5, h + 5), fill=(206, 17, 38))
    cx, cy, r = 5 + w / 2, 5 + h / 2, h * 0.17
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(140, 90, 40))
    d.rectangle((5, 5, w + 5, h + 5), outline=INK, width=6)
    return im


def people(L, t, t0, x, y):
    for j in range(4):
        pp = person('f%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110), (170, 120, 60)][j]).resize((66, 76) if j < 2 else (50, 58))
        pop(L, pp, x - 100 + j * 66, y + (0 if j < 2 else 8), t - t0 - j * 0.06)


def hook(L, t):
    t_brand = ph('Kia', 1)
    t_out = T_OUT()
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
            target[i] = (x + keys[i].width / 2, 120 + r * 80)
            x += keys[i].width + 14
    fade = 1 - clamp01((t - t_out) / 0.35)
    for i, ((lbl, (tp, bt), org, r), kk) in enumerate(zip(HOOK_BADGES, keys)):
        ta = t_brand + i * 0.22                       # first badge exactly on 'Chevy'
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
@functools.lru_cache(None)
def gearstick(size=150):
    S = 3; s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * 0.1, s * 0.62, s * 0.9, s * 0.92), radius=12 * S, fill=(60, 64, 72), outline=INK, width=5 * S)
    for x in (0.3, 0.5, 0.7):
        d.line((s * x, s * 0.68, s * x, s * 0.86), fill=(170, 174, 180), width=4 * S)
    d.line((s * 0.3, s * 0.77, s * 0.7, s * 0.77), fill=(170, 174, 180), width=4 * S)
    d.line((s * 0.5, s * 0.66, s * 0.5, s * 0.3), fill=(150, 154, 160), width=10 * S)
    d.ellipse((s * 0.34, s * 0.06, s * 0.66, s * 0.38), fill=(30, 30, 34), outline=INK, width=5 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def screen_icon(w=170):
    S = 2; h = int(w * 0.66)
    im = Image.new('RGBA', ((w + 12) * S, (h + 40) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6 * S, 6 * S, (w + 6) * S, (h + 6) * S), radius=14 * S, fill=(40, 42, 48), outline=INK, width=5 * S)
    d.rounded_rectangle((18 * S, 18 * S, (w - 6) * S, (h - 6) * S), radius=8 * S, fill=(70, 150, 230))
    d.rectangle((24 * S, 26 * S, (w * 0.5) * S, (h * 0.5) * S), fill=(140, 200, 255))
    d.rectangle(((w * 0.56) * S, 26 * S, (w - 14) * S, (h * 0.5) * S), fill=(110, 230, 160))
    d.rectangle((24 * S, (h * 0.58) * S, (w - 14) * S, (h - 14) * S), fill=(230, 236, 244))
    d.polygon([((w / 2 - 14) * S, (h + 6) * S), ((w / 2 + 26) * S, (h + 6) * S), ((w / 2 + 18) * S, (h + 32) * S), ((w / 2 - 6) * S, (h + 32) * S)],
              fill=(60, 64, 72), outline=INK)
    return im.resize((w + 12, h + 40), Image.LANCZOS)


@functools.lru_cache(None)
def usa_flag(w=170):
    h = int(w * 0.56); S = 2
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(7):
        y0 = 5 + i * h / 6.5
        d.rectangle((5 * S, y0 * S, (w + 5) * S, min(h + 5, y0 + h / 13) * S), fill=(190, 30, 45))
        if i < 6:
            d.rectangle((5 * S, (y0 + h / 13) * S, (w + 5) * S, (y0 + h / 6.5) * S), fill=WHITE)
    d.rectangle((5 * S, 5 * S, (5 + w * 0.42) * S, (5 + h * 0.54) * S), fill=(40, 60, 140))
    for r in range(4):
        for c in range(5):
            x, y = 5 + w * 0.42 * (c + 0.6) / 5.2, 5 + h * 0.54 * (r + 0.6) / 4.2
            d.ellipse(((x - 2.5) * S, (y - 2.5) * S, (x + 2.5) * S, (y + 2.5) * S), fill=WHITE)
    d.rectangle((5 * S, 5 * S, (w + 5) * S, (h + 5) * S), outline=INK, width=6 * S)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


@functools.lru_cache(None)
def honda_badge(size=160):
    """Red Honda 'H' emblem (as on the Type R)."""
    S = 3; s = size * S
    im = Image.new('RGBA', (s, int(s * 0.86)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w, h = s, int(s * 0.86)
    d.rounded_rectangle((6 * S, 6 * S, w - 6 * S, h - 6 * S), radius=30 * S, fill=(200, 205, 212), outline=INK, width=5 * S)
    d.rounded_rectangle((16 * S, 16 * S, w - 16 * S, h - 16 * S), radius=24 * S, fill=(215, 25, 35))
    sw = 0.2 * w
    d.polygon([(0.2 * w, 0.2 * h), (0.2 * w + sw, 0.22 * h), (0.2 * w + sw, 0.78 * h), (0.24 * w, 0.8 * h)], fill=WHITE)
    d.polygon([(0.8 * w, 0.2 * h), (0.8 * w - sw, 0.22 * h), (0.8 * w - sw, 0.78 * h), (0.76 * w, 0.8 * h)], fill=WHITE)
    d.polygon([(0.2 * w + sw, 0.44 * h), (0.8 * w - sw, 0.44 * h), (0.8 * w - sw, 0.58 * h), (0.2 * w + sw, 0.58 * h)], fill=WHITE)
    return im.resize((size, int(size * 0.86)), Image.LANCZOS)


@functools.lru_cache(None)
def mini_car(key, k=0.7):
    return _V.car_base(key, SC * k)


@functools.lru_cache(None)
def up_arrow(size=140, col=(60, 190, 90)):
    S = 3; s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0.5, 0.04), (0.92, 0.48), (0.66, 0.48), (0.66, 0.96), (0.34, 0.96), (0.34, 0.48), (0.08, 0.48)]
    d.polygon([(x * s, y * s) for x, y in pts], fill=col, outline=INK, width=6 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def kia_logo(w=380):
    """The real new Kia logo, cut from the user's rear-view image (the one people read as 'KN')."""
    src = Image.open(os.path.join(HERE, 'cars_src', 'HOOK_REAR.png')).convert('RGB')
    crop = src.crop(LOGO_BOX)
    h = int(w * crop.height / crop.width)
    crop = crop.resize((w, h), Image.LANCZOS)
    S = 2
    im = Image.new('RGBA', ((w + 40) * S, (h + 46) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8 * S, 14 * S, (w + 32) * S, (h + 42) * S), radius=22 * S, fill=(0, 0, 0, 80))
    d.rounded_rectangle((4 * S, 4 * S, (w + 32) * S, (h + 32) * S), radius=22 * S, fill=INK)
    im = im.resize((w + 40, h + 46), Image.LANCZOS)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=255)
    im.paste(crop, (14, 14), m)
    return im


@functools.lru_cache(None)
def search_bar(text, w=620):
    h = 96; S = 2
    im = Image.new('RGBA', ((w + 16) * S, (h + 20) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8 * S, 14 * S, (w + 8) * S, (h + 14) * S), radius=h * S // 2, fill=(0, 0, 0, 70))
    d.rounded_rectangle((4 * S, 4 * S, (w + 4) * S, (h + 4) * S), radius=h * S // 2, fill=WHITE, outline=INK, width=5 * S)
    cx, cy, r = 58 * S, (h / 2 + 2) * S, 20 * S
    d.ellipse((cx - r, cy - r - 6 * S, cx + r, cy + r - 6 * S), outline=(80, 84, 90), width=6 * S)
    d.line((cx + 13 * S, cy + 8 * S, cx + 30 * S, cy + 25 * S), fill=(80, 84, 90), width=7 * S)
    d.text((104 * S, cy), text, font=font(FONT_BLACK, 50 * S), fill=INK, anchor='lm')
    return im.resize((w + 16, h + 20), Image.LANCZOS)


@functools.lru_cache(None)
def browser(title, w=600):
    h = 300; S = 2
    im = Image.new('RGBA', ((w + 16) * S, (h + 20) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8 * S, 14 * S, (w + 8) * S, (h + 14) * S), radius=20 * S, fill=(0, 0, 0, 70))
    d.rounded_rectangle((4 * S, 4 * S, (w + 4) * S, (h + 4) * S), radius=20 * S, fill=WHITE, outline=INK, width=5 * S)
    d.rounded_rectangle((4 * S, 4 * S, (w + 4) * S, 62 * S), radius=20 * S, fill=(205, 208, 214), outline=INK, width=5 * S)
    d.rectangle((9 * S, 40 * S, (w - 1) * S, 60 * S), fill=(205, 208, 214))
    d.line((4 * S, 62 * S, (w + 4) * S, 62 * S), fill=INK, width=5 * S)
    for i, c in enumerate([(235, 90, 80), (240, 190, 60), (90, 190, 100)]):
        d.ellipse(((26 + i * 34) * S, 22 * S, (48 + i * 34) * S, 44 * S), fill=c, outline=INK, width=2 * S)
    lines, cur = [], ''
    for wd in title.split():
        if len(cur) + len(wd) > 12 and cur:
            lines.append(cur); cur = wd
        else:
            cur = (cur + ' ' + wd).strip()
    if cur:
        lines.append(cur)
    for i, ln in enumerate(lines):
        d.text((40 * S, (96 + i * 70) * S), ln, font=font(FONT_BLACK, 58 * S), fill=INK, anchor='lt')
    for i in range(3):
        y = (96 + len(lines) * 70 + 14 + i * 26) * S
        if y < (h - 10) * S:
            d.rounded_rectangle((40 * S, y, (w - 60 - i * 90) * S, y + 12 * S), radius=6 * S, fill=(210, 212, 216))
    return im.resize((w + 16, h + 20), Image.LANCZOS)


@functools.lru_cache(None)
def italy_flag(w=170):
    h = int(w * 0.66); S = 2
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, c in enumerate([(0, 146, 70), WHITE, (206, 43, 55)]):
        d.rectangle(((5 + i * w / 3) * S, 5 * S, (5 + (i + 1) * w / 3) * S, (h + 5) * S), fill=c)
    d.rectangle((5 * S, 5 * S, (w + 5) * S, (h + 5) * S), outline=INK, width=6 * S)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


@functools.lru_cache(None)
def korea_flag(w=170):
    h = int(w * 0.66); S = 3
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((5 * S, 5 * S, (w + 5) * S, (h + 5) * S), fill=WHITE)
    cx, cy, r = (5 + w / 2) * S, (5 + h / 2) * S, h * 0.25 * S
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(205, 46, 58))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 0, 180, fill=(0, 71, 160))
    d.ellipse((cx - r, cy - r / 2, cx, cy + r / 2), fill=(205, 46, 58))
    d.ellipse((cx, cy - r / 2, cx + r, cy + r / 2), fill=(0, 71, 160))
    for sx, sy in [(-1, -1), (1, 1), (-1, 1), (1, -1)]:
        bx, by = cx + sx * w * 0.32 * S, cy + sy * h * 0.3 * S
        for k in range(3):
            o = (k - 1) * 9 * S
            d.line((bx - 14 * S + o * sy * sx * 0, by + o - 0, bx + 14 * S, by + o), fill=INK, width=5 * S)
    d.rectangle((5 * S, 5 * S, (w + 5) * S, (h + 5) * S), outline=INK, width=6 * S)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


@functools.lru_cache(None)
def ski_mountain(w=190):
    h = int(w * 0.72); S = 3
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P = lambda x, y: ((5 + x * w) * S, (5 + y * h) * S)
    d.polygon([P(0, 1), P(0.36, 0.22), P(0.62, 0.62), P(0.72, 0.42), P(1, 1)], fill=(120, 140, 170), outline=INK, width=5 * S)
    d.polygon([P(0.36, 0.22), P(0.47, 0.39), P(0.4, 0.36), P(0.34, 0.42), P(0.27, 0.36)], fill=WHITE)
    d.polygon([P(0.72, 0.42), P(0.79, 0.55), P(0.73, 0.52), P(0.68, 0.5)], fill=WHITE)
    for k in range(2):                                   # two skis + poles
        d.line((P(0.1 + k * 0.06, 0.92)[0], P(0, 0.92)[1], P(0.44 + k * 0.06, 0.74)[0], P(0, 0.74)[1]), fill=(220, 40, 40), width=6 * S)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


@functools.lru_cache(None)
def dealer_shop(w=200):
    h = int(w * 0.8); S = 3
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    P = lambda x, y: ((5 + x * w) * S, (5 + y * h) * S)
    d.rectangle((*P(0.06, 0.34), *P(0.94, 1)), fill=(235, 236, 240), outline=INK, width=5 * S)
    d.rectangle((*P(0, 0.06), *P(1, 0.36)), fill=(30, 32, 36), outline=INK, width=5 * S)
    d.text(P(0.5, 0.21), 'KIA', font=font(FONT_BLACK, int(h * 0.24 * S)), fill=WHITE, anchor='mm')
    d.rectangle((*P(0.14, 0.48), *P(0.58, 0.88)), fill=(150, 200, 240), outline=INK, width=4 * S)
    d.rectangle((*P(0.66, 0.5), *P(0.86, 1)), fill=(110, 116, 126), outline=INK, width=4 * S)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


def type_text(full, t, starts):
    """Reveal the words of `full` as each start time passes."""
    words = full.split()
    n = sum(1 for s in starts if t >= s)
    return ' '.join(words[:n])


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('SPORTAGE', T_OUT(), a('Now'))
    seg('K4', a('K4'), a('K5'))
    seg('K5', a('K5'), a('Seltos'))
    seg('SELTOS', a('Seltos'), a('Sportage'))
    seg('SPORTAGE', a('Sportage'), a('Sorento'))
    seg('SORENTO', a('Sorento'), a('Telluride', 1))
    seg('TELLURIDE_EX', a('Telluride', 1), a('Carnival'))
    seg('CARNIVAL', a('Carnival'), a('E V means'))
    seg('EV6', a('E V means'), a('L X'), swaps=[(a('E V 9'), 'EV9')])
    seg('TELLURIDE_LX', a('L X'), a('S adds'))
    seg('TELLURIDE_S', a('S adds'), a('E X adds'))
    seg('TELLURIDE_EX', a('E X adds'), a('S X is'))
    seg('TELLURIDE_SX', a('S X is'), a('and S X'))
    seg('TELLURIDE_SX_PRESTIGE', a('and S X'), a('X Line'))
    seg('TELLURIDE_X_LINE', a('X Line'), a('X Pro adds'))
    seg('TELLURIDE_X_PRO', a('X Pro adds'), a('G T Line'))
    seg('K5_GT_LINE', a('G T Line'), a('while G T'))
    seg('K5_GT', a('while G T'), a('The Telluride is'))
    seg('TELLURIDE_SX_PRESTIGE', a('The Telluride is'), a('So a'))
    seg('TELLURIDE_X_PRO', a('So a'), a('And if you'))


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < T_OUT() + 0.45:
        hook(L, t)
    road = between(t, a('So a'), a('And if you'))
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= T_OUT():
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not road:
            ground_line(L, t, GY)
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def word_under(L, t, boxes, i, text, t0, col=INK, size=40):
    if t >= t0:
        bx = boxes[i]
        pop(L, word_lbl(text, size, col), bx[0], bx[1] + bx[3] / 2 + 40, t - t0)


def cur_of(t, pairs):
    cur = None
    for tt, i in pairs:
        if t >= tt:
            cur = (tt, i)
    return cur


def crown_on(L, t, t0, cars, key, size=120):
    c = car_of(cars, key)
    if c and t >= t0:
        _, st, info = c
        drop(L, icon('crown', size), st['cx'] - 40, info['top'] - 50, t - t0, from_y=-150)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 470
    # ---- Kia = rising out of Asia
    if between(t, T_OUT(), a('Ki')):
        name_key(L, t, 'KIA', a('Kia', 2), 'red', 110, hi_t=a('means', 1))
        if t >= a('rising'):
            pop(L, up_arrow(140), LX, IY, t - a('rising'))
        if t >= a('Asia', 1):
            pop(L, keycap('ASIA', 'blue', 60, pad=16), RX, IY, t - a('Asia', 1))
    # ---- Ki = to rise, A = Asia
    if between(t, a('Ki'), a('And no')):
        boxes = keys_row(L, t, [('KI', 'red', a('Ki')), ('A', 'blue', a('A stands'))], a('Ki'), size=110, gap=170)
        if t >= a('rise'):
            pop(L, up_arrow(110), boxes[0][0], IY + 30, t - a('rise'))
        word_under(L, t, boxes, 1, 'ASIA', a('Asia', 2), size=44)
    # ---- not "K N"
    if between(t, a('And no'), a('The new logo')):
        pop(L, kia_logo(400), 540, BAR_Y - 30, t - a('And no'))
        if t >= a('K', 1):
            pop(L, keycap('K N', 'ghost', 80, pad=22), 540, IY - 20, t - a('K', 1))
            red_x(L, 540, IY - 20, 75, t - a('N', 1))
    # ---- the new logo confused so many people
    if between(t, a('The new logo'), a('around')):
        pop(L, kia_logo(400), 540, BAR_Y - 30, t - a('The new logo'))
        if t >= a('confused'):
            pop(L, icon('question', 170), LX, IY, t - a('confused'))
        if t >= a('people'):
            for j in range(4):
                pp = person('f%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110), (170, 120, 60)][j]).resize((80, 92))
                pop(L, pp, RX - 120 + j * 72, IY, t - a('people') - j * 0.06)
    # ---- ~30,000 a month googled "K N car"
    if between(t, a('around'), a('Some')):
        seq = [f'{int(30000 * k / 28):,}' for k in range(28)] + ['30,000']
        counter_key(L, t, 540, BAR_Y - 40, seq, a('30,000'), step=0.025, style='red', size=84)
        if t >= a('month'):
            pop(L, keycap('A MONTH', 'dark', 44, pad=14), 540, BAR_Y + 60, t - a('month'))
        if t >= a('googled'):
            txt = type_text('KN CAR', t, [a('K', 2), a('car', 1)])
            pop(L, search_bar(txt), 540, IY - 10, t - a('googled'))
    # ---- dealers made "what is a K N car" pages
    if between(t, a('Some'), a('Now')):
        if t >= a('dealers'):
            pop(L, dealer_shop(150), 540, 115, t - a('dealers'))
        if t >= a('web'):
            txt = type_text('WHAT IS A KN CAR?', t, [a('what'), a('is', 1), a('a K N car'), a('K', 3), a('car', 2)])
            pop(L, browser(txt or ' ', 520), 540, 375, t - a('web'))
    # ---- the models
    if between(t, a('Now'), a('K4')):
        rows = [['K4', 'K5', 'SELTOS'], ['SPORTAGE', 'SORENTO'], ['TELLURIDE', 'CARNIVAL'], ['EV6', 'EV9']]
        for r, row in enumerate(rows):
            keys_row(L, t, [(l, 'ghost', 1e9) for l in row], a('models') + r * 0.08, size=46, gap=16, y=BAR_Y - 130 + r * 90)
    if between(t, a('K4'), a('Seltos')):
        boxes = keys_row(L, t, [('K4', 'dark', a('K4')), ('K5', 'dark', a('K5'))], a('K4'), size=100, gap=40)
        cur = cur_of(t, [(a('K4'), 0), (a('K5'), 1)])
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if t >= a('sedans'):
            pop(L, keycap('SEDAN', 'blue', 56, pad=16), 540, IY + 10, t - a('sedans'))
    if between(t, a('Seltos'), a('Sorento')):
        boxes = keys_row(L, t, [('SELTOS', 'green', a('Seltos')), ('SPORTAGE', 'green', a('Sportage'))], a('Seltos'), size=76, gap=30)
        cur = cur_of(t, [(a('Seltos'), 0), (a('Sportage'), 1)])
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if t >= a('small', 1):
            pop(L, keycap('SMALL SUV', 'orange', 54, pad=16), 540, IY + 10, t - a('small', 1))
    if between(t, a('Sorento'), a('Telluride', 1)):
        name_key(L, t, 'SORENTO', a('Sorento'), 'blue', 100, hi_t=a('Sorento'))
        if t >= a('midsize'):
            pop(L, keycap('MIDSIZE SUV', 'orange', 46, pad=14), 540, IY, t - a('midsize'))
        if t >= a('Sorrento'):
            pop(L, keycap('SORRENTO', 'ghost', 40, pad=12), LX + 20, IY - 10, t - a('Sorrento'))
        if t >= a('Italy'):
            pop(L, italy_flag(150), RX, IY - 10, t - a('Italy'))
    if between(t, a('Telluride', 1), a('Carnival')):
        name_key(L, t, 'TELLURIDE', a('Telluride', 1), 'dark', 96, hi_t=a('Telluride', 1))
        if t >= a('three row'):
            pop(L, keycap('3 ROWS', 'gold', 50, pad=16), LX, IY, t - a('three row'))
        if t >= a('ski'):
            pop(L, ski_mountain(180), RX, IY - 20, t - a('ski'))
        if t >= a('Colorado'):
            pop(L, keycap('COLORADO', 'blue', 40, pad=12), 560, IY - 30, t - a('Colorado'))
    if between(t, a('Carnival'), a('E V means')):
        name_key(L, t, 'CARNIVAL', a('Carnival'), 'blue', 96, hi_t=a('Carnival'))
        if t >= a('minivan'):
            pop(L, keycap('MINIVAN', 'orange', 50, pad=16), LX + 40, IY, t - a('minivan'))
        if t >= a('multi'):
            pop(L, keycap('MPV', 'gold', 56, pad=16), RX - 30, IY, t - a('multi'))
    if between(t, a('E V means'), a('Then the trims')):
        if t < a('like'):
            name_key(L, t, 'EV', a('E V means'), 'green', 120, hi_t=a('E V means'))
            if t >= a('electric'):
                pop(L, icon('bolt', 140), RX, IY, t - a('electric'))
        else:
            boxes = keys_row(L, t, [('EV6', 'green', a('E V 6')), ('EV9', 'green', a('E V 9'))], a('like'), size=100, gap=40)
            cur = cur_of(t, [(a('E V 6'), 0), (a('E V 9'), 1)])
            if cur:
                circle_key(L, t, boxes, cur[1], cur[0])
            pop(L, icon('bolt', 110), RX, IY + 20, 1)
    # ---- trims overview
    if between(t, a('Then the trims'), a('L X')):
        rows = [['LX', 'S', 'EX', 'SX'], ['SX PRESTIGE', 'X-LINE'], ['X-PRO', 'GT-LINE', 'GT']]
        for r, row in enumerate(rows):
            keys_row(L, t, [(l, 'ghost', 1e9) for l in row], a('trims') + r * 0.08, size=50, gap=16, y=BAR_Y - 90 + r * 100)
    if between(t, a('L X'), a('S adds')):
        name_key(L, t, 'LX', a('L X'), 'dark', 110, hi_t=a('L X'))
        if t >= a('base'):
            pop(L, stairs(0), RX, IY, t - a('base'))
    if between(t, a('S adds'), a('E X adds')):
        name_key(L, t, 'S', a('S adds'), 'dark', 120, hi_t=a('S adds'))
        if t >= a('more features'):
            pop(L, stairs(1), RX, IY, t - a('more features'))
            pop(L, icon('sparkle', 140), LX, IY, t - a('features'))
    if between(t, a('E X adds'), a('S X is')):
        name_key(L, t, 'EX', a('E X adds'), 'blue', 110, hi_t=a('E X adds'))
        if t >= a('comfort'):
            pop(L, icon('sofa', 140), RX, IY, t - a('comfort'))
    if between(t, a('S X is'), a('and S X')):
        name_key(L, t, 'SX', a('S X is'), 'gold', 110, hi_t=a('S X is'))
        if t >= a('fully', 1):
            pop(L, stairs(2), RX, IY, t - a('fully', 1))
    if between(t, a('and S X'), a('X Line')):
        name_key(L, t, 'SX PRESTIGE', a('and S X'), 'gold', 90, hi_t=a('Prestige', 1))
        crown_on(L, t, a('top'), cars, 'TELLURIDE_SX_PRESTIGE')
    if between(t, a('X Line'), a('X Pro adds')):
        name_key(L, t, 'X-LINE', a('X Line'), 'green', 100, hi_t=a('X Line'))
        if t >= a('rugged'):
            pop(L, icon('rocks', 165), LX, IY, t - a('rugged'))
        if t >= a('all wheel'):
            pop(L, keycap('AWD', 'green', 60, pad=16), RX, IY, t - a('all wheel'))
    if between(t, a('X Pro adds'), a('G T Line')):
        name_key(L, t, 'X-PRO', a('X Pro adds'), 'green', 110, hi_t=a('X Pro adds'))
        circle_on(L, t, a('tires'), cars, 'TELLURIDE_X_PRO', 0.81, 0.73, 0.11, 0.3)
        circle_on(L, t, a('tires') + 0.12, cars, 'TELLURIDE_X_PRO', 0.235, 0.73, 0.11, 0.3)
        if t >= a('off', 1):
            pop(L, icon('rocks', 165), LX, IY, t - a('off', 1))
        if t >= a('towing'):
            pop(L, trailer(200), RX, IY, t - a('towing'))
    if between(t, a('G T Line'), a('while G T')):
        name_key(L, t, 'GT-LINE', a('G T Line'), 'red', 100, hi_t=a('G T Line'))
        if t >= a('looks'):
            pop(L, icon('zigzag', 155), LX, IY, t - a('looks'))
        if t >= a('only'):
            pop(L, icon('engine', 165), RX, IY, t - a('only'))
            red_x(L, RX, IY, 70, t - a('only') - 0.1)
    if between(t, a('while G T'), a("Here's")):
        name_key(L, t, 'GT', a('while G T'), 'red', 120, hi_t=a('actually'))
        if t >= a('actually'):
            pop(L, icon('engine', 165), LX, IY, t - a('actually'))
        if t >= a('sporty', 2):
            pop(L, icon('gauge', 165), RX, IY, t - a('sporty', 2))
    if between(t, a("Here's"), a('The Telluride is')):
        pop(L, icon('question', 170), 540, 420, t - a("Here's"))
    # ---- built in Georgia; 2020 World Car of the Year; first Korean winner
    if between(t, a('The Telluride is'), a('and in 2020')):
        name_key(L, t, 'TELLURIDE', a('The Telluride is'), 'dark', 96)
        if t >= a('built', 1):
            pop(L, factory(180), LX, IY, t - a('built', 1))
        if t >= a('Georgia', 1):
            pop(L, keycap('GEORGIA', 'red', 50, pad=16), RX - 20, IY, t - a('Georgia', 1))
    if between(t, a('and in 2020'), a('Kia even')):
        if t < a('World'):
            name_key(L, t, '2020', a('2020'), 'gold', 110, hi_t=a('2020'))
        else:
            name_key(L, t, 'WORLD CAR OF THE YEAR', a('World'), 'gold', 54)
            pop(L, keycap('2020', 'gold', 46, pad=14), 540, BAR_Y - 95, t - a('World'))
        if t >= a('Year'):
            pop(L, icon('trophy', 130), RX, IY, t - a('Year'))
        if t >= a('first', 1):
            pop(L, keycap('1ST', 'red', 56, pad=16), 540, IY + 10, t - a('first', 1))
        if t >= a('Korean'):
            pop(L, korea_flag(150), LX, IY, t - a('Korean'))
    # ---- Super Bowl ad about the small Georgia town
    if between(t, a('Kia even'), a('So a')):
        if t >= a('Super'):
            name_key(L, t, 'SUPER BOWL', a('Super'), 'blue', 86)
        if t >= a('ad'):
            pop(L, screen_icon(170), LX, IY, t - a('ad'))
        if t >= a('small', 2):
            pop(L, icon('city', 165), RX, IY, t - a('small', 2))
        if t >= a('Georgia', 2):
            pop(L, keycap('GEORGIA', 'red', 44, pad=14), 540, IY + 20, t - a('Georgia', 2))
    # ---- recap: Telluride SX Prestige X-Pro
    if between(t, a('So a'), a('And if you')):
        keys_row(L, t, [('TELLURIDE', 'dark', a('Telluride', 3))], a('So a'), size=64, y=BAR_Y - 95)
        keys_row(L, t, [('SX PRESTIGE', 'gold', a('S X Prestige X', 1)), ('X-PRO', 'green', a('X Pro is'))], a('So a') + 0.1, size=64, gap=20)
        if t >= a('biggest'):
            pop(L, keycap('BIGGEST SUV', 'orange', 44, pad=14), 540, IY, t - a('biggest'))
        if t >= a('fully', 2):
            pop(L, stairs(2, 150), LX, IY + 10, t - a('fully', 2))
        if t >= a('off', 2):
            pop(L, icon('rocks', 165), RX, IY, t - a('off', 2))
    if a('And if you') <= t < END - 0.25:
        C.cheat_sheet(L, t - a('And if you'))


def hp_seq(top, n=28, plus=''):
    return [f'{int(top * k / n):,} HP' for k in range(n)] + [f'{top:,}{plus} HP']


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

