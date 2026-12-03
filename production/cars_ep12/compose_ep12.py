"""Episode 12: "Every Ford truck name explained in one minute" (60 fps).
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
SC = V.SC = 0.168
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
HOOK_BADGES = [  # label, colours, origin on the tailgate (source px), row  -- Ford logo + plate kept (user rule, 2 Dec 2026)
    ('F-150', ((60, 140, 255), (24, 86, 200)), (760, 505), 0),
    ('KING RANCH', ((205, 140, 70), (140, 86, 30)), (470, 560), 0),
    ('POWERBOOST', ((52, 200, 120), (20, 140, 76)), (1060, 560), 1),
]
TAIL_LIGHTS = [(290, 460), (1245, 460)]


@functools.lru_cache(None)
def hook_car():
    from import_cars import remove_bg
    im = remove_bg(Image.open(os.path.join(HERE, 'cars_src', 'HOOK_REAR.png'))).convert('RGBA')
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 25, 0, a[..., 3])
    lum = a[..., :3].astype(int).mean(2)
    below = np.zeros(lum.shape, bool); below[885:] = True          # ground showing between the rear tyres
    a[..., 3] = np.where(below & (lum > 120), 0, a[..., 3])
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
    p = clamp01(t / ph('F Series'))
    return 1 + HOOK_ZOOM * (p * p * (3 - 2 * p) * 0.35 + p * 0.65)     # slow, almost linear, eased at both ends




# ======================================================================= episode 12 body
from compose_audi import pump
from compose_amg import person
import compose2 as _V

# Sync rule: every visual starts exactly when its word starts (onsets snapped by refine_onsets.py).


def between(t, a, b):
    return a <= t < b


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


@functools.lru_cache(None)
def crate(w=70):
    im = Image.new('RGBA', (w + 6, w + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, w, w), fill=(205, 150, 80), outline=INK, width=5)
    d.line((3, 3, w, w), fill=INK, width=3)
    d.line((w, 3, 3, w), fill=INK, width=3)
    return im


@functools.lru_cache(None)
def trailer_icon(w=230):
    """Box trailer with hitch bar (towing cue)."""
    h = int(w * 0.62)
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bw = w * 0.78
    d.line((bw - 4, h * 0.62, w + 4, h * 0.62), fill=INK, width=8)
    d.ellipse((w - 12, h * 0.62 - 9, w + 6, h * 0.62 + 9), fill=INK)
    d.rounded_rectangle((5, 5, bw, h * 0.75), radius=12, fill=(226, 228, 232), outline=INK, width=6)
    for k in range(1, 4):
        xx = 5 + (bw - 5) * k / 4
        d.line((xx, 14, xx, h * 0.75 - 10), fill=(170, 174, 180), width=4)
    r = h * 0.2
    cx = bw / 2
    d.ellipse((cx - r, h + 4 - 2 * r, cx + r, h + 4), fill=(40, 40, 44), outline=INK, width=5)
    d.ellipse((cx - r * 0.45, h + 4 - r - r * 0.45, cx + r * 0.45, h + 4 - r + r * 0.45), fill=(170, 174, 180))
    return im


def trailer(L, info, t0, t):
    """A box trailer hitched to the rear (towing)."""
    if t < t0:
        return
    p = ease_out(clamp01((t - t0) / 0.4))
    rx, ry = info['rear']
    gy = ry
    hx = info['x0'] + 10
    w, h = 330, 230
    x1 = hx - 40 + (1 - p) * -500
    x0 = x1 - w
    d = ImageDraw.Draw(L)
    d.line((x1, gy - 70, hx + 10, gy - 70), fill=INK, width=9)
    d.rounded_rectangle((x0, gy - 60 - h, x1, gy - 40), radius=14, fill=(226, 228, 232), outline=INK, width=7)
    for k in range(1, 4):
        xx = x0 + w * k / 4
        d.line((xx, gy - 50 - h, xx, gy - 50), fill=(180, 184, 190), width=4)
    wx, r = (x0 + x1) / 2, 46
    d.ellipse((wx - r, gy - 2 * r, wx + r, gy), fill=(40, 40, 44), outline=INK, width=5)
    d.ellipse((wx - r * 0.45, gy - r - r * 0.45, wx + r * 0.45, gy - r + r * 0.45), fill=(170, 174, 180))


# ======================================================================= hook (two-row badge layout)

# ======================================================================= hook (two-row badge layout)
def hook(L, t):
    t_brand = ph('Ford', 1)
    t_out = ph('F Series')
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
    keys = [hook_key(lbl, tp, bt, size=58) for lbl, (tp, bt), _, _ in HOOK_BADGES]
    rows = {}
    for i, (_, _, _, r) in enumerate(HOOK_BADGES):
        rows.setdefault(r, []).append(i)
    target = {}
    for r, idx in rows.items():
        total = sum(keys[i].width for i in idx) + 14 * (len(idx) - 1)
        x = W / 2 - total / 2
        for i in idx:
            target[i] = (x + keys[i].width / 2, 120 + r * 88)
            x += keys[i].width + 14
    fade = 1 - clamp01((t - t_out) / 0.35)
    for i, ((lbl, (tp, bt), org, r), kk) in enumerate(zip(HOOK_BADGES, keys)):
        ta = t_brand + i * 0.22                       # first badge exactly on 'Ford'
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
    seg('XLT', a('F Series'), a('first came'))
    seg('F150_1975', a('first came'), a('The F 250'))
    seg('F250', a('The F 250'), a('Smaller'))
    seg('RANGER', a('Smaller'), a('Then the trims'))
    seg('XL', a('X L', 1), a('S T X'))
    seg('STX', a('S T X'), a('X L T'))
    seg('XLT', a('X L T'), a('Lariat'))
    seg('LARIAT', a('Lariat'), a('King Ranch', 1))
    seg('KINGRANCH', a('King Ranch', 1), a('Platinum'))
    seg('PLATINUM', a('Platinum'), a('Tremor'))
    seg('TREMOR', a('Tremor'), a('Raptor', 1))
    seg('RAPTOR', a('Raptor', 1), a('F X 4'), burnout=True)
    seg('XLT', a('F X 4'), a('Now the'))
    seg('LIGHTNING', a('Now the'), a('And the F'))
    seg('XLT', a('And the F'), a('So an'))
    seg('KINGRANCH', a('So an'), a('And if you'))
    SHAKES.extend([(a('heavy towing'), 0.3, 5), (a('supercharged'), 0.4, 7), (a('dead'), 0.3, 6)])


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('F Series') + 0.45:
        hook(L, t)
    desert = between(t, a('Raptor', 1), a('F X 4'))
    road = between(t, a('So an'), a('And if you'))
    trail = between(t, a('Tremor'), a('Raptor', 1))
    if desert:
        dunes(L, t, GY)
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('F Series'):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not (desert or road):
            ground_line(L, t, GY)
    if between(t, a('Smaller'), a('Then the trims')):
        ghost_behind(L, 'XLT', 'RANGER')
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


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


def trim_key(L, t, label, t0, style, size=84):
    return name_key(L, t, label, t0, style, size, hi_t=t0)


def beats(L, t, cars):
    a = ph
    # ---- F Series = Ford's full-size pickup line
    if between(t, a('F Series'), a('The bigger')):
        trim_key(L, t, 'F-SERIES', a('F Series'), 'blue', 90)
    # ---- the bigger the number, the more it can carry and tow
    if between(t, a('The bigger'), a('The F 150')):
        boxes = keys_row(L, t, [('150', 'blue', a('number')), ('250', 'dark', a('number') + 0.15)], a('The bigger'), size=84, gap=60)
        if t >= a('number') + 0.3:
            arrow_draw(L, (boxes[0][0] + 70, BAR_Y), (boxes[1][0] - 70, BAR_Y), t - a('number') - 0.3, col=RED)
        c = car_of(cars, 'XLT')
        if c and t >= a('carry'):
            _, st, info = c
            bx0, by, bw, bh = feat_xy(info, 'XLT', st['sc'], 0.05, 0.36)
            for i in range(3):
                drop(L, crate(64), bx0 + 40 + i * 72, by - 30, t - a('carry') - i * 0.1, from_y=-260)
        if t >= a('tow'):
            pop(L, trailer_icon(230), 880, 440, t - a('tow'))
    # ---- F-150: everyday half ton truck, first came out in 1975
    if between(t, a('The F 150'), a('The F 250')):
        trim_key(L, t, 'F-150', a('F 150', 1), 'blue', 90)
        if between(t, a('half ton'), a('first came')):
            pop(L, keycap('½ TON', 'dark', 50, pad=14), 880, 470, t - a('half ton'))
        if t >= a('1975'):
            pop(L, keycap('1975', 'gold', 56, pad=14), 880, 470, t - a('1975'))
    # ---- F-250 and up: Super Duty, heavy towing
    if between(t, a('The F 250'), a('Smaller')):
        boxes = keys_row(L, t, [('F-250', 'dark', a('F 250')), ('SUPER DUTY', 'red', a('Super Duty'))], a('The F 250'), size=70, gap=20)
        circle_key(L, t, boxes, 1 if t >= a('Super Duty') else 0, a('Super Duty') if t >= a('Super Duty') else a('F 250'))
        if t >= a('heavy towing'):
            pop(L, trailer_icon(230), 880, 440, t - a('heavy towing'))
    # ---- smaller: Ranger, smallest: Maverick
    if between(t, a('Smaller'), a('Then the trims')):
        boxes = keys_row(L, t, [('F-150', 'ghost', 99), ('RANGER', 'blue', a('Ranger')), ('MAVERICK', 'teal', a('Maverick'))],
                         a('Smaller'), size=60, gap=18)
        circle_key(L, t, boxes, 2 if t >= a('Maverick') else 1, a('Maverick') if t >= a('Maverick') else a('Ranger'))
    # ---- trims
    if between(t, a('Then the trims'), a('X L', 1)):
        for i, lab in enumerate(['XL', 'STX', 'XLT', 'LARIAT']):
            pop(L, keycap(lab, 'ghost', 50, pad=14), 200 + i * 230, BAR_Y, t - a('trims') - i * 0.05)
    if between(t, a('X L', 1), a('S T X')):
        trim_key(L, t, 'XL', a('X L', 1), 'dark', 96)
    if between(t, a('S T X'), a('X L T')):
        trim_key(L, t, 'STX', a('S T X'), 'dark', 96)
        if t >= a('sportier'):
            for i, (x, y) in enumerate([(160, 470), (920, 450), (540, 440)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - a('sportier') - i * 0.06)
    if between(t, a('X L T'), a('Lariat')):
        trim_key(L, t, 'XLT', a('X L T'), 'blue', 96)
        if t >= a('most people'):
            for j in range(5):
                pp = person('p%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110), (170, 120, 60), (120, 90, 150)][j]).resize((76, 88))
                pop(L, pp, 120 + j * 80, 470, t - a('most people') - j * 0.06)
    if between(t, a('Lariat'), a('King Ranch', 1)):
        trim_key(L, t, 'LARIAT', a('Lariat'), 'red', 90)
        if t >= a('leather', 1):
            pop(L, leather((40, 40, 44)), 880, 470, t - a('leather', 1))
    if between(t, a('King Ranch', 1), a('Platinum')):
        trim_key(L, t, 'KING RANCH', a('King Ranch', 1), 'orange', 84)
        if t >= a('Texas', 1):
            pop(L, texas_flag(150), 180, 470, t - a('Texas', 1))
        if t >= a('leather', 2):
            pop(L, leather((150, 92, 45)), 880, 470, t - a('leather', 2))
    if between(t, a('Platinum'), a('Tremor')):
        trim_key(L, t, 'PLATINUM', a('Platinum'), 'white', 84)
        c = car_of(cars, 'PLATINUM')
        if c and t >= a('top luxury'):
            _, st, info = c
            drop(L, icon('crown', 130), st['cx'] - 60, info['top'] - 50, t - a('top luxury'), from_y=-150)
    if between(t, a('Tremor'), a('Raptor', 1)):
        trim_key(L, t, 'TREMOR', a('Tremor'), 'dark', 90)
        if t >= a('trails'):
            pop(L, icon('rocks', 150), 880, 470, t - a('trails'))
    if between(t, a('Raptor', 1), a('F X 4')):
        boxes = keys_row(L, t, [('RAPTOR', 'orange', a('Raptor', 1)), ('R', 'red', a('R', 1))], a('Raptor', 1) - 9, size=84, gap=20)
        circle_key(L, t, boxes, 1 if t >= a('R', 1) else 0, a('R', 1) if t >= a('R', 1) else a('Raptor', 1))
        if t >= a('supercharged'):
            pop(L, turbo_icon(130), 180, 470, t - a('supercharged'))
        if t >= a('5.2'):
            pop(L, keycap('5.2 L', 'dark', 50, pad=14), 680, 470, t - a('5.2'))
        if t >= a('V8'):
            pop(L, keycap('V8', 'red', 50, pad=14), 900, 470, t - a('V8'))
    # ---- FX4 is just an off road package, not a trim
    if between(t, a('F X 4'), a('Eco Boost')):
        trim_key(L, t, 'FX4', a('F X 4'), 'dark', 96)
        if t >= a('off road'):
            pop(L, icon('rocks', 140), 880, 470, t - a('off road'))
        if t >= a('not a trim'):
            k = keycap('TRIM', 'ghost', 44, pad=12)
            pop(L, k, 200, 470, t - a('not a trim'))
            red_x(L, 200, 470, 60, t - a('not a trim') - 0.1)
    # ---- EcoBoost = turbo, PowerBoost = hybrid
    if between(t, a('Eco Boost'), a('Now the')):
        boxes = keys_row(L, t, [('ECOBOOST', 'blue', a('Eco Boost')), ('POWERBOOST', 'green', a('Power Boost', 1))], a('Eco Boost'), size=60, gap=20)
        circle_key(L, t, boxes, 1 if t >= a('Power Boost', 1) else 0, a('Power Boost', 1) if t >= a('Power Boost', 1) else a('Eco Boost'))
        if between(t, a('turbo'), a('Power Boost', 1)):
            pop(L, turbo_icon(140), 200, 480, t - a('turbo'))
        if t >= a('hybrid', 1):
            pop(L, icon('plug', 110), 200, 470, t - a('hybrid', 1))
            battery_anim(L, 880, 470, 0.55, (t - a('hybrid', 1)) / 0.8, col=(40, 200, 120))
    # ---- Lightning: fully electric F-150 is dead, stopped 2025, next one has a gas generator
    if between(t, a('Now the'), a('And the F')):
        trim_key(L, t, 'LIGHTNING', a('Lightning'), 'teal', 84)
        if between(t, a('fully electric'), a('2025')):
            pop(L, icon('bolt', 110), 880, 470, t - a('fully electric'))
        c = car_of(cars, 'LIGHTNING')
        if c and t >= a('dead'):
            _, st, info = c
            red_x(L, st['cx'], info['top'] + 130, 150, t - a('dead'), width=18)
        if between(t, a('2025'), a('next one')):
            pop(L, keycap('2025', 'dark', 56, pad=14), 880, 470, t - a('2025'))
        if t >= a('gas generator'):
            pop(L, pump((200, 60, 50), 'GAS', 150), 180, 480, t - a('gas generator'))
            pop(L, icon('engine', 120), 880, 470, t - a('generator'))
    # ---- best-selling truck in America for 49 years straight
    if between(t, a('And the F'), a('So an')):
        trim_key(L, t, 'F-SERIES', a('And the F'), 'blue', 90)
        if t >= a('best selling'):
            pop(L, icon('trophy', 140), 180, 480, t - a('best selling'))
        if t >= a('49'):
            counter_key(L, t, 880, 470, list(range(1, 50)), a('49'), step=0.012, style='gold', size=64)
    # ---- recap: F-150 King Ranch PowerBoost
    if between(t, a('So an'), a('And if you')):
        items = [('F-150', 'blue', a('F 150', 3)), ('KING RANCH', 'orange', a('King Ranch', 2)), ('POWERBOOST', 'green', a('Power Boost', 2))]
        boxes = keys_row(L, t, items, a('So an'), size=44, gap=10)
        cues = [(a('everyday', 2), 0), (a('Texas ranch'), 1), (a('hybrid engine'), 2)]
        cur = None
        for tt, i in cues:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('Texas ranch'), a('hybrid engine')):
            pop(L, texas_flag(130), 180, 470, t - a('Texas ranch'))
            pop(L, leather((150, 92, 45), 130), 880, 470, t - a('leather', 3))
        if t >= a('hybrid engine'):
            pop(L, icon('plug', 110), 180, 470, t - a('hybrid engine'))
            battery_anim(L, 880, 470, 0.55, (t - a('hybrid engine')) / 0.8, col=(40, 200, 120))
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

