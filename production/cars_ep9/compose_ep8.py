"""Episode 8: "Every Volkswagen model explained in one minute".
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
HOOK_W = 640                         # displayed width of the rear-view car
HOOK_TOP = 360
HOOK_ZOOM = 0.45                     # rule: slow push-in on the hook car (reference: ~1.45x over ~2.5 s)
HOOK_ZOOM_ANCHOR = (540, 940)        # zoom grows upward from the car's bottom
HOOK_BADGES = [  # label, keycap colour (top, bottom), origin on the tailgate in source px of HOOK_REAR.png
    ('GOLF', ((60, 140, 255), (24, 86, 200)), (725, 575)),
    ('GTI', ((240, 64, 56), (176, 18, 22)), (420, 585)),
    ('TSI', ((52, 200, 120), (20, 140, 76)), (1030, 585)),
    ('DSG', ((255, 150, 40), (205, 98, 8)), (1030, 630)),
]
TAIL_LIGHTS = [(330, 455), (1120, 455), (440, 450), (1010, 450)]    # source px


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
    p = clamp01(t / (ph('the name') - 0.1))
    return 1 + HOOK_ZOOM * (p * p * (3 - 2 * p) * 0.35 + p * 0.65)     # slow, almost linear, eased at both ends


def hook(L, t):
    t_brand = ph('Volkswagen', 1)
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

from compose_audi import pump
from parts import part

GOLFS = 'GOLFGTI'


# ======================================================================= timeline
SUVS = [('TCROSS', 'the T-Cross'), ('TROC', 'the T-Roc'), ('TIGUAN', 'the Tiguan'), ('TAYRON', 'the Tayron'), ('TOUAREG', 'and the Touareg')]
IDS = [('ID3', 'ID.3', 'like the ID.3'), ('ID4', 'ID.4', 'ID.4'), ('ID7', 'ID.7', 'ID.7')]


def build():
    SEGS.clear()
    seg('POLO', ph('the Polo') - 0.1, ph('while the Golf') - 0.12)
    seg('GOLF', ph('while the Golf') - 0.1, ph('and the Passat') - 0.12)
    seg('PASSAT', ph('and the Passat') - 0.1, ph('but when') - 0.12)
    seg('TIGUAN', ph('SUV', 1) - 0.2, ph('the T-Cross') - 0.12)
    for i, (k, p) in enumerate(SUVS):
        end = ph(SUVS[i + 1][1]) - 0.12 if i + 1 < len(SUVS) else ph('then the letters') - 0.12
        seg(k, ph(p) - 0.1, end)
        if k == 'TOUAREG':
            SEGS[-1]['shine_at'] = ph('top of')
    seg('GOLF', ph('then the letters') - 0.1, ph('GTI is') - 0.12)
    seg('GOLFGTI', ph('GTI is') - 0.1, ph('GTD is') - 0.12)
    seg('GOLFGTD', ph('GTD is') - 0.1, ph('and GTE') - 0.12)
    seg('GOLFGTE', ph('and GTE') - 0.1, ph('but R') - 0.12, cruise=False)
    seg('GOLFR', ph('but R') - 0.1, ph('while R-Line') - 0.12, burnout=True)
    seg('GOLFRLINE', ph('while R-Line') - 0.1, ph('then you have') - 0.12)
    seg('ID3', ph('then you have') - 0.1, ph('like the ID.3') - 0.12, cruise=False)
    for i, (k, lab, p) in enumerate(IDS):
        end = ph(IDS[i + 1][2]) - 0.12 if i + 1 < len(IDS) else ph('and the engine') - 0.12
        seg(k, ph(p) - 0.1, end)
    seg('GOLFGTI', ph('so a Golf') - 0.1, ph('and if you') - 0.05)


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    if t < ph('the name') + 0.35:
        hook(L, t)
    if between(t, ph('the Polo') - 0.1, ph('while the Golf') - 0.1):
        city(L, t, GY + 4)
    if between(t, ph('but R') - 0.1, ph('while R-Line') - 0.1):
        race_track(L, t, GY)
    if between(t, ph('so a Golf') - 0.1, ph('and if you') - 0.05):
        mountains_road(L, t, GY)
    still = between(t, ph('and GTE') - 0.1, ph('but R') - 0.1) or between(t, ph('then you have') - 0.1, ph('like the ID.3') - 0.1)
    roads = between(t, ph('but R') - 0.1, ph('while R-Line') - 0.1) or between(t, ph('so a Golf') - 0.1, ph('and if you') - 0.05)
    quiet = between(t, ph('the Polo') - 0.1, ph('while the Golf') - 0.1)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and not still and not quiet:
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not roads:
            ground_line(L, t, GY)
    if between(t, ph('and the engine') - 0.1, ph('so a Golf') - 0.1):
        engine_letters(L, t)
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def between(t, a, b):
    return a <= t < b


def name_key(L, t, label, t0, style='yellow', size=84, hi_t=None):
    boxes = bar(L, t, [(label, style, size)], y=BAR_Y, t0=t0)
    if hi_t is not None:
        bx = boxes[0]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 26, bx[3] / 2 + 22, t - hi_t)
    return boxes


def ghost_behind(L, key, front_key):
    Lf = CAR_META[front_key]['L'] * SC
    Lg = CAR_META[key]['L'] * SC
    draw_car(L, key, CX - Lf / 2 + Lg / 2, GY, SC, ghost=True)


def plug_in(L, t, cars, key, t_plug, front=True):
    c = car_of(cars, key)
    if not c:
        return
    _, st, info = c
    port = (info['front'][0] - 95, info['top'] + (GY - info['top']) * 0.36) if front else (info['rear'][0] + 70, info['top'] + (GY - info['top']) * 0.42)
    p = ease_out(clamp01((t - t_plug) / 0.45))
    px, py = lerp(W + 100, port[0] + 30, p), lerp(380, port[1], p)
    d = ImageDraw.Draw(L)
    d.line([(W + 40, 360), (px + 40, py)], fill=INK, width=12)
    d.line([(W + 40, 360), (px + 40, py)], fill=(40, 170, 100), width=6)
    pl = icon('plug', 110).rotate(90, expand=True)
    paste_clip(L, pl, int(px - 20), int(py - pl.height / 2))
    if p >= 1:
        if t < t_plug + 0.9:
            sparks(L, port[0], port[1], t, seed=4)
        battery_anim(L, 220, 450, 0.75, (t - t_plug - 0.45) / 1.0, col=(40, 200, 120))


def engine_letters(L, t):
    """TSI / TDI / DSG over the engine and gearbox."""
    a = ph
    if between(t, a('and the engine') - 0.1, a('TSI means') - 0.1):
        eng = part('ENGINE', w=700)
        pop(L, eng, 540, 600, t - a('and the engine') + 0.1)
        bar(L, t, [('???', 'dark', 84)], y=BAR_Y, t0=a('and the engine') - 0.1, hi=(0, a('letters', 2)))
    for p0, p1, lab, col, nm in (('TSI means', 'TDI means', 'TSI', (30, 170, 100), 'P'), ('TDI means', 'and DSG', 'TDI', (40, 40, 40), 'D')):
        if between(t, a(p0) - 0.1, a(p1) - 0.1):
            eng = part('ENGINE', w=600)
            paste_clip(L, eng, int(380 - eng.width / 2), int(620 - eng.height / 2))
            bar(L, t, [(lab, 'dark', 96)], y=BAR_Y, t0=a(p0) - 0.1, hi=(0, a(p0)))
            pop(L, pump(col, nm, 220), 850, 600, t - a('petrol' if lab == 'TSI' else 'diesel', 2 if lab == 'TSI' else 2))
    if between(t, a('and DSG') - 0.1, a('so a Golf') - 0.1):
        bar(L, t, [('DSG', 'orange', 96)], y=BAR_Y, t0=a('and DSG') - 0.1, hi=(0, a('DSG', 1)))
        gb = part('GEARBOX', w=720)
        pop(L, gb, 540, 760, t - a('and DSG') + 0.1)
        tc = a('dual-clutch')
        for i, x in enumerate((330, 750)):
            if t > tc + i * 0.25:
                cl = part('CLUTCH', h=230)
                pop(L, cl, x, 450, t - tc - i * 0.25)
                pop(L, keycap(str(i + 1), 'orange', 44, pad=14), x, 590, t - tc - i * 0.25 - 0.1)


def beats(L, t, cars):
    a = ph
    # ---- the name tells you the type (hand-off from the hook)
    if between(t, a('the name') - 0.1, a('the Polo') - 0.1):
        p = ease_out(clamp01((t - a('the name') - 0.05) / 0.4))
        draw_car(L, 'GOLF', lerp(W + 500, CX, p), GY, SC, ghost=True)
        name_key(L, t, '?', a('the name') + 0.1, 'ghost', 110, hi_t=a('type'))
    # ---- Polo / Golf / Passat
    for p0, p1, key, lab in (('the Polo', 'while the Golf', 'POLO', 'POLO'), ('while the Golf', 'and the Passat', 'GOLF', 'GOLF'),
                             ('and the Passat', 'but when', 'PASSAT', 'PASSAT')):
        if between(t, a(p0) - 0.1, a(p1) - 0.1):
            name_key(L, t, lab, a(p0) - 0.1, 'yellow', 84, hi_t=a(p0) + 0.15)
            if key == 'GOLF':
                ghost_behind(L, 'POLO', 'GOLF')
            if key == 'PASSAT' and t > a('comfortable'):
                drop(L, icon('sofa', 140), 170, 500, t - a('comfortable'))
    # ---- T at the beginning = SUV
    if between(t, a('but when') - 0.1, a('the T-Cross') - 0.1):
        tT = a('a T')
        boxes = bar(L, t, [('T', 'red' if t > tT else 'ghost', 120)], y=BAR_Y + 20, t0=a('but when') - 0.1)
        if t > tT:
            ellipse_draw(L, boxes[0][0], boxes[0][1], 100, 90, t - tT)
            p = ease_out(clamp01((t - tT) / 0.4))
            draw_car(L, 'TIGUAN', lerp(W + 500, CX, p), GY, SC, ghost=True)
        if t > a('beginning') - 0.1:
            labels = ['T-CROSS', 'T-ROC', 'TIGUAN', 'TAYRON', 'TOUAREG']
            for i, lb in enumerate(labels):
                ta = a('beginning') - 0.1 + i * 0.1
                pop(L, keycap(lb, 'yellow', 38, pad=12), 120 + i * 210, 420, t - ta)
    # ---- the five T SUVs
    for i, (key, p0) in enumerate(SUVS):
        p1 = SUVS[i + 1][1] if i + 1 < len(SUVS) else 'then the letters'
        if between(t, a(p0) - 0.1, a(p1) - 0.1):
            lab = {'TCROSS': 'T-CROSS', 'TROC': 'T-ROC', 'TIGUAN': 'TIGUAN', 'TAYRON': 'TAYRON', 'TOUAREG': 'TOUAREG'}[key]
            name_key(L, t, lab, a(p0) - 0.1, 'yellow', 80, hi_t=a(p0) + 0.15)
            if i > 0 and key != 'TOUAREG':
                ghost_behind(L, SUVS[i - 1][0], key)
            c = car_of(cars, key)
            if key == 'TAYRON' and c and t > a('more space'):
                _, st, info = c
                ellipse_draw(L, info['x0'] + info['w'] * 0.27, info['top'] + 110, 160, 70, t - a('more space'))
            if key == 'TOUAREG' and c and t > a('top of'):
                _, st, info = c
                drop(L, icon('crown', 140), st['cx'] - 40, info['top'] - 50, t - a('top of'), from_y=-150)
    # ---- letters after the model name = version
    if between(t, a('then the letters') - 0.1, a('GTI is') - 0.1):
        tl = a('letters after')
        boxes = bar(L, t, [('GOLF', 'yellow', 80), ('???', 'dark' if t > tl else 'ghost', 80)], y=BAR_Y, t0=a('then the letters') - 0.1, gap=20)
        if t > tl:
            ellipse_draw(L, boxes[1][0], boxes[1][1], boxes[1][2] / 2 + 26, boxes[1][3] / 2 + 22, t - tl)
    # ---- GTI / GTD / GTE
    for p0, p1, key, lab, style in (('GTI is', 'GTD is', 'GOLFGTI', 'GTI', 'red'), ('GTD is', 'and GTE', 'GOLFGTD', 'GTD', 'dark'),
                                    ('and GTE', 'but R', 'GOLFGTE', 'GTE', 'blue')):
        if between(t, a(p0) - 0.1, a(p1) - 0.1):
            boxes = bar(L, t, [('GOLF', 'ghost', 72), (lab, style, 84)], y=BAR_Y, t0=a(p0) - 0.1, gap=20, hi=(1, a(p0) + 0.1))
            if lab == 'GTI' and t > a('petrol', 1):
                pop(L, pump((30, 170, 100), 'P', 170), 150, 480, t - a('petrol', 1))
            if lab == 'GTD' and t > a('diesel', 1):
                pop(L, pump((40, 40, 40), 'D', 170), 150, 480, t - a('diesel', 1))
            if lab == 'GTE':
                plug_in(L, t, cars, 'GOLFGTE', a('plug-in') - 0.3, front=True)
    # ---- R takes performance further
    if between(t, a('but R') - 0.1, a('while R-Line') - 0.1):
        bar(L, t, [('GOLF', 'ghost', 72), ('R', 'blue', 96)], y=BAR_Y, t0=a('but R') - 0.1, gap=20, hi=(1, a('R', 1)))
        if t > a('performance') - 0.1:
            v = clamp01((t - a('performance') + 0.1) / 0.6)
            gauge(L, 900, 460, 95, 0.1 + 0.85 * ease_out(v) + 0.02 * math.sin(t * 50))
    # ---- R-Line = design package, not a full R
    if between(t, a('while R-Line') - 0.1, a('then you have') - 0.1):
        bar(L, t, [('GOLF', 'ghost', 72), ('R-LINE', 'white', 84)], y=BAR_Y, t0=a('while R-Line') - 0.1, gap=20, hi=(1, a('R-Line') + 0.1))
        c = car_of(cars, 'GOLFRLINE')
        if c and t > a('design package') - 0.1:
            _, st, info = c
            rx, ry = info['rear']
            ellipse_draw(L, rx, ry - 50, 80, 80, t - a('design package') + 0.1)
            ellipse_draw(L, info['x0'] + info['w'] - 40, GY - 70, 75, 60, t - a('design package') + 0.25)
        if t > a('not a full'):
            k = keycap('R', 'blue', 70)
            pop(L, k, 880, 450, t - a('not a full'))
            d = ImageDraw.Draw(L)
            q = clamp01((t - a('not a full') - 0.15) / 0.25)
            d.line([(830, 500), (830 + 100 * q, 500 - 100 * q)], fill=RED, width=12)
            gauge(L, 170, 470, 80, 0.3 + 0.02 * math.sin(t * 30))
    # ---- ID = fully electric
    if between(t, a('then you have') - 0.1, a('like the ID.3') - 0.1):
        bar(L, t, [('ID', 'green', 120)], y=BAR_Y + 10, t0=a('then you have') - 0.1, hi=(0, a('ID', 1)))
        plug_in(L, t, cars, 'ID3', a('fully') - 0.35, front=False)
    for i, (key, lab, p0) in enumerate(IDS):
        p1 = IDS[i + 1][2] if i + 1 < len(IDS) else 'and the engine'
        if between(t, a(p0) - 0.1, a(p1) - 0.1):
            name_key(L, t, lab, a(p0) - 0.1, 'green', 84, hi_t=a(p0) + 0.1)
    # ---- recap: Golf GTI 2.0 TSI DSG
    if between(t, a('so a Golf') - 0.1, a('and if you') - 0.05):
        labs = [('GOLF', 'yellow', a('so a Golf')), ('GTI', 'red', a('GTI', 2)), ('2.0', 'dark', a('2.0')), ('TSI', 'green', a('TSI', 2)),
                ('DSG', 'orange', a('DSG', 2))]
        keys = [(l, s if t > tt else 'ghost', 56) for l, s, tt in labs]
        boxes = bar(L, t, keys, y=BAR_Y, t0=a('so a Golf') - 0.1, gap=10)
        expl = [(a('compact hatchback', 2), [0]), (a('sporty petrol'), [1, 3]), (a('dual-clutch', 2), [4])]
        cur = None
        for tt, idx in expl:
            if t > tt:
                cur = (tt, idx)
        if cur:
            for j in cur[1]:
                bx = boxes[j]
                ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 18, bx[3] / 2 + 16, t - cur[0])
    if t >= a('and if you') - 0.05 and t < END - 0.25:
        C.cheat_sheet(L, t - a('and if you') + 0.05)


BG = None


def render(t, fi):
    global BG
    if BG is None:
        BG = make_background().convert('RGBA')
        build()
        SHAKES.clear()
        SHAKES.extend([(ph('but R') , 0.35, 6), (ph('not a full'), 0.25, 6)])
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

