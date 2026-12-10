"""Style 2, episode 5: "Every Chevrolet Camaro generation explained" (60 fps).
White background, red captions, side-view hook + generation grid, timeline bar 1967-2024.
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
BAR_Y = 300


def ph(p, k=1):
    return C.at(p, k)


def seg(key, t_in, t_out, swaps=None, **kw):
    _seg(key, t_in, t_out, **kw)
    if swaps:
        SEGS[-1]['swaps'] = swaps


def rear_aligned(key, t0, y, sc, rear=150):
    return [(t0, rear + CAR_META[key]['L'] * sc / 2, y, sc)]


# ======================================================================= Style 2 body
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


# ======================================================================= Style 2 extras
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


def _canvas(size, S=3):
    im = Image.new('RGBA', (size * S, size * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), size * S


@functools.lru_cache(None)
def clapper(size=140):
    im, d, s = _canvas(size); S = 3
    d.rectangle((s * 0.1, s * 0.38, s * 0.9, s * 0.88), fill=(40, 42, 46), outline=INK, width=5 * S)
    d.polygon([(s * 0.1, s * 0.36), (s * 0.86, s * 0.14), (s * 0.9, s * 0.28), (s * 0.12, s * 0.5)], fill=WHITE, outline=INK)
    d.line((s * 0.1, s * 0.36, s * 0.86, s * 0.14), fill=INK, width=5 * S)
    for k in range(4):
        x = 0.2 + k * 0.17
        d.polygon([(s * x, s * (0.34 - k * 0.048)), (s * (x + 0.08), s * (0.32 - k * 0.048)), (s * (x + 0.04), s * (0.47 - k * 0.048)),
                   (s * (x - 0.04), s * (0.49 - k * 0.048))], fill=INK)
    for k in range(3):
        d.line((s * 0.18, s * (0.55 + k * 0.1), s * 0.82, s * (0.55 + k * 0.1)), fill=(200, 200, 200), width=3 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def gamepad(size=150):
    im, d, s = _canvas(size); S = 3
    d.rounded_rectangle((s * 0.08, s * 0.3, s * 0.92, s * 0.72), radius=s * 0.18, fill=(60, 64, 72), outline=INK, width=5 * S)
    d.rectangle((s * 0.22, s * 0.47, s * 0.38, s * 0.53), fill=WHITE)
    d.rectangle((s * 0.27, s * 0.42, s * 0.33, s * 0.58), fill=WHITE)
    for (x, y, c) in [(0.68, 0.42, (237, 28, 36)), (0.76, 0.5, (40, 170, 80)), (0.6, 0.5, (60, 120, 230)), (0.68, 0.58, (250, 190, 30))]:
        d.ellipse((s * (x - 0.035), s * (y - 0.035), s * (x + 0.035), s * (y + 0.035)), fill=c, outline=INK, width=2 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def wrench(size=130):
    im, d, s = _canvas(size); S = 3
    d.line((s * 0.25, s * 0.78, s * 0.68, s * 0.33), fill=(170, 174, 180), width=int(s * 0.12))
    d.ellipse((s * 0.56, s * 0.1, s * 0.92, s * 0.46), fill=(170, 174, 180), outline=INK, width=5 * S)
    d.polygon([(s * 0.74, s * 0.08), (s * 0.94, s * 0.28), (s * 0.78, s * 0.32), (s * 0.7, s * 0.24)], fill=(0, 0, 0, 0))
    d.ellipse((s * 0.14, s * 0.68, s * 0.34, s * 0.88), fill=(170, 174, 180), outline=INK, width=5 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def poster(w=190):
    """A framed poster of the A80 (poster car)."""
    h = int(w * 1.25)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, w - 4, h - 4), fill=(250, 240, 220), outline=INK, width=6)
    d.rectangle((16, 16, w - 16, h * 0.62), fill=(255, 200, 80))
    car = src_img('A80.png', w - 36)
    im.alpha_composite(car, (18, int(h * 0.62 - car.height - 4)))
    for k in range(3):
        y = h * (0.7 + k * 0.08)
        d.line((24, y, w - 24 - k * 30, y), fill=(170, 160, 140), width=6)
    for (x, y) in [(14, 14), (w - 14, 14)]:
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(237, 28, 36), outline=INK, width=2)
    return im


@functools.lru_cache(None)
def flag(kind, w=150):
    h = int(w * 0.62)
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == 'usa':
        for k in range(13):
            d.rectangle((5, 5 + k * h / 13, w + 5, 5 + (k + 1) * h / 13), fill=(178, 34, 52) if k % 2 == 0 else WHITE)
        d.rectangle((5, 5, 5 + w * 0.42, 5 + h * 7 / 13), fill=(60, 59, 110))
        for r in range(4):
            for c in range(5):
                x, y = 5 + w * (0.05 + c * 0.08), 5 + h * (0.07 + r * 0.13)
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=WHITE)
    elif kind == 'austria':
        for k, c in enumerate([(237, 41, 57), WHITE, (237, 41, 57)]):
            d.rectangle((5, 5 + k * h / 3, w + 5, 5 + (k + 1) * h / 3), fill=c)
    elif kind == 'germany':
        for k, c in enumerate([(20, 20, 20), (221, 0, 0), (255, 206, 0)]):
            d.rectangle((5, 5 + k * h / 3, w + 5, 5 + (k + 1) * h / 3), fill=c)
    d.rectangle((5, 5, w + 5, h + 5), outline=INK, width=6)
    return im


@functools.lru_cache(None)
def heart(size=90, col=(237, 28, 36)):
    im, d, s = _canvas(size); S = 3
    d.ellipse((s * 0.08, s * 0.14, s * 0.52, s * 0.56), fill=col, outline=INK, width=5 * S)
    d.ellipse((s * 0.48, s * 0.14, s * 0.92, s * 0.56), fill=col, outline=INK, width=5 * S)
    d.polygon([(s * 0.1, s * 0.42), (s * 0.9, s * 0.42), (s * 0.5, s * 0.92)], fill=col)
    d.line((s * 0.1, s * 0.43, s * 0.5, s * 0.92, s * 0.9, s * 0.43), fill=INK, width=5 * S)
    d.ellipse((s * 0.13, s * 0.17, s * 0.49, s * 0.53), fill=col)
    d.ellipse((s * 0.51, s * 0.17, s * 0.87, s * 0.53), fill=col)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def gearstick(size=150):
    im, d, s = _canvas(size); S = 3
    d.rounded_rectangle((s * 0.1, s * 0.62, s * 0.9, s * 0.92), radius=12 * S, fill=(60, 64, 72), outline=INK, width=5 * S)
    for x in (0.3, 0.5, 0.7):
        d.line((s * x, s * 0.68, s * x, s * 0.86), fill=(170, 174, 180), width=4 * S)
    d.line((s * 0.3, s * 0.77, s * 0.7, s * 0.77), fill=(170, 174, 180), width=4 * S)
    d.line((s * 0.5, s * 0.66, s * 0.5, s * 0.3), fill=(150, 154, 160), width=10 * S)
    d.ellipse((s * 0.34, s * 0.06, s * 0.66, s * 0.38), fill=(30, 30, 34), outline=INK, width=5 * S)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def chart_down(size=150):
    im, d, s = _canvas(size); S = 3
    d.line((s * 0.1, s * 0.1, s * 0.1, s * 0.9, s * 0.92, s * 0.9), fill=INK, width=6 * S)
    for k, hgt in enumerate([0.7, 0.55, 0.38, 0.2]):
        x = 0.18 + k * 0.18
        d.rectangle((s * x, s * (0.88 - hgt), s * (x + 0.12), s * 0.88), fill=(237, 28, 36) if k == 3 else (170, 174, 180), outline=INK, width=3 * S)
    d.line((s * 0.2, s * 0.2, s * 0.82, s * 0.62), fill=(237, 28, 36), width=7 * S)
    d.polygon([(s * 0.86, s * 0.66), (s * 0.7, s * 0.66), (s * 0.84, s * 0.5)], fill=(237, 28, 36))
    return im.resize((size, size), Image.LANCZOS)


def hp_seq(top, n=28, plus=''):
    return [f'{int(top * k / n):,} HP' for k in range(n)] + [f'{top:,}{plus} HP']



# ======================================================================= Style 2 HOOK
# Rule (user, 6 Dec 2026): the brand's most popular car slides in from the left on the brand word, then on
# "generation explained" it shrinks and every generation appears, row under row, driving.
HERO = 'CAMARO_1969'
GENS = ['CAMARO_1967', 'CAMARO_1970', 'CAMARO_1982', 'CAMARO_1993', 'CAMARO_2010_SS', 'CAMARO_2016_SS', 'CAMARO_1969']
HERO_SC = 0.19
GRID_SC = 0.062
GRID = {k: ((190 + 350 * (i % 3)) if i < 6 else 540, 380 + 150 * (i // 3)) for i, k in enumerate(GENS)}


def hook(L, t):
    a = ph
    t0, t_land = a('Every'), a('Camaro', 1) + 0.15
    t_sh, t_out = a('generation'), a('1967', 1) - 0.05
    trav = _V.CRUISE * t
    if t < t_sh:
        if t < t_land:
            p = ease_out(clamp01((t - t0) / (t_land - t0)))
            cx = lerp(-CAR_META[HERO]['L'] * HERO_SC / 2 - 60, CX, p)
            speed_lines(L, t, GY - 200, GY - 20, 1.0)
        else:
            cx = CX
            speed_lines(L, t, GY - 200, GY - 20, 0.6)
        ground_line(L, t, GY)
        draw_car(L, HERO, cx, GY, HERO_SC, travel=trav + cx, t=t)
        return
    exit_p = ease_in(clamp01((t - t_out) / 0.4))
    for i, k in enumerate(GENS):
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
                yy = y - 18 - j * 22
                ln = rng.uniform(40, 90)
                x1 = cx - CAR_META[k]['L'] * sc / 2 - 14 - rng.uniform(0, 20) - ((t * 260 + j * 37) % 30)
                d.line((x1 - ln, yy, x1, yy), fill=(190, 194, 200), width=4)
        draw_car(L, k, cx, y, sc, travel=trav * sc / HERO_SC + cx + i * 50, t=t)


# ======================================================================= Style 2 TIMELINE BAR
TL_Y0, TL_Y1, TL_X0, TL_X1 = 1967, 2024, 250, 830
TL_Y = 118
TL_RED = (237, 28, 36)


@functools.lru_cache(None)
def tl_year(text):
    return word_lbl(text, 44, INK)


def timeline(fr, t):
    d = ImageDraw.Draw(fr)
    p = clamp01(t / (END - 0.3))
    y = TL_Y
    d.rounded_rectangle((TL_X0, y - 9, TL_X1, y + 9), radius=9, fill=(226, 228, 232), outline=INK, width=4)
    x = TL_X0 + (TL_X1 - TL_X0) * p
    if x > TL_X0 + 10:
        d.rounded_rectangle((TL_X0, y - 9, x, y + 9), radius=9, fill=TL_RED, outline=INK, width=4)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=WHITE, outline=INK, width=5)
    l, r = tl_year(str(TL_Y0)), tl_year(str(TL_Y1))
    paste_clip(fr, l, int(TL_X0 - 24 - l.width), int(y - l.height / 2))
    paste_clip(fr, r, int(TL_X1 + 24), int(y - r.height / 2))


# ======================================================================= helpers
def feat_xy(info, key, sc, fx, fy):
    im = _V.car_base(key, sc)
    f = sc / C.PX_MM_RENDER
    pad = 80 * f
    return info['x0'] + pad + fx * (im.width - 2 * pad), info['y0'] + pad + fy * (im.height - 2 * pad), im.width - 2 * pad, im.height - 2 * pad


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
    """Exact sync (user, 10 Dec 2026): reserve the layout, but draw each key only from its own word - no ghosts."""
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


@functools.lru_cache(None)
def mini(key, k=0.35):
    return _V.car_base(key, SC * k)


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('CAMARO_1967', a('1967', 1), a('1970'))
    seg('CAMARO_1970', a('1970'), a('1982'))
    seg('CAMARO_1982', a('1982'), a('1993'), swaps=[(a('IROC'), 'CAMARO_IROC_Z_1985')])
    seg('CAMARO_1993', a('1993'), a('Then the gap'), swaps=[(a('1998'), 'CAMARO_1998_Z28')])
    seg('CAMARO_2010_SS', a('2010'), a('Its 2012'), swaps=[(a('Bumblebee'), 'CAMARO_2010_YELLOW')])
    seg('CAMARO_ZL1_2012', a('Its 2012'), a('2016'))
    seg('CAMARO_2016_SS', a('2016'), a('Its 2017'), swaps=[(a('Cadillac'), 'CADILLAC_ATS')])
    seg('CAMARO_ZL1_2017', a('Its 2017'), a("Here's"))
    seg('CAMARO_ZL1_2017', a('The Camaro ended'), a('Even'), swaps=[(a('Dodge'), 'CHALLENGER_2023'), (a('Mustang', 2), 'MUSTANG_2024')])
    seg('CAMARO_1967', a('So a'), a('And if you'), swaps=[(a('2017', 2), 'CAMARO_ZL1_2017')])


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('1967', 1) + 0.5:
        hook(L, t)
    road = between(t, a('So a'), a('And if you'))
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('1967', 1):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not road:
            ground_line(L, t, GY)
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def yr(L, t, label, t0, x, y, style='gold', size=54):
    if t >= t0:
        pop(L, keycap(label, style, size, pad=14), x, y, t - t0)


def kc(L, t, label, t0, x, y, style='dark', size=46):
    if t >= t0:
        pop(L, keycap(label, style, size, pad=14), x, y, t - t0)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 450
    # ---- GEN 1, 1967: the original, Chevy's answer to the Mustang
    if between(t, a('1967', 1), a('1970')):
        name_key(L, t, 'GEN 1', a('1967', 1), 'red', 100, hi_t=a('1967', 1))
        yr(L, t, '1967', a('1967', 1), RX, IY)
        if t < a('answer'):
            kc(L, t, 'ORIGINAL', a('original', 1), LX + 20, IY, 'gold', 46)
        else:
            pop(L, word_lbl('VS', 70, RED), 540, IY, t - a('answer'))
            if t >= a('Mustang', 1):
                pop(L, mini('MUSTANG_1965', 0.5), LX + 20, IY + 10, t - a('Mustang', 1))
    # ---- GEN 2, 1970: longer and lower, lasted until 1981
    if between(t, a('1970'), a('1982')):
        name_key(L, t, 'GEN 2', a('1970'), 'blue', 100, hi_t=a('1970'))
        if t < a('lasted'):
            yr(L, t, '1970', a('1970'), RX, IY)
        if t < a('lasted'):
            kc(L, t, 'LONGER', a('longer'), LX + 10, IY, 'dark', 46)
            kc(L, t, 'LOWER', a('lower'), 500, IY, 'dark', 46)
        else:
            yr(L, t, '1970', a('lasted'), LX, IY, 'gold', 54)
            arrow_draw(L, (LX + 110, IY), (RX - 110, IY), t - a('lasted'), dur=0.5)
            yr(L, t, '1981', a('1981'), RX, IY, 'red', 54)
    # ---- GEN 3, 1982: started with a four cylinder; 1985 IROC-Z brought the performance back
    if between(t, a('1982'), a('1993')):
        if t < a('IROC'):
            name_key(L, t, 'GEN 3', a('1982'), 'dark', 100, hi_t=a('1982'))
            yr(L, t, '1982', a('1982'), RX, IY)
            if t >= a('four'):
                pop(L, cylinders(4, 44), LX + 70, IY, t - a('four'))
                kc(L, t, '4 CYL', a('cylinder'), 560, IY, 'dark', 44)
        else:
            name_key(L, t, 'IROC-Z', a('IROC'), 'red', 96, hi_t=a('IROC'))
            yr(L, t, '1985', a('1985'), RX, IY)
            if t >= a('performance'):
                gauge(L, LX + 60, IY + 20, 85, ease_out(clamp01((t - a('performance')) / 0.6)) * 0.95)
                kc(L, t, 'PERFORMANCE', a('performance'), 520, IY, 'red', 42)
    # ---- GEN 4, 1993; 1998 LS1 V8, 305 hp
    if between(t, a('1993'), a('Then the gap')):
        if t < a('1998'):
            name_key(L, t, 'GEN 4', a('1993'), 'red', 100, hi_t=a('1993'))
            yr(L, t, '1993', a('1993'), RX, IY)
        else:
            name_key(L, t, 'LS1 V8', a('LS1'), 'dark', 92, hi_t=a('LS1'))
            yr(L, t, '1998', a('1998'), RX, IY)
            if t >= a('V8', 1):
                pop(L, cylinders(8, 34), LX + 110, IY, t - a('V8', 1))
            if t >= a('305'):
                counter_key(L, t, 620, IY, hp_seq(305), a('305'), step=0.03, style='red', size=50)
    # ---- the gap: production ended in 2002, seven years with no Camaro
    if between(t, a('Then the gap'), a('2010')):
        name_key(L, t, 'THE GAP', a('gap'), 'dark', 96, hi_t=a('gap'))
        if t < a('for seven'):
            if t >= a('Production'):
                pop(L, factory(170), 540, 600, t - a('Production'))
                red_x(L, 540, 600, 90, t - a('ended', 1))
            yr(L, t, '2002', a('2002'), RX, 450)
        else:
            if t >= a('seven'):
                counter_key(L, t, 540, 470, [f'{k} YEARS' for k in range(8)], a('seven'), step=0.05, style='gold', size=60)
            if t >= a('no'):
                draw_car(L, 'CAMARO_1998_Z28', CX, GY, SC, ghost=True)
                red_x(L, CX, GY - 120, 110, t - a('no'))
    # ---- GEN 5, 2010: retro like the 1969 car; Bumblebee in Transformers
    if between(t, a('2010'), a('Its 2012')):
        name_key(L, t, 'GEN 5', a('2010'), 'blue', 100, hi_t=a('2010'))
        if t < a('and', 6):
            yr(L, t, '2010', a('2010'), RX, IY)
            kc(L, t, 'RETRO', a('retro'), LX, IY, 'gold', 46)
            if t >= a('1969'):
                pop(L, mini('CAMARO_1969', 0.5), 500, IY + 10, t - a('1969'))
                yr(L, t, '1969', a('1969'), 500, IY - 80, 'red', 40)
        else:
            if t >= a('movie'):
                pop(L, clapper(140), LX + 10, IY, t - a('movie'))
            if t >= a('star'):
                pop(L, icon('sparkle', 110), 400, IY, t - a('star'))
            kc(L, t, 'BUMBLEBEE', a('Bumblebee'), 700, IY, 'gold', 46)
    # ---- 2012 ZL1: supercharged V8, 580 hp
    if between(t, a('Its 2012'), a('2016')):
        name_key(L, t, 'ZL1', a('Z L 1', 1), 'red', 100, hi_t=a('Z L 1', 1))
        yr(L, t, '2012', a('2012'), RX, IY)
        if t < a('580'):
            kc(L, t, 'SUPERCHARGED', a('supercharged'), 480, IY, 'dark', 42)
        else:
            counter_key(L, t, 480, IY, hp_seq(580), a('580'), step=0.03, style='red', size=50)
        kc(L, t, 'V8', a('V8', 2), LX - 50, IY, 'red', 50)
    # ---- GEN 6, 2016: 200 lb lighter, same platform as the Cadillac ATS
    if between(t, a('2016'), a('Its 2017')):
        name_key(L, t, 'GEN 6', a('2016'), 'dark', 100, hi_t=a('2016'))
        yr(L, t, '2016', a('2016'), RX, IY)
        if t < a('built'):
            kc(L, t, '-200 LB', a('200'), LX + 20, IY, 'green', 48)
            kc(L, t, 'LIGHTER', a('lighter'), 500, IY, 'green', 46)
        else:
            kc(L, t, 'SAME PLATFORM', a('same', 1), 470, IY, 'blue', 44)
            kc(L, t, 'CADILLAC ATS', a('Cadillac'), 540, IY + 100, 'gold', 44)
    # ---- 2017 ZL1: 650 hp
    if between(t, a('Its 2017'), a("Here's")):
        name_key(L, t, 'ZL1', a('Z L 1', 2), 'red', 100, hi_t=a('Z L 1', 2))
        yr(L, t, '2017', a('2017', 1), RX, IY)
        if t >= a('650', 1):
            counter_key(L, t, 480, IY, hp_seq(650), a('650', 1), step=0.03, style='red', size=56)
    if between(t, a("Here's"), a('The Camaro ended')):
        pop(L, icon('question', 150), 540, 440, t - a("Here's"))
    # ---- the Camaro ended in 2024, the Challenger died, the Mustang is alone
    if between(t, a('The Camaro ended'), a('Even')):
        if t < a('Dodge'):
            name_key(L, t, 'CAMARO', a('Camaro', 3), 'red', 92)
            yr(L, t, '2024', a('2024'), RX, IY)
            c = car_of(cars, 'CAMARO_ZL1_2017')
            if c:
                red_x(L, c[1]['cx'], GY - 130, 120, t - a('ended', 2))
        elif t < a('Mustang', 2):
            name_key(L, t, 'CHALLENGER', a('Challenger'), 'gold', 88)
            c = car_of(cars, 'CHALLENGER_2023')
            if c:
                red_x(L, c[1]['cx'], GY - 130, 120, t - a('died'))
            if t >= a('same', 2):
                yr(L, t, '2023', a('same', 2), RX, IY)
        else:
            name_key(L, t, 'MUSTANG', a('Mustang', 2), 'blue', 92)
            kc(L, t, 'ALONE', a('alone'), 540, IY, 'dark', 50)
    # ---- the name: a joke aimed at Ford - a small vicious animal that eats Mustangs
    if between(t, a('Even'), a('So a')):
        name_key(L, t, 'CAMARO', a('name'), 'red', 96, hi_t=a('name'))
        if t < a('because'):
            if t >= a('joke'):
                pop(L, word_lbl('HA HA', 70, RED), 540, 520, t - a('joke'))
            if t >= a('Ford'):
                arrow_draw(L, (540, 590), (540, 710), t - a('aimed'))
                kc(L, t, 'FORD', a('Ford'), 540, 780, 'blue', 70)
        else:
            items = [('SMALL', 'dark', a('small')), ('VICIOUS', 'red', a('vicious')), ('ANIMAL', 'gold', a('animal'))]
            keys_row(L, t, items, a('small'), size=50, gap=20, y=470)
            if t >= a('eats'):
                pop(L, mini('MUSTANG_2024', 0.6), 540, 640, t - a('eats'))
                red_x(L, 540, 640, 100, t - a('Mustangs'))
    # ---- recap: 1967 the original Mustang rival; 2017 ZL1 the same fight with 650 hp
    if between(t, a('So a'), a('And if you')):
        items = [('1967', 'red', a('1967', 2)), ('ZL1', 'blue', a('2017', 2))]
        boxes = keys_row(L, t, items, a('So a'), size=80, gap=40)
        cur = (a('2017', 2), 1) if t >= a('2017', 2) else ((a('1967', 2), 0) if t >= a('1967', 2) else None)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if t < a('and a 2017'):
            kc(L, t, 'ORIGINAL', a('original', 2), 300, IY, 'gold', 44)
            kc(L, t, 'MUSTANG RIVAL', a('Mustang', 3), 720, IY, 'blue', 42)
        else:
            kc(L, t, 'SAME FIGHT', a('same', 3), 330, IY, 'dark', 44)
            if t >= a('650', 2):
                counter_key(L, t, 760, IY, hp_seq(650), a('650', 2), step=0.03, style='red', size=46)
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
    timeline(fr, t)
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
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-profile:v', 'high', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-x264-params', 'keyint=60:min-keyint=60', out], stdin=subprocess.PIPE)
    for fi in rng:
        p.stdin.write(render(fi / FPS, fi).tobytes())
        if fi % 300 == 0:
            print('frame', fi, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out)


if __name__ == '__main__':
    main()

