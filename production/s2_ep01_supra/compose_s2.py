"""Style 2, episode 1: "Every Toyota Supra generation explained in one minute" (60 fps).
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
HERO = 'A80'
GENS = ['A40', 'A60', 'A70', 'A80', 'A90']
HERO_SC = 0.2
GRID_SC = 0.1
GRID = {'A40': (290, 440), 'A60': (790, 440), 'A70': (290, 630), 'A80': (790, 630), 'A90': (540, 820)}


def hook(L, t):
    a = ph
    t0, t_land = a('Every'), a('Supra', 1) + 0.15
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
TL_Y0, TL_Y1, TL_X0, TL_X1 = 1978, 2019, 250, 830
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
def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('A40', a('A40'), a('A60'))
    seg('A60', a('A60'), a('A70'))
    seg('A70', a('A70'), a('Then the legend'))
    seg('A80', a('A80', 1), a('Then the gap'))
    seg('A90', a('A90', 1), a('So an'))
    seg('A80', a('So an'), a('And if you'), swaps=[(a('A90', 2), 'A90')])


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('A40') + 0.5:
        hook(L, t)
    road = between(t, a('So an'), a('And if you'))
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('A40'):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not road:
            ground_line(L, t, GY)
    if between(t, a('left the Celica'), a('in 1986')):
        tr = t - a('left the Celica')
        draw_car(L, 'CELICA', CX - 120 - 520 * ease_in(clamp01(tr / 1.0)), GY, SC, ghost=True)
    if between(t, a('no Supra'), a("Here's")):
        draw_car(L, 'A80', CX, GY, SC, ghost=True)
    cars = draw_cars(L, t)
    if between(t, a('longer Celica'), a('A60')):
        ghost_behind(L, 'CELICA', 'A40')          # drawn over the A40 so its shorter outline shows
    if between(t, a('platform'), a("it's built")):
        ghost_behind(L, 'Z4', 'A90')
    beats(L, t, cars)
    return L


def word_under(L, t, boxes, i, text, t0, col=INK, size=40):
    if t >= t0:
        bx = boxes[i]
        pop(L, word_lbl(text, size, col), bx[0], bx[1] + bx[3] / 2 + 40, t - t0)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 470
    # ---- A40: 1978, a longer Celica, six cylinder engine
    if between(t, a('A40'), a('A60')):
        name_key(L, t, 'A40', a('A40'), 'dark', 96, hi_t=a('A40'))
        if t >= a('1978'):
            pop(L, keycap('1978', 'gold', 56, pad=14), RX, IY, t - a('1978'))
        if t >= a('six cylinder'):
            pop(L, cylinders(6, 34), LX + 10, IY, t - a('six cylinder'))
    # ---- A60: 1981, pop up headlights, sharper lines, first real sports car
    if between(t, a('A60'), a('A70')):
        name_key(L, t, 'A60', a('A60'), 'blue', 96, hi_t=a('A60'))
        if between(t, a('1981'), a('the first')):
            pop(L, keycap('1981', 'gold', 56, pad=14), RX, IY, t - a('1981'))
        circle_on(L, t, a('pop up'), cars, 'A60', 0.95, 0.47, 0.06, 0.12)
        if t >= a('sharper lines'):
            pop(L, icon('zigzag', 120), LX, IY, t - a('sharper lines'))
        if t >= a('real sports car'):
            pop(L, icon('flag', 120), RX, IY, t - a('real sports car'))
    # ---- A70: left the Celica behind in 1986, turbo straight six, removable roof
    if between(t, a('A70'), a('Then the legend')):
        name_key(L, t, 'A70', a('A70'), 'dark', 96, hi_t=a('A70'))
        if between(t, a('1986'), a('removable roof')):
            pop(L, keycap('1986', 'gold', 56, pad=14), RX, IY, t - a('1986'))
        if t >= a('turbo straight six', 1):
            pop(L, turbo_icon(120), LX, IY, t - a('turbo straight six', 1))
        if t >= a('straight six', 1):
            pop(L, cylinders(6, 26), LX + 10, IY + 90, t - a('straight six', 1))
        if t >= a('removable roof'):
            circle_on(L, t, a('removable roof'), cars, 'A70', 0.47, 0.1, 0.12, 0.12)
            pop(L, keycap('TARGA', 'dark', 46, pad=14), RX, IY, t - a('removable roof'))
    # ---- the legend
    if between(t, a('Then the legend'), a('A80', 1)):
        pop(L, icon('trophy', 170), 540, 560, t - a('legend'))
    # ---- A80: 1993, 2JZ twin turbo straight six, 0-60 under 5 s, 1,000 hp, movies, games, poster
    if between(t, a('A80', 1), a('Then the gap')):
        name_key(L, t, 'A80', a('A80', 1), 'red', 96, hi_t=a('A80', 1))
        if between(t, a('1993'), a('2JZ')):
            pop(L, keycap('1993', 'gold', 56, pad=14), RX, IY, t - a('1993'))
        if between(t, a('2JZ'), a('Zero to sixty')):
            pop(L, src_img('ENGINE_2JZ.png', 250), RX - 20, IY - 20, t - a('2JZ'))
        if between(t, a('twin turbo', 1), a('Zero to sixty')):
            pop(L, turbo_icon(100), LX - 50, IY, t - a('twin turbo', 1))
            pop(L, turbo_icon(100), LX + 60, IY, t - a('twin turbo', 1) - 0.08)
        if between(t, a('Zero to sixty'), a('tuners')):
            pop(L, icon('gauge', 120), LX, IY, t - a('Zero to sixty'))
            if t >= a('five seconds'):
                pop(L, keycap('< 5 SEC', 'red', 50, pad=14), RX - 20, IY, t - a('five seconds'))
        if between(t, a('tuners'), a('Movies')):
            pop(L, wrench(120), LX, IY, t - a('tuners'))
            if t >= a('1,000'):
                counter_key(L, t, RX - 30, IY, hp_seq(1000, plus='+'), a('1,000'), step=0.022, style='red', size=46)
        if t >= a('Movies'):
            pop(L, clapper(130), LX, IY, t - a('Movies'))
        if between(t, a('video games'), a('poster car')):
            pop(L, gamepad(140), RX, IY, t - a('video games'))
        if t >= a('poster car'):
            pop(L, poster(170), RX, IY - 30, t - a('poster car'))
    # ---- the gap: sales dropped, America lost it in 1998, production ended in 2002, 17 years with no Supra
    if between(t, a('Then the gap'), a("Here's")):
        if t >= a('Sales dropped'):
            pop(L, chart_down(150), LX, IY + 120 if t >= a('Seventeen years') else IY, t - a('Sales dropped'))
        if between(t, a('America'), a('Seventeen years')):
            pop(L, flag('usa', 150), 540, IY, t - a('America'))
            if t >= a('lost'):
                red_x(L, 540, IY, 70, t - a('lost'))
            if t >= a('1998'):
                pop(L, keycap('1998', 'dark', 50, pad=14), 540, IY + 120, t - a('1998'))
        if between(t, a('production ended'), a('Seventeen years')):
            pop(L, factory(150), RX, IY, t - a('production ended'))
            if t >= a('2002'):
                pop(L, keycap('2002', 'dark', 50, pad=14), RX, IY + 120, t - a('2002'))
        if t >= a('Seventeen years'):
            counter_key(L, t, 540, BAR_Y, [f'{k} YEARS' for k in range(18)], a('Seventeen years'), step=0.03, style='dark', size=60)
    if between(t, a("Here's"), a('A90', 1)):
        pop(L, icon('question', 150), 540, 560, t - a("Here's"))
    # ---- A90: 2019, half BMW, Z4 platform, built in Austria, BMW straight six, manual since 2023, GR = Gazoo Racing
    if between(t, a('A90', 1), a('So an')):
        if t < a('half BMW'):
            name_key(L, t, 'A90', a('A90', 1), 'gold', 96, hi_t=a('A90', 1))
        elif t < a('G R'):
            boxes = keys_row(L, t, [('TOYOTA', 'red', a('half BMW')), ('BMW', 'blue', a('half BMW') + 0.25)], a('half BMW'), size=70, gap=24)
            circle_key(L, t, boxes, 1, a('half BMW') + 0.25)
        else:
            boxes = keys_row(L, t, [('G', 'red', a('G R')), ('R', 'red', a('G R') + 0.27)], a('G R'), size=96, gap=110)
            word_under(L, t, boxes, 0, 'GAZOO', a('Gazoo'))
            word_under(L, t, boxes, 1, 'RACING', a('Racing'))
        if between(t, a('2019'), a('half BMW')):
            pop(L, keycap('2019', 'gold', 56, pad=14), RX, IY, t - a('2019'))
        if between(t, a('Z4'), a("it's built")):
            pop(L, keycap('Z4', 'blue', 56, pad=14), LX, IY, t - a('Z4'))
        if between(t, a('Austria'), a('Since 2023')):
            pop(L, flag('austria', 140), RX, IY, t - a('Austria'))
        if between(t, a('straight six', 3), a('Since 2023')):
            pop(L, cylinders(6, 34), LX + 10, IY, t - a('straight six', 3))
        if between(t, a('Since 2023'), a('G R')):
            pop(L, keycap('2023', 'gold', 56, pad=14), RX, IY, t - a('Since 2023'))
            if t >= a('manual'):
                pop(L, gearstick(140), LX, IY, t - a('manual'))
        if t >= a('performance division'):
            pop(L, icon('gauge', 120), RX, IY, t - a('performance division'))
    # ---- recap: A80 Japanese legend, A90 same idea with a German heart
    if between(t, a('So an'), a('And if you')):
        boxes = keys_row(L, t, [('A80', 'red', a('A80', 2)), ('A90', 'gold', a('A90', 2))], a('So an'), size=80, gap=60)
        cur = None
        for tt, i in [(a('A80', 2), 0), (a('A90', 2), 1)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('Japanese legend'), a('A90', 2)):
            pop(L, icon('japan', 130), LX, IY, t - a('Japanese legend'))
            pop(L, icon('trophy', 120), RX, IY, t - a('legend', 2))
        if t >= a('German heart'):
            pop(L, flag('germany', 130), LX, IY, t - a('German heart'))
            pop(L, heart(100), RX, IY, t - a('heart'))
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
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fi in rng:
        p.stdin.write(render(fi / FPS, fi).tobytes())
        if fi % 300 == 0:
            print('frame', fi, flush=True)
    p.stdin.close(); p.wait()
    print('wrote', out)


if __name__ == '__main__':
    main()

