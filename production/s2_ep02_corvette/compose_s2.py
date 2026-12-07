"""Style 2, episode 2: "Every Chevrolet Corvette generation explained in one minute" (60 fps).
White background, red captions, side-view hook + generation grid, timeline bar 1953-2020.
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
SC = V.SC = 0.19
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
HERO = 'C2'
GENS = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8']
HERO_SC = 0.2
GRID_SC = 0.095
GRID = {k: (290 + 500 * (i % 2), 360 + 160 * (i // 2)) for i, k in enumerate(GENS)}


def hook(L, t):
    a = ph
    t0, t_land = a('Every'), a('Corvette', 1) + 0.15
    t_sh, t_out = a('explained'), a('minute')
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
            ta = t_sh + 0.08 + i * 0.1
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
TL_Y0, TL_Y1, TL_X0, TL_X1 = 1953, 2020, 250, 830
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


def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('C1', a('C1'), a('C2', 1))
    seg('C2', a('C2', 1), a('C3', 1))
    seg('C3', a('C3', 1), a('C4'))
    seg('C4', a('C4'), a('C5'))
    seg('C5', a('C5'), a('C6'))
    seg('C6', a('C6'), a('C7'))
    seg('C7', a('C7'), a("Here's"))
    seg('C8', a('C8', 1), a('So a'), swaps=[(a('the engine'), 'C8_CUTAWAY'), (a('It only'), 'C8')])
    seg('C3', a('So a'), END, swaps=[(a('C8', 2), 'C8')])


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('C1') + 0.5:
        hook(L, t)
    road = t >= a('So a')
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('C1'):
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


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 470
    # ---- C1: 1953, first American sports car, fibreglass body; 300 built by hand; six cylinder, V8 in 1955
    if between(t, a('C1'), a('Then the icon')):
        name_key(L, t, 'C1', a('C1'), 'dark', 96, hi_t=a('C1'))
        if between(t, a('1953'), a('Only')):
            yr(L, t, '1953', a('1953'), RX, IY)
        if between(t, a('American'), a('Only')):
            pop(L, flag('usa', 140), LX, IY, t - a('American'))
        if t < a('Only'):
            circle_on(L, t, a('fibreglass'), cars, 'C1', 0.5, 0.45, 0.32, 0.3)
        if between(t, a('300'), a('It started')):
            counter_key(L, t, RX - 20, IY, [str(k) for k in range(0, 301, 12)] + ['300'], a('300'), step=0.025, style='dark', size=56)
        if between(t, a('hand'), a('It started')):
            pop(L, wrench(120), LX, IY, t - a('hand'))
        if between(t, a('six cylinder'), a('V8', 1)):
            pop(L, cylinders(6, 34), LX + 10, IY, t - a('six cylinder'))
        if t >= a('V8', 1):
            pop(L, cylinders(8, 30), LX + 10, IY, t - a('V8', 1))
        yr(L, t, '1955', a('1955'), RX, IY)
    if between(t, a('Then the icon'), a('C2', 1)):
        pop(L, icon('trophy', 170), RX, IY, t - a('icon'))
    # ---- C2: 1963 Sting Ray, split rear window for one year only
    if between(t, a('C2', 1), a('C3', 1)):
        name_key(L, t, 'C2', a('C2', 1), 'red', 96, hi_t=a('C2', 1))
        yr(L, t, '1963', a('1963'), RX, IY)
        if t >= a('Sting Ray'):
            pop(L, keycap('STING RAY', 'gold', 50, pad=14), LX + 40, IY, t - a('Sting Ray'))
        if t < a('one year'):
            circle_on(L, t, a('split rear window'), cars, 'C2', 0.3, 0.12, 0.14, 0.16)
        if t >= a('one year'):
            pop(L, keycap('1 YEAR', 'dark', 50, pad=14), RX, IY + 95, t - a('one year'))
    # ---- C3: shark shaped, 1968 to 1982; weak years, emissions cut its power in the seventies
    if between(t, a('C3', 1), a('C4')):
        name_key(L, t, 'C3', a('C3', 1), 'blue', 96, hi_t=a('C3', 1))
        if between(t, a('shark'), a('Then the weak')):
            pop(L, shark(170), LX, IY, t - a('shark'))
        if between(t, a('1968'), a('Then the weak')):
            yr(L, t, '1968', a('1968'), RX, IY)
        if between(t, a('1982'), a('Then the weak')):
            yr(L, t, '1982', a('1982'), RX, IY + 95, 'dark')
        if t >= a('weak'):
            pop(L, chart_down(150), LX, IY, t - a('weak'))
        if t >= a('Emissions'):
            pop(L, icon('gauge', 130), RX, IY, t - a('Emissions'))
        if t >= a('seventies'):
            pop(L, keycap("70s", 'dark', 50, pad=14), RX, IY + 100, t - a('seventies'))
    # ---- C4: 1984, digital dash; 1990 ZR1 with a Lotus designed engine, 375 hp
    if between(t, a('C4'), a('C5')):
        if t < a('Z R 1', 1):
            name_key(L, t, 'C4', a('C4'), 'dark', 96, hi_t=a('C4'))
            yr(L, t, '1984', a('1984'), RX, IY)
            if t >= a('digital dash'):
                pop(L, digital_dash(200), LX + 10, IY, t - a('digital dash'))
        else:
            boxes = keys_row(L, t, [('C4', 'dark', a('C4')), ('ZR1', 'red', a('Z R 1', 1))], a('C4'), size=86, gap=30)
            circle_key(L, t, boxes, 1, a('Z R 1', 1))
            yr(L, t, '1990', a('1990'), RX, IY)
            if t >= a('Lotus'):
                pop(L, keycap('LOTUS', 'green', 52, pad=14), LX + 20, IY, t - a('Lotus'))
            if t >= a('375'):
                counter_key(L, t, RX - 30, IY + 90, hp_seq(375), a('375'), step=0.03, style='red', size=46)
    # ---- C5: 1997, 5.7 litre V8, gearbox mounted at the rear
    if between(t, a('C5'), a('C6')):
        name_key(L, t, 'C5', a('C5'), 'gold', 96, hi_t=a('C5'))
        yr(L, t, '1997', a('1997'), RX, IY)
        if t >= a('5.7'):
            pop(L, keycap('5.7L V8', 'dark', 52, pad=14), LX + 30, IY, t - a('5.7'))
        if t >= a('gearbox'):
            pop(L, gearstick(120), RX, IY + 120, t - a('gearbox'))
        circle_on(L, t, a('rear', 2), cars, 'C5', 0.2, 0.55, 0.14, 0.3)
    # ---- C6: 2005; 2006 Z06 with a 7.0 litre V8 and 505 hp; 2009 ZR1 with 638
    if between(t, a('C6'), a('C7')):
        if t < a('Z O 6'):
            name_key(L, t, 'C6', a('C6'), 'dark', 96, hi_t=a('C6'))
            yr(L, t, '2005', a('2005'), RX, IY)
        else:
            z1 = t >= a('Z R 1', 2)
            boxes = keys_row(L, t, [('C6', 'dark', a('C6')), ('Z06', 'blue', a('Z O 6')), ('ZR1', 'red' if z1 else 'ghost', a('Z R 1', 2))],
                             a('C6'), size=76, gap=24)
            circle_key(L, t, boxes, 2 if z1 else 1, a('Z R 1', 2) if z1 else a('Z O 6'))
            if not z1:
                yr(L, t, '2006', a('2006'), RX, IY)
                if t >= a('7.0'):
                    pop(L, keycap('7.0L V8', 'dark', 50, pad=14), LX + 30, IY, t - a('7.0'))
                if t >= a('505'):
                    counter_key(L, t, RX - 30, IY + 90, hp_seq(505), a('505'), step=0.03, style='red', size=46)
            else:
                yr(L, t, '2009', a('2009'), RX, IY)
                if t >= a('638'):
                    counter_key(L, t, RX - 30, IY + 90, hp_seq(638), a('638'), step=0.03, style='red', size=46)
    # ---- C7: 2014, Stingray name back; 2019 ZR1 with 755 hp
    if between(t, a('C7'), a("Here's")):
        if t < a('Z R 1', 3):
            name_key(L, t, 'C7', a('C7'), 'red', 96, hi_t=a('C7'))
            yr(L, t, '2014', a('2014'), RX, IY)
            if t >= a('Stingray'):
                pop(L, keycap('STINGRAY', 'gold', 50, pad=14), LX + 40, IY, t - a('Stingray'))
        else:
            boxes = keys_row(L, t, [('C7', 'red', a('C7')), ('ZR1', 'red', a('Z R 1', 3))], a('C7'), size=86, gap=30)
            circle_key(L, t, boxes, 1, a('Z R 1', 3))
            yr(L, t, '2019', a('2019'), RX, IY)
            if t >= a('755'):
                counter_key(L, t, RX - 30, IY + 90, hp_seq(755), a('755'), step=0.03, style='red', size=46)
    if between(t, a("Here's"), a('C8', 1)):
        pop(L, icon('question', 150), 540, 440, t - a("Here's"))
    # ---- C8: 2020, after 67 years the engine moved behind the driver; dual clutch only, no manual
    if between(t, a('C8', 1), a('So a')):
        name_key(L, t, 'C8', a('C8', 1), 'blue', 96, hi_t=a('C8', 1))
        if between(t, a('2020'), a('the engine')):
            yr(L, t, '2020', a('2020'), RX, IY)
        if between(t, a('67'), a('the engine')):
            counter_key(L, t, LX + 20, IY, [f'{k} YEARS' for k in range(0, 68, 3)] + ['67 YEARS'], a('67'), step=0.03, style='dark', size=46)
        if t < a('It only'):
            circle_on(L, t, a('behind'), cars, 'C8_CUTAWAY', 0.3, 0.38, 0.16, 0.3)
        if t >= a('dual clutch'):
            pop(L, keycap('DUAL CLUTCH', 'blue', 46, pad=14), LX + 60, IY, t - a('dual clutch'))
        if t >= a('manual'):
            pop(L, gearstick(120), RX, IY, t - a('manual'))
            red_x(L, RX, IY, 60, t - a('manual') - 0.1)
    # ---- recap: C3 shark shaped V8 classic, C8 same name with a supercar layout
    if t >= a('So a'):
        items = [('C3', 'blue', a('C3', 2)), ('C8', 'blue', a('C8', 2))]
        boxes = keys_row(L, t, items, a('So a'), size=86, gap=60)
        cur = (a('C8', 2), 1) if t >= a('C8', 2) else ((a('C3', 2), 0) if t >= a('C3', 2) else None)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('shark', 2), a('C8', 2)):
            pop(L, shark(150), LX, IY, t - a('shark', 2))
        if between(t, a('V8', 4), a('C8', 2)):
            pop(L, cylinders(8, 28), RX, IY, t - a('V8', 4))
        if t >= a('supercar'):
            pop(L, icon('trophy', 120), RX, IY, t - a('supercar'))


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
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fi in rng:
        p.stdin.write(render(fi / FPS, fi).tobytes())
        if fi % 300 == 0:
            print('frame', fi, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out)


if __name__ == '__main__':
    main()

