"""Episode 15: "Every Chevy Silverado name explained in one minute" (60 fps).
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
HOOK_W = 480
HOOK_TOP = 420
HOOK_ZOOM = 0.35
HOOK_ZOOM_ANCHOR = (540, 920)
HOOK_BADGES = [  # label, colours, origin on the tailgate (source px), row  -- Chevy bowtie + plate kept (user rule, 2 Dec 2026)
    ('CHEVY', ((240, 190, 60), (190, 140, 20)), (598, 568), 0),
    ('SILVERADO', ((70, 74, 82), (30, 32, 36)), (305, 728), 1),
    ('LTZ', ((70, 130, 230), (30, 80, 170)), (980, 728), 1),
]
TAIL_LIGHTS = [(115, 610), (1085, 610)]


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


def hook_zoom(t):
    p = clamp01(t / ph('The number'))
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
    t_brand = ph('Chevy', 1)
    t_out = ph('The number')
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
def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('LT', a('The number'), a('The 2500'))
    seg('HD2500', a('The 2500'), a('Then the trims'))
    seg('WT', a('W T means'), a('Custom', 1))
    seg('CUSTOM', a('Custom', 1), a('L T is'))
    seg('LT', a('L T is'), a('R S T'))
    seg('RST', a('R S T'), a('L T Z'))
    seg('LTZ', a('L T Z'), a('High Country'))
    seg('HIGHCOUNTRY', a('High Country'), a('Then the off'))
    seg('TRAILBOSS', a('Trail Boss', 1), a('Z R 2'))
    seg('ZR2', a('Z R 2'), a('Z71'))
    seg('TRAILBOSS', a('Z71'), a('Under the hood'))
    seg('LT', a('Under the hood'), a("Here's"))
    seg('C10', a('Silverado started'), a('And in Mexico'), swaps=[(a('1999'), 'LTZ'), (a('Sierra'), 'SIERRA')])
    seg('HIGHCOUNTRY', a('And in Mexico'), a('So a'))
    seg('TRAILBOSS', a('So a'), a('And if you'))


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('The number') + 0.45:
        hook(L, t)
    road = between(t, a('So a'), a('And if you'))
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('The number'):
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


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 470
    # ---- the number = how heavy duty: 1500 everyday half ton; 2500 HD / 3500 HD heavy duty, towing and hauling
    if between(t, a('The number'), a('Then the trims')):
        items = [('1500', 'dark', a('1500', 1)), ('2500 HD', 'red', a('2500')), ('3500 HD', 'red', a('3500'))]
        boxes = keys_row(L, t, items, a('The number'), size=62, gap=24)
        cur = None
        for tt, i in [(a('1500', 1), 0), (a('2500'), 1), (a('3500'), 2)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('half ton'), a('The 2500')):
            pop(L, keycap('HALF TON', 'dark', 46, pad=14), RX - 30, IY, t - a('half ton'))
        if t >= a('towing'):
            pop(L, trailer(190), LX, IY, t - a('towing'))
        if t >= a('hauling'):
            pop(L, crate(130), RX, IY, t - a('hauling'))
    # ---- trims
    if between(t, a('Then the trims'), a('W T means')):
        for i, lab in enumerate(['WT', 'CUSTOM', 'LT', 'RST', 'LTZ', 'HIGH COUNTRY']):
            pop(L, keycap(lab, 'ghost', 50, pad=14), [200, 540, 880][i % 3], BAR_Y - 40 + (i // 3) * 110, t - a('trims') - i * 0.05)
    # ---- WT = Work Truck, the basic one
    if between(t, a('W T means'), a('Custom', 1)):
        boxes = keys_row(L, t, [('W', 'dark', a('W T means')), ('T', 'dark', a('W T means') + 0.38)], a('W T means'),
                         size=96, gap=110)
        word_under(L, t, boxes, 0, 'WORK', a('Work'))
        word_under(L, t, boxes, 1, 'TRUCK', a('Truck', 1))
        if t >= a('basic'):
            pop(L, stairs(0), RX, IY, t - a('basic'))
    # ---- Custom: body colour styling
    if between(t, a('Custom', 1), a('L T is')):
        name_key(L, t, 'CUSTOM', a('Custom', 1), 'blue', 90, hi_t=a('Custom', 1))
        circle_on(L, t, a('body color'), cars, 'CUSTOM', 0.955, 0.8, 0.06, 0.13)
        circle_on(L, t, a('body color') + 0.12, cars, 'CUSTOM', 0.04, 0.78, 0.05, 0.12)
    # ---- LT: mid level, most people buy it
    if between(t, a('L T is'), a('R S T')):
        name_key(L, t, 'LT', a('L T is'), 'dark', 96, hi_t=a('L T is'))
        if t >= a('mid level', 1):
            pop(L, stairs(1), LX, IY, t - a('mid level', 1))
        if t >= a('most people'):
            people(L, t, a('most people'), RX, IY)
    # ---- RST: an LT with a sportier street look
    if between(t, a('R S T'), a('L T Z')):
        name_key(L, t, 'RST', a('R S T'), 'red', 96, hi_t=a('R S T'))
        if t >= a('an L T'):
            pop(L, keycap('LT', 'dark', 60, pad=14), LX, IY, t - a('an L T') - 0.08)
        if t >= a('street look'):
            pop(L, icon('city', 140), RX, IY, t - a('street look'))
    # ---- LTZ: leather and more luxury
    if between(t, a('L T Z'), a('High Country')):
        name_key(L, t, 'LTZ', a('L T Z'), 'blue', 96, hi_t=a('L T Z'))
        if t >= a('leather'):
            pop(L, leather((95, 58, 32)), LX, IY, t - a('leather'))
        if t >= a('luxury', 1):
            for i, (x, y) in enumerate([(900, 450), (790, 500), (980, 520)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - a('luxury', 1) - i * 0.06)
    # ---- High Country: top luxury trim
    if between(t, a('High Country'), a('Then the off')):
        name_key(L, t, 'HIGH COUNTRY', a('High Country'), 'gold', 80, hi_t=a('High Country'))
        c = car_of(cars, 'HIGHCOUNTRY')
        if c and t >= a('top luxury'):
            _, st, info = c
            drop(L, icon('crown', 130), st['cx'] - 40, info['top'] - 50, t - a('top luxury'), from_y=-150)
    # ---- off road ones
    if between(t, a('Then the off'), a('Trail Boss', 1)):
        keys_row(L, t, [(k, 'ghost', a('ones')) for k in ['TRAIL BOSS', 'ZR2', 'Z71']], a('ones'), size=52, gap=16)
        if t >= a('off road', 1):
            pop(L, icon('rocks', 170), 540, IY + 60, t - a('off road', 1))
    # ---- Trail Boss: 2 inch lift, off road tyres; Custom or LT Trail Boss
    if between(t, a('Trail Boss', 1), a('Z R 2')):
        name_key(L, t, 'TRAIL BOSS', a('Trail Boss', 1), 'green', 86, hi_t=a('Trail Boss', 1))
        if between(t, a('two inch'), a('Custom', 2)):
            pop(L, keycap('+2 IN', 'gold', 60, pad=14), LX, IY, t - a('two inch'))
        if between(t, a('off road', 2), a('Custom', 2)):
            pop(L, icon('rocks', 130), RX, IY, t - a('off road', 2))
        circle_on(L, t, a('tires'), cars, 'TRAILBOSS', 0.822, 0.79, 0.078, 0.23)
        if t >= a('Custom', 2):
            pop(L, keycap('CUSTOM', 'blue', 50, pad=14), LX, IY, t - a('Custom', 2))
        if t >= a('L T Trail', 1):
            pop(L, keycap('LT', 'dark', 50, pad=14), RX, IY, t - a('L T Trail', 1))
    # ---- ZR2: the serious factory off roader
    if between(t, a('Z R 2'), a('Z71')):
        name_key(L, t, 'ZR2', a('Z R 2'), 'orange', 96, hi_t=a('Z R 2'))
        if t >= a('factory'):
            pop(L, factory(150), LX, IY, t - a('factory'))
        if t >= a('roader'):
            pop(L, icon('rocks', 140), RX, IY, t - a('roader'))
    # ---- Z71: an off road package, the name is an internal option code
    if between(t, a('Z71'), a('Under the hood')):
        name_key(L, t, 'Z71', a('Z71'), 'dark', 96, hi_t=a('Z71'))
        if t >= a('package'):
            pop(L, icon('rocks', 130), LX, IY, t - a('package'))
        if t >= a('option code'):
            pop(L, checklist(140), RX, IY - 10, t - a('option code'))
    # ---- engines: Turbo Max four cylinder, Duramax diesel
    if between(t, a('Under the hood'), a("Here's")):
        boxes = keys_row(L, t, [('TURBOMAX', 'blue', a('Turbo Max')), ('DURAMAX', 'red', a('Duramax', 1))], a('Under the hood'), size=66, gap=24)
        if t >= a('Turbo Max'):
            circle_key(L, t, boxes, 1 if t >= a('Duramax', 1) else 0, a('Duramax', 1) if t >= a('Duramax', 1) else a('Turbo Max'))
        if between(t, a('Turbo Max'), a('Duramax', 1)):
            pop(L, turbo_icon(130), RX, IY, t - a('Turbo Max'))
        if t >= a('four cylinder'):
            pop(L, cylinders(4, 40), LX + 20, IY, t - a('four cylinder'))
        if t >= a('diesel', 1):
            pop(L, pump((40, 42, 46), 'D', 150), RX, IY + 10, t - a('diesel', 1))
    if between(t, a("Here's"), a('Silverado started')):
        pop(L, icon('question', 150), 540, 560, t - a("Here's"))
    # ---- Silverado started in 1975 as a trim level; became the name in 1999
    if between(t, a('Silverado started'), a('And the GMC')):
        name_key(L, t, 'SILVERADO', a('Silverado started'), 'gold', 84, hi_t=a('Silverado started'))
        if between(t, a('1975'), a('1999')):
            pop(L, keycap('1975', 'dark', 60, pad=14), RX, IY, t - a('1975'))
        if between(t, a('trim level'), a('1999')):
            pop(L, keycap('TRIM', 'ghost', 50, pad=14), LX, IY, t - a('trim level'))
        c = car_of(cars, 'C10')
        if c and between(t, a('fanciest'), a('1999')):
            _, st, info = c
            drop(L, icon('crown', 120), st['cx'] - 30, info['top'] - 50, t - a('fanciest'), from_y=-150)
        if t >= a('1999'):
            pop(L, keycap('1999', 'gold', 60, pad=14), RX, IY, t - a('1999'))
    # ---- GMC Sierra: the same truck, different badge
    if between(t, a('And the GMC'), a('And in Mexico')):
        boxes = keys_row(L, t, [('SILVERADO', 'dark', a('And the GMC')), ('SIERRA', 'red', a('GMC'))], a('And the GMC'), size=58, gap=130)
        if t >= a('same truck'):
            pop(L, word_lbl('=', 84), 540 + (boxes[0][0] + boxes[0][2] / 2 + boxes[1][0] - boxes[1][2] / 2) / 2 - 540, BAR_Y - 6, t - a('same truck'))
        circle_on(L, t, a('different badge'), cars, 'SIERRA', 0.99, 0.45, 0.03, 0.2)
    # ---- Mexico: the fancier Silverados are called Cheyenne
    if between(t, a('And in Mexico'), a('So a')):
        if t >= a('Mexico'):
            pop(L, mexico_flag(150), LX, IY, t - a('Mexico'))
        if t >= a('fancier'):
            for i, (x, y) in enumerate([(900, 450), (790, 500), (980, 520)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - a('fancier') - i * 0.06)
        if t >= a('Cheyenne'):
            name_key(L, t, 'CHEYENNE', a('Cheyenne'), 'orange', 90, hi_t=a('Cheyenne'))
    # ---- recap: Silverado 1500 LT Trail Boss Duramax
    if between(t, a('So a'), a('And if you')):
        items = [('1500', 'dark', a('1500', 2)), ('LT TRAIL BOSS', 'green', a('L T Trail', 2)), ('DURAMAX', 'red', a('Duramax', 2))]
        boxes = keys_row(L, t, items, a('So a'), size=50, gap=12)
        cur = None
        for tt, i in [(a('everyday', 2), 0), (a('mid level', 2), 1), (a('diesel engine'), 2)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('lifted'), a('diesel engine')):
            pop(L, keycap('+2 IN', 'gold', 56, pad=14), LX, IY, t - a('lifted'))
        if t >= a('diesel engine'):
            pop(L, pump((40, 42, 46), 'D', 140), RX, IY + 10, t - a('diesel engine'))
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

