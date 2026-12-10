"""Style 2, episode 4: "Every BMW 3 Series generation explained" (60 fps).
White background, red captions, side-view hook + generation grid, timeline bar 1975-2019.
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
# "generation explained in one minute" it shrinks and every generation appears, row under row, driving.
HERO = 'G20_M340I'
GENS = ['E21_1975', 'E30_1982', 'E36_1990', 'E46_1998', 'E90_2005', 'F30_2012', 'G20_M340I']
HERO_SC = 0.19
GRID_SC = 0.062
GRID = {k: ((190 + 350 * (i % 3)) if i < 6 else 540, 380 + 150 * (i // 3)) for i, k in enumerate(GENS)}


def hook(L, t):
    a = ph
    t0, t_land = a('Every'), a('Series', 1) + 0.15
    t_sh, t_out = a('generation'), a('E21') - 0.05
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
    # ---- grid of every generation, driving
    exit_p = ease_in(clamp01((t - t_out) / 0.4))
    for i, k in enumerate(GENS):
        gx, gy = GRID[k]
        if k == HERO:
            p = ease_out(clamp01((t - t_sh) / 0.55))
            cx, y, sc = lerp(CX, gx, p), lerp(GY, gy, p), lerp(HERO_SC, GRID_SC, p)
        else:
            ta = t_sh + 0.06 + i * 0.06
            if t < ta:
                continue
            p = ease_out(clamp01((t - ta) / 0.45))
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
# Rule (user, 6 Dec 2026): simple timeline at the top, first year on the left, latest car's year on the right,
# filling up gradually over the length of the video.
TL_Y0, TL_Y1, TL_X0, TL_X1 = 1975, 2019, 250, 830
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
def shark(w=170):
    im, d, P = _canvas(w)
    S = 3
    k = lambda x, y: (x * P, y * P)
    body = [k(0.04, 0.58), k(0.3, 0.42), k(0.44, 0.4), k(0.52, 0.12), k(0.62, 0.4), k(0.8, 0.44), k(0.9, 0.36), k(0.98, 0.26),
            k(0.94, 0.52), k(0.98, 0.76), k(0.88, 0.66), k(0.74, 0.66), k(0.4, 0.7), k(0.16, 0.68)]
    d.polygon(body, fill=(120, 140, 160), outline=INK, width=5 * S)
    d.ellipse((*k(0.14, 0.5), *k(0.19, 0.55)), fill=INK)
    for i in range(3):
        x = 0.25 + i * 0.04
        d.line((*k(x, 0.5), *k(x - 0.015, 0.6)), fill=INK, width=3 * S)
    return im.resize((w, w), Image.LANCZOS)


def digital_dash(w=210):
    h = int(w * 0.52)
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=18 * S, fill=(22, 24, 28), outline=INK, width=5 * S)
    d.text((w * S * 0.36, h * S * 0.5), '88', font=font(FONT_BLACK, int(h * 0.62) * S), fill=(80, 255, 140), anchor='mm')
    for i in range(6):
        x0 = w * S * (0.64 + i * 0.05)
        top = h * S * (0.72 - i * 0.08)
        d.rectangle((x0, top, x0 + w * S * 0.035, h * S * 0.8), fill=(255, 190, 40) if i < 4 else (255, 70, 60))
    return im.resize((w, h), Image.LANCZOS)


@functools.lru_cache(None)
def mini(key, k=0.35):
    return _V.car_base(key, SC * k)


def crown_on(L, t, t0, cars, key, size=110):
    c = car_of(cars, key)
    if c and t >= t0:
        _, st, info = c
        drop(L, icon('crown', size), st['cx'] - 40, info['top'] - 50, t - t0, from_y=-150)


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('E21_1975', a('E21'), a('E30', 1))
    seg('E30_1982', a('E30', 1), a('E36'))
    seg('E36_1990', a('E36'), a('Then the legend'), swaps=[(a('compact'), 'E36_COMPACT')])
    seg('E46_1998', a('Then the legend'), a('Then the first'))
    seg('E90_2005', a('Then the first'), a('F30'), swaps=[(a('2006'), 'E92_335I_COUPE')])
    seg('F30_2012', a('F30'), a('G20', 1))
    seg('G20_330E', a('G20', 1), a("Here's"), swaps=[(a('M'), 'G20_M340I')])
    seg('F32_4_SERIES', a('The coupe'), a('so'))
    seg('G20_330E', a('so'), a('So an'), swaps=[(a('estate'), 'G21_TOURING')])
    seg('E30_1982', a('So an'), a('And if you'), swaps=[(a('and a G20'), 'G20_330E')])


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('E21') + 0.5:
        hook(L, t)
    road = between(t, a('So an'), a('And if you'))
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('E21'):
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


def yr(L, t, label, t0, x, y, style='gold', size=54):
    if t >= t0:
        pop(L, keycap(label, style, size, pad=14), x, y, t - t0)


def kc(L, t, label, t0, x, y, style='dark', size=46):
    if t >= t0:
        pop(L, keycap(label, style, size, pad=14), x, y, t - t0)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 450
    # ---- E21, 1975: small rear wheel drive sedan, replaced the 02 series; 1977 six cylinder
    if between(t, a('E21'), a('E30', 1)):
        name_key(L, t, 'E21', a('E21'), 'red', 100, hi_t=a('E21'))
        if t < a('and', 1):
            yr(L, t, '1975', a('1975'), RX, IY)
            if t < a('replaced'):
                kc(L, t, 'SMALL', a('small'), LX, IY, 'dark', 44)
                kc(L, t, 'RWD', a('rear', 1), 540, IY, 'blue', 46)
            else:
                pop(L, mini('BMW_2002', 0.5), LX + 60, IY + 10, t - a('replaced'))
                kc(L, t, '02 SERIES', a('02'), LX + 60, IY - 90, 'dark', 40)
                red_x(L, LX + 60, IY + 10, 70, t - a('series', 2))
        else:
            yr(L, t, '1977', a('1977'), RX, IY)
            if t >= a('six', 1):
                pop(L, cylinders(6, 44), LX + 90, IY, t - a('six', 1))
                kc(L, t, '6 CYL', a('cylinder', 1), 540, IY + 90, 'red', 40)
    # ---- E30, 1982: the loved one, boxy and light, first 3 Series with four doors and a diesel; over two million built
    if between(t, a('E30', 1), a('E36')):
        name_key(L, t, 'E30', a('E30', 1), 'red', 100, hi_t=a('E30', 1))
        if t < a('and', 3):
            if t < a('boxy') and t >= a('love'):
                pop(L, heart(130), LX, IY, t - a('love'))
            yr(L, t, '1982', a('1982'), RX, IY)
            kc(L, t, 'BOXY', a('boxy'), LX, IY, 'dark', 46)
            kc(L, t, 'LIGHT', a('light', 1), 540, IY, 'green', 46)
        elif t < a('Over'):
            kc(L, t, '4 DOORS', a('four', 1), LX + 20, IY, 'blue', 46)
            circle_on(L, t, a('door', 1), cars, 'E30_1982', 0.47, 0.5, 0.25, 0.32)
            if t >= a('diesel'):
                pop(L, pump((40, 44, 50), 'D', 120), RX, IY, t - a('diesel'))
        else:
            if t >= a('two'):
                counter_key(L, t, 540, IY, [f'{k / 10:.1f}M' for k in range(0, 20)] + ['2,000,000+'], a('two'), step=0.03, style='gold', size=50)
            if t >= a('built'):
                pop(L, factory(130), LX, IY, t - a('built'))
    # ---- E36, 1990: rounder, cheaper to build; compact hatchback in 1994
    if between(t, a('E36'), a('Then the legend')):
        name_key(L, t, 'E36', a('E36'), 'blue', 100, hi_t=a('E36'))
        if t < a('compact'):
            yr(L, t, '1990', a('1990'), RX, IY)
            kc(L, t, 'ROUNDER', a('rounder'), LX + 20, IY, 'dark', 44)
            kc(L, t, 'CHEAPER', a('cheaper'), 540, IY, 'green', 44)
        else:
            kc(L, t, 'COMPACT', a('compact'), LX + 30, IY, 'red', 46)
            yr(L, t, '1994', a('1994'), RX, IY)
            circle_on(L, t, a('hatchback'), cars, 'E36_COMPACT', 0.1, 0.4, 0.12, 0.35)
    # ---- the legend: E46, 1998, smooth straight six, almost perfect 50:50
    if between(t, a('Then the legend'), a('Then the first')):
        if t < a('E46'):
            crown_on(L, t, a('legend'), cars, 'E46_1998')
        else:
            name_key(L, t, 'E46', a('E46'), 'gold', 100, hi_t=a('E46'))
            if t < a('smooth'):
                crown_on(L, t, a('legend'), cars, 'E46_1998')
            if t < a('almost'):
                yr(L, t, '1998', a('1998'), RX, IY)
                if t >= a('straight', 1):
                    pop(L, cylinders(6, 44), LX + 90, IY, t - a('straight', 1))
                    kc(L, t, 'STRAIGHT 6', a('six', 2), LX + 90, IY + 90, 'red', 40)
            else:
                if t >= a('fifty', 1):
                    pop(L, word_lbl('50', 84, INK), 330, IY, t - a('fifty', 1))
                if t >= a('fifty', 2):
                    pop(L, word_lbl('50', 84, INK), 750, IY, t - a('fifty', 2))
                if t >= a('weight'):
                    d = ImageDraw.Draw(L)
                    p = ease_out(clamp01((t - a('weight')) / 0.3))
                    d.line((540 - 300 * p, IY + 70, 540 + 300 * p, IY + 70), fill=INK, width=10)
                    d.polygon([(540, IY + 70), (510, IY + 125), (570, IY + 125)], fill=(237, 28, 36), outline=INK)
    # ---- first turbo: E90, 2005; 2006 335i twin turbo straight six, 300 hp
    if between(t, a('Then the first'), a('F30')):
        if t < a('E90'):
            pop(L, turbo_icon(150), 540, IY, t - a('turbo', 1))
        elif t < a('2006'):
            name_key(L, t, 'E90', a('E90'), 'dark', 100, hi_t=a('E90'))
            yr(L, t, '2005', a('2005'), RX, IY)
        else:
            name_key(L, t, '335i', a('335i'), 'blue', 96, hi_t=a('335i'))
            yr(L, t, '2006', a('2006'), RX, IY)
            if t >= a('twin'):
                pop(L, turbo_icon(95), LX - 40, IY, t - a('twin'))
                pop(L, turbo_icon(95), LX + 60, IY, t - a('turbo', 2))
            if t >= a('straight', 2):
                kc(L, t, 'STRAIGHT 6', a('straight', 2), 540, IY, 'red', 40)
            if t >= a('300'):
                counter_key(L, t, RX, IY + 100, hp_seq(300), a('300'), step=0.03, style='red', size=46)
    # ---- F30, 2012: 2.0 litre turbo four cylinder as the main engine
    if between(t, a('F30'), a('G20', 1)):
        name_key(L, t, 'F30', a('F30'), 'blue', 100, hi_t=a('F30'))
        yr(L, t, '2012', a('2012'), RX, IY)
        kc(L, t, '2.0L', a('2.0'), LX, IY, 'dark', 52)
        if t >= a('turbo', 3):
            pop(L, turbo_icon(100), 420, IY, t - a('turbo', 3))
        if t >= a('four', 2):
            pop(L, cylinders(4, 40), 640, IY, t - a('four', 2))
        if t >= a('main'):
            kc(L, t, 'MAIN ENGINE', a('main'), 540, IY + 110, 'gold', 40)
    # ---- G20, 2019: bigger, heavier, plug-in hybrid, M340i 382 hp
    if between(t, a('G20', 1), a("Here's")):
        if t < a('M'):
            name_key(L, t, 'G20', a('G20', 1), 'red', 100, hi_t=a('G20', 1))
        else:
            name_key(L, t, 'M340i', a('M'), 'blue', 92, hi_t=a('M'))
        if t < a('plug', 1):
            yr(L, t, '2019', a('2019'), RX, IY)
            kc(L, t, 'BIGGER', a('bigger'), LX, IY, 'dark', 44)
            kc(L, t, 'HEAVIER', a('heavier'), 520, IY, 'dark', 44)
        elif t < a('M'):
            pop(L, icon('plug', 120), LX + 40, IY, t - a('plug', 1))
            circle_on(L, t, a('plug', 1), cars, 'G20_330E', 0.72, 0.47, 0.07, 0.14)
            pop(L, word_lbl('+', 80), 540, IY - 10, t - a('hybrid', 1))
            pop(L, icon('battery', 120), RX - 40, IY, t - a('hybrid', 1) - 0.1)
        elif t >= a('382'):
            counter_key(L, t, 540, IY, hp_seq(382), a('382'), step=0.03, style='red', size=52)
    if between(t, a("Here's"), a('The coupe')):
        pop(L, icon('question', 150), 540, 440, t - a("Here's"))
    # ---- coupe and convertible left in 2013 and became the 4 Series
    if between(t, a('The coupe'), a('so')):
        if t < a('4'):
            items = [('COUPE', 'red', a('coupe')), ('CONVERTIBLE', 'red', a('convertible'))]
            boxes = keys_row(L, t, items, a('coupe'), size=60, gap=24)
            if t >= a('left'):
                for bx in boxes:
                    red_x(L, bx[0], bx[1], 44, t - a('left'), width=12)
            yr(L, t, '2013', a('2013'), RX, IY)
        else:
            name_key(L, t, '4 SERIES', a('4'), 'dark', 96, hi_t=a('4'))
            yr(L, t, '2013', a('2013'), RX, IY)
    # ---- today's 3 Series: only the sedan and the estate
    if between(t, a('so'), a('So an')):
        name_key(L, t, '3 SERIES', a('so'), 'red', 92)
        if t >= a('sedan'):
            items = [('SEDAN', 'blue', a('sedan')), ('ESTATE', 'gold', a('estate'))]
            boxes = keys_row(L, t, items, a('sedan'), size=54, gap=30, y=IY)
            circle_key(L, t, boxes, 1 if t >= a('estate') else 0, a('estate') if t >= a('estate') else a('sedan'))
    # ---- recap: E30 the light rear wheel drive classic; G20 the same recipe with a plug-in hybrid
    if between(t, a('So an'), a('And if you')):
        items = [('E30', 'red', a('E30', 2)), ('G20', 'blue', a('G20', 2))]
        boxes = keys_row(L, t, items, a('So an'), size=80, gap=40)
        cur = (a('G20', 2), 1) if t >= a('G20', 2) else ((a('E30', 2), 0) if t >= a('E30', 2) else None)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if t < a('and a G20'):
            kc(L, t, 'LIGHT', a('light', 2), LX, IY, 'green', 44)
            kc(L, t, 'RWD', a('rear', 2), 540, IY, 'blue', 44)
            kc(L, t, 'CLASSIC', a('classic'), RX - 20, IY, 'gold', 44)
        else:
            kc(L, t, 'SAME RECIPE', a('same'), LX + 60, IY, 'dark', 42)
            if t >= a('plug', 2):
                pop(L, icon('plug', 120), RX - 40, IY, t - a('plug', 2))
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
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-profile:v', 'high', '-tune', 'animation', '-pix_fmt', 'yuv420p', '-x264-params', 'keyint=60:min-keyint=60', out], stdin=subprocess.PIPE)
    for fi in rng:
        p.stdin.write(render(fi / FPS, fi).tobytes())
        if fi % 300 == 0:
            print('frame', fi, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out)


if __name__ == '__main__':
    main()

