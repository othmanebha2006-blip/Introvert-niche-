"""Episode 14: "Every Toyota truck name explained in one minute" (60 fps).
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
SC = V.SC = 0.16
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
HOOK_BADGES = [  # label, colours, origin on the tailgate (source px), row  -- Toyota logo + plate kept (user rule, 2 Dec 2026)
    ('TUNDRA', ((70, 74, 82), (30, 32, 36)), (768, 470), 0),
    ('1794 EDITION', ((205, 140, 70), (140, 86, 30)), (768, 560), 0),
    ('i-FORCE MAX', ((52, 200, 120), (20, 140, 76)), (768, 690), 1),
]
TAIL_LIGHTS = [(255, 470), (1280, 470)]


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
    p = clamp01(t / ph('Toyota', 2))
    return 1 + HOOK_ZOOM * (p * p * (3 - 2 * p) * 0.35 + p * 0.65)     # slow, almost linear, eased at both ends




# ======================================================================= episode 14 body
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
def texas_flag(w=170):
    h = int(w * 0.66)
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, w + 5, h // 2 + 5), fill=WHITE)
    d.rectangle((5, h // 2 + 5, w + 5, h + 5), fill=(191, 10, 48))
    d.rectangle((5, 5, 5 + w // 3, h + 5), fill=(0, 40, 104))
    cx, cy, r = 5 + w / 6, 5 + h / 2, h * 0.2
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.4
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=WHITE)
    d.rectangle((5, 5, w + 5, h + 5), outline=INK, width=6)
    return im

@functools.lru_cache(None)
def leather(col=(120, 70, 35), w=150):
    """Leather swatch with stitching."""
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

def dunes(L, t, gy):
    d = ImageDraw.Draw(L)
    for layer, (col, h_, sp, step) in enumerate([((236, 206, 150), 200, 30, 520), ((222, 184, 120), 130, 80, 380)]):
        off = (t * sp) % step
        pts = [(-step - off, gy + 20)]
        x = -step - off
        rng = random.Random(layer + 3)
        while x < W + step:
            pts.append((x + step / 2, gy - h_ * rng.uniform(0.6, 1.0)))
            x += step
            pts.append((x, gy - h_ * 0.15))
        pts.append((W + step, gy + 20))
        d.polygon(pts, fill=col)
    d.rectangle((0, gy - 4, W, gy + 40), fill=(214, 172, 110))


@functools.lru_cache(None)
def tent(size=150):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(s * 0.5, s * 0.12), (s * 0.95, s * 0.85), (s * 0.05, s * 0.85)], fill=(250, 150, 40), outline=INK, width=6 * S)
    d.polygon([(s * 0.5, s * 0.4), (s * 0.66, s * 0.85), (s * 0.34, s * 0.85)], fill=(70, 50, 30), outline=INK, width=5 * S)
    d.line((s * 0.02, s * 0.88, s * 0.98, s * 0.88), fill=INK, width=6 * S)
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
def ranch_house(w=230):
    """Old Spanish-colonial adobe ranch house with a red tile roof and a wooden fence."""
    S = 3
    h = int(w * 0.6)
    im = Image.new('RGBA', ((w + 10) * S, (h + 10) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    X = lambda v: (5 + v * w) * S
    Y = lambda v: (5 + v * h) * S
    d.rectangle((X(0.08), Y(0.42), X(0.72), Y(0.95)), fill=(240, 226, 200), outline=INK, width=5 * S)
    d.polygon([(X(0.02), Y(0.45)), (X(0.14), Y(0.18)), (X(0.66), Y(0.18)), (X(0.78), Y(0.45))], fill=(196, 84, 52), outline=INK, width=5 * S)
    for k in range(6):
        x = 0.16 + k * 0.09
        d.line((X(x), Y(0.2), X(x - 0.03), Y(0.44)), fill=(150, 56, 34), width=3 * S)
    d.rectangle((X(0.34), Y(0.62), X(0.46), Y(0.95)), fill=(130, 84, 44), outline=INK, width=4 * S)
    for x in (0.16, 0.56):
        d.rectangle((X(x), Y(0.58), X(x + 0.1), Y(0.74)), fill=(110, 76, 40), outline=INK, width=4 * S)
    for x in (0.78, 0.86, 0.94):
        d.line((X(x), Y(0.62), X(x), Y(0.95)), fill=(130, 84, 44), width=5 * S)
    for y in (0.7, 0.84):
        d.line((X(0.74), Y(y), X(0.98), Y(y)), fill=(130, 84, 44), width=5 * S)
    return im.resize((w + 10, h + 10), Image.LANCZOS)


@functools.lru_cache(None)
def spain_flag(w=150):
    h = int(w * 0.66)
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, w + 5, h + 5), fill=(198, 11, 30))
    d.rectangle((5, 5 + h // 4, w + 5, 5 + 3 * h // 4), fill=(255, 196, 0))
    d.rectangle((5, 5, w + 5, h + 5), outline=INK, width=6)
    return im


def hook(L, t):
    t_brand = ph('Toyota', 1)
    t_out = ph('Toyota', 2)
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
        ta = t_brand + i * 0.22                       # first badge exactly on 'Toyota'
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
    seg('SR5', a('Toyota', 2), a('The Tundra'))
    seg('TUNDRA', a('The Tundra'), a('Then the trims'))
    seg('SR', a('S R', 1), a('S R', 2))
    seg('SR5', a('S R', 2), a('T R D means'))
    seg('TRDSPORT', a('T R D means'), a('T R D Off'))
    seg('TRDOFFROAD', a('T R D Off'), a('T R D Pre'))
    seg('PRERUNNER', a('T R D Pre'), a('T R D Pro'))
    seg('TRDPRO', a('T R D Pro'), a('Trailhunter'))
    seg('TRAILHUNTER', a('Trailhunter'), a('Limited'))
    seg('LIMITED', a('Limited'), a('Capstone'), swaps=[(a('Platinum'), 'PLATINUM')])
    seg('CAPSTONE', a('Capstone'), a('Then the engine'))
    seg('TUNDRA', a('Then the engine'), a("Here's"))
    seg('T1794', a('The 1794'), a('So a'))
    seg('T1794', a('So a'), a('And if you'))


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('Toyota', 2) + 0.45:
        hook(L, t)
    road = between(t, a('So a'), a('And if you'))
    desert = between(t, a('desert'), a('T R D Pro'))
    if road:
        mountains_road(L, t, GY)
    if desert:
        dunes(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('Toyota', 2):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not (road or desert):
            ground_line(L, t, GY)
    if between(t, a('full size', 1), a('Then the trims')):
        ghost_behind(L, 'SR5', 'TUNDRA')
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
    # ---- two pickups: Tacoma (midsize, best seller 20+ years) and Tundra (full size, built in Texas)
    if between(t, a('Toyota', 2), a('Then the trims')):
        items = [('TACOMA', 'red', a('Tacoma')), ('TUNDRA', 'dark', a('Tundra', 1))]
        boxes = keys_row(L, t, items, a('two pickups'), size=72, gap=60)
        if t >= a('Tacoma'):
            circle_key(L, t, boxes, 1 if t >= a('Tundra', 1) else 0, a('Tundra', 1) if t >= a('Tundra', 1) else a('Tacoma'))
        word_under(L, t, boxes, 0, 'MIDSIZE', a('midsize', 1), size=34)
        word_under(L, t, boxes, 1, 'FULL SIZE', a('full size', 1), size=34)
        if between(t, a('best selling'), a('The Tundra')):
            pop(L, icon('trophy', 130), LX, IY + 30, t - a('best selling'))
        if between(t, a('two decades'), a('The Tundra')):
            pop(L, keycap('20+ YEARS', 'gold', 46, pad=14), RX - 20, IY + 30, t - a('two decades'))
        if t >= a('Texas', 1):
            pop(L, texas_flag(140), RX, IY + 20, t - a('Texas', 1))
    # ---- trims
    if between(t, a('Then the trims'), a('S R', 1)):
        for i, lab in enumerate(['SR', 'SR5', 'TRD', 'LIMITED']):
            pop(L, keycap(lab, 'ghost', 50, pad=14), 170 + i * 240, BAR_Y, t - a('trims') - i * 0.05)
    if between(t, a('S R', 1), a('S R', 2)):
        name_key(L, t, 'SR', a('S R', 1), 'dark', 96, hi_t=a('S R', 1))
    if between(t, a('S R', 2), a('T R D means')):
        name_key(L, t, 'SR5', a('S R', 2), 'blue', 96, hi_t=a('S R', 2))
        if t >= a('comfort'):
            pop(L, icon('sofa', 130), LX, IY, t - a('comfort'))
        if t >= a('features'):
            pop(L, icon('sparkle', 110), RX, IY, t - a('features'))
    # ---- TRD = Toyota Racing Development
    if between(t, a('T R D means'), a('T R D Sport')):
        boxes = keys_row(L, t, [('T', 'red', a('T R D means')), ('R', 'red', a('R', 3)), ('D', 'red', a('D', 1))], a('T R D means'),
                         size=96, gap=90)
        word_under(L, t, boxes, 0, 'TOYOTA', a('Toyota', 3))
        word_under(L, t, boxes, 1, 'RACING', a('Racing'))
        word_under(L, t, boxes, 2, 'DEVELOPMENT', a('Development'), size=32)
        if t >= a('performance'):
            pop(L, icon('gauge', 120), RX, IY + 40, t - a('performance'))
    if between(t, a('T R D Sport'), a('T R D Off')):
        name_key(L, t, 'TRD SPORT', a('T R D Sport'), 'red', 84, hi_t=a('T R D Sport'))
        if t >= a('street look'):
            pop(L, icon('city', 140), RX, IY, t - a('street look'))
    if between(t, a('T R D Off'), a('T R D Pre')):
        name_key(L, t, 'TRD OFF-ROAD', a('T R D Off'), 'dark', 80, hi_t=a('T R D Off'))
        if t >= a('off road', 2):
            pop(L, icon('rocks', 140), RX, IY, t - a('off road', 2))
    if between(t, a('T R D Pre'), a('T R D Pro')):
        name_key(L, t, 'TRD PRERUNNER', a('T R D Pre'), 'orange', 74, hi_t=a('T R D Pre'))
        if t >= a('two wheel drive'):
            pop(L, keycap('2WD', 'dark', 56, pad=14), RX, IY, t - a('two wheel drive'))
    if between(t, a('T R D Pro'), a('Trailhunter')):
        name_key(L, t, 'TRD PRO', a('T R D Pro'), 'gold', 90, hi_t=a('T R D Pro'))
        if t >= a('top', 1):
            pop(L, icon('trophy', 120), LX, IY, t - a('top', 1))
            pop(L, icon('rocks', 130), RX, IY, t - a('top', 1) - 0.08)
    if between(t, a('Trailhunter'), a('Limited')):
        name_key(L, t, 'TRAILHUNTER', a('Trailhunter'), 'green', 80, hi_t=a('Trailhunter'))
        if t >= a('overlanding'):
            pop(L, icon('route', 130), LX, IY, t - a('overlanding'))
        if t >= a('camping'):
            pop(L, tent(140), RX, IY, t - a('camping'))
    # ---- luxury: Limited, Platinum; Capstone = top luxury Tundra
    if between(t, a('Limited'), a('Capstone')):
        boxes = keys_row(L, t, [('LIMITED', 'blue', a('Limited')), ('PLATINUM', 'white', a('Platinum'))], a('Limited'), size=70, gap=24)
        circle_key(L, t, boxes, 1 if t >= a('Platinum') else 0, a('Platinum') if t >= a('Platinum') else a('Limited'))
        if t >= a('luxury', 1):
            for i, (x, y) in enumerate([(160, 470), (920, 450), (540, 440)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - a('luxury', 1) - i * 0.06)
    if between(t, a('Capstone'), a('Then the engine')):
        name_key(L, t, 'CAPSTONE', a('Capstone'), 'gold', 90, hi_t=a('Capstone'))
        c = car_of(cars, 'CAPSTONE')
        if c and t >= a('top luxury'):
            _, st, info = c
            drop(L, icon('crown', 130), st['cx'] - 40, info['top'] - 50, t - a('top luxury'), from_y=-150)
    # ---- engines: i-FORCE turbo, i-FORCE MAX hybrid
    if between(t, a('Then the engine'), a("Here's")):
        boxes = keys_row(L, t, [('i-FORCE', 'blue', a('i FORCE', 1)), ('i-FORCE MAX', 'green', a('i FORCE', 2))], a('Then the engine'),
                         size=66, gap=24)
        if t >= a('i FORCE', 1):
            circle_key(L, t, boxes, 1 if t >= a('i FORCE', 2) else 0, a('i FORCE', 2) if t >= a('i FORCE', 2) else a('i FORCE', 1))
        if between(t, a('turbo'), a('i FORCE', 2)):
            pop(L, turbo_icon(140), LX, IY, t - a('turbo'))
        if t >= a('hybrid', 1):
            pop(L, icon('plug', 110), LX, IY, t - a('hybrid', 1))
            battery_anim(L, RX, IY, 0.55, (t - a('hybrid', 1)) / 0.8, col=(40, 200, 120))
    if between(t, a("Here's"), a('The 1794')):
        pop(L, icon('question', 150), 540, 560, t - a("Here's"))
    # ---- the 1794 Edition: San Antonio plant on a ranch founded in 1794, Spanish settler, New Spain, western leather
    if between(t, a('The 1794'), a('So a')):
        name_key(L, t, '1794 EDITION', a('1794', 1), 'orange', 80, hi_t=a('1794', 1))
        if between(t, a('random'), a('Toyota', 4)):
            pop(L, icon('question', 120), RX, IY, t - a('random'))
        if between(t, a('San Antonio'), a('old ranch')):
            pop(L, factory(150), RX, IY, t - a('San Antonio'))
        if between(t, a('old ranch'), a('Spanish settler')):
            pop(L, ranch_house(230), LX + 30, IY, t - a('old ranch'))
        if between(t, a('1794', 2), a('oldest')):
            pop(L, keycap('1794', 'gold', 60, pad=14), RX, IY, t - a('1794', 2))
        if between(t, a('oldest'), a('Spanish settler')):
            pop(L, texas_flag(140), RX, IY, t - a('oldest'))
        if between(t, a('Spanish settler'), a('So that')):
            pop(L, spain_flag(140), LX, IY, t - a('Spanish settler'))
        if between(t, a('New Spain'), a('So that')):
            pop(L, keycap('NEW SPAIN', 'red', 44, pad=14), RX - 20, IY, t - a('New Spain'))
        if t >= a('western'):
            pop(L, leather((150, 92, 45)), RX, IY, t - a('western'))
    # ---- recap: Tundra 1794 Edition i-FORCE MAX
    if between(t, a('So a'), a('And if you')):
        items = [('TUNDRA', 'dark', a('Tundra', 3)), ('1794 EDITION', 'orange', a('1794', 3)), ('i-FORCE MAX', 'green', a('i FORCE', 3))]
        boxes = keys_row(L, t, items, a('So a'), size=46, gap=12)
        cur = None
        for tt, i in [(a('full size', 2), 0), (a('Texas ranch'), 1), (a('hybrid engine'), 2)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('Texas ranch'), a('hybrid engine')):
            pop(L, texas_flag(130), LX, IY, t - a('Texas ranch'))
            pop(L, leather((150, 92, 45), 130), RX, IY, t - a('leather', 2))
        if t >= a('hybrid engine'):
            pop(L, icon('plug', 110), LX, IY, t - a('hybrid engine'))
            battery_anim(L, RX, IY, 0.55, (t - a('hybrid engine')) / 0.8, col=(40, 200, 120))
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

