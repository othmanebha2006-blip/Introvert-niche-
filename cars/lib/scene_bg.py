"""Scene background required by the user (2026-12-11) for every car video from now on:
pale warm-grey paper, faded blue-grey mountains, dark asphalt road with white dashes (reference: IMG_2386).
Colours sampled from the user's reference image. Mountains drift slowly (parallax), dashes scroll fast,
so the scene never looks parked.

draw_background(ctx, t, W, H, road_y)   whole frame: paper colour + mountains + road
    road_y = y where the tyres touch the road (top edge of the asphalt band)
"""
import math, random
import cairo

PAPER = (230 / 255, 230 / 255, 227 / 255)   # user 2026-12-14: light grey #E6E6E3 (IMG_2548), hook + scene
MTN_BACK = (206 / 255, 215 / 255, 224 / 255)
MTN_FRONT = (187 / 255, 196 / 255, 210 / 255)
MTN_FOOT = (176 / 255, 184 / 255, 197 / 255)
ASPHALT = (89 / 255, 94 / 255, 98 / 255)
DASH = (241 / 255, 239 / 255, 242 / 255)
ROAD_H = 64


def _ridge(seed, period, n, hmin, hmax):
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        x = period * i / n + rnd.uniform(-period / n * 0.25, period / n * 0.25)
        pts.append((x, rnd.uniform(hmin, hmax), rnd.uniform(0.75, 1.3)))
    return pts


_BACK = _ridge(11, 1600, 6, 150, 260)
_FRONT = _ridge(23, 1300, 5, 90, 175)


def _mountains(ctx, peaks, period, offset, base_y, W, color):
    ctx.set_source_rgb(*color)
    k0 = int(math.floor(offset / period)) - 1
    for k in range(k0, k0 + int(W / period) + 3):
        for x, h, w in peaks:
            px = x + k * period - offset
            half = h * 1.35 * w
            if px + half < -10 or px - half > W + 10: continue
            ctx.move_to(px - half, base_y); ctx.line_to(px, base_y - h); ctx.line_to(px + half, base_y); ctx.close_path()
    ctx.fill()


def draw_background(ctx, t, W, H, road_y, mountains=True, road=True, alpha=1.0):
    ctx.set_source_rgb(*PAPER); ctx.paint()
    if mountains:
        ctx.push_group()
        _mountains(ctx, _BACK, 1600, t * 25, road_y, W, MTN_BACK)
        _mountains(ctx, _FRONT, 1300, t * 55, road_y, W, MTN_FRONT)
        # soft foot band where the mountains meet the road
        g = cairo.LinearGradient(0, road_y - 90, 0, road_y)
        g.add_color_stop_rgba(0, *MTN_FOOT, 0); g.add_color_stop_rgba(1, *MTN_FOOT, 0.9)
        ctx.set_source(g); ctx.rectangle(0, road_y - 90, W, 90); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    if road:
        ctx.set_source_rgba(*ASPHALT, alpha); ctx.rectangle(0, road_y, W, ROAD_H); ctx.fill()
        off = (t * 1100) % 150
        ctx.set_source_rgba(*DASH, alpha)
        for i in range(-1, int(W / 150) + 2):
            ctx.rectangle(i * 150 - off, road_y + ROAD_H / 2 - 4, 76, 8); ctx.fill()


def speed_lines(ctx, t, x0, y0, w, h, alpha=1.0, seed=7):
    """long thin grey lines streaming past the car (behind it and above the roof), like the reference"""
    rnd = random.Random(seed)
    ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.set_line_width(5)
    for i in range(6):
        yy = y0 + h * rnd.uniform(-0.12, 0.7)
        L = rnd.uniform(160, 300); sp = rnd.uniform(700, 1100); ph = rnd.uniform(0, 1400)
        xs = (x0 + w + 300) - ((t * sp + ph) % (w + 900))
        ctx.set_source_rgba(0.58, 0.6, 0.64, 0.7 * alpha)
        ctx.move_to(xs, yy); ctx.line_to(xs + L, yy); ctx.stroke()
