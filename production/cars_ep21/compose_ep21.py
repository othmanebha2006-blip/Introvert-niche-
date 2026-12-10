"""Episode 21: "Every Jeep name explained in one minute" (Style 1, 60 fps).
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
                      draw_puffs, mountains_road, race_track, SHAKES, shake_offset, counter_key)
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
HOOK_BADGES = [  # label, colours, origin on the rear (source px), row
    ('JEEP', ((70, 74, 82), (30, 32, 36)), (440, 600), 0),          # Jeep badge on the tailgate
    ('WRANGLER', ((52, 200, 120), (20, 140, 76)), (768, 505), 0),   # spare wheel centre
    ('RUBICON', ((237, 50, 45), (170, 25, 25)), (300, 755), 1),     # red tow hook
    ('X', ((250, 190, 40), (200, 140, 20)), (1085, 755), 1),        # red tow hook
]
HOOK_GAP = 0.15   # user, 10 Dec 2026: pop pop pop pop - each key right after the other, no wait
TAIL_LIGHTS = [(305, 478), (1205, 478)]
HAVE_OPEN = os.path.exists(os.path.join(HERE, 'cars_src', 'WRANGLER_OPEN.png'))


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
    return ph('minute')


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


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('COMPASS', T_OUT(), a('Cherokee', 1))
    seg('CHEROKEE', a('Cherokee', 1), a('Grand Cherokee', 1))
    seg('GRAND_CHEROKEE', a('Grand Cherokee', 1), a('Grand Cherokee L'))
    seg('GRAND_CHEROKEE_L', a('Grand Cherokee L'), a('Wrangler', 1))
    seg('WRANGLER', a('Wrangler', 1), a('Gladiator', 1), swaps=[(a('removable'), 'WRANGLER_OPEN')] if HAVE_OPEN else None)
    seg('GLADIATOR', a('Gladiator', 1), a('Wagoneer', 1))
    seg('GRAND_WAGONEER', a('Wagoneer', 1), a('Wagoneer S'))
    seg('WAGONEER_S', a('Wagoneer S'), a('Recon'))
    seg('RECON', a('Recon'), a('Then the trims'))
    seg('WRANGLER', a('Then the trims'), a('Sahara'))
    seg('WRANGLER_SAHARA', a('Sahara'), a('Willys'))
    seg('WRANGLER_WILLYS', a('Willys'), a('Rubicon is'))
    seg('WRANGLER_RUBICON', a('Rubicon is'), a('Rubicon X', 1))
    seg('WRANGLER_RUBICON_X', a('Rubicon X', 1), a('392 means'))
    seg('WRANGLER_392', a('392 means'), a('and the Moab'))
    seg('WRANGLER_MOAB_392', a('and the Moab'), a('Trailhawk'))
    seg('GC_TRAILHAWK', a('Trailhawk'), a('Mojave'))
    seg('GLADIATOR_MOJAVE', a('Mojave'), a('Limited'))
    seg('GRAND_CHEROKEE_L', a('Limited'), a('The Trail Rated'))
    seg('WRANGLER_RUBICON', a('The Trail Rated'), a("Here's"))
    seg('WRANGLER_4XE', a('4 x e', 1), a('and now every'))
    seg('WRANGLER', a('and now every'), a('So a'))
    seg('WRANGLER_RUBICON_X', a('So a'), a('And if you'))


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


def kc(L, t, label, t0, x, y, style='dark', size=50):
    if t >= t0:
        pop(L, keycap(label, style, size, pad=16), x, y, t - t0)


def x_on_car(L, t, t0, cars, key, s=120):
    c = car_of(cars, key)
    if c and t >= t0:
        _, st, info = c
        red_x(L, st['cx'], (info['top'] + GY) / 2, s, t - t0)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 405
    # ---- the models
    if between(t, T_OUT(), a('Cherokee', 1)):
        name_key(L, t, 'COMPASS', a('Compass'), 'green', 96, hi_t=a('Compass'))
        kc(L, t, 'SMALL', a('small'), 540, IY, 'dark', 52)
    if between(t, a('Cherokee', 1), a('Grand Cherokee', 1)):
        name_key(L, t, 'CHEROKEE', a('Cherokee', 1), 'blue', 96, hi_t=a('Cherokee', 1))
        kc(L, t, 'MIDSIZE', a('midsize'), LX + 40, IY, 'dark', 50)
        if t >= a('hybrid', 1):
            kc(L, t, 'HYBRID', a('hybrid', 1), 600, IY, 'green', 50)
            pop(L, icon('bolt', 90), RX, IY, t - a('hybrid', 1) - 0.05)
    if between(t, a('Grand Cherokee', 1), a('Grand Cherokee L')):
        name_key(L, t, 'GRAND CHEROKEE', a('Grand Cherokee', 1), 'red', 80, hi_t=a('Grand Cherokee', 1))
        kc(L, t, 'BIGGER', a('bigger'), LX + 20, IY, 'dark', 50)
        if t >= a('family'):
            people(L, t, a('family'), 560, IY)
        kc(L, t, 'SUV', a('SUV'), RX, IY, 'blue', 52)
    if between(t, a('Grand Cherokee L'), a('Wrangler', 1)):
        boxes = keys_row(L, t, [('GRAND CHEROKEE', 'red', a('Grand Cherokee L')), ('L', 'gold', a('L'))], a('Grand Cherokee L'), size=72, gap=16)
        circle_key(L, t, boxes, 1, a('L'))
        kc(L, t, '3RD ROW', a('third'), 540, IY, 'gold', 54)
        circle_on(L, t, a('third'), cars, 'GRAND_CHEROKEE_L', 0.2, 0.32, 0.13, 0.17)
    if between(t, a('Wrangler', 1), a('Gladiator', 1)):
        name_key(L, t, 'WRANGLER', a('Wrangler', 1), 'dark', 96, hi_t=a('Wrangler', 1))
        if t < a('removable'):
            kc(L, t, 'CLASSIC', a('classic'), LX + 20, IY, 'gold', 50)
            kc(L, t, 'OFF ROAD', a('off', 1), 620, IY, 'red', 50)
        else:
            kc(L, t, 'DOORS', a('doors'), LX + 40, IY, 'blue', 50)
            kc(L, t, 'ROOF', a('roof'), 520, IY, 'blue', 50)
            if not HAVE_OPEN:
                circle_on(L, t, a('doors'), cars, 'WRANGLER', 0.5, 0.45, 0.3, 0.35)
    if between(t, a('Gladiator', 1), a('Wagoneer', 1)):
        name_key(L, t, 'GLADIATOR', a('Gladiator', 1), 'blue', 96, hi_t=a('Gladiator', 1))
        kc(L, t, 'WRANGLER', a('Wrangler', 2), LX + 60, IY, 'dark', 48)
        if t >= a('pickup'):
            pop(L, word_lbl('+', 80), 430, IY - 8, t - a('pickup'))
            kc(L, t, 'PICKUP', a('pickup'), 620, IY, 'red', 50)
            circle_on(L, t, a('pickup'), cars, 'GLADIATOR', 0.16, 0.45, 0.17, 0.22)
    if between(t, a('Wagoneer', 1), a('Wagoneer S')):
        boxes = keys_row(L, t, [('WAGONEER', 'dark', a('Wagoneer', 1)), ('GRAND WAGONEER', 'gold', a('Grand Wagoneer'))], a('Wagoneer', 1),
                         size=50, gap=20)
        cur = cur_of(t, [(a('Wagoneer', 1), 0), (a('Grand Wagoneer'), 1)])
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        kc(L, t, 'BIG', a('big'), LX + 40, IY, 'dark', 52)
        kc(L, t, 'LUXURY', a('luxury', 1), RX - 80, IY, 'gold', 52)
        crown_on(L, t, a('luxury', 1), cars, 'GRAND_WAGONEER')
    if between(t, a('Wagoneer S'), a('Then the trims')):
        boxes = keys_row(L, t, [('WAGONEER S', 'blue', a('Wagoneer S')), ('RECON', 'green', a('Recon'))], a('Wagoneer S'), size=66, gap=30)
        cur = cur_of(t, [(a('Wagoneer S'), 0), (a('Recon'), 1)])
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if t >= a('electric'):
            pop(L, icon('bolt', 90), LX + 40, IY, t - a('electric'))
            kc(L, t, 'ELECTRIC', a('electric'), 560, IY, 'green', 54)
    # ---- the trims
    if between(t, a('Then the trims'), a('Sahara')):
        if t < a('Sport'):
            pop(L, keycap('TRIMS', 'yellow', 100, pad=26), 540, BAR_Y, t - a('trims'))
        else:
            name_key(L, t, 'SPORT', a('Sport'), 'dark', 96, hi_t=a('Sport'))
            kc(L, t, 'BASE', a('base', 1), LX + 20, IY, 'ghost', 50)
            pop(L, stairs(0, 150), 560, IY, t - a('base', 1))
    if between(t, a('Sahara'), a('Willys')):
        name_key(L, t, 'SAHARA', a('Sahara'), 'gold', 96, hi_t=a('Sahara'))
        if t >= a('comfy'):
            pop(L, icon('sofa', 100), LX + 40, IY, t - a('comfy'))
            kc(L, t, 'COMFY', a('comfy'), 560, IY, 'gold', 52)
    if between(t, a('Willys'), a('Rubicon is')):
        name_key(L, t, 'WILLYS', a('Willys'), 'green', 96, hi_t=a('Willys'))
        kc(L, t, 'CHEAPER', a('cheaper'), LX + 40, IY, 'green', 50)
        kc(L, t, 'TRAIL READY', a('trail', 1), 640, IY, 'dark', 48)
    if between(t, a('Rubicon is'), a('Rubicon X', 1)):
        name_key(L, t, 'RUBICON', a('Rubicon is'), 'red', 96, hi_t=a('Rubicon is'))
        if t < a('named'):
            kc(L, t, 'HARDCORE', a('hardcore', 1), LX + 60, IY, 'red', 50)
            kc(L, t, 'OFF ROAD', a('off', 2), 680, IY, 'dark', 50)
        else:
            kc(L, t, 'RUBICON TRAIL', a('Rubicon', 2), 320, IY, 'dark', 44)
            kc(L, t, 'CALIFORNIA', a('California'), 780, IY, 'gold', 44)
    if between(t, a('Rubicon X', 1), a('392 means')):
        boxes = keys_row(L, t, [('RUBICON', 'red', a('Rubicon X', 1)), ('X', 'dark', a('X', 1))], a('Rubicon X', 1), size=88, gap=16)
        circle_key(L, t, boxes, 1, a('X', 1))
        kc(L, t, 'MORE LUXURY', a('more', 1), 540, IY, 'gold', 50)
        crown_on(L, t, a('luxury', 2), cars, 'WRANGLER_RUBICON_X')
    if between(t, a('392 means'), a('and the Moab')):
        name_key(L, t, '392', a('392 means'), 'red', 104, hi_t=a('392 means'))
        if t < a('470'):
            kc(L, t, '6.4L', a('6.4'), LX, IY, 'dark', 52)
            kc(L, t, 'HEMI V8', a('Hemi'), 520, IY, 'red', 50)
            if t >= a('V8'):
                pop(L, cylinders(8, 32), 830, IY, t - a('V8'))
        else:
            kc(L, t, 'HEMI V8', a('Hemi'), LX + 60, IY, 'red', 50)
            counter_key(L, t, 640, IY, hp_seq(470), a('470'), step=0.03, style='red', size=52)
    if between(t, a('and the Moab'), a('Trailhawk')):
        name_key(L, t, 'MOAB 392', a('Moab'), 'dark', 92, hi_t=a('Moab'))
        if t >= a('80,000'):
            counter_key(L, t, 540, IY, [f'${k * 4},000' for k in range(20)] + ['$80,000+'], a('80,000'), step=0.03, style='gold', size=54)
    if between(t, a('Trailhawk'), a('Mojave')):
        name_key(L, t, 'TRAILHAWK', a('Trailhawk'), 'dark', 96, hi_t=a('Trailhawk'))
        kc(L, t, 'OFF ROAD', a('off', 3), LX + 40, IY, 'red', 50)
        kc(L, t, 'OTHER JEEPS', a('other'), 640, IY, 'blue', 46)
    if between(t, a('Mojave'), a('Limited')):
        name_key(L, t, 'MOJAVE', a('Mojave'), 'gold', 96, hi_t=a('Mojave'))
        kc(L, t, 'GLADIATOR', a('Gladiator', 2), LX + 60, IY, 'blue', 46)
        if t >= a('desert'):
            pop(L, icon('sun', 100), 560, IY, t - a('desert'))
            kc(L, t, 'DESERT', a('desert'), RX - 40, IY, 'gold', 48)
    if between(t, a('Limited'), a('The Trail Rated')):
        items = [('LIMITED', 'dark', a('Limited')), ('OVERLAND', 'blue', a('Overland')), ('SUMMIT', 'gold', a('Summit'))]
        boxes = keys_row(L, t, items, a('Limited'), size=50, gap=18)
        cur = cur_of(t, [(a('Limited'), 0), (a('Overland'), 1), (a('Summit'), 2)])
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
            pop(L, stairs(cur[1], 150), 540, IY, t - a('Limited'))
    if between(t, a('The Trail Rated'), a("Here's")):
        pop(L, trail_badge(250), 540, BAR_Y, t - a('Trail', 2))
        if t >= a('passed'):
            kc(L, t, 'OFF ROAD TESTS', a('passed'), 500, IY, 'dark', 46)
            tick(L, 830, IY, 40, t - a('passed'))
    if between(t, a("Here's"), a('4 x e', 1)):
        pop(L, icon('question', 220), 540, 400, t - a("Here's"))
    # ---- the twist: 4xe killed
    if between(t, a('4 x e', 1), a('So a')):
        if t < a('and now every'):
            name_key(L, t, '4XE', a('4 x e', 1), 'blue', 100, hi_t=a('4 x e', 1))
            if t < a('and the Wrangler'):
                if t >= a('plug', 1):
                    pop(L, icon('plug', 90), LX, IY, t - a('plug', 1))
                    kc(L, t, 'PLUG-IN HYBRID', a('plug', 1), 600, IY, 'green', 46)
                    circle_on(L, t, a('plug', 1), cars, 'WRANGLER_4XE', 0.715, 0.37, 0.045, 0.07)
            elif t < a('Jeep killed'):
                if t >= a("America's"):
                    pop(L, usa_flag(130), LX + 20, IY, t - a("America's"))
                    kc(L, t, '#1', a('best'), 400, IY, 'gold', 56)
                    kc(L, t, 'PLUG-IN HYBRID', a('plug', 2), 740, IY, 'green', 40)
            else:
                x_on_car(L, t, a('killed'), cars, 'WRANGLER_4XE')
        else:
            name_key(L, t, 'WRANGLER', a('and now every'), 'dark', 92)
            if t >= a('gas'):
                pop(L, pump((237, 28, 36), '', 110), LX + 60, IY, t - a('gas'))
                kc(L, t, 'GAS ONLY', a('gas'), 560, IY, 'red', 52)
    # ---- recap: Wrangler Rubicon X = the hardcore off roader with the nicer interior
    if between(t, a('So a'), a('And if you')):
        items = [('WRANGLER', 'dark', a('Wrangler', 6)), ('RUBICON', 'red', a('Rubicon', 4)), ('X', 'gold', a('X', 2))]
        boxes = keys_row(L, t, items, a('So a'), size=62, gap=16)
        cur = cur_of(t, [(a('Wrangler', 6), 0), (a('Rubicon', 4), 1), (a('X', 2), 2)])
        if cur and t < a('hardcore', 2):
            circle_key(L, t, boxes, cur[1], cur[0])
        kc(L, t, 'HARDCORE', a('hardcore', 2), LX + 40, IY, 'red', 48)
        kc(L, t, 'NICER INTERIOR', a('nicer'), 640, IY, 'gold', 44)
    if a('And if you') <= t < END - 0.25:
        C.cheat_sheet(L, t - a('And if you'))


def hp_seq(top, n=28, plus=''):
    return [f'{int(top * k / n):,} HP' for k in range(n)] + [f'{top:,}{plus} HP']


def make_background():
    # test (user, 10 Dec 2026): crumpled paper background from the user's reference screenshot
    p = Image.open(os.path.join(HERE, '..', 'backgrounds', 'paper_1080x1920.png')).convert('RGB')
    h = round(p.height * W / p.width)
    p = p.resize((W, h), Image.LANCZOS)
    top = (h - H) // 2
    return p.crop((0, top, W, top + H))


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

