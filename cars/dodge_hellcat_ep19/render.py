"""Every Dodge Hellcat name explained in one minute - Format A, built per cars/VIDEO_ENGINE_SPEC.md.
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
CH_MM, CG_MM = 5022, 5100
LEN_MM = dict(challenger_rt=CH_MM, challenger_scat_pack=CH_MM, challenger_hellcat=CH_MM, challenger_redeye=CH_MM, challenger_demon=CH_MM,
              challenger_demon170=CH_MM, challenger_jailbreak=CH_MM, charger_hellcat=CG_MM, charger_sixpack=CG_MM, charger_daytona=CG_MM,
              durango_hellcat=5110, hellcat_plane=4700)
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
                          wheels=[(w[0] * k, w[1] * k, (w[3] * 0.97 if len(w) > 3 else w[2] * 0.66) * k) for w in WHEELS.get(name, [])])
    return _CAR[name]


def draw_car(ctx, name, cx, t, squash=0.0, spin=True):
    c = car(name)
    bob = 0                              # user 2026-12-17: no bounce, the car must glide straight and smooth
    x0 = round(cx - c["w"] / 2)          # whole pixels: no bilinear blur on the car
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
            rr = r                               # exact rim radius, spun about the measured axle (tools/center_wheels.py)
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


T_COMPASS = at("SRT stands")         # first explained line: background starts here
T_CHEAT = at("And if you want")
T_PLANE, T_LIKE, T_SUPER, T_700 = at("fighter plane"), at("Just like"), at("is supercharged", 1, 1), at("700")
T_REDEYE, T_EYE = at("Redeye is"), at("red eye")
T_DEMON, T_DRAG, T_170, T_E85 = at("Demon was"), at("drag strip"), at("the Demon 170", 1, 1), at("E85")
T_JAIL, T_TWIST, T_ENDED = at("Jailbreak means"), at("Now the twist"), at("ended in")
T_NEW, T_SIX, T_ELEC, T_DAY = at("The new Charger"), at("six cylinder"), at("fully electric"), at("the Daytona", 1, 1)
T_DUR, T_RECAP = at("But the Hellcat"), at("So a Durango")
CARS = [
    (T_COMPASS, "charger_hellcat", "drive"),
    (at("RT simply"), "challenger_rt", "drive"),
    (at("One step up"), "challenger_scat_pack", "drive"),
    (at("Now the Hellcat"), "challenger_hellcat", "drive"),
    (T_PLANE, "hellcat_plane", "drive"),
    (T_LIKE, "challenger_hellcat", "drive"),
    (T_REDEYE, "challenger_redeye", "drive"),
    (T_DEMON, "challenger_demon", "drive"),
    (T_170, "challenger_demon170", "swap"),
    (T_JAIL, "challenger_jailbreak", "drive"),
    (T_TWIST, None, "out"),
    (at("The Charger and"), "charger_hellcat", "drive"),
    (T_NEW, "charger_sixpack", "drive"),
    (T_ELEC, "charger_daytona", "swap"),
    (T_DUR, "durango_hellcat", "drive"),
    (T_CHEAT, None, "out"),
]
for t, n, m in CARS:
    if m == "swap": sfx(t, "thud")
    else: sfx(t, "whoosh")


def G(main, sub=(), size=64, ssize=44):
    return dict(main=list(main), sub=list(sub), size=size, ssize=ssize, t0=min(x[2] for x in main))


GROUPS = [
    G([("SRT", RED, T_COMPASS)], [("STREET AND RACING", RED, at("Street and")), ("TECHNOLOGY", DARK, at("Technology")),
                                  ("FASTEST DODGES", ORANGE, at("fastest cars"))], ssize=38),
    G([("RT", BLUE, at("RT simply"))], [("ROAD AND TRACK", BLUE, at("Road and Track"))]),
    G([("SCAT PACK", ORANGE, at("the Scat Pack", 1, 1))], [("1960s NAME", TAN, at("sixties")), ("RAT PACK", DARK, at("Rat Pack"))]),
    G([("SCAT PACK", ORANGE, at("the Scat Pack", 1, 1)), ("392", GOLD, at("The 392", 1, 1))],
      [("CUBIC INCHES", GOLD, at("cubic inches")), ("6.4L HEMI V8", RED, at("6.4"))]),
    G([("HELLCAT", RED, at("Now the Hellcat", 1, 2))], []),
    G([("HELLCAT", RED, at("Now the Hellcat", 1, 2))], [("WW2 FIGHTER", NAVY, at("World War")), ("GRUMMAN F6F", BLUE, at("Grumman"))]),
    G([("HELLCAT", RED, T_LIKE)], [("SUPERCHARGED", ORANGE, T_SUPER), ("6.2L V8", DARK, at("6.2")), ("700+ HP", RED, T_700)], ssize=40),
    G([("REDEYE", RED, T_REDEYE)], [("EVEN MORE POWER", ORANGE, at("even higher")), ("RED EYE BADGE", RED, T_EYE)], ssize=40),
    G([("DEMON", DARK, T_DEMON)], [("DRAG STRIP", GREEN, T_DRAG)]),
    G([("DEMON 170", ORANGE, T_170)], [("1025 HP", RED, at("1025")), ("E85 FUEL", GREEN, T_E85)]),
    G([("JAILBREAK", PURPLE, T_JAIL)], [("BREAKS THE RULES", RED, at("breaks its")), ("ANY COLORS", ORANGE, at("any colors")),
                                       ("ANY OPTIONS", BLUE, at("options you want", 1))], ssize=38),
    G([("?", RED, T_TWIST)], []),
    G([("CHARGER", RED, at("The Charger and", 1, 1)), ("CHALLENGER", DARK, at("and Challenger Hellcats", 1, 1))], [("ENDED IN 2023", RED, T_ENDED)]),
    G([("NEW CHARGER", ORANGE, T_NEW)], [("SIX CYLINDER", DARK, T_SIX), ("SIXPACK", ORANGE, at("called the Sixpack", 1, 2))]),
    G([("NEW CHARGER", ORANGE, T_NEW), ("DAYTONA", BLUE, T_DAY)], [("FULLY ELECTRIC", TEAL, T_ELEC)]),
    G([("HELLCAT", RED, T_DUR), ("DURANGO", DARK, at("the Durango", 1, 1))], [("FAMILY SUV", TEAL, at("a family SUV", 1, 1)), ("710 HP", RED, at("710"))]),
    G([("DURANGO", DARK, at("So a Durango", 1, 2)), ("SRT", RED, at("Durango SRT", 1, 1)), ("HELLCAT", ORANGE, at("SRT Hellcat Jailbreak", 1, 1)),
       ("JAILBREAK", PURPLE, at("Hellcat Jailbreak is", 1, 1))],
      [("3 ROW FAMILY SUV", TEAL, at("three row")), ("SUPERCHARGED V8", ORANGE, at("supercharged V8")), ("ANY OPTIONS", BLUE, at("any options", 1))],
      size=50, ssize=34),
    G([("CHEAT", DARK, T_CHEAT)], []),
]
GROUPS[5]["t0"] = T_PLANE
GROUPS[14]["t0"] = T_ELEC
REPEAT = {(3, "SCAT PACK"), (5, "HELLCAT"), (14, "NEW CHARGER")}
for gi, g in enumerate(GROUPS):
    g["t1"] = GROUPS[gi + 1]["t0"] if gi + 1 < len(GROUPS) else 1e9
    for x in g["main"] + g["sub"]:
        if x[0] not in ("?", "CHEAT") and (gi, x[0]) not in REPEAT: sfx(x[2], "pop")
sfx(T_TWIST, "thud"); sfx(T_CHEAT, "ding")
for t in (T_SUPER, T_EYE, T_DRAG, T_E85, T_ENDED, T_SIX, T_ELEC): sfx(t + 0.05, "pop")

# hook: Challenger SRT Hellcat rear; SRT / HELLCAT / JAILBREAK pop off the badges
HOOK_KEYS = [("SRT", RED, (0.76, 0.33), (-190, 232)), ("HELLCAT", ORANGE, (0.84, 0.33), (130, 232)),
             ("JAILBREAK", PURPLE, (0.5, 0.44), (0, 352))]
for i in range(3): sfx(0.05 + 0.15 * i, "pop")
REAR_W = 640
TAIL_LIGHTS = ((0.24, 0.44), (0.76, 0.44))


def blower(ctx, cx, by, s):
    """supercharger on the hood: ribbed blower case + belt pulleys"""
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, by); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    rr_path(ctx, -95, -120, 190, 110, 18); ctx.set_source_rgb(0.78, 0.8, 0.83); ctx.fill_preserve()
    ctx.set_line_width(8); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    for i in range(6):
        x = -70 + i * 28
        ctx.new_path(); ctx.move_to(x, -108); ctx.line_to(x, -22); ctx.set_line_width(5); ctx.stroke()
    rr_path(ctx, -120, -12, 240, 30, 8); ctx.set_source_rgb(*RED); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(7); ctx.stroke()
    for x, r in ((-130, 34), (130, 26)):
        ctx.new_path(); ctx.arc(x, -65, r, 0, 2 * math.pi); ctx.set_source_rgb(0.25, 0.26, 0.28); ctx.fill_preserve()
        ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(7); ctx.stroke()
    ctx.new_path(); ctx.move_to(-130, -99); ctx.line_to(130, -91); ctx.move_to(-130, -31); ctx.line_to(130, -39)
    ctx.set_line_width(8); ctx.stroke()
    ctx.restore()


def cat_eye(ctx, cx, cy, s, t):
    """glowing red cat eye (the Redeye badge clue)"""
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    a = 0.75 + 0.25 * math.sin(t * 9)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 170); g.add_color_stop_rgba(0, 1, 0.15, 0.1, 0.55 * a); g.add_color_stop_rgba(1, 1, 0.1, 0.1, 0)
    ctx.set_source(g); ctx.arc(0, 0, 170, 0, 2 * math.pi); ctx.fill()
    ctx.new_path(); ctx.move_to(-120, 0); ctx.curve_to(-60, -78, 60, -78, 120, 0); ctx.curve_to(60, 78, -60, 78, -120, 0); ctx.close_path()
    eg = cairo.RadialGradient(0, 0, 5, 0, 0, 110); eg.add_color_stop_rgb(0, 1, 0.75, 0.3); eg.add_color_stop_rgb(0.5, 0.95, 0.15, 0.08); eg.add_color_stop_rgb(1, 0.55, 0.02, 0.02)
    ctx.set_source(eg); ctx.fill_preserve(); ctx.set_line_width(9); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.move_to(0, -52); ctx.curve_to(18, -20, 18, 20, 0, 52); ctx.curve_to(-18, 20, -18, -20, 0, -52); ctx.close_path()
    ctx.set_source_rgb(0.05, 0.02, 0.02); ctx.fill()
    ctx.new_path(); ctx.arc(-30, -22, 10, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    ctx.restore()


def drag_tree(ctx, cx, cy, s, dt):
    """drag strip 'christmas tree': 3 ambers then green light one after the other"""
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.rectangle(-10, 150, 20, 120); ctx.set_source_rgb(0.3, 0.3, 0.33); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    rr_path(ctx, -55, -170, 110, 330, 22); ctx.set_source_rgb(0.14, 0.15, 0.17); ctx.fill_preserve(); ctx.set_line_width(8); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    for i in range(4):
        on = dt >= 0.15 + 0.22 * i
        col = GREEN if i == 3 else GOLD
        y = -120 + i * 80
        if on:
            g = cairo.RadialGradient(0, y, 0, 0, y, 60); g.add_color_stop_rgba(0, *col, 0.6); g.add_color_stop_rgba(1, *col, 0)
            ctx.set_source(g); ctx.arc(0, y, 60, 0, 2 * math.pi); ctx.fill()
        ctx.new_path(); ctx.arc(0, y, 30, 0, 2 * math.pi)
        ctx.set_source_rgb(*(col if on else [c * 0.3 for c in col])); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


def inline6(ctx, cx, cy, s, n_on):
    """straight six engine icon: six cylinders in a row lighting up"""
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    for i in range(6):
        x = -165 + i * 56
        ctx.new_path(); ctx.rectangle(x, -80, 50, 74)
        ctx.set_source_rgb(*(ORANGE if i < n_on else (0.75, 0.75, 0.78))); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
        ctx.new_path(); ctx.rectangle(x - 3, -98, 56, 18); ctx.set_source_rgb(0.3, 0.3, 0.33); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.rectangle(-180, -6, 360, 46); ctx.set_source_rgb(0.3, 0.3, 0.33); ctx.fill_preserve(); ctx.set_line_width(6); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


def glow(ctx, X, Y, r, t, col=YELLOW):
    a = 0.65 + 0.35 * math.sin(t * 10)
    for wdt, al in ((30, 0.4 * a), (14, 1.0 * a)):
        ctx.new_path(); ctx.arc(X, Y, r + 8, 0, 2 * math.pi); ctx.set_line_width(wdt); ctx.set_source_rgba(*col, al); ctx.stroke()


def seat(ctx, cx, by, s):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, by); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    rr_path(ctx, -18, -70, 26, 62, 9); rr_path(ctx, -18, -16, 50, 18, 7)
    ctx.set_source_rgb(*TAN); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgb(0, 0, 0); ctx.stroke(); ctx.restore()


def dbl_arrow(ctx, xa, xb, y, p):
    """yellow double arrow from the middle outwards (bed length)"""
    if p <= 0: return
    m = (xa + xb) / 2; h = (xb - xa) / 2 * eo(p)
    a, b = m - h, m + h
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for wdt, col in ((18, (0, 0, 0)), (9, YELLOW)):
        ctx.new_path(); ctx.move_to(a, y); ctx.line_to(b, y)
        ctx.move_to(a + 26, y - 22); ctx.line_to(a, y); ctx.line_to(a + 26, y + 22)
        ctx.move_to(b - 26, y - 22); ctx.line_to(b, y); ctx.line_to(b - 26, y + 22)
        ctx.set_line_width(wdt); ctx.set_source_rgb(*col); ctx.stroke()


def rocks(ctx, cx, by, s):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, by); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for pts, col in ((((-150, 0), (-130, -70), (-70, -110), (-10, -60), (10, 0)), (0.55, 0.53, 0.5)),
                     (((-30, 0), (0, -130), (60, -170), (120, -100), (150, 0)), (0.62, 0.6, 0.57)),
                     (((90, 0), (120, -50), (170, -60), (200, 0)), (0.5, 0.48, 0.45))):
        ctx.new_path(); ctx.move_to(*pts[0])
        for q in pts[1:]: ctx.line_to(*q)
        ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


def dunes(ctx, t, alpha):
    ctx.save()
    for k, (h, col, sp) in enumerate(((170, (0.88, 0.76, 0.55), 40), (110, (0.82, 0.68, 0.45), 90))):
        off = (t * sp) % 600
        ctx.new_path(); ctx.move_to(-10, ROAD_Y + 6)
        for i in range(-1, 4):
            x = i * 600 - off + k * 250
            ctx.curve_to(x + 150, ROAD_Y + 6 - h, x + 300, ROAD_Y + 6 - h, x + 600, ROAD_Y + 6)
        ctx.line_to(W + 10, ROAD_Y + 6); ctx.close_path()
        ctx.set_source_rgba(*col, alpha); ctx.fill()
    ctx.restore()


def camera(ctx, cx, cy, s):
    if s <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.rectangle(-60, -38, 120, 80); ctx.set_source_rgb(0.2, 0.21, 0.24); ctx.fill_preserve()
    ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.rectangle(-30, -54, 40, 18); ctx.set_source_rgb(0.2, 0.21, 0.24); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 2, 26, 0, 2 * math.pi); ctx.set_source_rgb(*BLUE); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path(); ctx.arc(-8, -6, 8, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    ctx.new_path(); ctx.arc(44, -24, 7, 0, 2 * math.pi); ctx.set_source_rgb(*RED); ctx.fill()
    ctx.restore()


def strap(ctx, xa, ya, xb, yb, p):
    """recovery strap from the front hook, sagging then pulled taut"""
    sag = 90 * (1 - eo(p))
    for wdt, col in ((20, (0, 0, 0)), (12, ORANGE)):
        ctx.new_path(); ctx.move_to(xa, ya); ctx.curve_to(xa + (xb - xa) * 0.3, ya + sag, xa + (xb - xa) * 0.7, yb + sag, xb, yb)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(wdt); ctx.set_source_rgb(*col); ctx.stroke()


def rr_path(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()


def rope(ctx, cx, cy, s, p):
    """cowboy lasso: loop + coiled rope, drawn progressively"""
    if p <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    n = 120; pts = []
    for i in range(int(n * clamp(p)) + 1):
        u = i / n
        if u < 0.55:                                   # the loop
            a = -math.pi / 2 + 2 * math.pi * u / 0.55
            pts.append((95 * math.cos(a), -40 + 55 * math.sin(a)))
        else:                                          # the tail, waving down to a hand coil
            v = (u - 0.55) / 0.45                      # tail flies off to the right like a thrown lasso
            pts.append((95 * (1 - v) * 0 + 0 + 230 * v, 15 - 60 * v + 22 * math.sin(v * 11)))
    for wdt, col in ((16, (0, 0, 0)), (9, (0.78, 0.6, 0.35))):
        ctx.new_path(); ctx.move_to(*pts[0])
        for q in pts[1:]: ctx.line_to(*q)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(wdt); ctx.set_source_rgb(*col); ctx.stroke()
    ctx.restore()


def turbo(ctx, cx, cy, s):
    if s <= 0.01: return
    """snail turbo icon"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.new_path(); ctx.arc(0, 0, 52, 0, 2 * math.pi); ctx.set_source_rgb(0.7, 0.72, 0.75); ctx.fill_preserve()
    ctx.set_line_width(7); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.new_path()
    for i in range(60):
        a = i / 60 * 4 * math.pi; r = 6 + 40 * i / 60
        ctx.line_to(r * math.cos(a), r * math.sin(a))
    ctx.set_line_width(6); ctx.stroke()
    ctx.rectangle(30, -62, 50, 30); ctx.set_source_rgb(0.7, 0.72, 0.75); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.stroke()
    ctx.restore()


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
    if g["main"][0][0] == "CHEAT": return
    last = max((x[2] for x in g["main"] if x[2] <= t), default=None)
    for row, size, y in ((g["main"], g["size"], KEY_Y1), (g["sub"], g["ssize"], KEY_Y2)):
        if not row or row[0][0] == "?": continue
        gap = 26
        sizes = [key_size(ctx, x[0], size)[0] for x in row]
        tot = sum(sizes) + gap * (len(row) - 1)
        sc = min(1.0, (950 if row is g["sub"] else 1080 - 130 - 52 * len(row)) / tot)   # keep off the phone UI edges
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
    zoom = 1 + 0.3 * (min(t, t_out) / t_out) ** 0.8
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
    ctx.get_source().set_filter(cairo.FILTER_BEST); ctx.paint(); ctx.restore()
    # glowing tail lights
    glow = 0.55 + 0.25 * math.sin(t * 9)
    for fx, fy in TAIL_LIGHTS:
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
    if t < T_COMPASS:
        ctx.set_source_rgb(*PAPER); ctx.paint()                # user 2026-12-14: grey #E6E6E3
    else:
        draw_background(ctx, t, W, H, ROAD_Y + 4)


def frame(ctx, t):
    BG(ctx, t)
    if t < T_COMPASS + 0.1:
        draw_hook(ctx, t)
    drawn = car_state(t) if t >= T_COMPASS else []
    for n, cx, sq in drawn:
        c = car(n)
        if n == "hellcat_plane":                                                # the WW2 fighter flies, it does not drive
            y0 = ROAD_Y - 105 - c["h"] + 8 * math.sin(t * 2.6)
            ctx.save(); ctx.translate(cx, ROAD_Y + 2); ctx.scale(c["w"] * 0.4, 12)
            g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, 0.16); g.add_color_stop_rgba(1, 0, 0, 0, 0)
            ctx.set_source(g); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.fill(); ctx.restore()
            speed_lines(ctx, t, cx - c["w"] / 2, y0, c["w"], c["h"])
            ctx.save(); ctx.translate(0, y0); ctx.set_source_surface(c["s"], round(cx - c["w"] / 2), 0); ctx.paint(); ctx.restore()
            continue
        speed_lines(ctx, t, cx - c["w"] / 2, ROAD_Y - c["h"], c["w"], c["h"])
        draw_car(ctx, n, cx, t, sq)
    cur = drawn[-1] if drawn else None
    if cur:
        n, cx, _ = cur; c = car(n); x0 = round(cx - c["w"] / 2); y0 = ROAD_Y + 4 - c["h"]
        if n == "challenger_hellcat" and T_SUPER <= t < T_REDEYE:              # blower pops up on the hood
            blower(ctx, x0 + c["w"] * 0.8, y0 + c["h"] * 0.33, 0.62 * pop_scale(t - T_SUPER))
        if n == "challenger_redeye" and t >= T_EYE:
            cat_eye(ctx, cx, y0 - 95, 0.75 * pop_scale(t - T_EYE, 0.25), t)
        if n == "challenger_demon" and t >= T_DRAG:
            drag_tree(ctx, cx - 330, y0 - 120, 0.5 * pop_scale(t - T_DRAG), t - T_DRAG)
        if n == "challenger_demon170" and t >= T_E85:
            fuel_pump(ctx, cx, y0 - 70, 0.72 * pop_scale(t - T_E85), GREEN)
        if n == "charger_hellcat" and t >= T_ENDED:
            red_x(ctx, cx, y0 + c["h"] * 0.5, 150, (t - T_ENDED) / 0.25)
        if n == "charger_sixpack" and t >= T_SIX:
            inline6(ctx, cx, y0 - 40, 0.62 * pop_scale(t - T_SIX), int(clamp((t - T_SIX) / 0.6) * 6))
        if n == "charger_daytona" and t >= T_ELEC:
            bolt(ctx, cx - 70, y0 - 85, 0.9 * pop_scale(t - T_ELEC))
            plug(ctx, cx + 80, y0 - 105, 0.75 * pop_scale(t - T_ELEC - 0.1))
    if T_TWIST <= t < at("The Charger and"):
        s = pop_scale(t - T_TWIST, 0.25)
        ctx.save(); ctx.translate(540, 660 + 10 * math.sin(t * 6)); ctx.rotate(0.06 * math.sin(t * 4)); ctx.scale(s, s)
        caption_text(ctx, "!", 0, 0, size=520, fill=RED); ctx.restore()
    for g in GROUPS:
        if g["t0"] <= t < g["t1"]:
            draw_group_keys(ctx, g, t)
    if t >= T_CHEAT:
        cheat_sheet(ctx, t - T_CHEAT)
    cap = caption_at(t)
    if cap: caption_text(ctx, cap, 540, CAP_Y, size=CAP_SIZE, fill=YELLOW)      # user 2026-12-14: yellow #F6E824


CHEAT_TITLE = "DODGE HELLCAT · CHEAT SHEET"
CHEAT = [("SRT", RED, "STREET AND RACING TECHNOLOGY"), ("RT", BLUE, "ROAD AND TRACK"), ("SCAT PACK", ORANGE, "1960s NAME, RAT PACK"),
         ("392", GOLD, "CUBIC INCHES, 6.4L HEMI V8"), ("HELLCAT", RED, "WW2 FIGHTER, 700+ HP SUPERCHARGED"),
         ("REDEYE", RED, "HELLCAT TURNED UP HIGHER"), ("DEMON", DARK, "BUILT FOR THE DRAG STRIP"), ("DEMON 170", ORANGE, "1025 HP ON E85"),
         ("JAILBREAK", PURPLE, "ANY COLORS, ANY OPTIONS"), ("SIXPACK", ORANGE, "NEW CHARGER SIX CYLINDER"), ("DAYTONA", BLUE, "FULLY ELECTRIC CHARGER"),
         ("DURANGO", DARK, "HELLCAT FAMILY SUV, 710 HP")]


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
