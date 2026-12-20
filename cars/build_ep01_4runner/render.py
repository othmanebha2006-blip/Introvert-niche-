"""Build series ep01: $12,000 Toyota 4Runner trail rig - Format A, built per cars/VIDEO_ENGINE_SPEC.md.
python3 render.py test t1 t2 ...   -> work/test_<t>.png stills
python3 render.py chunk i n        -> work/chunk_<i>.mp4 (frames i::n split in contiguous ranges)
python3 render.py sfx              -> work/sfx.wav"""
import sys, os, json, math, re, subprocess, random
import numpy as np, cairo
from PIL import Image

W, H, FPS = 1080, 1920, 60
WORDS = json.load(open("work/words.json"))
TM = json.load(open("work/timemap.json"))
WHEELS = json.load(open("imgs/wheels.json"))
VOICE_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  "work/voice_clear.wav"], capture_output=True, text=True).stdout)
T_END = VOICE_LEN + 0.35
NFR = int(T_END * FPS)
FONT = "Montserrat Black"
ROAD_Y = 905                     # tyre contact line
PPM = 0.18                       # px per mm (Durango 5110 mm -> 920 px; spec: longest car <= 920 px)
YELLOW = (0xF6 / 255, 0xE8 / 255, 0x24 / 255)

RED, BLUE, GOLD, DARK, GREEN = (0.86, 0.16, 0.16), (0.15, 0.42, 0.88), (0.93, 0.66, 0.08), (0.2, 0.21, 0.24), (0.15, 0.62, 0.3)
ORANGE, PURPLE, TEAL, NAVY, TAN = (0.95, 0.45, 0.1), (0.52, 0.3, 0.8), (0.05, 0.6, 0.62), (0.12, 0.2, 0.45), (0.72, 0.55, 0.32)


def norm(t): return re.sub(r"[^a-z0-9]", "", t.lower())


NW = [norm(w["w"]) for w in WORDS]


def at(phrase, occ=1, word=0):
    p = [norm(x) for x in phrase.split()]
    n = 0
    for i in range(len(NW) - len(p) + 1):
        if NW[i:i + len(p)] == p:
            n += 1
            if n == occ: return WORDS[i + word]["s"]
    raise KeyError(f"{phrase} #{occ}")


def end_of(phrase, occ=1):
    p = [norm(x) for x in phrase.split()]
    n = 0
    for i in range(len(NW) - len(p) + 1):
        if NW[i:i + len(p)] == p:
            n += 1
            if n == occ: return WORDS[i + len(p) - 1]["e"]
    raise KeyError(phrase)


# ------------------------------------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def ei(x): x = clamp(x); return x ** 3


def pop_scale(dt, dur=0.18):
    if dt < 0: return 0
    x = max(dt / dur, 0.02)
    if x >= 1: return 1
    return 1.15 * eo(x / 0.6) if x < 0.6 else 1.15 - 0.15 * eo((x - 0.6) / 0.4)


# ------------------------------------------------------------------------------------------------ text
def text_path(ctx, s, size, track=-0.055):
    ctx.select_font_face(FONT); ctx.set_font_size(size)
    x = 0
    for ch in s:
        ctx.move_to(x, 0); ctx.text_path(ch)
        x += ctx.text_extents(ch).x_advance + (track * size if ch != " " else 0.06 * size)
    return x - track * size


def text_width(ctx, s, size, track=-0.055):
    ctx.select_font_face(FONT); ctx.set_font_size(size)
    return sum(ctx.text_extents(ch).x_advance + (track * size if ch != " " else 0.06 * size) for ch in s) - track * size


def caption_text(ctx, s, cx, cy, size=76, fill=YELLOW):
    wdt = text_width(ctx, s, size)
    if wdt > 940: size *= 940 / wdt; wdt = 940
    x0, y0 = cx - wdt / 2, cy + size * 0.36
    for dx, dy, col, stroke in ((size * 0.075, size * 0.075, (0, 0, 0), True), (0, 0, None, True)):
        ctx.save(); ctx.translate(x0 + dx, y0 + dy); ctx.new_path(); text_path(ctx, s, size)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(size * 0.2)
        ctx.set_source_rgb(0, 0, 0); ctx.stroke_preserve()
        ctx.set_source_rgb(*(fill if col is None else col)); ctx.fill(); ctx.restore()


# ------------------------------------------------------------------------------------------------ keys
def key_size(ctx, text, size):
    tw = text_width(ctx, text, size, -0.03)
    return tw + size * 0.9, size * 1.45


def draw_key(ctx, text, color, cx, cy, size, scale=1.0, alpha=1.0):
    if scale <= 0.01: return
    w, h = key_size(ctx, text, size)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(scale, scale)
    r = h * 0.24; lip = h * 0.11
    def rr(x, y, ww, hh, rad):
        ctx.new_sub_path()
        ctx.arc(x + ww - rad, y + rad, rad, -math.pi / 2, 0); ctx.arc(x + ww - rad, y + hh - rad, rad, 0, math.pi / 2)
        ctx.arc(x + rad, y + hh - rad, rad, math.pi / 2, math.pi); ctx.arc(x + rad, y + rad, rad, math.pi, 1.5 * math.pi)
        ctx.close_path()
    # shadow
    rr(-w / 2 + 6, -h / 2 + 10, w, h + lip, r); ctx.set_source_rgba(0, 0, 0, 0.18 * alpha); ctx.fill()
    # body with darker lip
    rr(-w / 2, -h / 2, w, h + lip, r)
    ctx.set_source_rgba(*[c * 0.62 for c in color], alpha); ctx.fill_preserve()
    ctx.set_line_width(max(5, size * 0.13)); ctx.set_source_rgba(0, 0, 0, alpha); ctx.stroke()
    rr(-w / 2 + 3, -h / 2 + 3, w - 6, h - 4, r * 0.85)
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2)
    g.add_color_stop_rgba(0, *[min(1, c * 1.18 + 0.06) for c in color], alpha); g.add_color_stop_rgba(1, *color, alpha)
    ctx.set_source(g); ctx.fill()
    # gloss
    rr(-w / 2 + h * 0.18, -h / 2 + h * 0.1, w - h * 0.36, h * 0.18, h * 0.09)
    ctx.set_source_rgba(1, 1, 1, 0.22 * alpha); ctx.fill()
    tw = text_width(ctx, text, size, -0.03)
    ctx.save(); ctx.translate(-tw / 2, size * 0.36); ctx.new_path(); text_path(ctx, text, size, -0.03)
    ctx.set_line_width(size * 0.12); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgba(0, 0, 0, 0.55 * alpha)
    ctx.stroke_preserve(); ctx.set_source_rgba(1, 1, 1, alpha); ctx.fill(); ctx.restore()
    ctx.restore()


def hand_circle(ctx, cx, cy, rx, ry, p, seed=1):
    """yellow hand-drawn circle, drawn progressively (p 0..1)"""
    if p <= 0: return
    rnd = random.Random(seed)
    turns = 1.12 * eo(p)
    a0 = -2.4 + rnd.uniform(-0.3, 0.3)
    n = max(2, int(90 * turns))
    pts = []
    for i in range(n + 1):
        a = a0 + 2 * math.pi * turns * i / n
        k = 1 + 0.05 * math.sin(3 * a + seed) + 0.03 * (i / n)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    for wdt, col in ((15, (0, 0, 0)), (9, YELLOW)):
        ctx.new_path(); ctx.move_to(*pts[0])
        for q in pts[1:]: ctx.line_to(*q)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(wdt); ctx.set_source_rgb(*col); ctx.stroke()


# ------------------------------------------------------------------------------------------------ cars
CAR_W = 860                      # the one car of the episode, at most ~920 px wide (phone UI)
STAGES = ["4runner_stock", "4runner_lift", "4runner_tires", "4runner_armor", "4runner_final"]
_CAR = {}


def to_surface(rgba):
    a = rgba[..., 3:4].astype(np.float32) / 255
    pre = (rgba[..., :3].astype(np.float32) * a + 0.5).astype(np.uint8)
    h, w = rgba.shape[:2]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    buf = np.ndarray((h, s.get_stride() // 4, 4), np.uint8, s.get_data())
    buf[:, :w] = np.dstack([pre[..., 2], pre[..., 1], pre[..., 0], rgba[..., 3]])
    s.mark_dirty()
    return s


def _mask_surface(mask, col=(1, 0.92, 0.15)):
    h, w = mask.shape
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = int(col[0] * 255), int(col[1] * 255), int(col[2] * 255)
    rgba[..., 3] = (mask * 255).astype(np.uint8)
    return to_surface(rgba)


def car(name):
    """stage image scaled to CAR_W: 'full' surface (wheels on), 'body' surface (tyres cut out, wheel wells dark),
    wheels [(cx, cy, R_tyre, rim)] in scaled px, bottom = tyre contact row"""
    if name not in _CAR:
        im = Image.open(f"imgs/{name}.png")
        k = CAR_W / im.width
        sm = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        a = np.asarray(sm).copy()
        alpha = a[..., 3]
        bottom = int(np.where(alpha.max(1) > 60)[0].max()) + 1
        wh = []
        for w in WHEELS[name]:
            cx, cy = w[0] * k, w[1] * k
            wh.append((cx, cy, bottom - cy, w[3] * 0.97 * k))
        body = a.copy()
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        for cx, cy, R, _ in wh:
            hole = (xx - cx) ** 2 + (yy - cy) ** 2 <= (R + 2) ** 2
            body[hole & (alpha > 20) & (yy < cy - 0.1 * R), :3] = (20, 20, 22)     # wheel well: dark inside the arch
            body[hole & (yy >= cy - 0.1 * R)] = 0                                  # lower tyre half: gone (wheels drawn apart)
        nof = body.copy()
        cx1, cy1, R1, _ = wh[1]
        nof[((xx - cx1) ** 2 + (yy - cy1) ** 2 <= (R1 + 2) ** 2) & (yy > cy1 - R1 * 0.55)] = 0     # front wheel gone: no dark disc
        _CAR[name] = dict(s=to_surface(a), body=to_surface(body), nofront=to_surface(nof), w=sm.width, h=sm.height, k=k, wheels=wh, bottom=bottom, arr=a)
    return _CAR[name]


def part_masks():
    """yellow glow masks of the parts each stage adds (difference to the stage before), split into zones"""
    out = {}
    A = car("4runner_tires")["arr"].astype(int); B = car("4runner_armor")["arr"].astype(int); C = car("4runner_final")["arr"].astype(int)
    from scipy import ndimage as nd
    def diff(p, q):
        d = (np.abs(p[..., :3] - q[..., :3]).max(2) > 60) & (q[..., 3] > 100)
        d = nd.binary_opening(d, iterations=2)
        return nd.binary_dilation(d, iterations=2)
    d = diff(A, B); h, w = d.shape
    xs = np.arange(w)[None, :]; ys = np.arange(h)[:, None]
    # keep the tyres out (they did not change on purpose)
    for cx, cy, R, _ in car("4runner_armor")["wheels"]:
        d &= ~(((xs - cx) ** 2 + (ys - cy) ** 2) <= (R + 3) ** 2)
    out["rear"] = d & (xs < 0.2 * w)
    out["slider"] = d & (xs >= 0.2 * w) & (xs < 0.8 * w) & (ys > 0.6 * h)
    out["front"] = d & (xs >= 0.8 * w)
    out["rack"] = diff(B, C) & (ys < 0.25 * h)
    return {k: _mask_surface(v.astype(np.float32)) for k, v in out.items()}


_MASKS = {}


def masks():
    if not _MASKS: _MASKS.update(part_masks())
    return _MASKS


def draw_build(ctx, name, cx, t, lift=0.0, ground=None, glow_parts=(), wheel_gone=0.0, extra=None):
    """the build: body (lifted by `lift` px) over separately drawn, spinning wheels.
    ground: optional (dy_rear, dy_front) for the hook bumps. wheel_gone: 0..1 front wheel rolls away."""
    c = car(name)
    x0 = round(cx - c["w"] / 2)
    base = ROAD_Y + 4 - c["bottom"]                     # canvas top so the tyres touch the road
    # ground shadow
    ctx.save(); ctx.translate(cx, ROAD_Y + 2); ctx.scale(c["w"] * 0.52, 16)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, 0.28); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ctx.save()
    if ground:                                          # rigid car pitched over the bumps
        (wr, wf) = c["wheels"][0][0], c["wheels"][1][0]
        dr, df = ground
        ctx.translate(0, -(dr + df) / 2)
        ang = math.atan2(dr - df, wf - wr)
        ctx.translate(cx, ROAD_Y); ctx.rotate(ang); ctx.translate(-cx, -ROAD_Y)
    # body (front drops when the front wheel leaves)
    ctx.save()
    if wheel_gone > 0:
        rx, ry = x0 + c["wheels"][0][0], ROAD_Y
        ctx.translate(rx, ry); ctx.rotate(0.07 * eo(wheel_gone * 2.5)); ctx.translate(-rx, -ry)
    ctx.set_source_surface(c["nofront" if wheel_gone > 0 else "body"], x0, base - lift); ctx.paint()
    for zone, a in glow_parts:
        if a > 0:
            ctx.set_source_surface(masks()[zone], x0, base - lift); ctx.paint_with_alpha(a)
    if extra: extra(ctx, x0, base - lift, c)
    ctx.restore()
    # wheels
    ang = t * 9.0
    for k, (wx, wy, R, rim) in enumerate(c["wheels"]):
        X, Y = x0 + wx, base + wy
        dx = 0
        if k == 1 and wheel_gone > 0:
            dx = 900 * ei(wheel_gone) + 60 * wheel_gone
            ang2 = ang + dx / R
        else:
            ang2 = ang
        for j, (da, al) in enumerate(((0, 1.0), (-0.12, 0.35), (-0.24, 0.18))):
            ctx.save(); ctx.translate(dx, 0); ctx.new_path(); ctx.arc(X, Y, R, 0, 2 * math.pi); ctx.clip()
            ctx.translate(X, Y); ctx.rotate(ang2 + da); ctx.translate(-X, -Y)
            ctx.set_source_surface(c["s"], x0, base); ctx.paint_with_alpha(al); ctx.restore()
    ctx.restore()
    return x0, base - lift, c


def draw_road(ctx, t, alpha=1.0):
    ctx.set_source_rgba(0.15, 0.15, 0.17, 0.85 * alpha); ctx.rectangle(0, ROAD_Y + 6, W, 6); ctx.fill()
    off = (t * 1100) % 130
    ctx.set_source_rgba(0.35, 0.35, 0.38, 0.75 * alpha)
    for i in range(-1, 10):
        x = i * 130 - off
        ctx.rectangle(x, ROAD_Y + 26, 70, 7); ctx.fill()


def speed_lines(ctx, t, x0, y0, w, h, alpha=1.0):
    rnd = random.Random(7)
    for i in range(7):
        yy = y0 + h * (0.15 + 0.11 * i)
        L = rnd.uniform(90, 220); sp = rnd.uniform(900, 1500); ph = rnd.uniform(0, 600)
        xe = x0 + 30 - ((t * sp + ph) % 520)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(5)
        ctx.set_source_rgba(0.45, 0.47, 0.52, 0.55 * alpha)
        ctx.move_to(xe - L, yy); ctx.line_to(xe, yy); ctx.stroke()


# ------------------------------------------------------------------------------------------------ props
def crown(ctx, cx, by, s=1.0):
    ctx.save(); ctx.translate(cx, by); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(-70, 0); ctx.line_to(-80, -70); ctx.line_to(-40, -35); ctx.line_to(0, -90)
    ctx.line_to(40, -35); ctx.line_to(80, -70); ctx.line_to(70, 0); ctx.close_path()
    ctx.set_source_rgb(*GOLD); ctx.fill_preserve(); ctx.set_line_width(7); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    for x, y in ((-80, -70), (0, -90), (80, -70)):
        ctx.arc(x, y, 11, 0, 2 * math.pi); ctx.set_source_rgb(*RED); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()


def bolt(ctx, cx, cy, s=1.0):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path()
    for x, y in ((15, -80), (-45, 10), (-5, 10), (-20, 80), (45, -15), (5, -15), (25, -80)): ctx.line_to(x, y)
    ctx.close_path(); ctx.set_source_rgb(1, 0.85, 0.1); ctx.fill_preserve()
    ctx.set_line_width(7); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgb(0, 0, 0); ctx.stroke(); ctx.restore()


def plug(ctx, cx, cy, s=1.0):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.move_to(0, 40); ctx.curve_to(0, 90, -60, 70, -70, 110)
    ctx.set_line_width(16); ctx.set_source_rgb(0, 0, 0); ctx.stroke_preserve(); ctx.set_line_width(9); ctx.set_source_rgb(0.3, 0.3, 0.32); ctx.stroke()
    for x in (-18, 18):
        ctx.rectangle(x - 7, -70, 14, 40); ctx.set_source_rgb(0.85, 0.85, 0.85); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.move_to(-40, -32); ctx.line_to(40, -32); ctx.line_to(30, 20); ctx.arc(0, 20, 30, 0, math.pi); ctx.close_path()
    ctx.set_source_rgb(*GREEN); ctx.fill_preserve(); ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


def fuel_pump(ctx, cx, cy, s=1.0, col=None):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.rectangle(-45, -70, 70, 140)
    ctx.set_source_rgb(*(col or RED)); ctx.fill_preserve(); ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.rectangle(-32, -55, 44, 36); ctx.set_source_rgb(0.9, 0.95, 1); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.move_to(25, -40); ctx.line_to(50, -20); ctx.line_to(50, 40); ctx.curve_to(50, 60, 70, 60, 70, 40); ctx.line_to(70, -30)
    ctx.set_line_width(9); ctx.stroke(); ctx.restore()


def check(ctx, cx, cy, s=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.set_source_rgb(*GREEN); ctx.fill_preserve(); ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.move_to(-28, 2); ctx.line_to(-8, 24); ctx.line_to(30, -22)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(20); ctx.set_source_rgb(0, 0, 0); ctx.stroke_preserve(); ctx.set_line_width(12); ctx.set_source_rgb(1, 1, 1); ctx.stroke()
    ctx.restore()


def red_x(ctx, cx, cy, s, p):
    ctx.save(); ctx.translate(cx, cy); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (a, b) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        q = clamp(p * 2 - i)
        if q <= 0: continue
        xa, ya = a[0] * s, a[1] * s; xb, yb = xa + (b[0] * s - xa) * eo(q), ya + (b[1] * s - ya) * eo(q)
        for wdt, col in ((44, (0, 0, 0)), (30, (0.9, 0.1, 0.1))):
            ctx.new_path(); ctx.move_to(xa, ya); ctx.line_to(xb, yb); ctx.set_line_width(wdt); ctx.set_source_rgb(*col); ctx.stroke()
    ctx.restore()


def cylinders(ctx, cx, cy, s, n_on, per_bank=4):
    """V engine icon seen from the front: two banks tilted out into a V, each bank a stack of cylinders
    (back ones offset for depth); cylinders light up one by one (n_on)"""
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    for bank, ang in ((0, -0.62), (1, 0.62)):
        for i in reversed(range(per_bank)):
            k = bank * per_bank + i
            ctx.save(); ctx.rotate(ang); ctx.translate(9 * i * (1 if bank else -1) * 0.35, -9 * i)
            ctx.new_path(); ctx.rectangle(-26, -112, 52, 74)
            ctx.set_source_rgb(*(ORANGE if k < n_on else (0.75, 0.75, 0.78))); ctx.fill_preserve()
            ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
            ctx.new_path(); ctx.rectangle(-31, -128, 62, 18)                       # head
            ctx.set_source_rgb(0.3, 0.3, 0.33); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
            ctx.restore()
    ctx.new_path(); ctx.move_to(-62, -40); ctx.line_to(62, -40); ctx.line_to(46, 12); ctx.line_to(-46, 12); ctx.close_path()   # block
    ctx.set_source_rgb(0.3, 0.3, 0.33); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


def shield(ctx, cx, cy, s, text_lines):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.move_to(-130, -100); ctx.line_to(130, -100); ctx.line_to(130, 10); ctx.curve_to(130, 80, 40, 110, 0, 130)
    ctx.curve_to(-40, 110, -130, 80, -130, 10); ctx.close_path()
    ctx.set_source_rgb(0.12, 0.13, 0.15); ctx.fill_preserve(); ctx.set_line_width(10); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.move_to(-112, -84); ctx.line_to(112, -84); ctx.line_to(112, 8); ctx.curve_to(112, 66, 34, 92, 0, 110)
    ctx.curve_to(-34, 92, -112, 66, -112, 8); ctx.close_path(); ctx.set_line_width(5); ctx.set_source_rgb(0.85, 0.85, 0.85); ctx.stroke()
    for i, (tx, sz) in enumerate(text_lines):
        w = text_width(ctx, tx, sz, -0.03)
        ctx.save(); ctx.translate(-w / 2, -28 + i * 64); ctx.new_path(); text_path(ctx, tx, sz, -0.03)
        ctx.set_source_rgb(1, 1, 1); ctx.fill(); ctx.restore()
    ctx.restore()


def burst(ctx, x, y, dt, color, n=8, seed=3):
    if not 0 <= dt < 0.3: return
    p = dt / 0.3; rnd = random.Random(seed)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.2, 0.2)
        r0, r1 = 20 + 70 * eo(p), 40 + 110 * eo(p)
        ctx.move_to(x + r0 * math.cos(a), y + r0 * math.sin(a)); ctx.line_to(x + r1 * math.cos(a), y + r1 * math.sin(a))
        ctx.set_line_width(8 * (1 - p) + 1); ctx.set_source_rgba(*color, 1 - p); ctx.stroke()


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from scene_bg import draw_background, speed_lines, PAPER          # user rules 2026-12-11: white + mountains + asphalt road
KEY_Y1, KEY_Y2 = 290, 425          # user 2026-12-19: keys lower so the TikTok search bar does not cover them (was 185 / 330)
CAP_Y, CAP_SIZE, CAP_RED = 1100, 70, (0xFB / 255, 0x31 / 255, 0x24 / 255)   # main caption rule


# ================================================================================================ SCRIPT
SFX = []           # (t, kind)
def sfx(t, kind): SFX.append((round(t, 3), kind))


T_STEP, T_FRAME, T_UNDER, T_LOCKER = at("Step one"), at("a frame I'll", 1, 1), at("Underneath"), at("rear locker")
T_NEXT, T_LIFT, T_COIL, T_STIFF, T_ARMS = at("Next a three"), at("three inch lift", 1, 2), at("coilovers"), at("stiffer coils"), at("upper control")
T_33, T_GEARS, T_TURN = at("Then 33"), at("4.88"), at("actually turn")
T_ARMOR, T_ROCK, T_SKID, T_BUMPER, T_WINCH, T_TRAIL = at("Now armor"), at("Rock sliders"), at("skid plates"), at("steel front bumper"), at("a winch", 1, 1), at("the trail always")
T_BEFORE, T_TIMING, T_PUMP, T_BALL, T_WHEEL = at("Before any trip"), at("timing belt"), at("water pump"), at("and the lower ball"), at("a wheel leaving", 1, 1)
T_ENGINE, T_183, T_NEVER = at("The engine stays"), at("183"), at("never stops")
T_FINAL, T_RACK, T_SPARE, T_AIR = at("Finally"), at("roof rack"), at("full-size spare"), at("air compressor")
T_GRAND, T_CRAWL, T_ROLL, T_ZERO, T_FOLLOW = at("For 12 grand"), at("rock crawler"), at("roll-down"), at("zero regrets"), at("Follow for")
T_COMPASS = T_STEP                    # hook ends here
T_CHEAT = T_FOLLOW
LIFT_PX = 24                          # the 3-inch lift, drawn bigger than life so it reads on a phone
TYRE_PX = 10                          # 33s raise the body a bit more

CARS = [
    (-9, "4runner_final", "drive"),
    (T_STEP, "4runner_stock", "drive"),
    (T_UNDER, None, "out"),
    (T_NEXT, "4runner_lift", "drive"),
    (T_33, "4runner_tires", "swap"),
    (T_ARMOR, "4runner_armor", "swap"),
    (T_BEFORE, None, "out"),
    (T_BALL, "4runner_armor", "drive"),
    (T_ENGINE, None, "out"),
    (T_FINAL, "4runner_final", "drive"),
    (T_FOLLOW, None, "out"),
]
for t, n, m in CARS[1:]:
    sfx(t, "thud" if m == "swap" else "whoosh")


def lift_px(name, t):
    if name == "4runner_stock": return 0.0
    if name == "4runner_lift": return LIFT_PX * eo((t - T_LIFT) / 0.6) if t >= T_LIFT else 0.0
    return LIFT_PX + TYRE_PX


def G(main, sub=(), size=64, ssize=44):
    return dict(main=list(main), sub=list(sub), size=size, ssize=ssize, t0=min(x[2] for x in main))


GROUPS = [
    G([("2001 4RUNNER", GREEN, at("2001"))], [("3.4L V6", RED, at("3.4")), ("4WD + LOW RANGE", BLUE, at("real four-wheel")),
                                             ("FRAME CHECK", ORANGE, T_FRAME)], ssize=38),
    G([("SAME BONES", DARK, at("shares its")), ("PRADO", GREEN, at("Land Cruiser"))], [("FACTORY REAR LOCKER", ORANGE, T_LOCKER)]),
    G([("3-INCH LIFT", BLUE, T_LIFT)], [("COILOVERS", BLUE, T_COIL), ("STIFFER COILS", TEAL, T_STIFF), ("UPPER ARMS", ORANGE, T_ARMS)], ssize=38),
    G([("33-INCH A/T", DARK, at("33")), ("4.88 GEARS", GOLD, T_GEARS)], [("V6 CAN TURN THEM", RED, T_TURN)]),
    G([("ARMOR", DARK, T_ARMOR)], [("SLIDERS", ORANGE, T_ROCK), ("SKIDS", DARK, T_SKID), ("STEEL BUMPER", DARK, T_BUMPER), ("WINCH", RED, T_WINCH)], ssize=38),
    G([("ARMOR", DARK, T_ARMOR)], [("THE TRAIL ALWAYS WINS", RED, T_TRAIL)]),
    G([("BEFORE ANY TRIP", DARK, T_BEFORE)], [("TIMING BELT", ORANGE, T_TIMING), ("WATER PUMP", BLUE, T_PUMP)]),
    G([("BALL JOINTS", RED, at("lower ball joints", 1, 1))], [("OR THE WHEEL LEAVES", RED, T_WHEEL)]),
    G([("STOCK ENGINE", GREEN, T_ENGINE)], [("183 HP", RED, T_183), ("NEVER STOPS", GREEN, T_NEVER)]),
    G([("ROOF RACK", DARK, T_RACK)], [("FULL-SIZE SPARE", DARK, T_SPARE), ("AIR COMPRESSOR", BLUE, T_AIR)]),
    G([("$12,000", GOLD, T_GRAND)], [("ROCK CRAWLER", ORANGE, T_CRAWL), ("ROLL-DOWN WINDOW", BLUE, T_ROLL), ("ZERO REGRETS", GREEN, T_ZERO)], ssize=36),
    G([("CHEAT", DARK, T_CHEAT)], []),
]
GROUPS[5]["t0"] = T_TRAIL
GROUPS[7]["t0"] = T_BALL
REPEAT = {(5, "ARMOR")}
for gi, g in enumerate(GROUPS):
    g["t1"] = GROUPS[gi + 1]["t0"] if gi + 1 < len(GROUPS) else 1e9
    for x in g["main"] + g["sub"]:
        if x[0] not in ("?", "CHEAT") and (gi, x[0]) not in REPEAT: sfx(x[2], "pop")
sfx(T_CHEAT, "ding"); sfx(T_WHEEL + 0.3, "whoosh")
for i in range(6): sfx(0.1 + 0.12 * i, "pop")          # hook price counter ticks


# ------------------------------------------------------------------------------------------------ diagrams
def rr_path(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()


def card(ctx, s):
    """blueprint card in the scene area"""
    x0, y0, w, h = 110, 490, 860, 410
    ctx.save(); ctx.translate(540, y0 + h / 2); ctx.scale(s, s); ctx.translate(-540, -(y0 + h / 2))
    rr_path(ctx, x0 + 8, y0 + 12, w, h, 26); ctx.set_source_rgba(0, 0, 0, 0.16); ctx.fill()
    rr_path(ctx, x0, y0, w, h, 26); ctx.set_source_rgb(0.97, 0.975, 0.98); ctx.fill_preserve()
    ctx.save(); ctx.clip_preserve()
    ctx.set_line_width(1.5); ctx.set_source_rgba(0.55, 0.65, 0.8, 0.35)
    for x in range(x0, x0 + w, 40): ctx.move_to(x, y0); ctx.line_to(x, y0 + h)
    for y in range(y0, y0 + h, 40): ctx.move_to(x0, y); ctx.line_to(x0 + w, y)
    ctx.stroke(); ctx.restore()
    ctx.new_path(); rr_path(ctx, x0, y0, w, h, 26); ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()
    return x0, y0, w, h


def ink(ctx, col, lw=7):
    ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(0, 0, 0); ctx.stroke()


def padlock(ctx, cx, cy, s):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path(); ctx.arc(0, -30, 30, math.pi, 0); ctx.set_line_width(22); ctx.set_source_rgb(0, 0, 0); ctx.stroke_preserve()
    ctx.set_line_width(12); ctx.set_source_rgb(0.75, 0.76, 0.8); ctx.stroke()
    rr_path(ctx, -48, -32, 96, 80, 12); ink(ctx, GOLD)
    ctx.new_path(); ctx.arc(0, 2, 10, 0, 2 * math.pi); ctx.set_source_rgb(0, 0, 0); ctx.fill()
    ctx.rectangle(-4, 2, 8, 24); ctx.fill(); ctx.restore()


def chassis(ctx, t, s):
    """top view: ladder frame, IFS front, solid rear axle with the factory locker"""
    if s <= 0.01: return
    card(ctx, s)
    ctx.save(); ctx.translate(540, 695); ctx.scale(s, s)
    cy = 0
    for sx in (-1, 1):                                                    # wheels
        for x in (-250, 250):
            rr_path(ctx, x - 50, sx * 150 - 26, 100, 52, 14); ink(ctx, (0.15, 0.15, 0.17))
    for y in (-62, 62):                                                   # frame rails
        rr_path(ctx, -330, y - 14, 660, 28, 8); ink(ctx, (0.45, 0.47, 0.5))
    for x in (-200, -20, 160, 300):                                       # crossmembers
        ctx.new_path(); ctx.rectangle(x - 10, -62, 20, 124); ink(ctx, (0.45, 0.47, 0.5), 6)
    for sx in (-1, 1):                                                    # IFS arms
        ctx.new_path(); ctx.move_to(200, sx * 62); ctx.line_to(250, sx * 128); ctx.line_to(300, sx * 62)
        ctx.set_line_width(14); ctx.set_source_rgb(0, 0, 0); ctx.stroke_preserve(); ctx.set_line_width(7); ctx.set_source_rgb(*ORANGE); ctx.stroke()
    ctx.new_path(); ctx.rectangle(-262, -150, 24, 300); ink(ctx, (0.35, 0.36, 0.4))   # solid rear axle
    ctx.new_path(); ctx.rectangle(-250, -9, 230, 18); ink(ctx, (0.35, 0.36, 0.4), 5)  # driveshaft
    lk = t >= T_LOCKER
    if lk:
        a = 0.6 + 0.4 * math.sin(t * 10)
        g = cairo.RadialGradient(-250, 0, 0, -250, 0, 110); g.add_color_stop_rgba(0, *YELLOW, 0.8 * a); g.add_color_stop_rgba(1, *YELLOW, 0)
        ctx.set_source(g); ctx.arc(-250, 0, 110, 0, 2 * math.pi); ctx.fill()
    ctx.new_path(); ctx.arc(-250, 0, 46, 0, 2 * math.pi); ink(ctx, YELLOW if lk else (0.6, 0.62, 0.66))
    ctx.restore()
    if lk: padlock(ctx, 540 - 250 * s, 695 - 105 * s, 0.75 * pop_scale(t - T_LOCKER))


def timing(ctx, t, s):
    """timing belt (draws on), then the water pump spins and glows"""
    if s <= 0.01: return
    card(ctx, s)
    ctx.save(); ctx.translate(540, 695); ctx.scale(s, s)
    P = [(-170, -90, 62), (170, -90, 62), (0, 120, 50)]                   # cams, crank
    WP = (0, -5, 34)
    for x, y, r in P + [WP]:
        ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ink(ctx, (0.75, 0.76, 0.8))
        ctx.new_path(); ctx.arc(x, y, r * 0.25, 0, 2 * math.pi); ink(ctx, (0.3, 0.3, 0.33), 5)
    if t >= T_TIMING:                                                      # belt around the outside
        p = clamp((t - T_TIMING) / 0.7)
        pts = []
        for k in range(360):
            a = math.pi / 2 + 2 * math.pi * k / 360
            best = max(((x + r * math.cos(a)) * math.cos(a) + (y + r * math.sin(a)) * math.sin(a), x, y, r) for x, y, r in P)
            _, x, y, r = best
            pts.append((x + (r + 9) * math.cos(a), y + (r + 9) * math.sin(a)))
        n = len(pts) - 1 if p >= 0.97 else int(len(pts) * p)
        for wdt, col in ((22, (0, 0, 0)), (12, ORANGE)):
            ctx.new_path(); ctx.move_to(*pts[0])
            for q in pts[1:n + 1]: ctx.line_to(*q)
            if p >= 0.97: ctx.close_path()
            ctx.set_line_width(wdt); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgb(*col); ctx.stroke()
    if t >= T_PUMP:
        x, y, r = WP
        a = 0.6 + 0.4 * math.sin(t * 10)
        ctx.new_path(); ctx.arc(x, y, r + 14, 0, 2 * math.pi); ctx.set_line_width(14); ctx.set_source_rgba(*BLUE, a); ctx.stroke()
        for k in range(6):
            ang = t * 8 + k * math.pi / 3
            ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + r * 0.85 * math.cos(ang), y + r * 0.85 * math.sin(ang))
            ctx.set_line_width(6); ctx.set_source_rgb(*BLUE); ctx.stroke()
    ctx.restore()


def odometer(ctx, t, s):
    if s <= 0.01: return
    card(ctx, s)
    ctx.save(); ctx.translate(540, 695); ctx.scale(s, s)
    val = 299996 + max(0.0, t - T_ENGINE) * 0.9 + (max(0.0, t - T_NEVER) * 6 if t > T_NEVER else 0)
    rr_path(ctx, -330, -85, 660, 170, 22); ink(ctx, (0.1, 0.1, 0.12), 8)
    for k in range(6):
        x = -330 + 20 + k * 105
        rr_path(ctx, x, -65, 95, 130, 12); ctx.set_source_rgb(0.97, 0.97, 0.95); ctx.fill()
        place = 10 ** (5 - k)
        v = val / place
        d0 = int(v) % 10
        frac = v - int(v)
        roll = 0.0
        if k < 5:
            low = val - int(val / place) * place                         # carry roll when lower digits about to wrap
            roll = clamp((low - (place - 1)) / 1.0) if place > 1 else frac
        else:
            roll = frac
        ctx.save(); rr_path(ctx, x, -65, 95, 130, 12); ctx.clip()
        for j, dd in enumerate((d0, (d0 + 1) % 10)):
            yy = 38 + (j - roll) * 130
            txt = str(dd); tw = text_width(ctx, txt, 100, 0)
            ctx.save(); ctx.translate(x + 47 - tw / 2, yy); ctx.new_path(); text_path(ctx, txt, 100, 0)
            ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.fill(); ctx.restore()
        ctx.restore()
    tw = text_width(ctx, "MILES", 40)
    ctx.save(); ctx.translate(-tw / 2, 150); ctx.new_path(); text_path(ctx, "MILES", 40); ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.fill(); ctx.restore()
    ctx.restore()


def hammer(ctx, x, y, t):
    """hammer tapping the frame rail"""
    a = -0.9 + 0.9 * abs(math.sin(t * 7))
    ctx.save(); ctx.translate(x, y); ctx.rotate(a)
    rr_path(ctx, -8, -150, 16, 150, 6); ink(ctx, TAN, 6)
    rr_path(ctx, -40, -170, 90, 36, 8); ink(ctx, (0.55, 0.56, 0.6), 6)
    ctx.restore()
    if abs(math.sin(t * 7)) < 0.25:
        burst(ctx, x - 140, y + 10, 0.05, GOLD, seed=int(t * 7))


def ring_gear(ctx, X, Y, r, t, a=1.0):
    ctx.save(); ctx.translate(X, Y); ctx.rotate(t * 5)
    ctx.new_path()
    n = 18
    for k in range(n * 2):
        ang = math.pi * k / n
        rr = r if k % 2 == 0 else r * 0.84
        ctx.line_to(rr * math.cos(ang), rr * math.sin(ang))
    ctx.close_path(); ctx.set_source_rgba(*GOLD, 0.85 * a); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgba(0, 0, 0, a); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, r * 0.35, 0, 2 * math.pi); ctx.set_source_rgba(0.2, 0.2, 0.22, a); ctx.fill()
    ctx.restore()


def compressor(ctx, cx, cy, s):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    rr_path(ctx, -70, -40, 140, 80, 14); ink(ctx, RED)
    ctx.new_path(); ctx.arc(30, 0, 24, 0, 2 * math.pi); ink(ctx, (0.95, 0.95, 0.95), 5)
    ctx.new_path(); ctx.move_to(30, 0); ctx.line_to(42, -14); ctx.set_line_width(5); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.move_to(-70, 10); ctx.curve_to(-110, 10, -110, 60, -70, 60); ctx.set_line_width(9); ctx.stroke()
    ctx.restore()


def bumps(ctx, t):
    """hook terrain: trapezoid bumps scrolling under the car; returns ground(x) height"""
    sc = t * 520
    ctx.set_source_rgb(0.32, 0.31, 0.3)
    for k in range(-1, 4):
        x = k * 520 - (sc % 520) + 120
        ctx.new_path(); ctx.move_to(x, ROAD_Y + 6); ctx.line_to(x + 50, ROAD_Y - 22); ctx.line_to(x + 130, ROAD_Y - 22); ctx.line_to(x + 180, ROAD_Y + 6)
        ctx.close_path(); ctx.fill()


def bump_h(x, t):
    sc = t * 520
    u = (x + sc - 120) % 520
    if u < 50: return 28 * u / 50
    if u < 130: return 28
    if u < 180: return 28 * (180 - u) / 50
    return 0.0


# ================================================================================================ FRAME
def car_state(t):
    out = []
    cur = None; cur_t = None; prev = None; prev_t = None; swap_t = -9
    for ct, n, m in CARS:
        if ct > t: break
        if m == "drive": prev, prev_t = cur, ct; cur, cur_t = n, ct
        elif m == "swap": cur = n; swap_t = ct
        else: prev, prev_t = cur, ct; cur, cur_t = None, ct
    if prev and t - prev_t < 0.3:
        out.append((prev, 540 + (W / 2 + CAR_W / 2 + 40) * ei((t - prev_t) / 0.3), 0, prev_t))
    if cur:
        dx = (1 - eo((t - cur_t) / 0.3)) * (W / 2 + CAR_W / 2 + 40)
        out.append((cur, 540 - dx, swap_t, cur_t))
    return out


def card_scale(t, t0, t1):
    if t < t0 or t >= t1 + 0.2: return 0.0
    if t >= t1: return 1 - eo((t - t1) / 0.2)
    return pop_scale(t - t0, 0.25)


def draw_group_keys(ctx, g, t):
    if g["main"][0][0] == "CHEAT": return
    last = max((x[2] for x in g["main"] if x[2] <= t), default=None)
    for row, size, y in ((g["main"], g["size"], KEY_Y1), (g["sub"], g["ssize"], KEY_Y2)):
        if not row: continue
        gap = 26
        sizes = [key_size(ctx, x[0], size)[0] for x in row]
        tot = sum(sizes) + gap * (len(row) - 1)
        sc = min(1.0, (950 if row is g["sub"] else 1080 - 130 - 52 * len(row)) / tot)
        x = 540 - tot * sc / 2
        for (txt, col, t0), w in zip(row, sizes):
            cx = x + w * sc / 2; x += (w + gap) * sc
            if t < t0: continue
            draw_key(ctx, txt, col, cx, y, size * sc, pop_scale(t - t0))
            if row is g["main"] and t0 == last:
                kw, kh = key_size(ctx, txt, size * sc)
                hand_circle(ctx, cx, y + 4, kw / 2 + 26, kh / 2 + 26, (t - t0 - 0.04) / 0.28, seed=int(t0 * 100))


def price_counter(ctx, t):
    t_land = end_of("$12,000")
    p = clamp(t / max(0.3, t_land))
    v = int(12000 * eo(p) / 1) if p < 1 else 12000
    if p < 1: v = int(v / 37) * 37 + 488 * (int(t * 30) % 3)          # rolling digits
    v = min(v, 12000) if p < 1 else 12000
    txt = f"${v:,}"
    s = 1.0 + (0.12 * (1 - eo((t - t_land) / 0.25)) if t >= t_land else 0)
    ctx.save(); ctx.translate(540, 300); ctx.scale(s, s)
    caption_text(ctx, txt, 0, 0, size=130, fill=YELLOW if p >= 1 else (1, 1, 1)); ctx.restore()
    if t >= t_land + 0.1:
        draw_key(ctx, "USED PARTS · DIY LABOR", DARK, 540, 420, 34, pop_scale(t - t_land - 0.1))


def BG(ctx, t):
    draw_background(ctx, t, W, H, ROAD_Y + 4)


def frame(ctx, t):
    BG(ctx, t)
    hook = t < T_STEP
    if hook: bumps(ctx, t)
    for n, cx, swap_t, ct in car_state(t):
        c = car(n)
        ds = t - swap_t
        lift = lift_px(n, t)
        speed_lines(ctx, t, cx - c["w"] / 2, ROAD_Y - c["h"], c["w"], c["h"])
        glow = []
        pul = 0.45 + 0.3 * math.sin(t * 10)
        if n == "4runner_armor" and T_ARMOR <= t < T_BEFORE:
            glow = [("rear", pul if T_ARMOR <= t < T_ROCK else 0), ("slider", pul if T_ROCK <= t < T_BUMPER else 0),
                    ("front", pul if T_SKID <= t < T_TRAIL else 0)]
        if n == "4runner_final" and T_RACK <= t < T_AIR:
            glow = [("rack", pul)]
        ground = None
        if hook:
            x0 = cx - c["w"] / 2
            ground = (bump_h(x0 + c["wheels"][0][0], t), bump_h(x0 + c["wheels"][1][0], t))
        wg = clamp((t - T_WHEEL) / 1.2) if (n == "4runner_armor" and T_BALL <= ct and t >= T_WHEEL) else 0.0
        extra = None
        if n == "4runner_final" and t >= T_AIR and not hook:
            def extra(cc, x0, y0, c, t=t):
                compressor(cc, x0 + c["w"] * 0.19, y0 + c["h"] * 0.32, 0.7 * pop_scale(t - T_AIR))
        if n == "4runner_stock" and T_FRAME <= t < T_UNDER:
            pass
        sq = 0.05 * math.sin(ds / 0.2 * math.pi) * (1 - ds / 0.2) if 0 <= ds < 0.2 else 0
        ctx.save()
        if sq:
            ctx.translate(cx, ROAD_Y + 4); ctx.scale(1 + sq * 0.5, 1 - sq); ctx.translate(-cx, -(ROAD_Y + 4))
        x0, y0, c = draw_build(ctx, n, cx, t, lift, ground, glow, wg, extra)
        ctx.restore()
        if n == "4runner_stock" and T_FRAME <= t < T_UNDER:
            hammer(ctx, x0 + c["w"] * 0.62, ROAD_Y - 40, t)
        if n == "4runner_lift" and T_COIL <= t < T_33:
            for k, (wx, wy, R, rim) in enumerate(c["wheels"]):
                on = (k == 1 and t >= T_COIL) and t < T_STIFF or (k == 0 and T_STIFF <= t < T_ARMS) or t >= T_ARMS
                if on: glow_ring(ctx, x0 + wx, ROAD_Y + 4 - (c["bottom"] - wy), R * 1.08, t, BLUE)
        if n == "4runner_lift" and T_LIFT <= t < T_LIFT + 1.2:                  # up arrows while it rises
            for k, (wx, wy, R, rim) in enumerate(c["wheels"]):
                up_arrow(ctx, x0 + wx, ROAD_Y + 4 - (c["bottom"] - wy) - R - 70, clamp((t - T_LIFT) / 0.3) * (1 - clamp((t - T_LIFT - 0.9) / 0.3)))
        if n == "4runner_tires" and T_GEARS <= t < T_ARMOR:
            for wx, wy, R, rim in c["wheels"]:
                ring_gear(ctx, x0 + wx, ROAD_Y + 4 - (c["bottom"] - wy), rim * 1.05, t, pop_scale(t - T_GEARS))
    # diagram cards
    chassis(ctx, t, card_scale(t, T_UNDER + 0.15, T_NEXT - 0.2))
    timing(ctx, t, card_scale(t, T_BEFORE + 0.15, T_BALL - 0.2))
    odometer(ctx, t, card_scale(t, T_ENGINE + 0.15, T_FINAL - 0.2))
    if hook:
        price_counter(ctx, t)
    for g in GROUPS:
        if g["t0"] <= t < g["t1"] and not hook:
            draw_group_keys(ctx, g, t)
    if t >= T_CHEAT:
        cheat_sheet(ctx, t - T_CHEAT)
    cap = caption_at(t)
    if cap: caption_text(ctx, cap, 540, CAP_Y, size=CAP_SIZE, fill=YELLOW)


def glow_ring(ctx, X, Y, r, t, col):
    a = 0.65 + 0.35 * math.sin(t * 10)
    for wdt, al in ((30, 0.4 * a), (14, 1.0 * a)):
        ctx.new_path(); ctx.arc(X, Y, r, 0, 2 * math.pi); ctx.set_line_width(wdt); ctx.set_source_rgba(*col, al); ctx.stroke()


def up_arrow(ctx, x, y, a):
    if a <= 0: return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for wdt, col in ((20, (0, 0, 0)), (10, YELLOW)):
        ctx.new_path(); ctx.move_to(x, y + 40); ctx.line_to(x, y - 40); ctx.move_to(x - 26, y - 14); ctx.line_to(x, y - 40); ctx.line_to(x + 26, y - 14)
        ctx.set_line_width(wdt); ctx.set_source_rgba(*col, a); ctx.stroke()


CHEAT_TITLE = "4RUNNER BUILD · $12,000"
CHEAT = [("2001 4RUNNER", GREEN, "3.4L V6, 4WD + LOW RANGE"), ("LIFT", BLUE, "3 INCH, COILOVERS, UPPER ARMS"),
         ("TIRES", DARK, "33-INCH ALL-TERRAIN"), ("GEARS", GOLD, "4.88 RE-GEAR"), ("ARMOR", DARK, "SLIDERS, SKIDS, STEEL BUMPER"),
         ("WINCH", RED, "FRONT BUMPER WINCH"), ("SERVICE", ORANGE, "TIMING BELT, WATER PUMP, BALL JOINTS"),
         ("ENGINE", GREEN, "STOCK, 183 HP"), ("ROOF RACK", DARK, "FULL-SIZE SPARE"), ("AIR", BLUE, "ONBOARD COMPRESSOR")]


def cheat_sheet(ctx, dt):
    s = pop_scale(dt, 0.25)
    if s <= 0: return
    ctx.save(); ctx.translate(540, 570); ctx.scale(s, s); ctx.translate(-540, -570)
    x0, y0, w, h = 50, 140, 980, 860
    ctx.new_path(); ctx.rectangle(x0 + 10, y0 + 14, w, h); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.fill()
    ctx.rectangle(x0, y0, w, h); ctx.set_source_rgb(0.985, 0.98, 0.96); ctx.fill_preserve(); ctx.set_line_width(8); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.rectangle(x0, y0, w, 92); ctx.set_source_rgb(0.12, 0.13, 0.15); ctx.fill()
    title = CHEAT_TITLE; tw = text_width(ctx, title, 50)
    ctx.save(); ctx.translate(540 - tw / 2, y0 + 64); ctx.new_path(); text_path(ctx, title, 50); ctx.set_source_rgb(*YELLOW); ctx.fill(); ctx.restore()
    rh = (h - 110) / len(CHEAT)
    for i, (k, col, m) in enumerate(CHEAT):
        y = y0 + 110 + rh * (i + 0.5)
        ps = pop_scale(dt - 0.1 - 0.035 * i, 0.15)
        if ps <= 0: continue
        check(ctx, x0 + 50, y, 0.3 * ps)
        kw = key_size(ctx, k, 29)[0]
        draw_key(ctx, k, col, x0 + 95 + kw / 2, y - 3, 29, ps)
        ctx.save(); ctx.translate(x0 + 95 + kw + 20, y + 11); ctx.new_path(); text_path(ctx, m, 29, -0.03)
        ctx.set_source_rgba(0.15, 0.15, 0.17, ps); ctx.fill(); ctx.restore()
    ctx.restore()


# ------------------------------------------------------------------------------------------------ captions
def build_chunks():
    chunks = []; cur = []
    for i, w in enumerate(WORDS):
        txt = w["w"].upper()
        if cur and (len(" ".join(x["w"] for x in cur + [w])) > 11 or cur[-1]["w"][-1] in ",.?!"):
            chunks.append(cur); cur = []
        cur.append(w)
        if len(cur) == 3: chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    k = 0
    while k < len(chunks) - 1:                     # never flash a chunk for less than 0.15 s
        if chunks[k + 1][0]["s"] - chunks[k][0]["s"] < 0.15 and chunks[k][-1]["w"][-1] not in ",.?!":
            chunks[k] = chunks[k] + chunks.pop(k + 1)
        else:
            k += 1
    out = []
    for k, c in enumerate(chunks):
        s = c[0]["s"]
        nxt = chunks[k + 1][0]["s"] if k + 1 < len(chunks) else T_END
        e = nxt if nxt - c[-1]["e"] <= 0.6 else c[-1]["e"] + 0.15
        out.append((s, e, " ".join(x["w"] for x in c).upper()))
    return out


CHUNKS = build_chunks()


def caption_at(t):
    for s, e, txt in CHUNKS:
        if s <= t < e: return txt
    return None


# ------------------------------------------------------------------------------------------------ character
def char_src(t):
    for s0, s1, d0, sp in TM:                       # sp: voice tempo-up factor (character sped up the same)
        if t < d0 + (s1 - s0) / sp + 1e-6:
            return s0 + max(0.0, t - d0) * sp
    return TM[-1][1]


CH_CROP = (0, 330, 1080, 1520)       # x, y, w, h in the source frame
CH_SCALE = 0.5
CH_W, CH_H = int(CH_CROP[2] * CH_SCALE), int(CH_CROP[3] * CH_SCALE)
CH_X, CH_Y = (W - CH_W) // 2, H - CH_H - 12
N_SRC = int(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'src/character.mp4'], capture_output=True, text=True).stdout) * 30)


def char_index(t): return min(N_SRC - 1, int(char_src(t) * 30 + 0.5))


class CharReader:
    def __init__(self, first):
        self.idx = first
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{first / 30:.4f}", "-i", "src/character.mp4",
                                   "-vf", f"crop={CH_CROP[2]}:{CH_CROP[3]}:{CH_CROP[0]}:{CH_CROP[1]},hqdn3d=1.5:1.5:3:3,scale={CH_W}:{CH_H}:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709,unsharp=5:5:0.5:5:5:0",
                                   "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        self.cur = self._read()

    def _read(self):
        b = self.p.stdout.read(CH_W * CH_H * 3)
        if len(b) < CH_W * CH_H * 3: return None
        return np.frombuffer(b, np.uint8).reshape(CH_H, CH_W, 3)

    def get(self, idx):
        while self.idx < idx:
            nxt = self._read()
            if nxt is None: break
            self.cur = nxt; self.idx += 1
        return self.cur


LUT = np.clip(np.arange(256) * 255.0 / 246, 0, 255).astype(np.uint16)   # off-white -> pure white


def render_frame(surf, ctx, t, reader):
    frame(ctx, t)
    surf.flush()
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    ch = LUT[reader.get(char_index(t))]
    reg = buf[CH_Y:CH_Y + CH_H, CH_X:CH_X + CH_W, :3]
    reg[:] = (reg.astype(np.uint16) * ch // 255).astype(np.uint8)       # multiply onto the white background
    return buf


def run_chunk(i, n):
    f0, f1 = NFR * i // n, NFR * (i + 1) // n
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    reader = CharReader(char_index(f0 / FPS))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-tune", "animation", "-profile:v", "high",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
                            f"work/chunk_{i:02d}.mp4"], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        buf = render_frame(surf, ctx, f / FPS, reader)
        enc.stdin.write(buf.tobytes())
        if (f - f0) % 300 == 0: print(f"chunk {i}: {f - f0}/{f1 - f0}", flush=True)
    enc.stdin.close(); enc.wait(); reader.p.kill()


# ------------------------------------------------------------------------------------------------ sfx
def make_sfx():
    sr = 48000
    import soundfile as sf
    n = int(T_END * sr) + sr
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(1)

    def env(L, a=0.005, d=None):
        t = np.arange(L) / sr; e = np.minimum(1, t / a)
        return e * np.exp(-t / (d or L / sr / 4))

    def lp(x, k):
        return np.convolve(x, np.ones(k) / k, "same")

    def snd(kind):
        if kind == "pop":
            L = int(0.09 * sr); t = np.arange(L) / sr
            f = 900 * np.exp(-t * 25) + 400
            return np.sin(2 * np.pi * np.cumsum(f) / sr) * env(L, 0.002, 0.025)
        if kind == "whoosh":
            L = int(0.38 * sr); t = np.arange(L) / sr
            x = rng.standard_normal(L)
            x = lp(x, 6) - lp(x, 40)
            return x * np.sin(np.pi * t / t[-1]) ** 2 * 0.9
        if kind == "thud":
            L = int(0.25 * sr); t = np.arange(L) / sr
            f = 110 * np.exp(-t * 8) + 45
            return np.sin(2 * np.pi * np.cumsum(f) / sr) * env(L, 0.003, 0.07) * 1.3
        if kind == "rev":
            L = int(0.6 * sr); t = np.arange(L) / sr
            f = 55 + 70 * np.sin(np.pi * t / t[-1]) ** 0.7
            ph = 2 * np.pi * np.cumsum(f) / sr
            x = sum(np.sin(ph * h) / h for h in range(1, 9)) + 0.15 * lp(rng.standard_normal(L), 8)
            return x * np.sin(np.pi * t / t[-1]) * 0.6
        if kind == "screech":
            L = int(0.7 * sr); t = np.arange(L) / sr
            f = 2300 + 250 * np.sin(2 * np.pi * 9 * t)
            x = np.sin(2 * np.pi * np.cumsum(f) / sr) * 0.5 + 0.4 * (lp(rng.standard_normal(L), 3) - lp(rng.standard_normal(L), 20))
            return x * np.minimum(1, t / 0.03) * np.exp(-t * 2.5) * 0.7
        if kind == "ding":
            L = int(1.0 * sr); t = np.arange(L) / sr
            return (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 2640 * t) + 0.25 * np.sin(2 * np.pi * 3960 * t)) * np.exp(-t * 4) * 0.6
        raise KeyError(kind)

    GAIN = dict(rev=0.0, pop=0.5)          # user: engine "vrrr" removed, key/icon pops lowered
    for t, k in SFX:
        if GAIN.get(k, 1.0) == 0: continue
        x = snd(k).astype(np.float32); x /= max(1e-6, np.abs(x).max()); x *= GAIN.get(k, 1.0)
        i = int(t * sr); out[i:i + len(x)] += x[:max(0, n - i)]
    sf.write("work/sfx.wav", out[:int(T_END * sr)], sr)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "test":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
        for a in sys.argv[2:]:
            t = float(a)
            reader = CharReader(char_index(t))
            buf = render_frame(surf, ctx, t, reader)
            Image.frombuffer("RGBA", (W, H), buf.tobytes(), "raw", "BGRA", 0, 1).convert("RGB").save(f"work/test_{a}.png")
            reader.p.kill()
    elif cmd == "chunk":
        run_chunk(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "sfx":
        make_sfx(); print(len(SFX), "sfx")
    elif cmd == "info":
        print("T_END", T_END, "frames", NFR)
        for s, e, c in CHUNKS[:12]: print(round(s, 2), round(e, 2), c)
