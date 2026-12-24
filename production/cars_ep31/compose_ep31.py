"""Episode 31: "Every Subaru name explained in one minute" (US audience, grid hook) (Style 1, 60 fps).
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
    return ph('star')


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
# One famous car appears on "Every", then every car of the video shows up driving slowly in place, row under row.
HERO = 'OUTBACK'
GRID_KEYS = ['IMPREZA', 'CROSSTREK', 'FORESTER', 'OUTBACK',
             'ASCENT', 'LEGACY', 'WRX', 'WRX_STI',
             'BRZ', 'GR86', 'SOLTERRA', 'IMPREZA_WRX_2002',
             'OUTBACK_1996', 'CROSSTREK_WILDERNESS', 'OUTBACK_WILDERNESS', 'FORESTER_WILDERNESS']
HERO_SC = 0.19
GRID_SC = 0.045
GRID = {k: (150 + 260 * (i % 4), 400 + 140 * (i // 4)) for i, k in enumerate(GRID_KEYS)}


def T_SHRINK():
    return ph('explained')


def hook(L, t):
    a = ph
    t0, t_land = a('Every'), a('Subaru') + 0.25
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


# ======================================================================= drawn props
def star_pts(cx, cy, r, ri=None):
    ri = ri or r * 0.42
    return [(cx + (r if i % 2 == 0 else ri) * math.cos(math.radians(-90 + 36 * i)),
             cy + (r if i % 2 == 0 else ri) * math.sin(math.radians(-90 + 36 * i))) for i in range(10)]


LOGO_W, LOGO_H = 560, 340
LOGO_STARS = [(175, 165, 78), (335, 118, 36), (420, 150, 36), (318, 215, 36), (400, 245, 36), (478, 210, 36)]


@functools.lru_cache(None)
def stars_logo():
    S = 3
    im = Image.new('RGBA', (LOGO_W * S, LOGO_H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((6 * S, 6 * S, (LOGO_W - 6) * S, (LOGO_H - 6) * S), fill=(20, 62, 150), outline=INK, width=9 * S)
    d.ellipse((24 * S, 24 * S, (LOGO_W - 24) * S, (LOGO_H - 24) * S), outline=(200, 205, 215), width=5 * S)
    for x, y, r in LOGO_STARS:
        d.polygon([(px * S, py * S) for px, py in star_pts(x, y, r)], fill=(245, 245, 245))
    return im.resize((LOGO_W, LOGO_H), Image.LANCZOS)


LOGO_CX, LOGO_CY = 540, 640


def logo_scene(L, t, t0):
    pop(L, stars_logo(), LOGO_CX, LOGO_CY, t - t0, dur=0.4)
    a = ph
    d = ImageDraw.Draw(L)
    ox, oy = LOGO_CX - LOGO_W / 2, LOGO_CY - LOGO_H / 2
    if a('one big') <= t < a('five'):
        x, y, r = LOGO_STARS[0]
        p = ease_out(clamp01((t - a('one big')) / 0.3))
        rr = (r + 22) * p
        d.ellipse((ox + x - rr, oy + y - rr, ox + x + rr, oy + y + rr), outline=YEL, width=10)
    if t >= a('five'):
        p = ease_out(clamp01((t - a('five')) / 0.3))
        for x, y, r in LOGO_STARS[1:]:
            rr = (r + 12) * p
            d.ellipse((ox + x - rr, oy + y - rr, ox + x + rr, oy + y + rr), outline=YEL, width=7)
    if a('six') <= t < a('one big'):
        for i, (x, y, r) in enumerate(LOGO_STARS):
            ti = a('six') + i * 0.12
            if t >= ti:
                pop(L, keycap(str(i + 1), 'yellow', 34, pad=8), ox + x, oy + y - r - 26, t - ti)


@functools.lru_cache(None)
def japan_flag(w=150):
    h = int(w * 0.66)
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, w + 4, h + 4), fill=(255, 255, 255), outline=INK, width=5)
    r = h * 0.3
    d.ellipse((w / 2 + 4 - r, h / 2 + 4 - r, w / 2 + 4 + r, h / 2 + 4 + r), fill=(200, 16, 46))
    return im


@functools.lru_cache(None)
def australia_flag(w=150):
    h = w // 2
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, w + 4, h + 4), fill=(0, 36, 125), outline=INK, width=5)
    hw, hh = w // 2, h // 2
    d.rectangle((4, 4, hw + 4, hh + 4), fill=(0, 36, 125))
    d.line((4, 4, hw + 4, hh + 4), fill=(255, 255, 255), width=7); d.line((hw + 4, 4, 4, hh + 4), fill=(255, 255, 255), width=7)
    d.line((hw // 2 + 4, 4, hw // 2 + 4, hh + 4), fill=(255, 255, 255), width=10); d.line((4, hh // 2 + 4, hw + 4, hh // 2 + 4), fill=(255, 255, 255), width=10)
    d.line((hw // 2 + 4, 4, hw // 2 + 4, hh + 4), fill=(200, 16, 46), width=5); d.line((4, hh // 2 + 4, hw + 4, hh // 2 + 4), fill=(200, 16, 46), width=5)
    for (x, y, r) in [(hw * 0.5, h * 0.75, 14), (w * 0.75, h * 0.22, 8), (w * 0.86, h * 0.45, 8), (w * 0.75, h * 0.8, 8), (w * 0.64, h * 0.5, 8)]:
        d.polygon(star_pts(x + 4, y + 4, r, r * 0.45), fill=(255, 255, 255))
    d.rectangle((4, 4, w + 4, h + 4), outline=INK, width=5)
    return im


def boxer_anim(L, t, t0, cx, cy):
    if t < t0:
        return
    p = ease_out(clamp01((t - t0) / 0.3))
    d = ImageDraw.Draw(L)
    s = 0.6 + 0.4 * p
    k = math.sin((t - t0) * 9.0)
    bw, bh = 90 * s, 120 * s
    d.rounded_rectangle((cx - bw, cy - bh / 2, cx + bw, cy + bh / 2), radius=16, fill=(120, 126, 136), outline=INK, width=7)
    d.ellipse((cx - 24 * s, cy - 24 * s, cx + 24 * s, cy + 24 * s), fill=(60, 64, 72), outline=INK, width=5)
    for side in (-1, 1):
        off = (40 + 30 * (k * side)) * s
        x0 = cx + side * (bw + 10 * s)
        x1 = x0 + side * (off + 60 * s)
        xa, xb = sorted((x0, x1))
        d.rounded_rectangle((xa, cy - 34 * s, xb, cy + 34 * s), radius=10, fill=(200, 204, 210), outline=INK, width=6)
        for j in range(3):
            xx = x1 - side * (14 + j * 12) * s
            d.line((xx, cy - 34 * s, xx, cy + 34 * s), fill=INK, width=3)
        cyl_x = cx + side * (bw + 120 * s)
        d.rounded_rectangle((min(cx + side * bw, cyl_x), cy - 46 * s, max(cx + side * bw, cyl_x), cy + 46 * s), radius=12, outline=INK, width=7)


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('IMPREZA', a('The Impreza'), a('The Crosstrek'))
    seg('CROSSTREK', a('The Crosstrek'), a('The Forester'))
    seg('FORESTER', a('The Forester'), a('Outback'))
    seg('OUTBACK', a('Outback'), a('famous'), swaps=[])
    seg('OUTBACK_1996', a('famous'), a('The Ascent'))
    seg('ASCENT', a('The Ascent'), a('The Legacy'))
    seg('LEGACY', a('The Legacy'), a('Now the fast'))
    seg('IMPREZA_WRX_2002', a('Now the fast'), a('WRX'))
    seg('WRX', a('WRX'), a('STI'))
    seg('WRX_STI', a('STI'), a('BRZ'))
    seg('BRZ', a('BRZ'), a('twin'))
    seg('BRZ', a('twin'), a('Boxer is'), kf=[(a('twin'), 300, GY, 0.1)])
    seg('GR86', a('twin'), a('Boxer is'), kf=[(a('twin'), 780, GY, 0.1)])
    seg('WRX', a('Boxer is'), a('Wilderness'))
    seg('OUTBACK_WILDERNESS', a('Wilderness'), a('Solterra'))
    seg('SOLTERRA', a('Solterra'), a('So a'))
    seg('CROSSTREK_WILDERNESS', a('So a'), a('And if you'))


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    # user, 19 Dec 2026: faded mountains + asphalt road under every car
    road = t < T_SHRINK() or T_OUT() <= t < a('And if you')
    if road and not between(t, T_OUT() + 0.3, a('The Impreza')):
        mountains_road(L, t, GY)
    if t < T_OUT() + 0.45:
        hook(L, t)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= T_OUT():
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
    if between(t, a('lifted'), a('The Forester')):
        ghost_behind(L, 'IMPREZA', 'CROSSTREK', align='front')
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
    # ---- hook text over the grid
    if between(t, a('Subaru is'), T_OUT()):
        kc(L, t, 'SUBARU', a('Subaru is'), 540, BAR_Y, 'blue', 90)
    # ---- six stars
    if between(t, T_OUT(), a('The Impreza')):
        logo_scene(L, t, T_OUT())
        if t < a('six'):
            pop(L, japan_flag(130), LX + 10, IY - 60, t - T_OUT())
            kc(L, t, 'STAR CLUSTER', T_OUT(), 620, IY - 60, 'blue', 56)
        elif t < a('one big'):
            kc(L, t, '6 STARS', a('six'), 540, IY - 60, 'yellow', 64)
        elif t < a('five'):
            kc(L, t, 'PARENT COMPANY', a('parent'), 540, IY - 60, 'dark', 52)
        else:
            kc(L, t, '5 MERGED COMPANIES', a('five'), 540, IY - 60, 'dark', 48)
    # ---- Impreza / Crosstrek / Forester
    if between(t, a('The Impreza'), a('The Crosstrek')):
        name_key(L, t, 'IMPREZA', a('The Impreza'), 'blue', 100, hi_t=a('The Impreza'))
        if t < a('Italian'):
            kc(L, t, 'SMALL ONE', a('small one'), 540, IY, 'dark', 56)
        else:
            kc(L, t, 'ITALIAN', a('Italian'), LX + 90, IY, 'green', 52)
            kc(L, t, 'BOLD FEAT', a('bold'), 770, IY, 'gold', 56)
    if between(t, a('The Crosstrek'), a('The Forester')):
        if t < a('cross plus'):
            name_key(L, t, 'CROSSTREK', a('The Crosstrek'), 'orange', 96, hi_t=a('The Crosstrek'))
            if t >= a('lifted'):
                pop(L, up_arrow(110), LX + 20, IY, t - a('lifted'))
                kc(L, t, 'LIFTED IMPREZA', a('lifted'), 620, IY, 'dark', 50)
        else:
            boxes = keys_row(L, t, [('CROSS', 'orange', a('cross plus')), ('+', 'white', a('cross plus') + 0.2),
                                    ('TREK', 'orange', a('cross plus') + 0.45)], a('cross plus'), size=84, gap=16)
    if between(t, a('The Forester'), a('Outback')):
        name_key(L, t, 'FORESTER', a('The Forester'), 'green', 100, hi_t=a('The Forester'))
        kc(L, t, 'MADE FOR THE FOREST', a('forest'), 540, IY, 'dark', 46)
    # ---- Outback
    if between(t, a('Outback'), a('The Ascent')):
        name_key(L, t, 'OUTBACK', a('Outback'), 'gold', 100, hi_t=a('Outback'))
        if t < a('famous'):
            if t >= a('Australian'):
                pop(L, australia_flag(140), LX + 20, IY, t - a('Australian'))
                kc(L, t, 'AUSTRALIAN DESERT', a('Australian'), 640, IY, 'gold', 46)
        else:
            pop(L, usa_flag(120), LX + 10, IY, t - a('America'))
            kc(L, t, 'FAMOUS IN AMERICA', a('famous'), 640, IY, 'dark', 46)
    # ---- Ascent / Legacy
    if between(t, a('The Ascent'), a('The Legacy')):
        name_key(L, t, 'ASCENT', a('The Ascent'), 'blue', 100, hi_t=a('The Ascent'))
        if t < a('climb'):
            kc(L, t, 'BIGGEST', a('biggest'), LX + 80, IY, 'red', 56)
            kc(L, t, '3 ROWS', a('three'), 780, IY, 'blue', 56)
        else:
            pop(L, icon('rocks', 120), LX + 20, IY, t - a('climb'))
            kc(L, t, 'ASCENT = CLIMB', a('climb'), 640, IY, 'dark', 50)
    if between(t, a('The Legacy'), a('Now the fast')):
        boxes = name_key(L, t, 'LEGACY', a('The Legacy'), 'red', 100, hi_t=a('The Legacy'))
        if t < a('gone'):
            kc(L, t, 'FAMILY SEDAN', a('family sedan'), 540, IY, 'dark', 54)
        else:
            red_x(L, boxes[0][0], boxes[0][1], 70, t - a('gone'))
            kc(L, t, 'GONE', a('gone'), 540, IY, 'red', 64)
    # ---- fast ones
    if between(t, a('Now the fast'), a('WRX')):
        kc(L, t, 'FAST ONES', a('Now the fast'), 540, BAR_Y, 'yellow', 96)
    if between(t, a('WRX'), a('STI')):
        if t < a('World'):
            name_key(L, t, 'WRX', a('WRX'), 'orange', 110, hi_t=a('WRX'))
        else:
            boxes = keys_row(L, t, [('W', 'orange', a('World')), ('R', 'orange', a('World') + 0.35), ('X', 'orange', a('World') + 0.7)],
                             a('World'), size=96, gap=20)
            kc(L, t, 'WORLD RALLY EXPERIMENTAL', a('World'), 540, IY + 10, 'dark', 40)
    if between(t, a('STI'), a('BRZ')):
        name_key(L, t, 'STI', a('STI'), 'blue', 110, hi_t=a('STI'))
        if t < a('racing'):
            kc(L, t, 'SUBARU TECNICA INTERNATIONAL', a('Subaru Tecnica'), 540, IY, 'dark', 36)
        else:
            pop(L, icon('trophy', 110), LX + 20, IY, t - a('racing'))
            kc(L, t, 'RACING TEAM', a('racing'), 640, IY, 'gold', 54)
    if between(t, a('BRZ'), a('Boxer is')):
        if t < a('twin'):
            items = [('B', 'blue', a('boxer engine')), ('R', 'blue', a('rear')), ('Z', 'blue', a('zenith'))]
            boxes = keys_row(L, t, items, a('BRZ'), size=100, gap=20)
            cur = cur_of(t, [(a('boxer engine'), 0), (a('rear'), 1), (a('zenith'), 2)])
            if cur:
                circle_key(L, t, boxes, cur[1], cur[0])
                kc(L, t, ['BOXER ENGINE', 'REAR WHEEL DRIVE', 'ZENITH'][cur[1]], cur[0], 540, IY + 10, 'dark', 50)
        else:
            kc(L, t, 'BRZ', a('twin'), 300, BAR_Y + 40, 'blue', 70)
            kc(L, t, 'GR86', a('Toyota'), 780, BAR_Y + 40, 'red', 70)
            kc(L, t, 'TWINS', a('twin'), 540, IY + 60, 'yellow', 64)
    if between(t, a('Boxer is'), a('Wilderness')):
        kc(L, t, 'BOXER ENGINE', a('Boxer is'), 540, BAR_Y - 30, 'blue', 70)
        boxer_anim(L, t, a('Boxer is') + 0.2, 540, IY + 40)
        if t >= a('punch'):
            kc(L, t, 'PUNCH SIDE TO SIDE', a('punch'), 540, IY + 150, 'dark', 40)
    # ---- Wilderness / Solterra
    if between(t, a('Wilderness'), a('Solterra')):
        name_key(L, t, 'WILDERNESS', a('Wilderness'), 'green', 96, hi_t=a('Wilderness'))
        if t < a('clearance'):
            kc(L, t, 'OFF ROAD TRIM', a('off road'), 540, IY, 'dark', 54)
        else:
            pop(L, up_arrow(110), LX + 20, IY, t - a('clearance'))
            kc(L, t, 'MORE CLEARANCE', a('clearance'), 640, IY, 'green', 50)
    if between(t, a('Solterra'), a('So a')):
        if t < a('sun'):
            name_key(L, t, 'SOLTERRA', a('Solterra'), 'teal', 96, hi_t=a('Solterra'))
            if t >= a('electric'):
                pop(L, icon('bolt', 90), LX + 40, IY, t - a('electric'))
                kc(L, t, 'ELECTRIC', a('electric'), 640, IY, 'teal', 58)
        else:
            boxes = keys_row(L, t, [('SOL', 'gold', a('sun')), ('TERRA', 'green', a('sun') + 0.35)], a('sun'), size=96, gap=18)
            kc(L, t, 'SUN + EARTH', a('sun') + 0.35, LX + 130, IY + 10, 'dark', 50)
            kc(L, t, 'LATIN', a('Latin'), 820, IY + 10, 'red', 50)
    # ---- recap
    if between(t, a('So a'), a('And if you')):
        boxes = keys_row(L, t, [('CROSSTREK', 'orange', a('Crosstrek Wilderness')), ('WILDERNESS', 'green', a('Crosstrek Wilderness') + 0.3)],
                         a('Crosstrek Wilderness'), size=70, gap=18)
        cur = cur_of(t, [(a('small Impreza'), 0), (a('trail', 2), 0), (a('toughest'), 1)])
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
            lbl, st = {a('small Impreza'): ('SMALL IMPREZA', 'blue'), a('trail', 2): ('LIFTED FOR THE TRAIL', 'orange'),
                       a('toughest'): ('TOUGHEST OFF ROAD TRIM', 'green')}[cur[0]]
            kc(L, t, lbl, cur[0], 540, IY + 20, st, 44)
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

