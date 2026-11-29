"""Episode 7: "Stage 1, Stage 2 and Stage 3 remaps explained in one minute".
Topic video (not model names). Ideas taken from the reference (dyno hook, air dots, ECU sliders, cylinder,
heat), made more alive: wheels and rollers spin, air flows through the engine and changes colour with heat,
the cylinder fires with an explosion that grows, power bars race. Only what the script says (rule 0b).

usage: python3 compose_ep7.py [--frames t,t,...]
"""
import math, os, random, subprocess, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import compose as C
import compose2 as V
from compose import (W, H, FPS, ease_out, ease_back, font, FONT_BLACK, FONT_XB, FONT_MONO, INK, YEL, WHITE, RED, keycap, tag, icon,
                     paste_clip, pop, CAR_META, draw_caption, draw_character, draw_text_outline, make_background, B, END)
from compose2 import (draw_car, speed_lines, drop, ellipse_draw, arrow_draw, gauge, sparks, lerp, clamp01, ease_in, draw_puffs,
                      SHAKES, shake_offset)
from compose_audi import flash, pump
from parts import part

V.GY = GY = 820
V.CX = CX = 540
SC = 0.19
BAR_Y = 200
ORANGE = (255, 150, 40)
BLUE_AIR = (70, 150, 255)
HOT_AIR = (240, 60, 40)
FUEL = (255, 170, 30)
STAGE_STYLE = {1: 'yellow', 2: 'orange', 3: 'red'}


def ph(p, k=1):
    return C.at(p, k)


def between(t, a, b):
    return a <= t < b


# ======================================================================= helpers
def appear(L, im, cx, cy, tr, dur=0.3, from_scale=0.3):
    """Pop-in centred."""
    pop(L, im, cx, cy, tr, dur=dur, scale_from=from_scale)


def slide_in(L, im, cx, cy, tr, dx=-900, dur=0.35):
    if tr < 0:
        return
    p = ease_out(clamp01(tr / dur))
    paste_clip(L, im, int(cx + dx * (1 - p) - im.width / 2), int(cy - im.height / 2))


def shake_xy(t, amp, seed=1):
    r = random.Random(int(t * 40) + seed)
    return r.uniform(-amp, amp), r.uniform(-amp, amp)


def stage_key(L, t, n, t0, y=110, size=64):
    """Current stage key at the top."""
    k = keycap(f'STAGE {n}', STAGE_STYLE[n], size)
    appear(L, k, W / 2, y, t - t0)


# ======================================================================= dyno + car
def car_geom(key, cx, sc):
    m = CAR_META[key]
    f = sc / C.PX_MM_RENDER * 2
    left = cx - m['W'] * f / 2
    wheels = [(left + wx * f, wy * f) for wx, wy in m['wheels']]
    return m, f, left, wheels


def dyno(L, t, key, cx, gy, sc, flame=0.0, smoke=False):
    m, f, left, wheels = car_geom(key, cx, sc)
    d = ImageDraw.Draw(L)
    wr = m['wheel_r'] * f
    # platform with hazard stripes
    d.rectangle((40, gy + 6, W - 40, gy + 40), fill=(70, 72, 78))
    for x in range(40, W - 40, 44):
        d.polygon([(x, gy + 40), (x + 22, gy + 6), (x + 44, gy + 6), (x + 22, gy + 40)], fill=(250, 200, 40))
    d.rectangle((40, gy + 6, W - 40, gy + 40), outline=INK, width=4)
    # rollers under each wheel (spinning)
    rr = wr * 0.42
    ang = t * 22
    for wx, _ in wheels:
        for sx in (-1, 1):
            rx, ry = wx + sx * wr * 0.48, gy + rr * 0.15
            d.ellipse((rx - rr, ry - rr, rx + rr, ry + rr), fill=(190, 194, 200), outline=INK, width=4)
            for k in range(3):
                a = ang + k * 2.094
                d.line([(rx, ry), (rx + rr * 0.85 * math.cos(a), ry + rr * 0.85 * math.sin(a))], fill=(110, 114, 120), width=5)
            d.ellipse((rx - 7, ry - 7, rx + 7, ry + 7), fill=INK)
    info = draw_car(L, key, cx, gy, sc, travel=t * 900)
    # exhaust flames (pointing left from the rear bumper)
    rear_x = cx - m['L'] * sc / 2 + 6
    ey = gy - m['Hmm'] * sc * 0.16
    if flame > 0:
        rng = random.Random(int(t * 30))
        for kk, col in enumerate([(255, 90, 20), (255, 160, 30), (255, 230, 120)]):
            ln = (70 + rng.randint(0, 50)) * flame * (1 - kk * 0.25)
            hh = (16 + rng.randint(0, 8)) * (0.6 + 0.4 * flame) * (1 - kk * 0.25)
            d.polygon([(rear_x, ey - hh), (rear_x - ln, ey + rng.randint(-6, 6)), (rear_x, ey + hh)], fill=col)
    if smoke:
        draw_puffs(L, rear_x - 30, ey, t, 0, rate=0.05, life=0.9, drift=260, size=(20, 80), alpha=0.6, seed=7, rise=80)
    return info, wheels, wr


def power_counter(L, value, cx, cy, size=120, plus=False, col=YEL):
    txt = f'{int(value)}' + ('+' if plus else '')
    draw_text_outline(L, (cx, cy), txt, font(FONT_BLACK, size), fill=col, stroke=10)
    draw_text_outline(L, (cx, cy + size * 0.72), 'HP', font(FONT_BLACK, int(size * 0.38)), fill=WHITE, stroke=6)


# ======================================================================= engine + air flow
ENG_W = 820
ENG_C = (540, 580)
# air path (normalised to the ENGINE image): enters at the turbo inlet, up the charge pipe, into the manifold
AIR_PATH = [(1.18, 0.44), (0.80, 0.44), (0.93, 0.22), (0.86, 0.06), (0.62, 0.12), (0.50, 0.42)]


def engine(L, t, scale=1.0, cx=None, cy=None, shake=0.0):
    im = part('ENGINE', w=int(ENG_W * scale))
    cx = ENG_C[0] if cx is None else cx
    cy = ENG_C[1] if cy is None else cy
    if shake:
        dx, dy = shake_xy(t, shake)
        cx, cy = cx + dx, cy + dy
    paste_clip(L, im, int(cx - im.width / 2), int(cy - im.height / 2))
    return cx - im.width / 2, cy - im.height / 2, im.width, im.height


def path_pt(path, p, box):
    x0, y0, w, h = box
    seg = len(path) - 1
    i = min(int(p * seg), seg - 1)
    q = p * seg - i
    (ax, ay), (bx, by) = path[i], path[i + 1]
    return x0 + w * lerp(ax, bx, q), y0 + h * lerp(ay, by, q)


def air_dots(L, t, box, n=14, speed=0.55, col_fn=None, r=11, path=AIR_PATH):
    d = ImageDraw.Draw(L)
    for k in range(n):
        p = (t * speed + k / n) % 1.0
        x, y = path_pt(path, p, box)
        col = col_fn(p) if col_fn else BLUE_AIR
        d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=INK, width=3)


def mix(c1, c2, p):
    return tuple(int(lerp(a, b, clamp01(p))) for a, b in zip(c1, c2))


# ======================================================================= ECU tuning panel
def panel(L, t, cx, cy, vals, tr=1.0, hi=None):
    """White card with three sliders BOOST / FUEL / IGNITION; vals 0..1."""
    p = ease_back(clamp01(tr / 0.35))
    if p <= 0.01:
        return
    w, h = int(560 * p), int(400 * p)
    card = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((8, 12, w + 8, h + 12), radius=22, fill=(0, 0, 0, 70))
    d.rounded_rectangle((4, 4, w + 4, h + 4), radius=22, fill=(255, 255, 255), outline=INK, width=6)
    labs = ['BOOST', 'FUEL', 'IGNITION']
    for i, (lab, v) in enumerate(zip(labs, vals)):
        y = 4 + h * (0.22 + 0.29 * i)
        d.text((28 * p, y - 40 * p), lab, font=font(FONT_BLACK, max(8, int(38 * p))), fill=INK if hi in (None, i) else (170, 172, 176))
        x0, x1 = 28 * p, w - 28 * p
        d.rounded_rectangle((x0, y + 4 * p, x1, y + 22 * p), radius=9, fill=(220, 222, 226), outline=INK, width=3)
        xv = lerp(x0, x1, clamp01(v))
        col = [(255, 150, 40), (255, 190, 40), (70, 150, 255)][i]
        d.rounded_rectangle((x0, y + 4 * p, xv, y + 22 * p), radius=9, fill=col)
        d.ellipse((xv - 20 * p, y - 7 * p, xv + 20 * p, y + 33 * p), fill=WHITE, outline=INK, width=4)
    paste_clip(L, card, int(cx - card.width / 2), int(cy - card.height / 2))


# ======================================================================= cylinder
CYL_H = 640
CYL_C = (540, 590)


def cylinder(L, t, t_fire, power=1.0, knock=False, fuel=True, air=True, shake=0.0):
    im = part('CYLINDER', h=CYL_H)
    cx, cy = CYL_C
    if shake:
        dx, dy = shake_xy(t, shake, seed=3)
        cx, cy = cx + dx, cy + dy
    x0, y0 = cx - im.width / 2, cy - im.height / 2
    paste_clip(L, im, int(x0), int(y0))
    w, h = im.width, im.height
    d = ImageDraw.Draw(L)
    # chamber centre (normalised in the cylinder image)
    chx, chy = x0 + w * 0.5, y0 + h * 0.36
    cyc = (t - t_fire) % 1.2 if t > t_fire else -1
    if 0 <= cyc < 0.55:
        q = cyc / 0.55
        if air:
            for k in range(6):
                pp = (q + k / 6) % 1
                x, y = lerp(x0 + w * 0.18, chx - 40, pp), lerp(y0 + h * 0.10, chy, pp)
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=HOT_AIR if knock else BLUE_AIR, outline=INK, width=2)
        if fuel:
            for k in range(5):
                pp = (q + k / 5) % 1
                x, y = lerp(x0 + w * 0.82, chx + 40, pp), lerp(y0 + h * 0.10, chy, pp)
                d.ellipse((x - 7, y - 9, x + 7, y + 9), fill=FUEL, outline=INK, width=2)
    if 0.55 <= cyc < 1.2:
        q = (cyc - 0.55) / 0.65
        sx, sy = x0 + w * 0.5, y0 + h * 0.21
        if q < 0.12:
            sparks(L, sx, sy + 10, t, n=10, seed=5)
        rr = (60 + 120 * power) * ease_out(clamp01(q / 0.5)) * (1 - 0.6 * clamp01((q - 0.5) / 0.5))
        if rr > 4:
            over = Image.new('RGBA', L.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(over)
            cols = [(255, 90, 20, 200), (255, 170, 40, 220), (255, 240, 150, 230)] if not knock else [(200, 20, 20, 220), (255, 60, 40, 220), (255, 200, 120, 220)]
            for kk, c in enumerate(cols):
                r2 = rr * (1 - kk * 0.3)
                od.ellipse((chx - r2 * 1.25, chy - r2 * 0.55, chx + r2 * 1.25, chy + r2 * 0.55), fill=c)
            mask = Image.new('L', L.size, 0)
            ImageDraw.Draw(mask).rectangle((x0 + w * 0.25, y0 + h * 0.2, x0 + w * 0.75, y0 + h * 0.5), fill=255)
            over.putalpha(Image.fromarray(np.minimum(np.asarray(over.getchannel('A')), np.asarray(mask))))
            L.alpha_composite(over)
            if knock:
                for k in range(8):
                    a = k * math.pi / 4 + t
                    d.line([(chx + 60 * math.cos(a), chy + 30 * math.sin(a)), (chx + 120 * math.cos(a), chy + 60 * math.sin(a))], fill=RED, width=6)
            # piston pushed down: arrow
            arrow_draw(L, (x0 + w * 1.05, y0 + h * 0.42), (x0 + w * 1.05, y0 + h * 0.72), q * 0.3 / 0.3, col=ORANGE, width=10)
    return x0, y0, w, h


# ======================================================================= small drawings
def thermometer(L, cx, cy, level, h=240):
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((cx - 22, cy - h / 2, cx + 22, cy + h / 2), radius=22, fill=WHITE, outline=INK, width=6)
    d.ellipse((cx - 40, cy + h / 2 - 40, cx + 40, cy + h / 2 + 40), fill=RED, outline=INK, width=6)
    top = cy + h / 2 - (h - 30) * clamp01(level)
    d.rounded_rectangle((cx - 10, top, cx + 10, cy + h / 2), radius=8, fill=RED)


@functools.lru_cache(None)
def snowflake(size=150):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    for k in range(6):
        a = k * math.pi / 3
        x, y = c + c * 0.85 * math.cos(a), c + c * 0.85 * math.sin(a)
        d.line([(c, c), (x, y)], fill=INK, width=26)
        d.line([(c, c), (x, y)], fill=(120, 190, 255), width=14)
        for sgn in (-1, 1):
            bx, by = c + c * 0.55 * math.cos(a), c + c * 0.55 * math.sin(a)
            d.line([(bx, by), (bx + c * 0.22 * math.cos(a + sgn * 0.8), by + c * 0.22 * math.sin(a + sgn * 0.8))], fill=(120, 190, 255), width=12)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def calendar(size=170):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 50, s - 20, s - 20), radius=30, fill=WHITE, outline=INK, width=18)
    d.rounded_rectangle((20, 50, s - 20, s * 0.34), radius=30, fill=RED, outline=INK, width=18)
    for k in range(3):
        for j in range(4):
            x, y = 70 + j * (s - 140) / 3.6, s * 0.45 + k * s * 0.15
            d.rectangle((x, y, x + 50, y + 40), fill=(200, 202, 206))
    for x in (s * 0.3, s * 0.7):
        d.rounded_rectangle((x - 16, 10, x + 16, 100), radius=12, fill=INK)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def shield(size=170):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(s * 0.5, s * 0.05), (s * 0.9, s * 0.2), (s * 0.85, s * 0.6), (s * 0.5, s * 0.95), (s * 0.15, s * 0.6), (s * 0.1, s * 0.2)]
    d.polygon(pts, fill=(60, 180, 110), outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=20, joint='curve')
    d.line([(s * 0.3, s * 0.5), (s * 0.45, s * 0.66), (s * 0.72, s * 0.34)], fill=WHITE, width=34, joint='curve')
    return im.resize((size, size), Image.LANCZOS)


def stress_marks(L, cx, cy, t, r=110, seed=1):
    d = ImageDraw.Draw(L)
    rng = random.Random(int(t * 12) + seed)
    for k in range(6):
        a = rng.uniform(0, 2 * math.pi)
        x, y = cx + r * math.cos(a), cy + r * 0.75 * math.sin(a)
        pts = [(x, y)]
        for j in range(3):
            pts.append((pts[-1][0] + 16 * math.cos(a) + rng.uniform(-10, 10), pts[-1][1] + 16 * math.sin(a) + rng.uniform(-10, 10)))
        d.line(pts, fill=RED, width=6)


def tuner_rows(L, t, t0):
    """Every tuner defines the stages differently: three tuners, three different splits."""
    splits = [(0.30, 0.65), (0.22, 0.50), (0.40, 0.80)]
    d = ImageDraw.Draw(L)
    lap = part('LAPTOP', h=110)
    for i, (a, b) in enumerate(splits):
        tr = t - t0 - i * 0.25
        if tr < 0:
            continue
        y = 420 + i * 170
        paste_clip(L, lap, 70, int(y - lap.height / 2))
        x0, x1 = 260, 1000
        p = ease_out(clamp01(tr / 0.5))
        segs = [(0, a, (250, 210, 40)), (a, b, (255, 150, 40)), (b, 1.0, (235, 60, 50))]
        for k, (s0, s1, col) in enumerate(segs):
            xs, xe = lerp(x0, x1, s0), lerp(x0, x1, min(s1, p))
            if xe > xs:
                d.rectangle((xs, y - 32, xe, y + 32), fill=col)
                if p >= s1:
                    d.text(((xs + lerp(x0, x1, s1)) / 2, y), str(k + 1), font=font(FONT_BLACK, 40), fill=INK, anchor='mm')
        d.rectangle((x0, y - 32, x1, y + 32), outline=INK, width=6)


def power_bars(L, t, t_gti, t_r, t_over):
    """GTI bar grows 245 -> ~300 and past a stock Golf R bar (R shown without a number: none in the script)."""
    d = ImageDraw.Draw(L)
    x0, x1 = 120, 980
    gti_v = 0.62
    if t > ph('can reach'):
        gti_v = lerp(0.62, 0.78, ease_out(clamp01((t - ph('can reach')) / 0.8)))
    if t > t_over:
        gti_v = lerp(0.78, 0.92, ease_out(clamp01((t - t_over) / 0.6)))
    rows = [('GOLFGTI', 430, gti_v, (235, 50, 50), t_gti)]
    if t > t_r:
        rows.append(('GOLFR', 720, 0.85, (50, 110, 235), t_r))
    for key, y, v, col, ta in rows:
        tr = t - ta
        p = ease_out(clamp01(tr / 0.5))
        d.rounded_rectangle((x0, y - 120, x1, y - 84), radius=18, fill=(215, 217, 221), outline=INK, width=4)
        if p * v > 0.02:
            d.rounded_rectangle((x0, y - 120, lerp(x0, x1, v * p), y - 84), radius=18, fill=col, outline=INK, width=4)
        draw_car(L, key, 330, y + 70, 0.105, travel=t * 700)
    if t > t_over:
        ellipse_draw(L, lerp(x0, x1, gti_v), 430 - 102, 60, 40, t - t_over)


# ======================================================================= scene
def hook_layer(t):
    HL = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    t2, t3 = ph('Stage 2', 1), ph('Stage 3', 1)
    st = 1 if t < t2 else (2 if t < t3 else 3)
    flame = {1: 0.6, 2: 1.0, 3: 1.6}[st]
    speed_lines(HL, t, 380, GY - 30, 0.5 + 0.3 * st)
    dyno(HL, t, 'GOLFGTI', CX, GY - 60, SC, flame=flame if (t * 6) % 1 < 0.7 else flame * 0.4, smoke=st == 3)
    if st == 3:
        flash(HL, CX, GY - 200, t - t3)
    return HL, st


def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    # ---------------- HOOK (0 - 3.6 s): GTI on the dyno, slow push-in, the three stage keys light up
    if t < ph('Stage 1 is') - 0.1:
        HL, st = hook_layer(t)
        z = 1 + 0.22 * clamp01(t / 3.4)
        if z > 1.002:
            HL = HL.resize((int(W * z), int(1000 * z)), Image.BICUBIC)
            ax, ay = 540, 900
            paste_clip(L, HL, int(ax - ax * z), int(ay - ay * z))
        else:
            L.alpha_composite(HL)
        times = [ph('Stage 1', 1), ph('Stage 2', 1), ph('Stage 3', 1)]
        keys = [keycap(f'STAGE {n}', STAGE_STYLE[n] if t >= times[n - 1] else 'ghost', 56) for n in (1, 2, 3)]
        gap = 16
        total = sum(k.width for k in keys) + gap * 2
        x = W / 2 - total / 2
        for n, k in enumerate(keys, 1):
            sc = 1.0 + (0.18 * (1 - clamp01((t - times[n - 1]) / 0.25)) if t >= times[n - 1] else 0)
            kk = k if sc < 1.01 else k.resize((int(k.width * sc), int(k.height * sc)), Image.BILINEAR)
            paste_clip(L, kk, int(x + k.width / 2 - kk.width / 2), int(BAR_Y - kk.height / 2))
            x += k.width + gap
        return L
    a = ph
    # ---------------- STAGE 1 intro: dyno, Stage 1 key
    if between(t, a('Stage 1 is') - 0.1, a('a tuner') - 0.1):
        speed_lines(L, t, 380, GY - 30, 0.6)
        dyno(L, t, 'GOLFGTI', CX, GY - 60, SC, flame=0.5)
        stage_key(L, t, 1, a('Stage 1 is') - 0.1, size=80)
        v = clamp01((t - a('power starts')) / 0.6) if t > a('power starts') else 0
        gauge(L, 900, 420, 95, 0.1 + 0.5 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---------------- tuner rewrites the software in the engine's computer (laptop -> car)
    if between(t, a('a tuner') - 0.1, a('the ECU') - 0.1):
        stage_key(L, t, 1, a('a tuner') - 5, size=56)
        draw_car(L, 'GOLFGTI', 640, 860, 0.15)
        lap = part('LAPTOP', h=260)
        slide_in(L, lap, 250, 470, t - a('a tuner') + 0.1, dx=-700)
        if t > a('software') - 0.1:
            d = ImageDraw.Draw(L)
            p = ease_out(clamp01((t - a('software') + 0.1) / 0.4))
            x0, y0, x1, y1 = 260, 590, 600, 760
            d.line([(x0, y0), (lerp(x0, x1, p), lerp(y0, y1, p))], fill=INK, width=12)
            if p >= 1:
                for k in range(4):                       # data pulses along the cable
                    q = (t * 1.6 + k / 4) % 1
                    x, y = lerp(x0, x1, q), lerp(y0, y1, q)
                    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(60, 200, 120), outline=INK, width=2)
        if t > a('computer'):
            ellipse_draw(L, 600, 760, 90, 70, t - a('computer'))
    # ---------------- the ECU
    if between(t, a('the ECU') - 0.1, a('it increases') - 0.1):
        stage_key(L, t, 1, a('a tuner') - 5, size=56)
        ecu = part('ECU', w=680)
        appear(L, ecu, 540, 560, t - a('the ECU') + 0.1)
        if t > a('ECU', 1):
            ellipse_draw(L, 540, 560, 380, 260, t - a('ECU', 1))
        if t > a('more power', 1) - 0.1:
            v = clamp01((t - a('more power', 1) + 0.1) / 0.6)
            gauge(L, 900, 300, 85, 0.15 + 0.6 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---------------- boost: turbo pushes more air into the engine
    if between(t, a('it increases') - 0.1, a('adds more fuel') - 0.1):
        stage_key(L, t, 1, a('a tuner') - 5, size=56)
        if t < a('which means') - 0.1:
            panel(L, t, 540, 560, (lerp(0.35, 0.8, ease_out(clamp01((t - a('boost', 1)) / 0.5))), 0.35, 0.35),
                  tr=t - a('it increases') + 0.1, hi=0)
        else:
            box = engine(L, t)
            spd = 0.45 if t < a('more air into') else 0.85
            air_dots(L, t, box, n=10 if t < a('more air into') else 18, speed=spd)
            if t > a('the turbo') - 0.05:
                x0, y0, w, h = box
                ellipse_draw(L, x0 + w * 0.79, y0 + h * 0.44, 95, 95, t - a('the turbo') + 0.05)
    # ---------------- adds more fuel
    if between(t, a('adds more fuel') - 0.1, a('and adjusts') - 0.1):
        stage_key(L, t, 1, a('a tuner') - 5, size=56)
        panel(L, t, 330, 560, (0.8, lerp(0.35, 0.8, ease_out(clamp01((t - a('fuel', 1)) / 0.5))), 0.35), tr=9, hi=1)
        inj = part('INJECTOR', h=360)
        appear(L, inj, 850, 500, t - a('adds more fuel') + 0.1)
        d = ImageDraw.Draw(L)
        for k in range(7):                               # fuel spray from the nozzle
            q = (t * 2 + k / 7) % 1
            x, y = 765 - 60 * q + 14 * math.sin(k), 680 + 180 * q
            d.ellipse((x - 7, y - 9, x + 7, y + 9), fill=FUEL, outline=INK, width=2)
    # ---------------- adjusts the ignition timing
    if between(t, a('and adjusts') - 0.1, a('more air and') - 0.1):
        stage_key(L, t, 1, a('a tuner') - 5, size=56)
        panel(L, t, 330, 560, (0.8, 0.8, lerp(0.35, 0.75, ease_out(clamp01((t - a('ignition')) / 0.5)))), tr=9, hi=2)
        sp = part('SPARKPLUG', h=380)
        appear(L, sp, 850, 500, t - a('and adjusts') + 0.1)
        if (t * 4) % 1 < 0.35:
            sparks(L, 785, 685, t, n=14, seed=2)
    # ---------------- bigger explosion in the cylinder -> more power
    if between(t, a('more air and') - 0.1, a('but the factory') - 0.1):
        stage_key(L, t, 1, a('a tuner') - 5, size=56)
        power = 1.0 if t < a('bigger explosion') else 1.8
        cylinder(L, t, a('more air and') - 0.1, power=power, shake=4 if t > a('bigger explosion') else 0)
        if t > a('creates more'):
            v = clamp01((t - a('creates more')) / 0.5)
            gauge(L, 910, 300, 85, 0.2 + 0.7 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---------------- factory keeps it safe: climates, fuel quality, long-term reliability
    if between(t, a('but the factory') - 0.1, a('Stage 2 takes') - 0.1):
        panel(L, t, 540, 400, (0.35, 0.35, 0.35), tr=t - a('but the factory') + 0.1)
        if t > a('safe'):
            appear(L, shield(150), 880, 230, t - a('safe'))
        if t > a('climates') - 0.15:
            appear(L, icon('sun', 200), 190, 790, t - a('climates') + 0.15)
            appear(L, snowflake(160), 390, 800, t - a('climates') - 0.05)
        if t > a('fuel quality') - 0.1:
            appear(L, pump((30, 170, 100), 'P', 200), 640, 790, t - a('fuel quality') + 0.1)
        if t > a('long-term') - 0.1:
            cal = calendar(190)
            appear(L, cal, 890, 790, t - a('long-term') + 0.1)
    # ---------------- STAGE 2: more boost -> more heat
    if between(t, a('Stage 2 takes') - 0.1, a('because more') - 0.1):
        speed_lines(L, t, 380, GY - 30, 0.9)
        dyno(L, t, 'GOLFGTI', CX, GY - 60, SC, flame=1.0)
        stage_key(L, t, 2, a('Stage 2 takes') - 0.1, size=80)
        v = clamp01((t - a('further') + 0.2) / 0.6)
        gauge(L, 900, 420, 95, 0.3 + 0.5 * ease_out(v) + 0.02 * math.sin(t * 40))
    if between(t, a('because more') - 0.1, a('and hot air') - 0.1):
        stage_key(L, t, 2, a('Stage 2 takes') - 5, size=56)
        box = engine(L, t, scale=0.9, cx=470)
        th = a('more heat')
        heat = clamp01((t - th + 0.3) / 0.8)
        air_dots(L, t, box, n=18, speed=0.85, col_fn=lambda p: mix(BLUE_AIR, HOT_AIR, heat * min(1, p * 1.6)))
        thermometer(L, 950, 560, 0.25 + 0.65 * heat)
    # ---------------- hot air: lose power + knock
    if between(t, a('and hot air') - 0.1, a('so you add') - 0.1):
        stage_key(L, t, 2, a('Stage 2 takes') - 5, size=56)
        knock = t > a('knock') - 0.4
        cylinder(L, t, a('and hot air') - 0.1, power=0.8, knock=knock, shake=9 if knock else 0)
        v = clamp01((t - a('lose power')) / 0.6) if t > a('lose power') else 0
        gauge(L, 910, 300, 85, 0.75 - 0.45 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---------------- bigger intercooler cools the air
    if between(t, a('so you add') - 0.1, a('usually') - 0.1):
        stage_key(L, t, 2, a('Stage 2 takes') - 5, size=56)
        big = t > a('bigger intercooler') - 0.05
        ic = part('INTERCOOLER_BIG' if big else 'INTERCOOLER', w=760 if big else 600)
        tr = t - (a('bigger intercooler') - 0.05) if big else t - a('so you add') + 0.1
        appear(L, ic, 540, 540, tr, from_scale=0.6 if big else 0.3)
        d = ImageDraw.Draw(L)
        cooling = t > a('cool that') - 0.1
        for k in range(14):                              # air passes left -> right through the core
            q = (t * 0.7 + k / 14) % 1
            x = lerp(90, 990, q)
            y = 540 + 70 * math.sin(k * 1.7)
            col = HOT_AIR if (not cooling or x < 540) else mix(HOT_AIR, BLUE_AIR, clamp01((x - 540) / 200))
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=col, outline=INK, width=3)
        if cooling:
            thermometer(L, 950, 300, lerp(0.85, 0.3, ease_out(clamp01((t - a('cool that')) / 0.7))), h=200)
    # ---------------- better exhaust + a remap to match
    if between(t, a('usually') - 0.1, a('then Stage 3') - 0.1):
        stage_key(L, t, 2, a('Stage 2 takes') - 5, size=56)
        ex = part('EXHAUST', w=900)
        slide_in(L, ex, 540, 400, t - a('better exhaust') + 0.1, dx=900)
        if t > a('remap', 1) - 0.2:
            lap = part('LAPTOP', h=260)
            appear(L, lap, 260, 760, t - a('remap', 1) + 0.2)
            panel(L, t, 760, 760, (0.9, 0.85, 0.75), tr=t - a('remap', 1), hi=None)
    # ---------------- STAGE 3: serious
    if between(t, a('then Stage 3') - 0.1, a('the standard turbo') - 0.1):
        speed_lines(L, t, 380, GY - 30, 1.4)
        dyno(L, t, 'GOLFGTI', CX, GY - 60, SC, flame=1.6, smoke=True)
        stage_key(L, t, 3, a('then Stage 3') - 0.1, size=80)
        v = clamp01((t - a('serious') + 0.3) / 0.6)
        gauge(L, 900, 420, 95, 0.4 + 0.55 * ease_out(v) + 0.02 * math.sin(t * 50))
    # ---------------- standard turbo can't keep up -> bigger turbo
    if between(t, a('the standard turbo') - 0.1, a('add larger') - 0.1):
        stage_key(L, t, 3, a('then Stage 3') - 5, size=56)
        swap = a('bigger one') - 0.15
        if t < a('so you replace'):
            tb = part('TURBO', h=400)
            dx, dy = shake_xy(t, 6 if t > a('keep up') - 0.3 else 0)
            paste_clip(L, tb, int(540 - tb.width / 2 + dx), int(560 - tb.height / 2 + dy))
            if t > a('keep up') - 0.3:
                stress_marks(L, 540, 560, t, r=260)
                thermometer(L, 960, 560, 0.95, h=240)
        else:
            tb = part('TURBO', h=400)
            p = ease_in(clamp01((t - a('so you replace')) / 0.35))
            paste_clip(L, tb, int(540 - tb.width / 2 - p * 900), int(560 - tb.height / 2))
            if t > swap:
                big = part('TURBO_BIG', h=540)
                drop(L, big, 540, 560, t - swap, from_y=-300)
                if t > a('bigger one'):
                    ellipse_draw(L, 540, 560, 420, 310, t - a('bigger one'))
    # ---------------- larger injectors -> more fuel
    if between(t, a('add larger') - 0.1, a('and sometimes') - 0.1):
        stage_key(L, t, 3, a('then Stage 3') - 5, size=56)
        big = t > a('injectors') - 0.1
        inj = part('INJECTOR', h=520 if big else 300)
        appear(L, inj, 540, 520, t - (a('injectors') - 0.1 if big else a('add larger') - 0.1), from_scale=0.6 if big else 0.3)
        if t > a('deliver') - 0.1:
            d = ImageDraw.Draw(L)
            for k in range(16):
                q = (t * 2.2 + k / 16) % 1
                x, y = 430 - 120 * q + 30 * math.sin(k * 2.1), 790 + 180 * q
                d.ellipse((x - 9, y - 12, x + 9, y + 12), fill=FUEL, outline=INK, width=2)
    # ---------------- stronger internals
    if between(t, a('and sometimes') - 0.1, a("but here's") - 0.1):
        stage_key(L, t, 3, a('then Stage 3') - 5, size=56)
        box = engine(L, t, scale=0.75, cx=350, cy=600)
        if t > a('internal parts') - 0.15:
            it = part('INTERNALS', h=520)
            drop(L, it, 860, 570, t - a('internal parts') + 0.15, from_y=-300)
            if t > a('handle'):
                ellipse_draw(L, 860, 570, 190, 300, t - a('handle'))
    # ---------------- not official standards
    if between(t, a("but here's") - 0.1, a('every tuner') - 0.1):
        times = [a("but here's") - 0.05, a("but here's") + 0.1, a("but here's") + 0.25]
        for n in (1, 2, 3):
            tr = t - times[n - 1]
            if tr >= 0:
                k = keycap(f'STAGE {n}', STAGE_STYLE[n] if t > a('Stage 1', 3) + (n - 1) * 0.3 else 'ghost', 84)
                dx, dy = shake_xy(t, 5 if t > a('official') else 0, seed=n)
                appear(L, k, 540 + dx, 360 + (n - 1) * 190 + dy, tr)
        if t > a('official'):
            d = ImageDraw.Draw(L)
            p = ease_out(clamp01((t - a('official')) / 0.3))
            d.line([(250, 230), (250 + 580 * p, 230 + 520 * p)], fill=RED, width=18)
            d.line([(830, 230), (830 - 580 * p, 230 + 520 * p)], fill=RED, width=18)
    # ---------------- every tuner defines them differently
    if between(t, a('every tuner') - 0.1, a('and more power') - 0.1):
        tuner_rows(L, t, a('every tuner') - 0.1)
    # ---------------- more stress on the engine, clutch and gearbox
    if between(t, a('and more power') - 0.1, a('so a Golf') - 0.1):
        items = [('ENGINE', a('and more power') + 0.1, (270, 330), 420), ('CLUTCH', a('clutch'), (810, 340), 360), ('GEARBOX', a('gearbox'), (540, 760), 680)]
        for name, ta, (x, y), size in items:
            tr = t - ta + 0.1
            if tr < 0:
                continue
            im = part(name, w=size)
            dx, dy = shake_xy(t, 4 if tr > 0.3 else 0, seed=len(name))
            appear(L, im, x + dx, y + dy, tr)
            if tr > 0.3:
                stress_marks(L, x, y, t, r=size * 0.55, seed=len(name))
    # ---------------- Golf GTI 245 hp -> ~300 hp, outperforming a stock Golf R
    if between(t, a('so a Golf') - 0.1, a('sometimes even') - 0.1):
        speed_lines(L, t, 380, GY - 30, 0.8)
        dyno(L, t, 'GOLFGTI', CX, GY - 60, SC, flame=0.6 if t < a('can reach') else 1.3)
        if t > a('245') - 0.1:
            v = 245
            if t > a('can reach'):
                v = lerp(245, 300, ease_out(clamp01((t - a('can reach')) / 1.2)))
            power_counter(L, v, 540, 300, size=130, plus=t > a('or more'), col=YEL if v < 299 else (120, 230, 120))
    if between(t, a('sometimes even') - 0.1, a('and if you') - 0.05):
        power_bars(L, t, a('sometimes even') - 0.1, a('Golf R') - 0.2, a('outperforming'))
        power_counter(L, 300, 900, 180, size=70, plus=True, col=(120, 230, 120))
    # ---------------- end card
    if t >= a('and if you') - 0.05 and t < END - 0.25:
        end_card(L, t - a('and if you') + 0.05)
    return L


def end_card(L, tr):
    p = ease_back(clamp01(tr / 0.35))
    rows = [(1, ['LAPTOP', 'ECU']), (2, ['INTERCOOLER_BIG', 'EXHAUST']), (3, ['TURBO_BIG', 'INJECTOR', 'INTERNALS'])]
    card = Image.new('RGBA', (960, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((10, 16, 950, 756), radius=36, fill=(0, 0, 0, 70))
    d.rounded_rectangle((4, 4, 944, 744), radius=36, fill=(255, 255, 255), outline=INK, width=6)
    for i, (n, parts_) in enumerate(rows):
        y = 130 + i * 230
        k = keycap(f'STAGE {n}', STAGE_STYLE[n], 50)
        card.alpha_composite(k, (36, int(y - k.height / 2)))
        x = 330
        for name in parts_:
            im = part(name, h=150)
            if im.width > 230:
                im = part(name, w=230)
            card.alpha_composite(im, (int(x), int(y - im.height / 2)))
            x += im.width + 24
        if i < 2:
            d.line([(40, y + 115), (904, y + 115)], fill=(220, 222, 226), width=4)
    if p < 0.999:
        card = card.resize((max(1, int(card.width * (0.4 + 0.6 * p))), max(1, int(card.height * (0.4 + 0.6 * p)))), Image.BILINEAR)
    paste_clip(L, card, int(W / 2 - card.width / 2), int(520 - card.height / 2))


BG = None


def render(t, fi):
    global BG
    if BG is None:
        BG = make_background().convert('RGBA')
        SHAKES.clear()
        SHAKES.extend([(ph('Stage 3', 1), 0.4, 8), (ph('then Stage 3') - 0.1, 0.5, 8), (ph('knock') - 0.4, 0.5, 7), (ph('official'), 0.3, 6)])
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
