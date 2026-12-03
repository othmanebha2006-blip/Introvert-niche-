"""Episode 11: "Every AMG number explained in one minute" (60 fps).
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
                      draw_puffs, mountains_road, race_track, SHAKES, shake_offset)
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
HOOK_W = 620
HOOK_TOP = 400
HOOK_ZOOM = 0.45
HOOK_ZOOM_ANCHOR = (540, 920)
HOOK_BADGES = [  # label, colours, origin on the boot lid (source px), row  -- logo and plate on the car are kept (user, 2 Dec 2026)
    ('AMG', ((240, 64, 56), (176, 18, 22)), (330, 590), 0),
    ('C 63', ((255, 214, 40), (226, 172, 0)), (900, 560), 0),
    ('S', ((255, 150, 40), (205, 98, 8)), (990, 560), 0),
    ('E PERFORMANCE', ((60, 140, 255), (24, 86, 200)), (940, 600), 1),
]
TAIL_LIGHTS = [(175, 600), (1080, 600)]


@functools.lru_cache(None)
def hook_car():
    from import_cars import remove_bg
    im = remove_bg(Image.open(os.path.join(HERE, 'cars_src', 'HOOK_REAR.png'))).convert('RGBA')
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] < 25, 0, a[..., 3])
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
    p = clamp01(t / ph('AMG is'))
    return 1 + HOOK_ZOOM * (p * p * (3 - 2 * p) * 0.35 + p * 0.65)     # slow, almost linear, eased at both ends




# ======================================================================= episode 11 body
from compose_audi import pump
from compose_amg import person, town_sign, amg_word
import compose2 as _V

# Sync rule: every visual starts exactly when its word starts (onsets snapped by refine_onsets.py).


def between(t, a, b):
    return a <= t < b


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


@functools.lru_cache(None)
def engine_img(w=520):
    from import_cars import remove_bg
    im = remove_bg(Image.open(os.path.join(HERE, 'cars_src', 'ENGINE_V8.png'))).convert('RGBA')
    bb = im.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox()
    im = im.crop(bb)
    k = w / im.width
    return im.resize((w, int(im.height * k)), Image.LANCZOS), bb, k


PLAQUE = (868, 210)     # signed plaque on top of the engine (source px)

# ======================================================================= hook (two-row badge layout)

# ======================================================================= hook (two-row badge layout)
def hook(L, t):
    t_brand = ph('AMG', 1)
    t_out = ph('AMG is')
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
        ta = t_brand + i * 0.22                       # first badge exactly on 'AMG'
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
    seg('C63', a('AMG is'), a('A M G'))
    seg('A35', a('35'), a('43'))
    seg('C43', a('43'), a('45'))
    seg('A45', a('45'), a('53'))
    th = a('hot hatch')
    SEGS[-1]['flames'] = lambda t, th=th: clamp01(1 - abs(t - th - 0.4) / 0.6)
    seg('E53', a('53'), a('63', 1))
    seg('S63', a('63', 1), a('The numbers used'))
    seg('SEL63', a('63 comes'), a('Most of'))
    seg('G63', a('Most of'), a('Add an'))
    seg('C63', a('Add an'), a('The top engines'))
    seg('C300', a('But AMG Line'), a('Black Series'))
    seg('GTBLACK', a('Black Series'), a("And here's"))
    seg('C63_V8', a('The C63'), a('So a C63'), swaps=[(a('four cylinder', 2), 'C63')])
    seg('C63', a('So a C63'), a('And if you'))
    SHAKES.extend([(a('extreme'), 0.35, 6), (a('twist'), 0.3, 5), (a('four cylinder', 2), 0.3, 6)])


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('AMG is') + 0.45:
        hook(L, t)
    track = between(t, a('Black Series'), a("And here's"))
    road = between(t, a('So a C63'), a('And if you'))
    if track:
        race_track(L, t, GY)
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('AMG is'):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not (track or road):
            ground_line(L, t, GY)
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def pistons(L, t, n, t0, x=870, y=470, v=False, t_off=None):
    if t >= t0 and (t_off is None or t < t_off):
        im = keycap('V8', 'dark', 64, pad=18) if v else cylinders(n, False, 46)
        pop(L, im, min(x, W - 30 - im.width / 2), y, t - t0)


def wheel_glow(L, t, t0, cars, key):
    c = car_of(cars, key)
    if not c or t < t0:
        return
    _, st, info = c
    from cars import CARS
    (rx, _), (fx, fy) = info['rear'], info['front']
    r = (fx - rx) * CARS[key]['r'] / CARS[key]['WB'] * 1.18
    for i, (wx, wy) in enumerate(((rx, fy), (fx, fy))):
        ellipse_draw(L, wx, wy, r, r, t - t0 - i * 0.08)


def beats(L, t, cars):
    a = ph
    # ---- AMG is Mercedes' performance division
    if between(t, a('AMG is'), a('A M G')):
        pop(L, amg_word(120), W / 2, BAR_Y, t - a('AMG is'))
        if t >= a('performance', 1):
            v = clamp01((t - a('performance', 1)) / 0.6)
            gauge(L, 870, 470, 90, 0.15 + 0.8 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---- A M G = Aufrecht, Melcher, Grossaspach
    if between(t, a('A M G'), a('The number tells')):
        ta, tm, tg = a('A M G'), a('M', 1), a('G', 1)
        boxes = bar(L, t, [('A', 'red' if t >= ta else 'ghost', 110), ('M', 'red' if t >= tm else 'ghost', 110),
                           ('G', 'red' if t >= tg else 'ghost', 110)], y=BAR_Y, t0=ta, gap=90)
        for i, (tt, nm) in enumerate([(a('Aufrecht', 1), 'AUFRECHT'), (a('Melcher'), 'MELCHER')]):
            if t >= tt:
                pop(L, keycap(nm, 'blue', 34, pad=12), boxes[i][0], 450, t - tt)
                circle_key(L, t, boxes, i, tt)
        if t >= a('founders'):
            for i in range(2):
                drop(L, person('f%d' % i, (90, 120, 170) if i == 0 else (120, 90, 150)).resize((150, 170)), boxes[i][0], 640,
                     t - a('founders') - i * 0.1, from_y=-200)
        tgr = a('Grossaspach')
        if t >= tgr:
            circle_key(L, t, boxes, 2, tgr)
            drop(L, town_sign('GROSSASPACH', 0.62), boxes[2][0] + 30, 470, t - tgr, from_y=-200)
        if t >= a('village'):
            pop(L, icon('city', 190), boxes[2][0] + 30, 660, t - a('village'))
        if t >= a('born'):
            arrow_draw(L, (boxes[0][0] + 80, 760), (boxes[2][0] - 80, 700), t - a('born'), col=RED)
    # ---- the number = how fast; 35 / 43 / 45 / 53 / 63
    if between(t, a('The number tells'), a('The numbers used')):
        items = [('35', 'yellow', a('35')), ('43', 'yellow', a('43')), ('45', 'red', a('45')), ('53', 'blue', a('53')), ('63', 'red', a('63', 1))]
        boxes = keys_row(L, t, items, a('The number tells'), size=74, gap=20)
        cur = None
        for i, (_, _, ton) in enumerate(items):
            if t >= ton:
                cur = (i, ton)
        if cur:
            circle_key(L, t, boxes, cur[0], cur[1])
        if between(t, a('fast'), a('35')):
            v = clamp01((t - a('fast')) / 0.5)
            gauge(L, W / 2, 640, 150, 0.1 + 0.85 * ease_out(v) + 0.02 * math.sin(t * 40))
        pistons(L, t, 4, a('four cylinder', 1), t_off=a('43'))
        pistons(L, t, 4, a('four cylinders'), t_off=a('53'))
        if between(t, a('most powerful'), a('53')):
            v = clamp01((t - a('most powerful')) / 0.5)
            gauge(L, 200, 470, 86, 0.2 + 0.75 * ease_out(v) + 0.02 * math.sin(t * 40))
        if t >= a('A45') and t < a('53'):
            pop(L, keycap('A45', 'red', 44, pad=12), 200, 470 if t < a('most powerful') else 360, t - a('A45'))
        pistons(L, t, 6, a('six cylinder', 1), t_off=a('63', 1))
        c = car_of(cars, 'S63')
        if c and t >= a('top dog'):
            _, st, info = c
            drop(L, icon('crown', 130), st['cx'] - 40, info['top'] - 50, t - a('top dog'), from_y=-150)
        pistons(L, t, 8, a('V8', 1), v=True)
    # ---- the numbers used to mean engine size
    if between(t, a('The numbers used'), a('63 comes')):
        name_key(L, t, '63', a('The numbers used'), 'red', 90)
        if t >= a('engine size'):
            im, _, _ = engine_img(520)
            pop(L, im, W / 2, 640, t - a('engine size'), dur=0.35, scale_from=0.5)
    # ---- 63 = 6.3 litre V8, 1960s 300 SEL
    if between(t, a('63 comes'), a('Most of')):
        boxes = keys_row(L, t, [('63', 'red', a('63 comes')), ('6.3 L', 'dark', a('6.3'))], a('63 comes'), size=84, gap=24)
        circle_key(L, t, boxes, 1, a('6.3'))
        if t >= a('legendary'):
            for i, (x, y) in enumerate([(120, 250), (960, 250), (540, 180)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(50 * tw) + 10), x, y, t - a('legendary') - i * 0.06)
        pistons(L, t, 8, a('V8', 2), v=True)
        if t >= a('1960s'):
            pop(L, keycap('1960s', 'dark', 44, pad=12), 190, 470, t - a('1960s'))
        if t >= a('300'):
            pop(L, keycap('300 SEL', 'gold', 44, pad=12), 520, 470, t - a('300'))
    # ---- today's 63s are 4 litre
    if between(t, a('Most of'), a('Add an')):
        boxes = keys_row(L, t, [('63', 'red', a('63s')), ('4 L', 'dark', a('4'))], a('Most of'), size=84, gap=24)
        circle_key(L, t, boxes, 1, a('4'))
    # ---- S / E Performance / 4MATIC+
    if between(t, a('Add an'), a('The top engines')):
        items = [('63', 'red', a('Add an')), ('S', 'orange', a('S', 2)), ('E PERFORMANCE', 'blue', a('E Performance', 1)),
                 ('4MATIC+', 'dark', a('Fourmatic'))]
        boxes = keys_row(L, t, items, a('Add an'), size=42, gap=10)
        cur = None
        for i, (_, _, ton) in enumerate(items[1:], 1):
            if t >= ton:
                cur = (i, ton)
        if cur:
            circle_key(L, t, boxes, cur[0], cur[1])
        if between(t, a('more power'), a('E Performance', 1)):
            v = clamp01((t - a('more power')) / 0.5)
            gauge(L, 870, 470, 86, 0.3 + 0.65 * ease_out(v) + 0.02 * math.sin(t * 40))
        if between(t, a('plug in', 1), a('Fourmatic')):
            pop(L, icon('plug', 120), 200, 460, t - a('plug in', 1))
            battery_anim(L, 870, 470, 0.55, (t - a('plug in', 1)) / 1.0, col=(40, 200, 120))
        if t >= a('four wheel'):
            wheel_glow(L, t, a('four wheel'), cars, 'C63')
    # ---- one man, one engine
    if between(t, a('The top engines'), a('But AMG Line')):
        im, bb, k = engine_img(560)
        ex, ey = W / 2 + 90, 640
        pop(L, im, ex, ey, t - a('The top engines'), dur=0.35, scale_from=0.5)
        keys_row(L, t, [('ONE MAN', 'dark', a('one man')), ('ONE ENGINE', 'red', a('one engine'))], a('The top engines'), size=56, gap=18)
        if t >= a('one man'):
            drop(L, person('tech', (40, 40, 44)).resize((170, 194)), 130, 700, t - a('one man'), from_y=-200)
        if t >= a('by hand'):
            sparks(L, ex - 60, ey + 40, t, n=8, seed=4)
        if t >= a('plaque'):
            px = ex - im.width / 2 + (PLAQUE[0] - bb[0]) * k
            py = ey - im.height / 2 + (PLAQUE[1] - bb[1]) * k
            ellipse_draw(L, px, py, 70, 40, t - a('plaque'))
    # ---- AMG Line is just a trim
    if between(t, a('But AMG Line'), a('Black Series')):
        name_key(L, t, 'AMG LINE', a('AMG Line'), 'dark', 80, hi_t=a('AMG Line'))
        wheel_glow(L, t, a('Bigger wheels'), cars, 'C300')
        circle_on(L, t, a('sportier bumpers'), cars, 'C300', 0.96, 0.66, 0.07, 0.3)
        circle_on(L, t, a('sportier bumpers') + 0.12, cars, 'C300', 0.035, 0.66, 0.06, 0.3)
        if t >= a('no extra'):
            gauge(L, 870, 470, 86, 0.18 + 0.02 * math.sin(t * 6))
            red_x(L, 870, 450, 70, t - a('no extra'))
    # ---- Black Series
    if between(t, a('Black Series'), a("And here's")):
        name_key(L, t, 'BLACK SERIES', a('Black Series'), 'dark', 76, hi_t=a('Black Series'))
        if t >= a('extreme'):
            v = clamp01((t - a('extreme')) / 0.4)
            gauge(L, 870, 470, 86, 0.4 + 0.58 * ease_out(v) + 0.02 * math.sin(t * 40))
        circle_on(L, t, a('track focused'), cars, 'GTBLACK', 0.06, 0.12, 0.09, 0.22)
    # ---- the twist: V8 -> four cylinder hybrid
    if between(t, a("And here's"), a('The C63')):
        if t >= a('twist'):
            pop(L, icon('question', 200), W / 2, 560, t - a('twist'))
    if between(t, a('The C63'), a('So a C63')):
        name_key(L, t, 'C63', a('The C63'), 'yellow', 90, hi_t=a('The C63'))
        if t >= a('four cylinder', 2):
            flash(L, 540, 640, t - a('four cylinder', 2))
        pistons(L, t, 8, a('V8', 3), v=True, t_off=a('four cylinder', 2))
        pistons(L, t, 4, a('four cylinder', 2), t_off=a('six cylinders'))
        if between(t, a('hybrid', 2), a('Fans')):
            pop(L, icon('plug', 120), 200, 460, t - a('hybrid', 2))
        if t >= a('Fans'):
            for j in range(3):
                pp = person('fan%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110)][j]).resize((80, 92))
                pop(L, pp, 120 + j * 85, 470, t - a('Fans') - j * 0.08)
        if between(t, a('hated'), a('six cylinders')):
            red_x(L, 870, 470, 90, t - a('hated'))
        if t >= a('confirmed'):
            pop(L, amg_word(70), 540, 470, t - a('confirmed'))
        pistons(L, t, 6, a('six cylinders'))
    # ---- recap: C63 S E Performance
    if between(t, a('So a C63'), a('And if you')):
        items = [('C63', 'yellow', a('C63', 2)), ('S', 'orange', a('S', 3)), ('E PERFORMANCE', 'blue', a('E Performance', 2))]
        boxes = keys_row(L, t, items, a('So a C63'), size=56, gap=14)
        cues = [(a('midsize'), 0), (a('top number'), 0), (a('extra power'), 1), (a('plug in', 2), 2)]
        cur = None
        for tt, i in cues:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('extra power'), a('plug in', 2)):
            v = clamp01((t - a('extra power')) / 0.5)
            gauge(L, 870, 470, 86, 0.3 + 0.65 * ease_out(v) + 0.02 * math.sin(t * 40))
        if t >= a('plug in', 2):
            pop(L, icon('plug', 110), 200, 460, t - a('plug in', 2))
            battery_anim(L, 870, 470, 0.55, (t - a('plug in', 2)) / 1.0, col=(40, 200, 120))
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

