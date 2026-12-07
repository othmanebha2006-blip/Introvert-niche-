"""Episode 16: "Every GMC name explained in one minute" (Style 1, 60 fps).
Rear-view badge hook (rules 4a), plain #E6E6E3 background, no header, character played exactly as supplied.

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
HOOK_BADGES = [  # label, colours, origin on the tailgate (source px), row -- lettering kept as ChatGPT drew it (user rule)
    ('GMC', ((230, 60, 52), (165, 28, 22)), (595, 563), 0),
    ('SIERRA', ((70, 74, 82), (30, 32, 36)), (500, 677), 1),
    ('1500', ((240, 190, 60), (190, 140, 20)), (713, 677), 1),
]
TAIL_LIGHTS = [(97, 595), (1085, 595)]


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
    return ph('GMC', 2)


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
    t_brand = ph('GMC', 1)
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
def mountain(w=200):
    S = 2
    h = int(w * 0.72)
    im = Image.new('RGBA', ((w + 12) * S, (h + 12) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pk = ((w * 0.55 + 6) * S, 6 * S)
    base = [(6 * S, (h + 6) * S), ((w + 6) * S, (h + 6) * S)]
    d.polygon([base[0], ((w * 0.25 + 6) * S, (h * 0.45 + 6) * S), pk, base[1]], fill=(120, 128, 140), outline=INK, width=5 * S)
    d.polygon([((w * 0.43 + 6) * S, (h * 0.24 + 6) * S), pk, ((w * 0.68 + 6) * S, (h * 0.26 + 6) * S),
               ((w * 0.6 + 6) * S, (h * 0.33 + 6) * S), ((w * 0.52 + 6) * S, (h * 0.27 + 6) * S)], fill=WHITE, outline=INK, width=4 * S)
    return im.resize((w + 12, h + 12), Image.LANCZOS)


def pie(frac, size=150):
    S = 2
    im = Image.new('RGBA', ((size + 12) * S, (size + 12) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box = (6 * S, 6 * S, (size + 6) * S, (size + 6) * S)
    d.ellipse(box, fill=(225, 227, 230), outline=INK, width=5 * S)
    if frac > 0.001:
        d.pieslice(box, -90, -90 + 360 * frac, fill=(236, 196, 92), outline=INK, width=5 * S)
    return im.resize((size + 12, size + 12), Image.LANCZOS)


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('ELEVATION', T_OUT(), a('It started'), swaps=[(a('SUVs', 1), 'YUKON')])
    seg('GMC_1911', a('It started'), a('First the'))
    seg('CANYON', a('First the'), a('Sierra', 1))
    seg('ELEVATION', a('Sierra', 1), a('Sierra', 2))
    seg('SIERRA_HD', a('Sierra', 2), a('Under the'))
    seg('SLT', a('Under the'), a('Then the SUVs'), swaps=[(a('Chevy'), 'SILVERADO')])
    seg('TERRAIN', a('Then the SUVs'), a('Acadia'))
    seg('ACADIA', a('Acadia'), a('Yukon', 1))
    seg('YUKON', a('Yukon', 1), a('Yukon', 2))
    seg('YUKON_XL', a('Yukon', 2), a('Then the trims'))
    seg('PRO', a('Then the trims'), a('S L E'))
    seg('SLT', a('S L E'), a('Elevation'))
    seg('ELEVATION', a('Elevation'), a('A T 4 is'))
    seg('AT4', a('A T 4 is'), a('A T 4 X'))
    seg('AT4X', a('A T 4 X'), a('Denali is'))
    seg('DENALI', a('Denali is'), a('Denali Ultimate'))
    seg('DENALI_ULTIMATE', a('Denali Ultimate'), a("Here's"))
    seg('YUKON_DENALI_1999', a('Denali started'), a('And the Hummer'),
        swaps=[(a('Lincoln'), 'NAVIGATOR_1998'), (a('and now'), 'DENALI')])
    seg('HUMMER_EV', a('And the Hummer'), a('So a'))
    seg('DENALI_ULTIMATE', a('So a'), a('And if you'))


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


def sparkles(L, t, t0):
    for i, (x, y) in enumerate([(900, 450), (790, 500), (980, 520)]):
        tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
        pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - t0 - i * 0.06)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 470
    # ---- GMC makes only trucks and SUVs
    if between(t, T_OUT(), a('It started')):
        boxes = keys_row(L, t, [('TRUCKS', 'dark', a('trucks')), ('SUVS', 'orange', a('SUVs', 1))], a('only'), size=70, gap=30)
        cur = (a('SUVs', 1), 1) if t >= a('SUVs', 1) else ((a('trucks'), 0) if t >= a('trucks') else None)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
    # ---- General Motors Truck Company, 1911
    if between(t, a('It started'), a('First the')):
        boxes = keys_row(L, t, [('G', 'red', a('General')), ('M', 'red', a('Motors')), ('C', 'red', a('Company'))], a('It started'),
                         size=96, gap=110)
        word_under(L, t, boxes, 0, 'GENERAL', a('General'), size=34)
        word_under(L, t, boxes, 1, 'MOTORS', a('Motors'), size=34)
        word_under(L, t, boxes, 2, 'TRUCK CO.', a('Truck', 1), size=34)
        if t >= a('1911'):
            pop(L, keycap('1911', 'gold', 60, pad=14), RX + 20, IY + 60, t - a('1911'))
    # ---- pickups: Canyon midsize, Sierra 1500 full size, Sierra HD heavy duty
    if between(t, a('First the'), a('Under the')):
        items = [('CANYON', 'blue', a('Canyon')), ('SIERRA 1500', 'dark', a('Sierra', 1)), ('SIERRA HD', 'red', a('Sierra', 2))]
        boxes = keys_row(L, t, items, a('pickups'), size=42, gap=10)
        cur = None
        for tt, i in [(a('Canyon'), 0), (a('Sierra', 1), 1), (a('Sierra', 2), 2)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('midsize'), a('Sierra', 1)):
            pop(L, keycap('MIDSIZE', 'ghost', 48, pad=14), RX, IY, t - a('midsize'))
        if between(t, a('full', 1), a('Sierra', 2)):
            pop(L, keycap('FULL SIZE', 'dark', 48, pad=14), RX, IY, t - a('full', 1))
        if t >= a('heavy'):
            pop(L, trailer(190), RX - 10, IY, t - a('heavy'))
    # ---- under the skin, Sierra = Chevy Silverado
    if between(t, a('Under the'), a('Then the SUVs')):
        boxes = keys_row(L, t, [('SIERRA', 'red', a('Sierra', 3)), ('SILVERADO', 'gold', a('Chevy'))], a('Under the'), size=58, gap=130)
        if t >= a('basically'):
            pop(L, word_lbl('=', 84), (boxes[0][0] + boxes[0][2] / 2 + boxes[1][0] - boxes[1][2] / 2) / 2, BAR_Y - 6, t - a('basically'))
    # ---- SUVs: Terrain small, Acadia three row family, Yukon big, Yukon XL extra long
    if between(t, a('Then the SUVs'), a('Yukon', 2)):
        items = [('TERRAIN', 'blue', a('Terrain')), ('ACADIA', 'red', a('Acadia')), ('YUKON', 'dark', a('Yukon', 1))]
        boxes = keys_row(L, t, items, a('SUVs', 2), size=56, gap=16)
        cur = None
        for tt, i in [(a('Terrain'), 0), (a('Acadia'), 1), (a('Yukon', 1), 2)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('small'), a('Acadia')):
            pop(L, stairs(0), RX, IY, t - a('small'))
        if between(t, a('three row'), a('Yukon', 1)):
            pop(L, keycap('3 ROWS', 'dark', 50, pad=14), LX, IY, t - a('three row'))
        if between(t, a('family'), a('Yukon', 1)):
            people(L, t, a('family'), RX, IY)
        if t >= a('big'):
            pop(L, stairs(2), RX, IY, t - a('big'))
    if between(t, a('Yukon', 2), a('Then the trims')):
        name_key(L, t, 'YUKON XL', a('Yukon', 2), 'dark', 90, hi_t=a('X L'))
        if t >= a('extra long'):
            pop(L, keycap('EXTRA LONG', 'gold', 50, pad=14), RX - 40, IY, t - a('extra long'))
    # ---- trims
    if between(t, a('Then the trims'), a('Pro')):
        labs = ['PRO', 'SLE', 'SLT', 'ELEVATION', 'AT4', 'AT4X', 'DENALI', 'ULTIMATE']
        for i, lab in enumerate(labs):
            pop(L, keycap(lab, 'ghost', 40, pad=12), [150, 410, 670, 930][i % 4], BAR_Y - 40 + (i // 4) * 100, t - a('trims') - i * 0.05)
    if between(t, a('Pro'), a('S L E')):
        name_key(L, t, 'PRO', a('Pro'), 'dark', 96, hi_t=a('Pro'))
        if t >= a('basic'):
            pop(L, stairs(0), LX, IY, t - a('basic'))
        if t >= a('work truck'):
            pop(L, keycap('WORK TRUCK', 'ghost', 46, pad=14), RX - 40, IY, t - a('work truck'))
    # ---- SLE, SLT: old middle trims, being phased out for Elevation
    if between(t, a('S L E'), a('Elevation')):
        boxes = keys_row(L, t, [('SLE', 'blue', a('S L E')), ('SLT', 'blue', a('S L T'))], a('S L E'), size=90, gap=60)
        if t >= a('middle'):
            pop(L, stairs(1), RX, IY, t - a('middle'))
        if t >= a('phasing'):
            for i in range(2):
                bx = boxes[i]
                red_x(L, bx[0], bx[1], bx[3] / 2 + 6, t - a('phasing') - i * 0.15)
    if between(t, a('Elevation'), a('A T 4 is')):
        name_key(L, t, 'ELEVATION', a('Elevation'), 'blue', 88, hi_t=a('Elevation'))
        if t >= a('sportier'):
            pop(L, icon('city', 140), RX, IY, t - a('sportier'))
    # ---- AT4: off road trim with a factory lift
    if between(t, a('A T 4 is'), a('A T 4 X')):
        name_key(L, t, 'AT4', a('A T 4 is'), 'red', 96, hi_t=a('A T 4 is'))
        if t >= a('off road', 1):
            pop(L, icon('rocks', 130), LX, IY, t - a('off road', 1))
        if t >= a('factory'):
            pop(L, factory(140), RX - 40, IY - 10, t - a('factory'))
        if t >= a('lift'):
            pop(L, keycap('LIFT', 'gold', 46, pad=14), RX + 70, IY + 70, t - a('lift'))
    # ---- AT4X: the extreme off roader
    if between(t, a('A T 4 X'), a('Denali is')):
        name_key(L, t, 'AT4X', a('A T 4 X'), 'orange', 96, hi_t=a('A T 4 X'))
        if t >= a('extreme'):
            pop(L, icon('rocks', 150), RX, IY, t - a('extreme'))
        circle_on(L, t, a('roader'), cars, 'AT4X', 0.822, 0.79, 0.085, 0.24)
    # ---- Denali: luxury; named after the tallest mountain in North America; 'the high one'
    if between(t, a('Denali is'), a('Denali Ultimate')):
        name_key(L, t, 'DENALI', a('Denali is'), 'gold', 96, hi_t=a('Denali is'))
        if between(t, a('luxury', 1), a('named')):
            sparkles(L, t, a('luxury', 1))
        if t >= a('mountain'):
            pop(L, mountain(220), RX - 20, IY - 10, t - a('mountain'))
        if t >= a('high'):
            pop(L, icon('sparkle', 60), RX + 22, IY - 110, t - a('high'))     # the peak lights up on 'the high one'
    # ---- Denali Ultimate: top of everything
    if between(t, a('Denali Ultimate'), a("Here's")):
        name_key(L, t, 'DENALI ULTIMATE', a('Denali Ultimate'), 'gold', 74, hi_t=a('Ultimate'))
        c = car_of(cars, 'DENALI_ULTIMATE')
        if c and t >= a('top', 1):
            _, st, info = c
            drop(L, icon('crown', 130), st['cx'] - 40, info['top'] - 50, t - a('top', 1), from_y=-150)
    if between(t, a("Here's"), a('Denali started')):
        pop(L, icon('question', 150), 540, 560, t - a("Here's"))
    # ---- Denali started on one fancy Yukon in 1999, against the Navigator; now ~1 in 3 GMC sales
    if between(t, a('Denali started'), a('And the Hummer')):
        if t < a('Lincoln'):
            name_key(L, t, 'DENALI', a('Denali started'), 'gold', 90, hi_t=a('Denali started'))
            if t >= a('fancy'):
                sparkles(L, t, a('fancy'))
            if t >= a('1999'):
                pop(L, keycap('1999', 'gold', 60, pad=14), LX, IY, t - a('1999'))
        elif t < a('and now'):
            boxes = keys_row(L, t, [('DENALI', 'gold', a('Denali started')), ('NAVIGATOR', 'dark', a('Lincoln'))], a('Lincoln'), size=62, gap=120)
            pop(L, word_lbl('VS', 56), (boxes[0][0] + boxes[0][2] / 2 + boxes[1][0] - boxes[1][2] / 2) / 2, BAR_Y, t - a('fight'))
        else:
            name_key(L, t, 'DENALI', a('and now'), 'gold', 90)
            if t >= a('one in three'):
                pop(L, pie(min(1 / 3, (t - a('one in three')) / 0.5 / 3), 150), RX, IY, t - a('one in three'))
            if t >= a('GMC', 4):
                pop(L, keycap('GMC', 'red', 50, pad=14), LX, IY, t - a('GMC', 4))
    # ---- Hummer is back, now a GMC, fully electric
    if between(t, a('And the Hummer'), a('So a')):
        boxes = keys_row(L, t, [('HUMMER', 'dark', a('Hummer')), ('GMC', 'red', a('GMC', 5))], a('Hummer'), size=72, gap=20)
        if t >= a('electric'):
            pop(L, icon('bolt', 140), RX, IY, t - a('electric'))
    # ---- recap: Sierra 1500 Denali Ultimate
    if between(t, a('So a'), a('And if you')):
        items = [('SIERRA 1500', 'dark', a('Sierra', 4)), ('DENALI ULTIMATE', 'gold', a('Denali', 4))]
        boxes = keys_row(L, t, items, a('So a'), size=54, gap=16)
        cur = None
        for tt, i in [(a('full size', 2), 0), (a('top', 2), 1)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        c = car_of(cars, 'DENALI_ULTIMATE')
        if c and t >= a('top', 2):
            _, st, info = c
            drop(L, icon('crown', 120), st['cx'] - 40, info['top'] - 50, t - a('top', 2), from_y=-150)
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

