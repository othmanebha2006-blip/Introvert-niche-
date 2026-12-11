"""Every Jeep name explained in one minute - Format A, built per cars/VIDEO_ENGINE_SPEC.md.
python3 render.py test t1 t2 ...   -> work/test_<t>.png stills
python3 render.py chunk i n        -> work/chunk_<i>.mp4 (frames i::n split in contiguous ranges)
python3 render.py sfx              -> work/sfx.wav"""
import sys, json, math, re, subprocess, random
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
PPM = 0.186                      # px per mm (Gladiator 5591 mm -> 1040 px)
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
    if wdt > 1000: size *= 1000 / wdt; wdt = 1000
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
LEN_MM = dict(compass=4404, cherokee=4624, grand_cherokee=4914, grand_cherokee_l=5204, wrangler=4882,
              gladiator=5591, gladiator_blue=5591, wagoneer=5453, wagoneer_s=4886, recon=4880, sahara=4882,
              willys=4882, rubicon=4882, rubicon_x=4882, wrangler_392=4882, moab_392=4882, trailhawk=4914,
              mojave=5591, wrangler_4xe=4882)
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


def car(name):
    if name not in _CAR:
        im = Image.open(f"imgs/{name}.png")
        k = LEN_MM[name] * PPM / im.width
        sm = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        a = np.asarray(sm)
        cols = a[..., 3] > 60
        mid = cols[:, int(sm.width * 0.3):int(sm.width * 0.7)]
        roof = int(np.argmax(mid.any(1)))
        _CAR[name] = dict(s=to_surface(a), w=sm.width, h=sm.height, k=k, roof=roof,
                          wheels=[(x * k, y * k, r * k) for x, y, r in WHEELS[name]])
    return _CAR[name]


def draw_car(ctx, name, cx, t, squash=0.0, spin=True):
    c = car(name)
    bob = 1.6 * math.sin(t * 23) + 0.8 * math.sin(t * 37)
    x0 = cx - c["w"] / 2
    bottom = ROAD_Y + 4
    # ground shadow
    ctx.save(); ctx.translate(cx, ROAD_Y + 2); ctx.scale(c["w"] * 0.52, 16)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, 0.28); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ctx.save()
    ctx.translate(cx, bottom); ctx.scale(1 + squash * 0.5, 1 - squash); ctx.translate(-cx, -bottom)
    y0 = bottom - c["h"]
    # body (bobbing slightly on suspension), wheels stay on the road
    ctx.save(); ctx.translate(0, bob)
    ctx.set_source_surface(c["s"], x0, y0); ctx.paint(); ctx.restore()
    if spin:
        ang = t * 9.0
        for wx, wy, r in c["wheels"]:
            rr = r * 0.66
            X, Y = x0 + wx, y0 + wy
            # paint the tyre/rim area un-bobbed then the spinning rim
            for j, (da, al) in enumerate(((0, 1.0), (-0.12, 0.35), (-0.24, 0.18))):
                ctx.save(); ctx.new_path(); ctx.arc(X, Y, rr, 0, 2 * math.pi); ctx.clip()
                ctx.translate(X, Y); ctx.rotate(ang + da); ctx.translate(-X, -Y)
                ctx.set_source_surface(c["s"], x0, y0); ctx.paint_with_alpha(al); ctx.restore()
    ctx.restore()
    return x0, y0 + bob, c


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
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path()
    for x, y in ((15, -80), (-45, 10), (-5, 10), (-20, 80), (45, -15), (5, -15), (25, -80)): ctx.line_to(x, y)
    ctx.close_path(); ctx.set_source_rgb(1, 0.85, 0.1); ctx.fill_preserve()
    ctx.set_line_width(7); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgb(0, 0, 0); ctx.stroke(); ctx.restore()


def plug(ctx, cx, cy, s=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.move_to(0, 40); ctx.curve_to(0, 90, -60, 70, -70, 110)
    ctx.set_line_width(16); ctx.set_source_rgb(0, 0, 0); ctx.stroke_preserve(); ctx.set_line_width(9); ctx.set_source_rgb(0.3, 0.3, 0.32); ctx.stroke()
    for x in (-18, 18):
        ctx.rectangle(x - 7, -70, 14, 40); ctx.set_source_rgb(0.85, 0.85, 0.85); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(5); ctx.stroke()
    ctx.new_path(); ctx.move_to(-40, -32); ctx.line_to(40, -32); ctx.line_to(30, 20); ctx.arc(0, 20, 30, 0, math.pi); ctx.close_path()
    ctx.set_source_rgb(*GREEN); ctx.fill_preserve(); ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


def fuel_pump(ctx, cx, cy, s=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.rectangle(-45, -70, 70, 140)
    ctx.set_source_rgb(*RED); ctx.fill_preserve(); ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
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


def cylinders(ctx, cx, cy, s, n_on):
    """V8: two banks of 4 cylinders in a V, each lights on in turn"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    for bank, ang in ((0, -0.5), (1, 0.5)):
        for i in range(4):
            k = bank * 4 + i
            ctx.save(); ctx.translate((i - 1.5) * 52, 0); ctx.rotate(ang)
            ctx.rectangle(-18, -95, 36, 70)
            ctx.set_source_rgb(*(ORANGE if k < n_on else (0.75, 0.75, 0.78))); ctx.fill_preserve()
            ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke(); ctx.restore()
    ctx.rectangle(-110, -30, 220, 40); ctx.set_source_rgb(0.3, 0.3, 0.33); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


def shield(ctx, cx, cy, s, text_lines):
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


# ================================================================================================ SCRIPT
SFX = []           # (t, kind)
def sfx(t, kind): SFX.append((round(t, 3), kind))


T_COMPASS = at("Compass")
# ---- cars: (t, name, mode) mode = drive | swap | out
CARS = [
    (T_COMPASS, "compass", "drive"),
    (at("Cherokee"), "cherokee", "drive"),
    (at("Grand Cherokee"), "grand_cherokee", "drive"),
    (at("Grand Cherokee L"), "grand_cherokee_l", "swap"),
    (at("Wrangler is the classic"), "wrangler", "drive"),
    (at("Gladiator is"), "gladiator", "drive"),
    (at("Wagoneer and Grand"), "wagoneer", "drive"),
    (at("Grand Wagoneer"), "wagoneer", "swap"),
    (at("Wagoneer S"), "wagoneer_s", "drive"),
    (at("Recon"), "recon", "drive"),
    (at("Sport"), "wrangler", "drive"),
    (at("Sahara"), "sahara", "swap"),
    (at("Willys"), "willys", "swap"),
    (at("Rubicon is"), "rubicon", "swap"),
    (at("Rubicon X adds"), "rubicon_x", "swap"),
    (at("392 means"), "wrangler_392", "swap"),
    (at("Moab"), "moab_392", "swap"),
    (at("Trailhawk"), "trailhawk", "drive"),
    (at("Mojave"), "mojave", "drive"),
    (at("Limited"), "grand_cherokee", "drive"),
    (at("Overland"), "grand_cherokee_l", "swap"),
    (at("Summit"), "grand_cherokee_l", "swap"),
    (at("The Trail Rated"), "gladiator_blue", "drive"),
    (at("Here's the twist"), None, "out"),
    (at("4xE used"), "wrangler_4xe", "drive"),
    (at("every Wrangler"), "wrangler", "swap"),
    (at("So a Wrangler", 1, 2), "rubicon_x", "drive"),
    (at("And if you want"), None, "out"),
]
for t, n, m in CARS:
    if m == "drive": sfx(t, "whoosh")
    elif m == "swap": sfx(t, "thud"); sfx(t + 0.05, "rev")
    else: sfx(t, "whoosh")

# ---- key groups: main row [(text, color, t)], sub row [(text, color, t)] , shown from first t until next group
def G(main, sub=(), size=64, ssize=44):
    return dict(main=list(main), sub=list(sub), size=size, ssize=ssize, t0=min(x[2] for x in main))


GROUPS = [
    G([("COMPASS", BLUE, at("Compass"))], [("SMALL", GREEN, at("small"))]),
    G([("CHEROKEE", RED, at("Cherokee"))], [("MIDSIZE", ORANGE, at("midsize")), ("HYBRID", GREEN, at("hybrid"))]),
    G([("GRAND CHEROKEE", GOLD, at("Grand Cherokee"))], [("FAMILY SUV", BLUE, at("family"))]),
    G([("GRAND CHEROKEE L", PURPLE, at("Grand Cherokee L"))], [("3RD ROW", TEAL, at("third"))]),
    G([("WRANGLER", GREEN, at("Wrangler is the classic"))],
      [("OFF ROADER", ORANGE, at("off roader")), ("DOORS", DARK, at("doors")), ("ROOF", DARK, at("roof"))]),
    G([("GLADIATOR", RED, at("Gladiator is"))], [("WRANGLER", GREEN, at("a Wrangler pickup", 1, 1)), ("PICKUP TRUCK", BLUE, at("pickup"))]),
    G([("WAGONEER", NAVY, at("Wagoneer and Grand")), ("GRAND WAGONEER", GOLD, at("Grand Wagoneer"))],
      [("BIG LUXURY", PURPLE, at("big luxury"))], size=54),
    G([("WAGONEER S", BLUE, at("Wagoneer S")), ("RECON", ORANGE, at("Recon"))], [("FULLY ELECTRIC", GREEN, at("fully electric"))]),
    G([("SPORT", DARK, at("Sport"))], [("BASE", BLUE, at("base"))]),
    G([("SAHARA", GOLD, at("Sahara"))], [("COMFY", PURPLE, at("comfy"))]),
    G([("WILLYS", GREEN, at("Willys"))], [("CHEAPER", BLUE, at("cheaper")), ("TRAIL READY", ORANGE, at("trail ready"))]),
    G([("RUBICON", RED, at("Rubicon is"))], [("HARDCORE", DARK, at("hardcore")), ("RUBICON TRAIL", ORANGE, at("the Rubicon Trail", 1, 1)),
                                            ("CALIFORNIA", BLUE, at("California"))], ssize=40),
    G([("RUBICON X", DARK, at("Rubicon X adds"))], [("MORE LUXURY", PURPLE, at("more luxury"))]),
    G([("392", GOLD, at("392 means"))], [("6.4 L", BLUE, at("6.4")), ("HEMI V8", RED, at("Hemi"))]),
    G([("MOAB 392", DARK, at("Moab"))], []),
    G([("TRAILHAWK", ORANGE, at("Trailhawk"))], [("OFF ROAD VERSION", GREEN, at("off road version"))]),
    G([("MOJAVE", TAN, at("Mojave"))], [("GLADIATOR", RED, at("the Gladiator built", 1, 1)), ("DESERT", ORANGE, at("desert"))]),
    G([("LIMITED", BLUE, at("Limited")), ("OVERLAND", GREEN, at("Overland")), ("SUMMIT", GOLD, at("Summit"))],
      [("MORE LUXURY", PURPLE, at("go up in luxury", 1, 3))], size=52),
    G([("TRAIL RATED", DARK, at("The Trail Rated", 1, 1))], [("OFF ROAD TESTS", GREEN, at("off road tests"))]),
    G([("?", RED, at("Here's the twist"))], []),     # placeholder group: twist (drawn specially)
    G([("4XE", BLUE, at("4xE used"))], [("PLUG-IN HYBRID", GREEN, at("plug in hybrid")), ("#1 IN AMERICA", GOLD, at("best selling"))], ssize=40),
    G([("WRANGLER", GREEN, at("every Wrangler", 1, 1))], [("GAS ONLY", RED, at("gas only"))]),
    G([("WRANGLER", GREEN, at("So a Wrangler", 1, 2)), ("RUBICON", RED, at("So a Wrangler Rubicon", 1, 3)), ("X", DARK, at("Rubicon X is", 1, 1))],
      [("HARDCORE", DARK, at("hardcore", 2)), ("NICER INTERIOR", PURPLE, at("nicer"))], size=58),
    G([("CHEAT", DARK, at("And if you want"))], []),   # cheat sheet
]
for gi, g in enumerate(GROUPS):
    g["t1"] = GROUPS[gi + 1]["t0"] if gi + 1 < len(GROUPS) else 1e9
    for x in g["main"] + g["sub"]:
        if x[0] not in ("?", "CHEAT"): sfx(x[2], "pop")
for ph in ("Then the trims", "Here's the twist"): sfx(at(ph), "thud")
T_TWIST, T_CHEAT = at("Here's the twist"), at("And if you want")
sfx(T_CHEAT, "ding")
T_HP, T_PRICE = at("470"), at("$80,000.")
sfx(T_HP, "rev"); sfx(T_HP + 0.25, "rev")
T_KILL = at("killed"); sfx(T_KILL, "screech")
# props
T_LUX1, T_LUX2, T_LUX3 = at("big luxury", 1, 1), at("more luxury", 1, 1), at("go up in luxury", 1, 3)
T_ELEC, T_V8, T_PLUG, T_GAS = at("fully electric", 1, 1), at("V8"), at("plug in hybrid"), at("gas only")
T_BEST, T_PASS, T_BED, T_INT = at("best selling"), at("passed"), at("pickup"), at("nicer interior", 1, 1)
T_RATED = at("The Trail Rated", 1, 1)
for t in (T_LUX1, T_LUX2, T_LUX3, T_BEST): sfx(t, "pop")
for t in (T_ELEC, T_V8, T_PLUG, T_GAS, T_PASS): sfx(t, "pop")

# hook
HOOK_KEYS = [("WRANGLER", GREEN, (0.21, 0.59), (-200, 112)), ("RUBICON", RED, (0.5, 0.49), (200, 112)),
             ("X", DARK, (0.75, 0.44), (-110, 222)), ("4XE", BLUE, (0.5, 0.78), (110, 222))]
for i in range(4): sfx(0.05 + 0.15 * i, "pop")
REAR_W = 520


# ================================================================================================ FRAME
_REAR = {}


def rear():
    if not _REAR:
        im = Image.open("imgs/rear_hook.png")
        k = REAR_W * 1.5 / im.width
        sm = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        _REAR.update(s=to_surface(np.asarray(sm)), w=sm.width, h=sm.height)
    return _REAR


def car_state(t):
    """returns list of (name, cx, squash) to draw"""
    out = []
    cur = None; cur_t = None
    prev = None; prev_t = None
    swap_t = -9
    for ct, n, m in CARS:
        if ct > t: break
        if m == "drive":
            prev, prev_t = cur, ct; cur, cur_t = n, ct
        elif m == "swap":
            cur = n; swap_t = ct
        else:
            prev, prev_t = cur, ct; cur, cur_t = None, ct
    if prev and t - prev_t < 0.3:
        out.append((prev, 540 + (W / 2 + car(prev)["w"] / 2 + 40) * ei((t - prev_t) / 0.3), 0))
    if cur:
        dx = (1 - eo((t - cur_t) / 0.3)) * (W / 2 + car(cur)["w"] / 2 + 40)
        ds = t - swap_t
        sq = 0.05 * math.sin(ds / 0.2 * math.pi) * (1 - ds / 0.2) if 0 <= ds < 0.2 else 0
        out.append((cur, 540 - dx, sq))
    return out


def draw_group_keys(ctx, g, t):
    if g["main"][0][0] in ("?", "CHEAT"): return
    last = max((x[2] for x in g["main"] if x[2] <= t), default=None)
    for row, size, y in ((g["main"], g["size"], 185), (g["sub"], g["ssize"], 330)):
        if not row: continue
        gap = 26
        sizes = [key_size(ctx, x[0], size)[0] for x in row]
        tot = sum(sizes) + gap * (len(row) - 1)
        sc = min(1.0, (1010 if row is g["sub"] else 1080 - 60 - 52 * len(row)) / tot)
        x = 540 - tot * sc / 2
        for (txt, col, t0), w in zip(row, sizes):
            cx = x + w * sc / 2; x += (w + gap) * sc
            if t < t0: continue
            draw_key(ctx, txt, col, cx, y, size * sc, pop_scale(t - t0))
            if row is g["main"] and t0 == last:
                kw, kh = key_size(ctx, txt, size * sc)
                hand_circle(ctx, cx, y + 4, kw / 2 + 26, kh / 2 + 26, (t - t0 - 0.04) / 0.28, seed=int(t0 * 100))


def draw_hook(ctx, t):
    R = rear()
    t_out = T_COMPASS - 0.22
    zoom = 1 + 0.45 * eo(min(t, t_out) / t_out) if t < t_out else 1.45
    zoom = 1 + 0.45 * (min(t, t_out) / t_out) ** 0.8
    base_w = REAR_W / (R["w"]) * zoom          # surface is 1.5x REAR_W
    sx = 0
    if t > t_out: sx = (W / 2 + REAR_W * zoom / 2 + 40) * ei((t - t_out) / 0.3)
    bottom = 935
    w, h = R["w"] * base_w, R["h"] * base_w
    x0, y0 = 540 - w / 2 + sx, bottom - h
    # ground shadow
    ctx.save(); ctx.translate(540 + sx, bottom - 4); ctx.scale(w * 0.55, 18)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, 0.3); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(x0, y0); ctx.scale(base_w, base_w); ctx.set_source_surface(R["s"], 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
    # glowing tail lights
    glow = 0.55 + 0.25 * math.sin(t * 9)
    for fx, fy in ((0.11, 0.467), (0.89, 0.467)):
        X, Y = x0 + fx * w, y0 + fy * h; r = 0.11 * w
        gg = cairo.RadialGradient(X, Y, 0, X, Y, r)
        gg.add_color_stop_rgba(0, 1, 0.25, 0.2, 0.75 * glow); gg.add_color_stop_rgba(1, 1, 0.1, 0.1, 0)
        ctx.set_source(gg); ctx.arc(X, Y, r, 0, 2 * math.pi); ctx.fill()
    # badge keys fly up
    if t < T_COMPASS:
        for i, (txt, col, (fx, fy), (dx, dy)) in enumerate(HOOK_KEYS):
            t0 = 0.05 + 0.15 * i
            if t < t0: continue
            p = eo((t - t0) / 0.38)
            ox, oy = x0 + fx * w, y0 + fy * h
            tx, ty = 540 + dx, dy
            x = ox + (tx - ox) * p
            y = oy + (ty - oy) * p - 120 * math.sin(math.pi * p) * 0.6
            burst(ctx, ox, oy, t - t0, col, seed=i + 2)
            draw_key(ctx, txt, col, x, y, 54, 0.45 + 0.55 * eo((t - t0) / 0.2))


def BG(ctx, t):
    ctx.set_source_rgb(1, 1, 1); ctx.paint()


def frame(ctx, t):
    BG(ctx, t)
    # ---------------- scene
    if t < T_COMPASS + 0.1:
        draw_hook(ctx, t)
    if t >= T_COMPASS - 0.001 and t < T_CHEAT + 0.3:
        draw_road(ctx, t, alpha=clamp((t - T_COMPASS) / 0.2) if t < T_CHEAT else 1 - clamp((t - T_CHEAT) / 0.3))
    drawn = car_state(t) if t >= T_COMPASS else []
    for n, cx, sq in drawn:
        c = car(n)
        speed_lines(ctx, t, cx - c["w"] / 2, ROAD_Y - c["h"], c["w"], c["h"])
        draw_car(ctx, n, cx, t, sq)
    cur = drawn[-1] if drawn else None
    if cur:
        n, cx, _ = cur; c = car(n); x0 = cx - c["w"] / 2; y0 = ROAD_Y + 4 - c["h"]
        roof = y0 + c["roof"]
        for tl, until in ((T_LUX1, at("Wagoneer S")), (T_LUX2, at("392 means")), (T_LUX3, T_RATED)):
            if tl <= t < until:
                p = eo((t - tl) / 0.3)
                bounce = 14 * math.sin(clamp((t - tl - 0.3) / 0.25) * math.pi) * (1 - clamp((t - tl - 0.3) / 0.25))
                crown(ctx, cx - c["w"] * 0.08, roof - 4 - (1 - p) * 380 - bounce, 0.9)
        if T_ELEC <= t < at("Then the trims") + 0.0:
            bolt(ctx, cx, y0 + c["h"] * 0.45, pop_scale(t - T_ELEC) * 1.1)
        if at("V8") <= t < at("Moab"):
            cylinders(ctx, cx + c["w"] * 0.27, y0 + 10, 1.0 * pop_scale(t - T_V8), int(clamp((t - T_V8) / 0.5) * 8))
        if T_HP <= t < at("Moab"):
            v = int(470 * eo((t - T_HP) / 1.0))
            draw_key(ctx, f"{v} HP", RED, cx - c["w"] * 0.22, y0 - 40, 52, pop_scale(t - T_HP))
        if T_PRICE <= t < at("Trailhawk"):
            v = int(80000 * eo((t - T_PRICE) / 1.0))
            draw_key(ctx, f"${v:,}", GOLD, 540, y0 - 40, 60, pop_scale(t - T_PRICE))
        if T_BED <= t < at("Wagoneer and Grand") and n == "gladiator":
            hand_circle(ctx, x0 + c["w"] * 0.17, y0 + c["h"] * 0.52, c["w"] * 0.2, c["h"] * 0.3, (t - T_BED) / 0.3, seed=5)
        if T_RATED <= t < T_TWIST:
            shield(ctx, x0 + c["w"] * 0.86, y0 + c["h"] * 0.12, 0.62 * pop_scale(t - T_RATED), [("TRAIL", 50), ("RATED", 50)])
        if T_PASS <= t < T_TWIST:
            check(ctx, x0 + c["w"] * 0.14, y0 + c["h"] * 0.05, pop_scale(t - T_PASS))
        if T_PLUG <= t < T_KILL:
            plug(ctx, x0 + c["w"] * 0.9, y0 + c["h"] * 0.05, 0.75 * pop_scale(t - T_PLUG))
        if T_BEST <= t < T_KILL:
            crown(ctx, cx - c["w"] * 0.08, roof - 4 - (1 - eo((t - T_BEST) / 0.3)) * 380, 0.9)
        if T_KILL <= t < at("every Wrangler"):
            red_x(ctx, cx, y0 + c["h"] * 0.5, c["h"] * 0.42, (t - T_KILL) / 0.25)
        if T_GAS <= t < at("So a"):
            fuel_pump(ctx, x0 + c["w"] * 0.9, y0 + c["h"] * 0.02, 0.85 * pop_scale(t - T_GAS))
        if T_INT <= t < T_CHEAT and n == "rubicon_x":
            hand_circle(ctx, x0 + c["w"] * 0.5, y0 + c["h"] * 0.25, c["w"] * 0.36, c["h"] * 0.2, (t - T_INT) / 0.3, seed=9)
    # twist: big question mark, no car
    if T_TWIST <= t < at("4xE used"):
        s = pop_scale(t - T_TWIST, 0.25)
        ctx.save(); ctx.translate(540, 560 + 10 * math.sin(t * 6)); ctx.rotate(0.06 * math.sin(t * 4)); ctx.scale(s, s)
        caption_text(ctx, "?", 0, 0, size=520, fill=RED); ctx.restore()
    # keys
    for g in GROUPS:
        if g["t0"] <= t < g["t1"]:
            draw_group_keys(ctx, g, t)
    if t >= T_CHEAT:
        cheat_sheet(ctx, t - T_CHEAT)
    # ---------------- caption
    cap = caption_at(t)
    if cap: caption_text(ctx, cap, 540, 1072)


CHEAT = [("COMPASS", BLUE, "SMALL ONE"), ("CHEROKEE", RED, "MIDSIZE HYBRID"), ("GRAND CHEROKEE", GOLD, "FAMILY SUV, L = 3RD ROW"),
         ("WRANGLER", GREEN, "CLASSIC OFF ROADER"), ("GLADIATOR", RED, "WRANGLER PICKUP"), ("WAGONEER", NAVY, "BIG LUXURY"),
         ("WAGONEER S · RECON", BLUE, "FULLY ELECTRIC"), ("SPORT", DARK, "BASE"), ("SAHARA", GOLD, "COMFY"),
         ("WILLYS", GREEN, "CHEAPER, TRAIL READY"), ("RUBICON", RED, "HARDCORE, X = LUXURY"), ("392", GOLD, "6.4 HEMI V8, 470 HP"),
         ("TRAILHAWK", ORANGE, "OFF ROAD VERSION"), ("MOJAVE", TAN, "DESERT GLADIATOR"),
         ("LIMITED · OVERLAND · SUMMIT", PURPLE, "UP IN LUXURY"), ("TRAIL RATED", DARK, "PASSED OFF ROAD TESTS"),
         ("4XE", BLUE, "PLUG-IN HYBRID, KILLED")]


def cheat_sheet(ctx, dt):
    s = pop_scale(dt, 0.25)
    if s <= 0: return
    ctx.save(); ctx.translate(540, 520); ctx.scale(s, s); ctx.translate(-540, -520)
    x0, y0, w, h = 50, 40, 980, 950
    ctx.new_path(); ctx.rectangle(x0 + 10, y0 + 14, w, h); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.fill()
    ctx.rectangle(x0, y0, w, h); ctx.set_source_rgb(0.985, 0.98, 0.96); ctx.fill_preserve(); ctx.set_line_width(8); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.rectangle(x0, y0, w, 92); ctx.set_source_rgb(0.12, 0.13, 0.15); ctx.fill()
    title = "JEEP · CHEAT SHEET"; tw = text_width(ctx, title, 50)
    ctx.save(); ctx.translate(540 - tw / 2, y0 + 64); ctx.new_path(); text_path(ctx, title, 50); ctx.set_source_rgb(*YELLOW); ctx.fill(); ctx.restore()
    rh = (h - 110) / len(CHEAT)
    for i, (k, col, m) in enumerate(CHEAT):
        y = y0 + 110 + rh * (i + 0.5)
        ps = pop_scale(dt - 0.15 - 0.04 * i, 0.15)
        if ps <= 0: continue
        kw = key_size(ctx, k, 29)[0]
        draw_key(ctx, k, col, x0 + 28 + kw / 2, y - 3, 29, ps)
        ctx.save(); ctx.translate(x0 + 28 + kw + 20, y + 11); ctx.new_path(); text_path(ctx, m, 30, -0.03)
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
    for s0, s1, d0 in TM:
        if t < d0 + (s1 - s0) + 1e-6:
            return s0 + max(0.0, t - d0)
    return TM[-1][1]


CH_CROP = (0, 330, 1080, 1520)       # x, y, w, h in the source frame
CH_SCALE = 0.5
CH_W, CH_H = int(CH_CROP[2] * CH_SCALE), int(CH_CROP[3] * CH_SCALE)
CH_X, CH_Y = (W - CH_W) // 2, H - CH_H - 12
N_SRC = int(69.5 * 30)


def char_index(t): return min(N_SRC - 1, int(char_src(t) * 30 + 0.5))


class CharReader:
    def __init__(self, first):
        self.idx = first
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{first / 30:.4f}", "-i", "src/character.mp4",
                                   "-vf", f"crop={CH_CROP[2]}:{CH_CROP[3]}:{CH_CROP[0]}:{CH_CROP[1]},scale={CH_W}:{CH_H}:flags=lanczos",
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
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-tune", "animation",
                            "-pix_fmt", "yuv420p", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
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
