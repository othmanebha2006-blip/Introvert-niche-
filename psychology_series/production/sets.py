"""Static backgrounds (rendered once per scene, cached as float BGRA arrays)."""
import math, random
import numpy as np, cairo, cv2
from engine import *

FLOOR = 1340

def _bg_base(ctx, top='#0E1328', bot='#1A2244', floor_y=FLOOR):
    g = cairo.LinearGradient(0, 0, 0, floor_y)
    g.add_color_stop_rgb(0, *hexc(top)[:3]); g.add_color_stop_rgb(1, *hexc(bot)[:3])
    ctx.rectangle(0, 0, W, floor_y); ctx.set_source(g); ctx.fill()
    g = cairo.LinearGradient(0, floor_y, 0, H)
    g.add_color_stop_rgb(0, *hexc('#141A33')[:3]); g.add_color_stop_rgb(1, *hexc('#05070F')[:3])
    ctx.rectangle(0, floor_y, W, H - floor_y); ctx.set_source(g); ctx.fill()
    # glossy floor seam + perspective lines
    ctx.rectangle(0, floor_y - 3, W, 6); ctx.set_source_rgba(*hexc('#2A3460')[:3], 1); ctx.fill()
    for i in range(-8, 9):
        ctx.move_to(W / 2 + i * 70, floor_y); ctx.line_to(W / 2 + i * 260, H)
        ctx.set_source_rgba(1, 1, 1, 0.025); ctx.set_line_width(2); ctx.stroke()

def lamp_cone(ctx, x, y_lamp, floor_y=FLOOR, width=300, a=1.0, color=AMBER):
    c = hexc(color)
    ctx.move_to(x - 26, y_lamp + 18); ctx.line_to(x + 26, y_lamp + 18); ctx.line_to(x + width, floor_y + 60); ctx.line_to(x - width, floor_y + 60); ctx.close_path()
    g = cairo.LinearGradient(0, y_lamp, 0, floor_y + 60)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.22 * a); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0.02 * a)
    ctx.set_source(g); ctx.fill()
    # pool on floor
    ctx.save(); ctx.translate(x, floor_y + 18); ctx.scale(1, 0.13)
    gg = cairo.RadialGradient(0, 0, 0, 0, 0, width * 1.05)
    gg.add_color_stop_rgba(0, c[0], c[1], c[2], 0.30 * a); gg.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.arc(0, 0, width * 1.05, 0, 7); ctx.set_source(gg); ctx.fill(); ctx.restore()

def pendant(ctx, x, y, a=1.0):
    ctx.move_to(x, 0); ctx.line_to(x, y); ctx.set_source_rgba(0.5, 0.55, 0.7, 0.5); ctx.set_line_width(2); ctx.stroke()
    ctx.move_to(x - 34, y + 20); ctx.curve_to(x - 30, y - 6, x + 30, y - 6, x + 34, y + 20); ctx.close_path()
    ctx.set_source_rgb(*hexc('#2B3256')[:3]); ctx.fill()
    ctx.save(); ctx.translate(x, y + 20); ctx.scale(1, 0.3); ctx.arc(0, 0, 32, 0, 7); ctx.restore()
    ctx.set_source_rgba(*hexc('#FFE2B0')[:3], a); ctx.fill()

def bokeh_window(ctx, x, y, w, h, seed=3):
    rng = random.Random(seed)
    rrect(ctx, x - 10, y - 10, w + 20, h + 20, 10); ctx.set_source_rgb(*hexc('#2A2F4F')[:3]); ctx.fill()
    ctx.rectangle(x, y, w, h)
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *hexc('#0B1030')[:3]); g.add_color_stop_rgb(1, *hexc('#23295A')[:3])
    ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    for i in range(14):  # skyline
        bx = x + rng.uniform(-20, w); bw = rng.uniform(40, 90); bh = rng.uniform(80, h * 0.75)
        ctx.rectangle(bx, y + h - bh, bw, bh); ctx.set_source_rgb(*hexc('#141A3C')[:3]); ctx.fill()
        for k in range(int(bh / 26)):
            for m in range(int(bw / 22)):
                if rng.random() < 0.32:
                    ctx.rectangle(bx + 7 + m * 22, y + h - bh + 10 + k * 26, 8, 10); ctx.set_source_rgba(*hexc('#FFCF7A')[:3], rng.uniform(0.3, 0.8)); ctx.fill()
    for i in range(16):
        cx, cy, r = x + rng.uniform(0, w), y + rng.uniform(0, h), rng.uniform(8, 26)
        glow_dot(ctx, cx, cy, r * 2.2, rng.choice([AMBER, '#FF8F6B', SKY]), rng.uniform(0.4, 0.9))
    ctx.restore()
    ctx.set_source_rgb(*hexc('#2A2F4F')[:3]); ctx.set_line_width(8)
    ctx.move_to(x + w / 2, y); ctx.line_to(x + w / 2, y + h); ctx.stroke()

def plant(ctx, x, floor_y, s=1.0):
    rrect(ctx, x - 30 * s, floor_y - 70 * s, 60 * s, 70 * s, 10 * s); ctx.set_source_rgb(*hexc('#3A3352')[:3]); ctx.fill()
    for i, a in enumerate([-50, -25, -5, 18, 40, 62, -70]):
        ctx.save(); ctx.translate(x, floor_y - 68 * s); ctx.rotate(math.radians(a))
        ctx.move_to(0, 0); ctx.curve_to(-18 * s, -50 * s, -8 * s, -110 * s, 0, -130 * s * (0.8 + 0.1 * (i % 3)))
        ctx.curve_to(10 * s, -100 * s, 18 * s, -50 * s, 0, 0); ctx.set_source_rgb(*hexc('#1E4A45' if i % 2 else '#2A6158')[:3]); ctx.fill(); ctx.restore()

def shelf(ctx, x, y, w):
    ctx.rectangle(x, y, w, 10); ctx.set_source_rgb(*hexc('#5A3E2B')[:3]); ctx.fill()
    for i in range(int(w / 70)):
        cup(ctx, x + 35 + i * 70, y - 14, 0.9)

def cafe_bg(lights=1.0):
    s = new_surface(); ctx = cairo.Context(s)
    _bg_base(ctx, '#0C1126', '#1C2547')
    # wainscot
    ctx.rectangle(0, FLOOR - 240, W, 240); ctx.set_source_rgba(*hexc('#161D3B')[:3], 1); ctx.fill()
    for i in range(0, W, 90):
        rrect(ctx, i + 12, FLOOR - 222, 66, 196, 6); ctx.set_source_rgba(1, 1, 1, 0.035); ctx.set_line_width(2); ctx.stroke()
    ctx.rectangle(0, FLOOR - 246, W, 8); ctx.set_source_rgb(*hexc('#2B3360')[:3]); ctx.fill()
    bokeh_window(ctx, 330, 560, 420, 380)
    shelf(ctx, 60, 520, 210); shelf(ctx, 810, 520, 210)
    # neon sign (ours): "open late" in amber script-ish
    for x in (260, 820):
        lamp_cone(ctx, x, 300, a=lights); pendant(ctx, x, 300, lights)
        glow_dot(ctx, x, 322, 120, '#FFD08A', lights)
    plant(ctx, 50, FLOOR, 1.1); plant(ctx, 1035, FLOOR, 1.0)
    return surf_np(s).astype(np.float32).copy()

def dark_bg(spot_x=None, spot_a=1.0, tint=('#090C18', '#121833')):
    s = new_surface(); ctx = cairo.Context(s)
    _bg_base(ctx, *tint)
    if spot_x is not None:
        lamp_cone(ctx, spot_x, 250, width=260, a=spot_a, color='#FFE6BF'); pendant(ctx, spot_x, 250)
    return surf_np(s).astype(np.float32).copy()
