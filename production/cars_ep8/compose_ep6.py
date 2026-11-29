"""Episode 6: "Every Toyota model explained in one minute".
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
from compose2 import (draw_car, seg as _seg, SEGS, seg_state, draw_cars, speed_lines, ground_line, hill, city, sun_rays, drop,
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
HOOK_W = 680                         # displayed width of the rear-view car
HOOK_TOP = 375
HOOK_ZOOM = 0.45                     # rule: slow push-in on the hook car (reference: ~1.45x over ~2.5 s)
HOOK_ZOOM_ANCHOR = (540, 940)        # zoom grows upward from the car's bottom
HOOK_BADGES = [  # label, keycap colour (top, bottom), origin on the tailgate in source px of HOOK_REAR.png
    ('RAV4', ((240, 64, 56), (176, 18, 22)), (470, 565)),
    ('HYBRID', ((60, 140, 255), (24, 86, 200)), (1030, 565)),
    ('AWD', ((52, 200, 120), (20, 140, 76)), (1060, 615)),
]
TAIL_LIGHTS = [(300, 385), (1190, 385), (520, 380), (970, 380)]    # source px


@functools.lru_cache(None)
def hook_car():
    im = Image.open(os.path.join(HERE, 'cars_src', 'HOOK_REAR.png')).convert('RGBA')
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
    p = clamp01(t / (ph('the name') - 0.1))
    return 1 + HOOK_ZOOM * (p * p * (3 - 2 * p) * 0.35 + p * 0.65)     # slow, almost linear, eased at both ends


def hook(L, t):
    t_brand = ph('Toyota', 1)
    t_out = ph('the name') - 0.1
    im, bb, k = hook_car()
    z = hook_zoom(min(t, t_out))
    ax, ay = HOOK_ZOOM_ANCHOR
    zim = im.resize((int(im.width * z), int(im.height * z)), Image.BICUBIC) if z > 1.001 else im
    slide = ease_in(clamp01((t - t_out) / 0.4))
    bx0 = W / 2 - im.width / 2                       # unzoomed car origin
    X = lambda x: ax + (x - ax) * z - slide * (W + 400)
    Y = lambda y: ay + (y - ay) * z
    paste_clip(L, zim, int(X(bx0)), int(Y(HOOK_TOP)))
    def scr(p):                                      # tailgate point (source px) -> screen, with zoom
        x, y = src_to_screen(p, bx0)
        return X(x), Y(y)
    for p in TAIL_LIGHTS:
        x, y = scr(p)
        glow(L, x, y, 46 * z, 0.75 + 0.25 * math.sin(t * 5))
    keys = [hook_key(lbl, tp, bt) for lbl, (tp, bt), _ in HOOK_BADGES]
    gap = 14
    total = sum(kk.width for kk in keys) + gap * (len(keys) - 1)
    xs, x = [], W / 2 - total / 2
    for kk in keys:
        xs.append(x + kk.width / 2); x += kk.width + gap
    fade = 1 - clamp01((t - t_out) / 0.35)
    for i, ((lbl, (tp, bt), org), kk) in enumerate(zip(HOOK_BADGES, keys)):
        ta = t_brand + 0.15 + i * 0.28
        if t < ta:
            continue
        ox, oy = scr(org)
        burst(L, ox, oy, t - ta, tp)
        p = ease_back(clamp01((t - ta) / 0.45))
        sc = lerp(0.25, 1.0, p)
        cx, cy = lerp(ox, xs[i], ease_out(clamp01((t - ta) / 0.45))), lerp(oy, BAR_Y - 60, p)
        kim = kk if abs(sc - 1) < 0.01 else kk.resize((max(1, int(kk.width * sc)), max(1, int(kk.height * sc))), Image.BILINEAR)
        if fade < 1:
            a = np.asarray(kim).copy(); a[..., 3] = (a[..., 3] * fade).astype(np.uint8); kim = Image.fromarray(a)
        if fade > 0:
            paste_clip(L, kim, int(cx - kim.width / 2), int(cy - kim.height / 2))


# ======================================================================= timeline
def build():
    SEGS.clear()
    seg('YARIS', ph('the Yaris') - 0.1, ph('while the Corolla') - 0.12)
    seg('COROLLA', ph('while the Corolla') - 0.1, ph('and the Camry') - 0.12)
    seg('CAMRY', ph('and the Camry') - 0.1, ph('but when') - 0.12)
    tc = ph('C-HR') - 0.15
    seg('CHR', tc, ph('the RAV4') - 0.12, kf=[(tc, CX, 640, 0.12)])
    tx = ph('Corolla Cross') - 0.1
    seg('COROLLACROSS', tx, ph('the RAV4') - 0.1, kf=[(tx, CX, 900, 0.12)])
    seg('RAV4', ph('the RAV4') - 0.1, ph('the Highlander') - 0.12)
    seg('HIGHLANDER', ph('the Highlander') - 0.1, ph('and the Land') - 0.12)
    tg, tg2 = ph('and the Land') - 0.1, ph('then you have') - 0.12
    y0, y1 = GY + 80, GY - 110
    yl = lambda x: lerp(y0, y1, x / W)
    seg('LANDCRUISER', tg, tg2, kf=[(tg, CX - 120, yl(CX - 120), SC), (tg2, CX + 60, yl(CX + 60), SC)],
        mod=lambda t: (0, 0, math.degrees(math.atan2(y0 - y1, W)), 1))
    seg('HILUX', ph('then you have') - 0.1, ph('and the Fortuner') - 0.12)
    tf = ph('and the Fortuner') - 0.1
    seg('HILUX', tf, ph('but the names') - 0.12, kf=rear_aligned('HILUX', tf, 640, 0.12))
    seg('FORTUNER', tf + 0.2, ph('but the names') - 0.1, kf=rear_aligned('FORTUNER', tf + 0.2, 900, 0.12))
    seg('GRYARIS', ph('the GR Yaris') - 0.1, ph('GR Corolla', 1) - 0.12, burnout=True)
    seg('GRCOROLLA', ph('GR Corolla', 1) - 0.1, ph('the GR86') - 0.12, burnout=True)
    seg('GR86', ph('the GR86') - 0.1, ph('and the GR Supra') - 0.12)
    seg('GRSUPRA', ph('and the GR Supra') - 0.1, ph('then Hybrid') - 0.12, burnout=True)
    SEGS[-1]['flames'] = lambda t, a=ph('proper performance'): 1.0 if a < t < a + 0.9 else 0
    seg('RAV4', ph('then Hybrid') - 0.1, ph('while bZ') - 0.12, cruise=False)
    seg('BZ4X', ph('while bZ') - 0.1, ph('so a RAV4') - 0.12, cruise=False)
    seg('RAV4', ph('so a RAV4') - 0.1, ph('and a GR') - 0.12)
    seg('GRCOROLLA', ph('and a GR') - 0.1, ph('and if you') - 0.05)


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    t_hook_end = ph('the name') + 0.35
    if t < t_hook_end:
        hook(L, t)
    if ph('the Yaris') - 0.1 <= t < ph('while the Corolla') - 0.1:
        city(L, t, GY + 4)
    if ph('and the Land') - 0.1 <= t < ph('then you have') - 0.1:
        hill(L, GY + 80, GY - 110)
    if ph('the GR86') - 0.1 <= t < ph('then Hybrid') - 0.1:
        race_track(L, t, GY)
    if ph('the RAV4') - 0.1 <= t < ph('the Highlander') - 0.1 or ph('so a RAV4') - 0.1 <= t < ph('and a GR') - 0.1:
        mountains_road(L, t, GY)
    stacked = (ph('C-HR') - 0.15 <= t < ph('the RAV4') - 0.1) or (ph('and the Fortuner') - 0.1 <= t < ph('but the names') - 0.1)
    still = ph('then Hybrid') - 0.1 <= t < ph('so a RAV4') - 0.1
    roads = (ph('the GR86') - 0.1 <= t < ph('then Hybrid') - 0.1) or (ph('the RAV4') - 0.1 <= t < ph('the Highlander') - 0.1) or \
            (ph('so a RAV4') - 0.1 <= t < ph('and a GR') - 0.1)
    quiet = (ph('and the Land') - 0.1 <= t < ph('then you have') - 0.1) or (ph('the Yaris') - 0.1 <= t < ph('while the Corolla') - 0.1)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and not still and not quiet:
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not roads and not stacked:
            ground_line(L, t, GY)
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def name_key(L, t, label, t0, style='yellow', size=84, hi_t=None):
    boxes = bar(L, t, [(label, style, size)], y=BAR_Y, t0=t0)
    if hi_t is not None:
        bx = boxes[0]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 26, bx[3] / 2 + 22, t - hi_t)
    return boxes


def length_marker(L, t, tc, a, b, y_top=560):
    """Rears aligned: red dashed line at the end of car `a`, arrow to the end of car `b` (both at 0.12 px/mm)."""
    x0 = 150 + CAR_META[a]['L'] * 0.12
    x1 = 150 + CAR_META[b]['L'] * 0.12
    d = ImageDraw.Draw(L)
    p = ease_out(clamp01((t - tc) / 0.3))
    yb = 640 + (900 - 640) * p
    for y in range(y_top, int(yb), 22):
        d.line([(x0, y), (x0, min(y + 12, yb))], fill=RED, width=5)
    if p >= 1 and x1 - x0 > 8:
        arrow_draw(L, (x0 + 4, 925), (x1 + 2, 925), t - tc - 0.3, col=RED, width=8)


def ghost_behind(L, key, front_key):
    """Grey ghost of `key` behind the hero `front_key`, rear bumpers aligned (true scale)."""
    Lf = CAR_META[front_key]['L'] * SC
    Lg = CAR_META[key]['L'] * SC
    draw_car(L, key, CX - Lf / 2 + Lg / 2, GY, SC, ghost=True)


def beats(L, t, cars):
    # ---- the name tells you the type: one grey silhouette and a '?' key (hand-off from the hook)
    t0, t1 = ph('the name') - 0.1, ph('the Yaris') - 0.1
    if t0 <= t < t1:
        p = ease_out(clamp01((t - t0 - 0.15) / 0.4))
        draw_car(L, 'CAMRY', lerp(W + 500, CX, p), GY, SC, ghost=True)
        name_key(L, t, '?', t0 + 0.2, 'ghost', 110, hi_t=ph('type'))
    # ---- Yaris / Corolla / Camry
    for word, key, label, extra in (('the Yaris', 'YARIS', 'YARIS', None), ('while the Corolla', 'COROLLA', 'COROLLA', 'YARIS'),
                                    ('and the Camry', 'CAMRY', 'CAMRY', 'COROLLA')):
        nxt = {'YARIS': 'while the Corolla', 'COROLLA': 'and the Camry', 'CAMRY': 'but when'}[key]
        t0, t1 = ph(word) - 0.1, ph(nxt) - 0.1
        if t0 <= t < t1:
            name_key(L, t, label, t0, 'yellow', 80, hi_t=t0 + 0.2)
            if key == 'COROLLA' and t > ph('bigger', 1):
                ghost_behind(L, 'YARIS', 'COROLLA')
            if key == 'CAMRY' and t > ph('comfortable'):
                drop(L, icon('sofa', 140), 170, 520, t - ph('comfortable'))
    # ---- C-HR / Corolla Cross = compact crossovers
    t0, t1 = ph('C-HR') - 0.15, ph('the RAV4') - 0.1
    if t0 <= t < t1:
        tx = ph('Corolla Cross') - 0.1
        bar(L, t, [('C-HR', 'yellow' if t < tx else 'dark', 70), ('COROLLA CROSS', 'yellow' if t >= tx else 'ghost', 70)], y=BAR_Y, t0=t0, gap=20)
    # ---- RAV4 / Highlander
    t0, t1 = ph('the RAV4') - 0.1, ph('the Highlander') - 0.1
    if t0 <= t < t1:
        name_key(L, t, 'RAV4', t0, 'yellow', 84, hi_t=t0 + 0.2)
    t0, t1 = ph('the Highlander') - 0.1, ph('and the Land') - 0.1
    if t0 <= t < t1:
        name_key(L, t, 'HIGHLANDER', t0, 'yellow', 80, hi_t=t0 + 0.2)
        c = car_of(cars, 'HIGHLANDER')
        if c and t > ph('more space'):
            _, st, info = c
            ellipse_draw(L, info['x0'] + info['w'] * 0.3, info['top'] + 110, 180, 70, t - ph('more space'))
    # ---- Land Cruiser
    t0, t1 = ph('and the Land') - 0.1, ph('then you have') - 0.1
    if t0 <= t < t1:
        name_key(L, t, 'LAND CRUISER', t0, 'dark', 74, hi_t=t0 + 0.2)
        if t > ph('legendary'):
            drop(L, icon('trophy', 130), 900, 470, t - ph('legendary'))
    # ---- Hilux pickup
    t0, t1 = ph('then you have') - 0.1, ph('and the Fortuner') - 0.1
    if t0 <= t < t1:
        name_key(L, t, 'HILUX', t0, 'dark', 84, hi_t=t0 + 0.2)
        c = car_of(cars, 'HILUX')
        if c and t > ph('pickup'):
            _, st, info = c
            ellipse_draw(L, info['x0'] + info['w'] * 0.17, info['top'] + (GY - info['top']) * 0.42, 140, 70, t - ph('pickup'))
    # ---- Fortuner on a similar platform (Hilux above, Fortuner below, rears aligned)
    t0, t1 = ph('and the Fortuner') - 0.1, ph('but the names') - 0.1
    if t0 <= t < t1:
        bar(L, t, [('HILUX', 'dark', 66), ('FORTUNER', 'yellow', 66)], y=BAR_Y, t0=t0, gap=24)
        if t > ph('similar platform'):
            pop(L, keycap('=', 'yellow', 60), 940, 770, t - ph('similar platform'))
    # ---- GR = Gazoo Racing
    t0, t1 = ph('but the names') - 0.1, ph('the GR Yaris') - 0.1
    if t0 <= t < t1:
        tg = ph('GR', 1) - 0.1
        boxes = bar(L, t, [('G', 'red' if t > tg else 'ghost', 110), ('R', 'red' if t > tg else 'ghost', 110)], y=BAR_Y + 60, t0=t0, gap=40)
        if t > tg:
            ellipse_draw(L, W / 2, BAR_Y + 60, 190, 100, t - tg)
        if t > ph('Gazoo'):
            pop(L, tag('GAZOO', bg=RED, size=34), boxes[0][0], BAR_Y + 180, t - ph('Gazoo'))
        if t > ph('Racing'):
            pop(L, tag('RACING', bg=RED, size=34), boxes[1][0], BAR_Y + 180, t - ph('Racing'))
        if t > ph('performance division') - 0.1:
            v = clamp01((t - ph('performance division') + 0.1) / 0.6)
            gauge(L, W / 2, 760, 150, 0.08 + 0.87 * ease_out(v) + 0.02 * math.sin(t * 50))
    # ---- GR Yaris / GR Corolla hot hatches
    t0, t1 = ph('the GR Yaris') - 0.1, ph('the GR86') - 0.1
    if t0 <= t < t1:
        tc = ph('GR Corolla', 1) - 0.1
        bar(L, t, [('GR', 'red', 76), ('YARIS' if t < tc else 'COROLLA', 'yellow', 76)], y=BAR_Y, t0=t0)
        if t > ph('hot hatchbacks') - 0.1:
            v = clamp01((t - ph('hot hatchbacks') + 0.1) / 0.5)
            gauge(L, 900, 500, 85, 0.2 + 0.7 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---- GR86 rear-wheel drive
    t0, t1 = ph('the GR86') - 0.1, ph('and the GR Supra') - 0.1
    if t0 <= t < t1:
        bar(L, t, [('GR', 'red', 80), ('86', 'yellow', 80)], y=BAR_Y, t0=t0)
        c = car_of(cars, 'GR86')
        if c and t > ph('rear-wheel-drive'):
            _, st, info = c
            m = CAR_META['GR86']
            f = st['sc'] / C.PX_MM_RENDER * 2
            wx, wy = m['wheels'][0]
            ellipse_draw(L, info['x0'] + wx * f, info['y0'] + wy * f, 78, 78, t - ph('rear-wheel-drive'), col=RED)
    # ---- GR Supra
    t0, t1 = ph('and the GR Supra') - 0.1, ph('then Hybrid') - 0.1
    if t0 <= t < t1:
        bar(L, t, [('GR', 'red', 80), ('SUPRA', 'yellow', 80)], y=BAR_Y, t0=t0)
        if t > ph('proper performance') - 0.1:
            v = clamp01((t - ph('proper performance') + 0.1) / 0.5)
            gauge(L, 900, 500, 90, 0.2 + 0.77 * ease_out(v) + 0.02 * math.sin(t * 50))
    # ---- Hybrid: petrol engine + electric power
    t0, t1 = ph('then Hybrid') - 0.1, ph('while bZ') - 0.1
    if t0 <= t < t1:
        bar(L, t, [('HYBRID', 'blue', 90)], y=BAR_Y, t0=t0, hi=(0, ph('Hybrid', 1)))
        if t > ph('petrol engine') - 0.1:
            engine_anim(L, 190, 470, 0.5, t)
        if t > ph('electric power') - 0.1:
            battery_anim(L, 890, 470, 0.6, 0.55 + 0.1 * math.sin(t * 3), col=(60, 160, 255))
            energy_flow(L, (300, 470), (790, 470), t)
    # ---- bZ: fully electric family
    t0, t1 = ph('while bZ') - 0.1, ph('so a RAV4') - 0.1
    if t0 <= t < t1:
        bar(L, t, [('bZ', 'green', 110)], y=BAR_Y, t0=t0, hi=(0, ph('bZ', 1)))
        c = car_of(cars, 'BZ4X')
        if c:
            _, st, info = c
            port = (info['front'][0] - 95, info['top'] + (GY - info['top']) * 0.36)
            tp = ph('fully') - 0.35
            p = ease_out(clamp01((t - tp) / 0.45))
            px, py = lerp(W + 100, port[0] + 30, p), lerp(380, port[1], p)
            d = ImageDraw.Draw(L)
            d.line([(W + 40, 360), (px + 40, py)], fill=INK, width=12)
            d.line([(W + 40, 360), (px + 40, py)], fill=(40, 170, 100), width=6)
            pl = icon('plug', 110).rotate(90, expand=True)
            paste_clip(L, pl, int(px - 20), int(py - pl.height / 2))
            if p >= 1:
                if t < tp + 0.9:
                    sparks(L, port[0], port[1], t, seed=4)
                battery_anim(L, 230, 450, 0.75, (t - tp - 0.45) / 1.0, col=(40, 200, 120))
    # ---- recap 1: RAV4 Hybrid
    t0, t1 = ph('so a RAV4') - 0.1, ph('and a GR') - 0.1
    if t0 <= t < t1:
        th = ph('Hybrid', 2)
        boxes = bar(L, t, [('RAV4', 'yellow', 80), ('HYBRID', 'blue' if t > th else 'ghost', 80)], y=BAR_Y, t0=t0, gap=20)
        cur = 0 if t < ph('hybrid powertrain') else 1
        bx = boxes[cur]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 24, bx[3] / 2 + 20, t - (ph('family SUV', 2) if cur == 0 else ph('hybrid powertrain')))
    # ---- recap 2: GR Corolla
    t0, t1 = ph('and a GR') - 0.1, ph('and if you') - 0.05
    if t0 <= t < t1:
        boxes = bar(L, t, [('GR', 'red', 80), ('COROLLA', 'yellow', 80)], y=BAR_Y, t0=t0, gap=20)
        cur = 1 if t < ph('built for') else 0
        bx = boxes[cur]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 24, bx[3] / 2 + 20, t - (ph('compact hatchback') if cur == 1 else ph('built for')))
        if t > ph('built for'):
            v = clamp01((t - ph('built for')) / 0.5)
            gauge(L, 900, 500, 85, 0.2 + 0.75 * ease_out(v) + 0.02 * math.sin(t * 40))
    if t >= ph('and if you') - 0.05 and t < END - 0.25:
        C.cheat_sheet(L, t - ph('and if you') + 0.05)


BG = None


def render(t, fi):
    global BG
    if BG is None:
        BG = make_background().convert('RGBA')
        build()
        SHAKES.clear()
        SHAKES.extend([(ph('GR', 1) - 0.1, 0.3, 6), (ph('proper performance'), 0.5, 6)])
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
    out = os.path.join(B, 'video_noaudio.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fi in range(int(END * FPS)):
        p.stdin.write(render(fi / FPS, fi).tobytes())
        if fi % 300 == 0:
            print('frame', fi, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out)


if __name__ == '__main__':
    main()
