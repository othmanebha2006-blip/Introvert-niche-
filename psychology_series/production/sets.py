"""Static backgrounds, built to the measured reference look (analysis/05_sets_props.md, 06_floor_reflection_dof.md).

Rules: neutral near-black wall (brightest just above the floor), ONE warm-neutral light per table/set (#FFE3B8 cone at
~0.24 alpha, feathered), crisp flat lamp pool on the floor, set pieces flat/dark with a top-lit gradient + thin top rim,
NO outlines on set pieces, mid layer slightly soft (sigma 1.2), no bokeh, no perspective lines.
Everything is rendered once per set and cached as a float32 premultiplied BGRA array.
"""
import math, random
import numpy as np, cairo, cv2
from engine import *

FLOOR = 1390
LIGHT = '#FFE3B8'

# ---------------------------------------------------------------- helpers
def _arr(s): return surf_np(s).astype(np.float32).copy()
def _layer(): s = new_surface(); return s, cairo.Context(s)
def _soft(arr, sigma): return cv2.GaussianBlur(arr, (0, 0), sigma) if sigma > 0 else arr
def _over(dst, src):
    a = src[..., 3:4] / 255.0
    dst[..., :3] = src[..., :3] + dst[..., :3] * (1 - a); dst[..., 3:4] = src[..., 3:4] + dst[..., 3:4] * (1 - a)
    return dst
def _add(dst, src, k=1.0):
    dst[..., :3] += src[..., :3] * k; return dst

def lighten(h, k):
    c = hexc(h); return tuple(min(1, x + k) for x in c[:3])

def vol(ctx, rect, base, top_k=0.06, rim=True, r=0):
    """flat volume, top-lit: vertical gradient (top lighter) + thin lighter rim on the top edge."""
    x0, y0, w, h = rect
    rrect(ctx, x0, y0, w, h, r) if r else ctx.rectangle(x0, y0, w, h)
    g = cairo.LinearGradient(0, y0, 0, y0 + h)
    g.add_color_stop_rgb(0, *lighten(base, top_k)); g.add_color_stop_rgb(1, *hexc(base)[:3])
    ctx.set_source(g); ctx.fill()
    if rim:
        ctx.rectangle(x0 + max(2, r * 0.6), y0, w - 2 * max(2, r * 0.6), 2); ctx.set_source_rgb(*lighten(base, 0.05)); ctx.fill()

def base_wall(ctx, floor_y=FLOOR, cool=0.0):
    g = cairo.LinearGradient(0, 0, 0, floor_y)
    for st, col in ((0.0, '#030404'), (0.25, '#06070A'), (0.55, '#090A0E'), (0.93, '#0C0D12'), (1.0, '#0A0B0F')):
        c = hexc(col); g.add_color_stop_rgb(st, c[0], c[1], min(1, c[2] + cool))
    ctx.rectangle(0, 0, W, floor_y); ctx.set_source(g); ctx.fill()
    g = cairo.LinearGradient(0, floor_y, 0, H)
    g.add_color_stop_rgb(0, 10 / 255, 11 / 255, 14 / 255); g.add_color_stop_rgb(1, 4 / 255, 4 / 255, 6 / 255)
    ctx.rectangle(0, floor_y, W, H - floor_y); ctx.set_source(g); ctx.fill()
    # baseboard + 2 highlight lines (the only floor detail in the reference)
    ctx.rectangle(0, floor_y - 28, W, 26); ctx.set_source_rgb(13 / 255, 14 / 255, 18 / 255); ctx.fill()
    for yy in (floor_y - 30, floor_y - 2):
        ctx.rectangle(0, yy, W, 2); ctx.set_source_rgb(23 / 255, 24 / 255, 29 / 255); ctx.fill()

def cone_layer(x, y_shade, half_top=50, half_floor=320, a=0.24, floor_y=FLOOR, col=LIGHT, sigma=20):
    s, c = _layer(); cc = hexc(col)
    c.move_to(x - half_top, y_shade + 10); c.line_to(x + half_top, y_shade + 10)
    c.line_to(x + half_floor, floor_y); c.line_to(x - half_floor, floor_y); c.close_path()
    g = cairo.LinearGradient(0, y_shade, 0, floor_y)
    g.add_color_stop_rgba(0, *cc[:3], a * 1.05); g.add_color_stop_rgba(1, *cc[:3], a * 0.90)
    c.set_source(g); c.fill()
    g = cairo.RadialGradient(x, y_shade + 30, 0, x, y_shade + 30, 150)   # hot spot under the shade
    g.add_color_stop_rgba(0, *cc[:3], 0.30); g.add_color_stop_rgba(1, *cc[:3], 0)
    c.set_source(g); c.arc(x, y_shade + 30, 150, 0, 7); c.fill()
    arr = _soft(_arr(s), sigma)
    arr[floor_y + 2:] = 0          # the cone stops at the floor line
    return arr

def wall_wash(x, y, r, a=0.10, col=LIGHT):
    s, c = _layer(); cc = hexc(col)
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *cc[:3], a); g.add_color_stop_rgba(1, *cc[:3], 0)
    c.set_source(g); c.arc(x, y, r, 0, 7); c.fill(); return _arr(s)

def floor_pool(img, cx, floor_y=FLOOR, w=700, add=(25, 33, 40), band=True):
    """crisp flat ellipse pool right under the seam (BGR additive) + warm band under the seam."""
    h = 0.16 * w; cy = floor_y + 4 + h / 2
    yy, xx = np.ogrid[:H, :W]
    r = np.sqrt(((xx - cx) / (w / 2)) ** 2 + ((yy - cy) / (h / 2)) ** 2)
    m = np.clip((1.0 - r) * (w / 2) / 11.0 + 0.5, 0, 1).astype(np.float32)
    m[:floor_y + 2] = 0
    m = cv2.GaussianBlur(m, (0, 0), 3)
    img[..., :3] += m[..., None] * np.float32(add) * 0.8
    if band:
        yb = np.arange(H, dtype=np.float32)[:, None]
        bm = np.clip(1 - (yb - floor_y) / 52.0, 0, 1) * (yb >= floor_y)
        xm = np.clip(1 - np.abs(np.arange(W, dtype=np.float32)[None, :] - cx) / (w * 0.62), 0, 1) ** 0.8
        img[..., :3] += (bm * xm)[..., None] * np.float32((20, 27, 32))
    return img

def pendant(ctx, x, y_shade, cord_top=0):
    ctx.move_to(x, cord_top); ctx.line_to(x, y_shade - 24); ctx.set_source_rgb(*hexc('#2E2E33')[:3]); ctx.set_line_width(2); ctx.stroke()
    ctx.move_to(x - 27, y_shade - 24); ctx.line_to(x + 27, y_shade - 24); ctx.line_to(x + 48, y_shade); ctx.line_to(x - 48, y_shade); ctx.close_path()
    g = cairo.LinearGradient(0, y_shade - 24, 0, y_shade); g.add_color_stop_rgb(0, *hexc('#3F3A37')[:3]); g.add_color_stop_rgb(1, *hexc('#645749')[:3])
    ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.translate(x, y_shade + 1); ctx.scale(1, 0.14); ctx.arc(0, 0, 46, 0, 7); ctx.restore()
    ctx.set_source_rgb(*hexc('#FFEFD4')[:3]); ctx.fill()

def pendant_glow(x, y_shade):
    s, c = _layer(); g = cairo.RadialGradient(x, y_shade + 4, 0, x, y_shade + 4, 70)
    g.add_color_stop_rgba(0, 1, 0.92, 0.8, 0.55); g.add_color_stop_rgba(0.4, 1, 0.9, 0.75, 0.18); g.add_color_stop_rgba(1, 1, 0.9, 0.75, 0)
    c.set_source(g); c.arc(x, y_shade + 4, 70, 0, 7); c.fill(); return _soft(_arr(s), 6)

def night_window(ctx, x, y, w, h, seed=3, moon=None):
    rng = random.Random(seed)
    ctx.rectangle(x, y, w, h); ctx.set_source_rgb(*hexc('#070B13')[:3]); ctx.fill()
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    for i in range(14):   # stars
        ctx.arc(x + rng.uniform(0, w), y + rng.uniform(0, h * 0.5), rng.uniform(1.0, 1.8), 0, 7)
        ctx.set_source_rgba(0.6, 0.63, 0.67, rng.uniform(0.4, 0.8)); ctx.fill()
    if moon:
        mx, my = moon
        ctx.arc(mx, my, 62, 0, 7); ctx.set_source_rgb(*hexc('#121318')[:3]); ctx.fill()
        ctx.arc(mx, my, 46, 0, 7); ctx.set_source_rgb(*hexc('#E9ECF2')[:3]); ctx.fill()
        ctx.arc(mx + 20, my - 12, 42, 0, 7); ctx.set_source_rgb(*hexc('#070B13')[:3]); ctx.fill()
    bx = x - 30
    while bx < x + w:   # skyline blocks (+4 L) with sparse tan windows
        bw = rng.uniform(60, 130); bh = rng.uniform(110, h * 0.62)
        ctx.rectangle(bx, y + h - bh, bw, bh); ctx.set_source_rgb(*hexc('#0D0F17')[:3]); ctx.fill()
        for k in range(int((bh - 20) / 30)):
            for m in range(int((bw - 10) / 22)):
                if rng.random() < 0.15:
                    ctx.rectangle(bx + 8 + m * 22, y + h - bh + 14 + k * 30, 11, 17)
                    ctx.set_source_rgba(*hexc(rng.choice(['#8A7656', '#7E674F']))[:3], 0.85); ctx.fill()
        bx += bw + rng.uniform(4, 20)
    ctx.restore()
    ctx.set_source_rgb(*hexc('#16171C')[:3])
    ctx.set_line_width(20); ctx.rectangle(x - 10, y - 10, w + 20, h + 20); ctx.stroke()
    ctx.set_line_width(14); ctx.move_to(x + w / 2, y); ctx.line_to(x + w / 2, y + h); ctx.stroke()
    ctx.move_to(x, y + h * 0.45); ctx.line_to(x + w, y + h * 0.45); ctx.stroke()
    vol(ctx, (x - 30, y + h + 10, w + 60, 20), '#1A1A1E')

def string_lights(ctx, glow_ctx, x0, x1, y, sag=30, n=7, unlit=(), r=11):
    ctx.move_to(x0, y)
    for i in range(41):
        u = i / 40; ctx.line_to(lerp(x0, x1, u), y + sag * 4 * u * (1 - u))
    ctx.set_source_rgb(*hexc('#1A191D')[:3]); ctx.set_line_width(2); ctx.stroke()
    for i in range(n):
        u = (i + 0.5) / n; xx = lerp(x0, x1, u); yy = y + sag * 4 * u * (1 - u)
        ctx.rectangle(xx - 1, yy, 2, 12); ctx.set_source_rgb(*hexc('#1A191D')[:3]); ctx.fill()
        rrect(ctx, xx - 4, yy + 10, 8, 6, 2); ctx.fill()
        if i in unlit:
            ctx.arc(xx, yy + 16 + r, r, 0, 7); ctx.set_source_rgb(*hexc('#17181D')[:3]); ctx.fill()
        else:
            ctx.arc(xx, yy + 16 + r, r, 0, 7); ctx.set_source_rgb(*hexc('#FFEBC1')[:3]); ctx.fill()
            g = cairo.RadialGradient(xx, yy + 16 + r, 0, xx, yy + 16 + r, r * 4)
            g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.45); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
            glow_ctx.set_source(g); glow_ctx.arc(xx, yy + 16 + r, r * 4, 0, 7); glow_ctx.fill()

def dado(ctx, y=830):
    ctx.rectangle(0, y, W, 3); ctx.set_source_rgb(*hexc('#101114')[:3]); ctx.fill()

def _finish(far, mid, adds, pools):
    img = far
    if mid is not None: img = _over(img, _soft(mid, 1.2))
    for a in adds: img = _add(img, a)
    for p in pools: floor_pool(img, **p)
    img[..., 3] = 255
    return img

# ---------------------------------------------------------------- sets
def cafe_bg(lights=1.0):
    """night café, two tables: window centred behind, a pendant over each table, string lights across the top."""
    sb, cb = _layer(); base_wall(cb); dado(cb, 860)
    far = _arr(sb)
    sm, cm = _layer()
    night_window(cm, 360, 470, 360, 330, seed=4, moon=(640, 540))
    vol(cm, (990, FLOOR - 430, 160, 430), '#121318')       # dark door at the right edge
    sg, cg = _layer()
    string_lights(cm, cg, -40, 1120, 250, sag=40, n=9, unlit=(2, 7), r=9)
    for x in (300, 790): pendant(cm, x, 760)
    mid = _arr(sm)
    adds = [_soft(_arr(sg), 4) * lights]
    for x in (300, 790):
        adds.append(cone_layer(x, 760, 46, 300, 0.22 * lights))
        adds.append(pendant_glow(x, 760) * lights)
    return _finish(far, mid, adds, [dict(cx=300, w=620), dict(cx=790, w=620)] if lights > 0.3 else [])

def void_bg(spot_x=540, y_shade=665, a=0.24, wash=False):
    sb, cb = _layer(); base_wall(cb); dado(cb, 830)
    far = _arr(sb)
    sm, cm = _layer()
    if spot_x is not None: pendant(cm, spot_x, y_shade)
    mid = _arr(sm)
    adds = []
    if spot_x is not None: adds += [cone_layer(spot_x, y_shade, 50, 320, a), pendant_glow(spot_x, y_shade)]
    if wash: adds.append(wall_wash(540, 1000, 700, 0.06))
    return _finish(far, mid, adds, [dict(cx=spot_x, w=680)] if spot_x is not None else [])

def dark_bg(spot_x=None, spot_a=1.0, tint=None):
    if spot_x is None: return void_bg(None, wash=True)
    return void_bg(spot_x, 665, 0.24 * spot_a)
