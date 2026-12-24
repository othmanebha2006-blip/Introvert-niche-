"""Episode 30: "Every Ford SUV name explained in one minute" (US audience, grid hook) (Style 1, 60 fps).
Rear-view badge hook (rules 4a) ending by ~2 s, flat #E6E6E3 background (user, 10 Dec 2026), standard encode as the hit videos.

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
                      draw_puffs, mountains_road, race_track, SHAKES, shake_offset, counter_key, route)
from compose_audi import flash, car_of

HERE = os.path.dirname(os.path.abspath(__file__))
V.GY = GY = 820
V.CX = CX = 540
SC = V.SC = 0.17
V.DIN, V.DOUT = 0.3, 0.3   # user, 10 Dec 2026: cars drive in/out faster so the video never feels slow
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
HOOK_T0 = 0.05
HOOK_BADGES = []   # grid hook this episode (no rear view)
HOOK_GAP = 0.15
TAIL_LIGHTS = []


@functools.lru_cache(None)
def hook_car():
    from import_cars import remove_bg
    im = remove_bg(Image.open(os.path.join(HERE, 'cars_src', 'HOOK_REAR.png'))).convert('RGBA')
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 25, 0, a[..., 3])
    lum = a[..., :3].astype(int).mean(2)
    below = np.zeros(lum.shape, bool); below[980:] = True         # ground showing between the rear tyres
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
    return ph('small')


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
    t_brand = HOOK_T0                      # user, 10 Dec 2026: badges pop right at the start of the video
    t_out = T_OUT()
    im, bb, k = hook_car()
    z = hook_zoom(min(t, t_out))
    ax, ay = HOOK_ZOOM_ANCHOR   # as the Toyota hook the user showed (10 Dec 2026): the car grows and rises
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
    keys = [hook_key(lbl, tp, bt, size=54) for lbl, (tp, bt), _, _ in HOOK_BADGES]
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
        ta = t_brand + i * HOOK_GAP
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
    """Sync rule (user, 10 Dec 2026): a key appears exactly when its word is spoken - never before (no ghost
    placeholders of words still to come). Layout is computed for the whole row so keys never shift."""
    yy = BAR_Y if y is None else y
    ims = [keycap(l, s, size) for l, s, _ in items]
    x = W / 2 - (sum(i.width for i in ims) + gap * (len(ims) - 1)) / 2
    boxes = []
    for (l, s, ton), im in zip(items, ims):
        bx = (x + im.width / 2, yy, im.width, im.height)
        if t >= ton:
            pop(L, im, bx[0], bx[1], t - ton)
        boxes.append(bx)
        x += im.width + gap
    return boxes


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
    """Sync rule (user, 10 Dec 2026): a key appears exactly when its word is spoken - never before (no ghost
    placeholders of words still to come). Layout is computed for the whole row so keys never shift."""
    yy = BAR_Y if y is None else y
    ims = [keycap(l, s, size) for l, s, _ in items]
    x = W / 2 - (sum(i.width for i in ims) + gap * (len(ims) - 1)) / 2
    boxes = []
    for (l, s, ton), im in zip(items, ims):
        bx = (x + im.width / 2, yy, im.width, im.height)
        if t >= ton:
            pop(L, im, bx[0], bx[1], t - ton)
        boxes.append(bx)
        x += im.width + gap
    return boxes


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
def m_badge(w=300):
    """BMW M badge: the three Motorsport stripes (light blue, dark blue, red) and a chrome M."""
    h = int(w * 0.42); S = 3
    im = Image.new('RGBA', ((w + 20) * S, (h + 26) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8 * S, 14 * S, (w + 12) * S, (h + 22) * S), radius=20 * S, fill=(0, 0, 0, 80))
    d.rounded_rectangle((4 * S, 4 * S, (w + 8) * S, (h + 12) * S), radius=20 * S, fill=WHITE, outline=INK, width=5 * S)
    sw = w * 0.11
    for i, c in enumerate([(0, 160, 225), (30, 50, 130), (225, 30, 40)]):
        x0 = 30 + i * (sw + 6)
        d.polygon([((x0 + 26) * S, 22 * S), ((x0 + 26 + sw) * S, 22 * S), ((x0 + sw) * S, (h - 6) * S), (x0 * S, (h - 6) * S)], fill=c)
    d.text(((w * 0.68) * S, (h / 2 + 8) * S), 'M', font=font(FONT_BLACK, int(h * 0.95) * S), fill=(60, 64, 72), anchor='mm',
           stroke_width=3 * S, stroke_fill=INK)
    return im.resize((w + 20, h + 26), Image.LANCZOS)


@functools.lru_cache(None)
def interior(w=470):
    im = Image.open(os.path.join(HERE, 'cars_src', 'PREMIUM_INTERIOR.png')).convert('RGBA')
    h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    out = Image.new('RGBA', (w + 20, h + 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((8, 14, w + 16, h + 22), radius=22, fill=(0, 0, 0, 80))
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=255)
    out.paste(im, (6, 6), m)
    d.rounded_rectangle((4, 4, w + 8, h + 8), radius=20, outline=INK, width=6)
    return out


def trail_badge(w=230):
    """Trail Rated style badge: dark shield-shaped plate with a red/white border (drawn, words are said in the script)."""
    h = int(w * 0.62)
    S = 3
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(5, 5), (w + 5, 5), (w + 5, h * 0.72 + 5), ((w + 10) / 2, h + 5), (5, h * 0.72 + 5)]
    d.polygon([(x * S, y * S) for x, y in pts], fill=(196, 30, 36), outline=INK)
    d.line([(x * S, y * S) for x, y in pts + [pts[0]]], fill=INK, width=6 * S)
    inner = [(16, 16), (w - 6, 16), (w - 6, h * 0.68), ((w + 10) / 2, h - 8), (16, h * 0.68)]
    d.polygon([(x * S, y * S) for x, y in inner], fill=(30, 32, 36))
    f = font(FONT_BLACK, int(h * 0.26) * S)
    d.text(((w + 10) / 2 * S, h * 0.3 * S), 'TRAIL', font=f, fill=WHITE, anchor='mm')
    d.text(((w + 10) / 2 * S, h * 0.56 * S), 'RATED', font=f, fill=(255, 214, 40), anchor='mm')
    return im.resize((w + 10, h + 10), Image.LANCZOS)


def tick(L, x, y, s, tr, col=(40, 170, 80)):
    if tr < 0:
        return
    d = ImageDraw.Draw(L)
    p = ease_out(clamp01(tr / 0.3))
    a, b, c = (x - s, y), (x - s * 0.3, y + s * 0.7), (x + s, y - s * 0.8)
    if p < 0.4:
        q = p / 0.4
        d.line([a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=col, width=16)
    else:
        q = (p - 0.4) / 0.6
        d.line([a, b, (b[0] + (c[0] - b[0]) * q, b[1] + (c[1] - b[1]) * q)], fill=col, width=16, joint='curve')


def bearing(L, x, y, t, t0, r=90):
    """ball bearing ('I roll'): outer + inner steel rings, balls rolling round."""
    if t < t0:
        return
    sz = int(r * 2 + 20)
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = sz / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=(150, 156, 166), outline=INK, width=6)
    d.ellipse([c - r * 0.82, c - r * 0.82, c + r * 0.82, c + r * 0.82], fill=(225, 228, 232), outline=INK, width=4)
    d.ellipse([c - r * 0.42, c - r * 0.42, c + r * 0.42, c + r * 0.42], fill=(150, 156, 166), outline=INK, width=5)
    d.ellipse([c - r * 0.24, c - r * 0.24, c + r * 0.24, c + r * 0.24], fill=(230, 230, 227), outline=INK, width=4)
    ang = (t - t0) * 2.2
    for k in range(8):
        a_ = ang + k * math.pi / 4
        bx, by = c + math.cos(a_) * r * 0.62, c + math.sin(a_) * r * 0.62
        br = r * 0.17
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(200, 205, 212), outline=INK, width=3)
        d.ellipse([bx - br * 0.5, by - br * 0.6, bx - br * 0.05, by - br * 0.15], fill=WHITE)
    pop(L, im, x, y, t - t0)


def iron_mark(L, x, y, t, t0, r=70):
    """the old alchemy symbol for iron: a circle with an arrow up and to the right."""
    if t < t0:
        return
    sz = int(r * 3.2)
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = r * 1.2, sz - r * 1.2
    p = clamp01((t - t0) / 0.5)
    d.arc([cx - r, cy - r, cx + r, cy + r], 135, 135 + 360 * p, fill=(110, 116, 126), width=16)
    if p >= 1:
        q = clamp01((t - t0 - 0.5) / 0.25)
        ax0, ay0 = cx + r * 0.72, cy - r * 0.72
        ax1, ay1 = ax0 + (r * 1.2) * q, ay0 - (r * 1.2) * q
        d.line([ax0, ay0, ax1, ay1], fill=(110, 116, 126), width=16)
        if q >= 1:
            d.polygon([(ax1 + 8, ay1 - 8), (ax1 - 52, ay1 - 2), (ax1 + 2, ay1 + 52)], fill=(110, 116, 126))
    pop(L, im, x, y, t - t0)


def lasso(L, x, y, t, t0, r=70):
    """a cowboy's rope: a coiled loop with a running knot and a tail."""
    if t < t0:
        return
    sz = int(r * 3.4)
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = sz / 2
    col, dark = (196, 150, 90), (120, 82, 40)
    p = clamp01((t - t0) / 0.5)
    for k, rr in enumerate([r, r * 0.86, r * 0.72]):
        d.arc([c - rr * 1.25, c - rr, c + rr * 1.25, c + rr], 0, 360 * p, fill=dark, width=14)
        d.arc([c - rr * 1.25, c - rr, c + rr * 1.25, c + rr], 0, 360 * p, fill=col, width=9)
    if p >= 1:
        d.line([c + r * 1.1, c + r * 0.4, c + r * 1.6, c + r * 1.5], fill=dark, width=14)
        d.line([c + r * 1.1, c + r * 0.4, c + r * 1.6, c + r * 1.5], fill=col, width=9)
        d.ellipse([c + r * 0.95, c + r * 0.2, c + r * 1.3, c + r * 0.6], fill=dark)
    pop(L, im, x, y, t - t0)


# ======================================================================= GRID HOOK (user, 22 Dec 2026)
# The user asked for the old hook back: one famous car appears on "Every", then every car of the video shows up
# driving slowly in place, row under row.
HERO = 'OUTERBANKS'
GRID_KEYS = ['BRONCO_SPORT', 'ESCAPE', 'EDGE', 'MACH_E',
             'EXPLORER', 'EXPLORER_ST', 'EXPLORER_TIMBERLINE', 'EXPEDITION',
             'EXPEDITION_MAX', 'BRONCO_1966', 'BRONCO_1993', 'BIGBEND',
             'OUTERBANKS', 'BADLANDS', 'WILDTRAK', 'BRONCO_RAPTOR']
HERO_SC = 0.19
GRID_SC = 0.043
GRID = {k: (150 + 260 * (i % 4), 400 + 140 * (i // 4)) for i, k in enumerate(GRID_KEYS)}


def T_SHRINK():
    return ph('explained')


def hook(L, t):
    a = ph
    t0, t_land = a('Every'), a('SUV') + 0.1
    t_sh, t_out = T_SHRINK(), T_OUT()
    trav = _V.CRUISE * t
    if t < t_sh:
        if t < t_land:
            p = ease_out(clamp01((t - t0) / (t_land - t0)))
            cx = lerp(-CAR_META[HERO]['L'] * HERO_SC / 2 - 60, CX, p)
            speed_lines(L, t, GY - 200, GY - 20, 1.0)
        else:
            cx = CX
            speed_lines(L, t, GY - 200, GY - 20, 0.6)
        draw_car(L, HERO, cx, GY, HERO_SC, travel=trav + cx, t=t)
        return
    exit_p = ease_in(clamp01((t - t_out) / 0.4))
    for i, k in enumerate(GRID_KEYS):
        gx, gy = GRID[k]
        if k == HERO:
            p = ease_out(clamp01((t - t_sh) / 0.45))
            cx, y, sc = lerp(CX, gx, p), lerp(GY, gy, p), lerp(HERO_SC, GRID_SC, p)
        else:
            ta = t_sh + 0.04 + i * 0.05
            if t < ta:
                continue
            p = ease_out(clamp01((t - ta) / 0.35))
            cx, y, sc = lerp(-200, gx, p), gy, GRID_SC
        cx += exit_p * (W + 400)
        sc = round(sc, 3)
        if abs(sc - GRID_SC) < 1e-6:
            d = ImageDraw.Draw(L)
            rng = random.Random(i)
            for j in range(3):
                yy = y - 16 - j * 20
                ln = rng.uniform(30, 70)
                x1 = cx - CAR_META[k]['L'] * sc / 2 - 12 - rng.uniform(0, 16) - ((t * 260 + j * 37) % 30)
                d.line((x1 - ln, yy, x1, yy), fill=(190, 194, 200), width=4)
        draw_car(L, k, cx, y, sc, travel=trav * sc / HERO_SC + cx + i * 50, t=t)


@functools.lru_cache(None)
def map_pin(size=110):
    S = 3; w, h = int(size * 0.8) * S, size * S
    im = Image.new('RGBA', (w + 12 * S, h + 12 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, r = w / 2 + 6 * S, w / 2
    d.polygon([(cx - r * 0.75, r * 1.5), (cx + r * 0.75, r * 1.5), (cx, h)], fill=(230, 50, 45), outline=INK)
    d.ellipse((cx - r, 6 * S, cx + r, 6 * S + 2 * r), fill=(230, 50, 45), outline=INK, width=5 * S)
    d.line([(cx - r * 0.72, r * 1.55), (cx, h), (cx + r * 0.72, r * 1.55)], fill=INK, width=5 * S)
    d.ellipse((cx - r * 0.4, 6 * S + r * 0.6, cx + r * 0.4, 6 * S + r * 1.4), fill=(255, 255, 255), outline=INK, width=4 * S)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def siren(L, x, y, t, t0):
    if t < t0:
        return
    on = int(t * 6) % 2
    for dx, col in ((-34, (230, 40, 40)), (34, (40, 90, 240))):
        a = 1.0 if (dx < 0) == bool(on) else 0.35
        r = 46
        over = Image.new('RGBA', (r * 2, r * 2), (0, 0, 0, 0))
        ImageDraw.Draw(over).ellipse((0, 0, r * 2 - 1, r * 2 - 1), fill=col + (int(200 * a),))
        over = over.filter(ImageFilter.GaussianBlur(10))
        paste_clip(L, over, int(x + dx - r), int(y - r))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((x - 64, y - 18, x + 64, y + 18), radius=14, outline=INK, width=6, fill=(250, 250, 250))
    d.rounded_rectangle((x - 60, y - 14, x - 4, y + 14), radius=10, fill=(230, 40, 40) if on else (120, 30, 30))
    d.rounded_rectangle((x + 4, y - 14, x + 60, y + 14), radius=10, fill=(40, 90, 240) if not on else (30, 40, 110))


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('BRONCO_SPORT', T_OUT(), a('The Bronco Sport'), kf=[(T_OUT(), 300, GY, 0.09)])
    seg('EXPEDITION_MAX', a('huge'), a('The Bronco Sport'), kf=[(a('huge'), 770, GY, 0.09)])
    seg('BRONCO_SPORT', a('The Bronco Sport'), a('Escape'))
    seg('ESCAPE', a('Escape'), a('The Explorer'))
    seg('EXPLORER', a('The Explorer'), a('The Expedition'))
    seg('EXPEDITION', a('The Expedition'), a('Max'))
    seg('EXPEDITION_MAX', a('Max'), a('Then the Bronco'))
    seg('BIGBEND', a('Then the Bronco'), a('first one'))
    seg('BRONCO_1966', a('first one'), a('died'))
    seg('BRONCO_1993', a('died'), a('came back'))
    seg('WILDTRAK', a('came back'), a('Big Bend'))
    seg('BIGBEND', a('Big Bend'), a('Outer Banks'))
    seg('OUTERBANKS', a('Outer Banks'), a('Badlands'))
    seg('BADLANDS', a('Badlands'), a('national'))
    seg('BIGBEND', a('national'), a('North Carolina'))
    seg('OUTERBANKS', a('North Carolina'), a('rocky'))
    seg('BADLANDS', a('rocky'), a('Wildtrak'))
    seg('WILDTRAK', a('Wildtrak'), a('Bronco Raptor'))
    seg('BRONCO_RAPTOR', a('Bronco Raptor'), a('On the Explorer'))
    seg('EXPLORER_ST', a('On the Explorer'), a('Timberline'))
    seg('EXPLORER_TIMBERLINE', a('Timberline'), a('The Edge'))
    seg('EDGE', a('The Edge'), a('Mustang Mach-E'))
    seg('MACH_E', a('Mustang Mach-E'), a('So a'))
    seg('OUTERBANKS', a('So a'), a('And if you'))


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    # user, 19 Dec 2026: faded mountains + asphalt road under every car
    road = t < T_SHRINK() or T_OUT() <= t < a('And if you')
    if road:
        mountains_road(L, t, GY)
    if t < T_OUT() + 0.45:
        hook(L, t)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= T_OUT():
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
    if between(t, a('longer'), a('Then the Bronco')):
        ghost_behind(L, 'EXPEDITION', 'EXPEDITION_MAX', align='front')
    if between(t, a('bones'), a('Escape')):
        ghost_behind(L, 'ESCAPE', 'BRONCO_SPORT', align='front')
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def cur_of(t, pairs):
    cur = None
    for tt, i in pairs:
        if t >= tt:
            cur = (tt, i)
    return cur


def kc(L, t, label, t0, x, y, style='dark', size=50):
    if t >= t0:
        pop(L, keycap(label, style, size, pad=16), x, y, t - t0)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 405
    # ---- small to huge, names = where you're going
    if between(t, T_OUT(), a('The Bronco Sport')):
        if t < a('names'):
            kc(L, t, 'SMALL', a('small'), 300, 560, 'dark', 54)
            kc(L, t, 'HUGE', a('huge'), 770, 520, 'red', 64)
        else:
            kc(L, t, 'NAMES', a('names'), 540, BAR_Y, 'yellow', 90)
            if t >= a('where'):
                pop(L, map_pin(110), 540, IY + 10, t - a('where'))
    # ---- Bronco Sport / Escape
    if between(t, a('The Bronco Sport'), a('Escape')):
        name_key(L, t, 'BRONCO SPORT', a('The Bronco Sport'), 'orange', 84, hi_t=a('The Bronco Sport'))
        if t < a('bones'):
            kc(L, t, 'SMALL ONE', a('small one'), 540, IY, 'dark', 56)
        else:
            kc(L, t, 'SAME BONES', a('bones'), 540, IY, 'dark', 56)
    if between(t, a('Escape'), a('The Explorer')):
        name_key(L, t, 'ESCAPE', a('Escape'), 'blue', 96, hi_t=a('Escape'))
        if t < a('daily'):
            kc(L, t, 'COMPACT FAMILY SUV', a('compact'), 540, IY, 'blue', 46)
        else:
            kc(L, t, 'DAILY COMMUTE', a('daily'), 540, IY, 'dark', 52)
    # ---- Explorer / Expedition
    if between(t, a('The Explorer'), a('The Expedition')):
        name_key(L, t, 'EXPLORER', a('The Explorer'), 'blue', 96, hi_t=a('The Explorer'))
        if t < a('best'):
            kc(L, t, 'MIDSIZE', a('midsize'), LX + 90, IY, 'dark', 54)
            kc(L, t, '3 ROWS', a('three'), 760, IY, 'blue', 56)
        else:
            if t >= a('American'):
                pop(L, usa_flag(120), LX + 10, IY, t - a('American'))
            kc(L, t, 'BEST SELLING SUV', a('best'), 640, IY, 'gold', 48)
    if between(t, a('The Expedition'), a('Max')):
        name_key(L, t, 'EXPEDITION', a('The Expedition'), 'dark', 90, hi_t=a('The Expedition'))
        kc(L, t, 'BIGGEST', a('biggest'), 540, IY, 'red', 60)
    if between(t, a('Max'), a('Then the Bronco')):
        boxes = keys_row(L, t, [('EXPEDITION', 'dark', a('Max') - 0.2), ('MAX', 'red', a('Max'))], a('Max') - 0.2, size=76, gap=18)
        circle_key(L, t, boxes, 1, a('Max'))
        if t < a('cargo'):
            kc(L, t, 'LONGER', a('longer'), 540, IY, 'dark', 58)
        else:
            pop(L, crate(100), LX + 40, IY, t - a('cargo'))
            kc(L, t, 'MORE CARGO', a('cargo'), 620, IY, 'dark', 54)
    # ---- the Bronco story
    if between(t, a('Then the Bronco'), a('Now the trims')):
        name_key(L, t, 'BRONCO', a('Then the Bronco'), 'orange', 100, hi_t=a('Then the Bronco'))
        if t < a('first one'):
            kc(L, t, 'UNTAMED WILD HORSE', a('untamed'), 540, IY, 'dark', 46)
        elif t < a('died'):
            kc(L, t, 'FIRST ONE', a('first one'), LX + 110, IY, 'dark', 52)
            kc(L, t, '1966', a('1966'), 780, IY, 'gold', 60)
        elif t < a('white'):
            kc(L, t, 'DIED', a('died'), LX + 90, IY, 'red', 56)
            kc(L, t, '1996', a('1996'), 760, IY, 'gold', 60)
        elif t < a('came back'):
            siren(L, LX + 40, IY, t, a('white'))
            kc(L, t, 'POLICE CHASE', a('chase'), 640, IY, 'dark', 52)
        else:
            kc(L, t, 'CAME BACK', a('came back'), LX + 120, IY, 'green', 52)
            kc(L, t, '2021', a('2021'), 790, IY, 'gold', 60)
    # ---- trims = real places
    if between(t, a('Now the trims'), a('Wildtrak')):
        if t < a('Big Bend'):
            kc(L, t, 'TRIMS', a('trims'), 540, BAR_Y, 'yellow', 100)
        elif t < a('real'):
            boxes = keys_row(L, t, [('BIG BEND', 'gold', a('Big Bend')), ('OUTER BANKS', 'green', a('Outer Banks')),
                                    ('BADLANDS', 'red', a('Badlands'))], a('Big Bend'), size=48, gap=12)
            cur = cur_of(t, [(a('Big Bend'), 0), (a('Outer Banks'), 1), (a('Badlands'), 2)])
            circle_key(L, t, boxes, cur[1], cur[0])
        elif t < a('national'):
            pop(L, usa_flag(130), LX + 20, IY, t - a('real'))
            kc(L, t, 'REAL PLACES', a('real'), 640, IY, 'dark', 56)
        elif t < a('North Carolina'):
            name_key(L, t, 'BIG BEND', a('national'), 'gold', 90)
            kc(L, t, 'NATIONAL PARK', a('national'), LX + 140, IY, 'green', 46)
            kc(L, t, 'TEXAS', a('Texas'), 820, IY, 'red', 54)
        elif t < a('rocky'):
            name_key(L, t, 'OUTER BANKS', a('North Carolina'), 'green', 84)
            kc(L, t, 'NORTH CAROLINA COAST', a('North Carolina'), 540, IY, 'blue', 44)
        else:
            name_key(L, t, 'BADLANDS', a('rocky'), 'red', 90)
            pop(L, icon('rocks', 120), LX + 20, IY, t - a('rocky'))
            kc(L, t, 'SOUTH DAKOTA', a('South Dakota'), 640, IY, 'dark', 52)
    if between(t, a('Wildtrak'), a('Bronco Raptor')):
        name_key(L, t, 'WILDTRAK', a('Wildtrak'), 'blue', 96, hi_t=a('Wildtrak'))
        kc(L, t, 'HIGH SPEED OFF ROAD', a('high'), 540, IY, 'dark', 46)
    if between(t, a('Bronco Raptor'), a('On the Explorer')):
        keys_row(L, t, [('BRONCO', 'orange', a('Bronco Raptor')), ('RAPTOR', 'red', a('Bronco Raptor') + 0.25)], a('Bronco Raptor'), size=84, gap=18)
        kc(L, t, 'DESERT RACER', a('desert'), 540, IY, 'gold', 54)
    # ---- Explorer trims
    if between(t, a('On the Explorer'), a('The Edge')):
        second = ('ST', 'red', a('ST')) if t < a('Timberline') else ('TIMBERLINE', 'green', a('Timberline'))
        boxes = keys_row(L, t, [('EXPLORER', 'blue', a('On the Explorer')), second], a('On the Explorer'), size=74, gap=18)
        circle_key(L, t, boxes, 1, second[2])
        if t < a('Timberline'):
            if t < a('Ford Performance'):
                kc(L, t, 'FAST ONE', a('fast'), 540, IY + 20, 'red', 56)
            else:
                kc(L, t, 'FORD PERFORMANCE', a('Ford Performance'), 540, IY + 20, 'blue', 48)
        else:
            kc(L, t, 'OFF ROAD', a('off', 2), 540, IY + 20, 'green', 58)
    # ---- Edge / Mach-E
    if between(t, a('The Edge'), a('Mustang Mach-E')):
        boxes = name_key(L, t, 'EDGE', a('The Edge'), 'dark', 110, hi_t=a('The Edge'))
        if t >= a('gone'):
            red_x(L, boxes[0][0], boxes[0][1], 70, t - a('gone'))
            pop(L, usa_flag(120), LX + 20, IY, t - a('gone'))
            kc(L, t, 'GONE IN AMERICA', a('gone'), 640, IY, 'red', 48)
    if between(t, a('Mustang Mach-E'), a('So a')):
        name_key(L, t, 'MUSTANG MACH-E', a('Mustang Mach-E'), 'blue', 76, hi_t=a('Mustang Mach-E'))
        if t < a('borrowed'):
            if t >= a('electric'):
                pop(L, icon('bolt', 90), LX + 40, IY, t - a('electric'))
                kc(L, t, 'ELECTRIC SUV', a('electric'), 620, IY, 'teal', 54)
        else:
            kc(L, t, 'BORROWED NAME', a('borrowed'), 540, IY, 'dark', 54)
    # ---- recap
    if between(t, a('So a'), a('And if you')):
        boxes = keys_row(L, t, [('BRONCO', 'orange', a('Bronco Outer Banks')), ('OUTER BANKS', 'green', a('Bronco Outer Banks') + 0.3)],
                         a('Bronco Outer Banks'), size=74, gap=18)
        cur = cur_of(t, [(a('wild horse', 2), 0), (a('comfy'), 1), (a('North Carolina', 2), 1)])
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
            lbl, st = {a('wild horse', 2): ('WILD HORSE SUV', 'orange'), a('comfy'): ('COMFY TRIM', 'green'),
                       a('North Carolina', 2): ('NORTH CAROLINA COAST', 'blue')}[cur[0]]
            kc(L, t, lbl, cur[0], 540, IY + 20, st, 48)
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

