"""Render the 3 style samples for the "obvious advice" series.

Usage: python3 render.py <style A|B|C> <voice.wav> <segs.json> <fonts_dir> <out.mp4>
Draws every shape with cairo (vector, anti-aliased), text with PIL, pipes frames to ffmpeg.
"""
import cairo, json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
STYLE, VOICE, SEGS, FONTS, OUT = sys.argv[1:6]
segs = json.load(open(SEGS))
DUR = segs[-1]["end"] + 0.35
NF = int(DUR * FPS)

TITLE = "How to Answer a Phone Call"
BRAND = "THE INTROVERT MANUAL"
LINES = [
    "How to answer a phone call.",
    "If your phone rings, and you just stare at it,",
    "have you considered pressing the green button?",
    "Congratulations.",
    "You've discovered phone calls.",
]
# picture shown during each spoken line (lines 3 and 4 share the last picture)
SCENE_OF_LINE = [0, 1, 2, 3, 3]


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


# ---------------------------------------------------------------- styles
STY = {
    "A": dict(  # Clean Doodle: closest to the reference
        lw=5.5, wob=0.0, boil=1, offset_fill=False,
        bg=["#F7EEF0", "#EEF2F4", "#EFF3EC", "#F2EEF6"],
        ink="#1E1E1E", skin="#FFFFFF", hair="#A3622F", dress="#5A77A6",
        phone="#3B3F4A", green="#6CBF7B", red="#D9645E", accent="#C9585E", paper="#FFFDF7",
        shadow=True,
    ),
    "B": dict(  # Sketchbook: wobbly marker lines that "boil", paper texture
        lw=7, wob=3.2, boil=4, offset_fill=True,
        bg=["#FBF7EE"] * 4,
        ink="#2A2420", skin="#FFF6EC", hair="#3B2A20", dress="#EC7A5C",
        phone="#2F4858", green="#58B368", red="#E5534B", accent="#2E86DE", paper="#FFFFFF",
        shadow=False,
    ),
    "C": dict(  # Bold Pop: thick outlines, saturated backgrounds, kinetic captions
        lw=11, wob=0.0, boil=1, offset_fill=False,
        bg=["#FFD23F", "#3A86FF", "#FF5D73", "#7B4AE2"],
        ink="#111111", skin="#FFFFFF", hair="#111111", dress="#FFFFFF",
        phone="#111111", green="#2FD06B", red="#FF3B3B", accent="#FFFFFF", paper="#FFFFFF",
        shadow=False,
    ),
    "D": dict(  # Chalkboard: chalk lines on a green board, chalk texture
        lw=7, wob=2.2, boil=5, offset_fill=False,
        bg=["#2F4A3A"] * 4,
        ink="#F4F1E8", skin="#2F4A3A", hair="#E9C46A", dress="#E07A5F",
        phone="#2F4A3A", green="#8FD694", red="#F08A7E", accent="#F4F1E8", paper="#2F4A3A",
        shadow=False, eye_fill="#2F4A3A", pupil="#F4F1E8", screen="#3C5A48", avatar="#2F4A3A",
        cert="#2F4A3A", cert_line="#E9C46A", seal="#E9C46A", cert_ink="#F4F1E8", wood="#2F4A3A", spark="#E9C46A",
    ),
    "E": dict(  # Blueprint manual: white technical lines on blueprint blue
        lw=4.5, wob=0.0, boil=1, offset_fill=False,
        bg=["#1D4F91"] * 4,
        ink="#EAF4FF", skin="#1D4F91", hair="#1D4F91", dress="#2A63AD",
        phone="#1D4F91", green="#2A63AD", red="#1D4F91", accent="#FFD166", paper="#1D4F91",
        shadow=False, eye_fill="#1D4F91", pupil="#EAF4FF", screen="#2A63AD", avatar="#1D4F91",
        cert="#1D4F91", cert_line="#EAF4FF", seal="#FFD166", cert_ink="#EAF4FF", wood="#1D4F91", spark="#FFD166",
    ),
    "F": dict(  # Dark mode minimal: white lines on near-black, one neon accent
        lw=5, wob=0.0, boil=1, offset_fill=False,
        bg=["#111114"] * 4,
        ink="#F2F2F2", skin="#111114", hair="#F2F2F2", dress="#111114",
        phone="#111114", green="#5BF0A5", red="#3A3A40", accent="#5BF0A5", paper="#111114",
        shadow=False, eye_fill="#111114", pupil="#F2F2F2", screen="#1C1C22", avatar="#111114",
        cert="#111114", cert_line="#5BF0A5", seal="#5BF0A5", cert_ink="#F2F2F2", wood="#111114", spark="#5BF0A5",
    ),
    "G": dict(  # Sticky notes on a cork board, marker drawings
        lw=6.5, wob=1.6, boil=6, offset_fill=False,
        bg=["#FFE873", "#9FE3F5", "#FFB3C7", "#B9F28C"],  # note colours
        ink="#1A1A1A", skin="#FFFFFF", hair="#1A1A1A", dress="#1A1A1A",
        phone="#1A1A1A", green="#2DB34A", red="#E23B3B", accent="#E23B3B", paper="#FFFFFF",
        shadow=False, spark="#1A1A1A",
    ),
    "H": dict(  # Comic book panels: thick ink, halftone, narration boxes
        lw=8.5, wob=0.0, boil=1, offset_fill=False,
        bg=["#FFF1B8", "#CDEBFF", "#FFD3D3", "#E3D7FF"],
        ink="#111111", skin="#FFE3CC", hair="#8B3A1E", dress="#E63946",
        phone="#1D3557", green="#2BB673", red="#E63946", accent="#E63946", paper="#FFFFFF",
        shadow=False, spark="#111111",
    ),
    # ---- A x G hybrids: A's clean lines/colours, G's paper-on-a-wall feel
    "I": dict(  # Pastel Sticky: one big pastel sticky note per scene on a pastel wall
        lw=5.5, wob=0.0, boil=1, offset_fill=False,
        ink="#1E1E1E", skin="#FFFFFF", hair="#A3622F", dress="#5A77A6",
        phone="#3B3F4A", green="#6CBF7B", red="#D9645E", accent="#C9585E", paper="#FFFDF7", shadow=True,
        bg=["#FFE9A8", "#CFE6F5", "#F7CFD8", "#D5EDC9"], wall=["#F7EEF0", "#EEF2F4", "#F7EEF0", "#EFF3EC"],
    ),
    "J": dict(  # Index Card: lined index card slides in on a pastel desk
        lw=5.5, wob=0.0, boil=1, offset_fill=False,
        ink="#1E1E1E", skin="#FFFFFF", hair="#A3622F", dress="#5A77A6",
        phone="#3B3F4A", green="#6CBF7B", red="#D9645E", accent="#C9585E", paper="#FFFDF7", shadow=True,
        bg=["#FFFFFF"] * 4, wall=["#F2E6DA", "#E3ECF2", "#EDE3F2", "#E4EEDF"],
    ),
    "K": dict(  # Polaroid: each scene is a taped instant photo, "Exhibit A/B/C"
        lw=5.5, wob=0.0, boil=1, offset_fill=False,
        ink="#1E1E1E", skin="#FFFFFF", hair="#A3622F", dress="#5A77A6",
        phone="#3B3F4A", green="#6CBF7B", red="#D9645E", accent="#C9585E", paper="#FFFDF7", shadow=True,
        bg=["#F7EEF0", "#EEF2F4", "#EFF3EC", "#F2EEF6"], wall=["#E9DCCB"] * 4,
    ),
    "L": dict(  # Doodle + Sticky captions: A's layout, title and captions on yellow sticky notes
        lw=5.5, wob=0.0, boil=1, offset_fill=False,
        ink="#1E1E1E", skin="#FFFFFF", hair="#A3622F", dress="#5A77A6",
        phone="#3B3F4A", green="#6CBF7B", red="#D9645E", accent="#C9585E", paper="#FFFDF7", shadow=True,
        bg=["#F7EEF0", "#EEF2F4", "#EFF3EC", "#F2EEF6"],
    ),
    "M": dict(  # Torn Paper: scene on torn white paper taped to pastel wall, taped caption strip
        lw=5.5, wob=0.0, boil=1, offset_fill=False,
        ink="#1E1E1E", skin="#FFFFFF", hair="#A3622F", dress="#5A77A6",
        phone="#3B3F4A", green="#6CBF7B", red="#D9645E", accent="#C9585E", paper="#FFFDF7", shadow=True,
        bg=["#FFFDF8"] * 4, wall=["#F6D9D5", "#D6E6F0", "#DCEBD3", "#E6DDF3"],
    ),
}[STYLE]
for k, v in dict(eye_fill="#FFFFFF", pupil=None, screen="#F4F7FB", avatar="#E9DFF5", cert="#FFF3D6", cert_line="#C99A4E",
                 seal="#E8B04B", cert_ink="#5A3E12", wood="#D9B48F",
                 spark=STY["accent"] if STYLE != "C" else "#FFFFFF").items():
    STY.setdefault(k, v)
STY["pupil"] = STY["pupil"] or STY["ink"]


# ---------------------------------------------------------------- pen with optional hand-drawn wobble
class Pen:
    def __init__(self, ctx, frame):
        self.c = ctx
        self.k = 0
        self.b = frame // STY["boil"]

    def _wob(self, pts, closed):
        w = STY["wob"]
        if w <= 0:
            return pts
        self.k += 1
        rng = np.random.default_rng(self.k * 7919 + self.b * 104729)
        ph = rng.uniform(0, 6.283, 4)
        out = []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            u = i / max(1, n - (0 if closed else 1))
            dx = w * (math.sin(6.283 * u * 2 + ph[0]) * 0.6 + math.sin(6.283 * u * 5 + ph[1]) * 0.4)
            dy = w * (math.sin(6.283 * u * 2 + ph[2]) * 0.6 + math.sin(6.283 * u * 5 + ph[3]) * 0.4)
            out.append((x + dx, y + dy))
        return out

    def _path(self, pts, closed):
        c = self.c
        c.new_path()
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        if closed:
            c.close_path()

    def shape(self, pts, fill=None, stroke=True, closed=True, lw=None):
        pts = self._wob(pts, closed)
        c = self.c
        if fill:
            if STY["offset_fill"]:
                c.save(); c.translate(7, 6)
                self._path(pts, closed); c.set_source_rgba(*hexc(fill)); c.fill()
                c.restore()
            else:
                self._path(pts, closed); c.set_source_rgba(*hexc(fill)); c.fill()
        if stroke:
            self._path(pts, closed)
            c.set_source_rgba(*hexc(STY["ink"] if stroke is True else stroke))
            c.set_line_width(lw or STY["lw"])
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.stroke()

    # primitives -> point lists
    @staticmethod
    def ell_pts(cx, cy, rx, ry, a0=0, a1=360, n=48):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    def circle(self, cx, cy, r, fill=None, stroke=True, lw=None):
        self.shape(self.ell_pts(cx, cy, r, r)[:-1], fill, stroke, True, lw)

    def ellipse(self, cx, cy, rx, ry, fill=None, stroke=True, lw=None):
        self.shape(self.ell_pts(cx, cy, rx, ry)[:-1], fill, stroke, True, lw)

    def arc(self, cx, cy, r, a0, a1, lw=None, color=True):
        self.shape(self.ell_pts(cx, cy, r, r, a0, a1, 24), None, color, False, lw)

    def line(self, pts, lw=None, color=True):
        dense = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 12))
            dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        dense.append(pts[-1])
        self.shape(dense, None, color, False, lw)

    def rrect(self, x, y, w, h, r, fill=None, stroke=True, lw=None):
        pts = []
        for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            pts += self.ell_pts(cx, cy, r, r, a, a + 90, 8)
        # densify straight edges so the wobble bends them too
        dense = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 14))
            dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        self.shape(dense, fill, stroke, True, lw)


# ---------------------------------------------------------------- characters & props
def person(p, x, y, s=1.0, face="neutral", pose="down", t=0.0, blink=False):
    """Stick figure with bun hair. (x, y) = point between the feet."""
    c = p.c
    c.save(); c.translate(x, y); c.scale(s, s)
    if STY["shadow"]:
        c.new_path(); c.save(); c.scale(1, 0.18); c.arc(0, 8 / 0.18, 75, 0, 6.3); c.restore()
        c.set_source_rgba(0, 0, 0, 0.07); c.fill()
    hy = -335
    # legs
    p.line([(-22, -120), (-26, 0), (-44, 0)])
    p.line([(22, -120), (26, 0), (44, 0)])
    # arms (drawn before dress so shoulders tuck in)
    if pose == "down":
        p.line([(-18, -255), (-58, -150)]); p.line([(18, -255), (58, -150)])
    elif pose == "phone":  # right hand holds phone in front of face
        p.line([(-18, -255), (-58, -150)]); p.line([(18, -255), (85, -205), (95, -255)])
    elif pose == "cert":  # both hands forward holding a sign
        p.line([(-18, -255), (-70, -200), (-95, -205)]); p.line([(18, -255), (70, -200), (95, -205)])
    # dress
    p.shape([(-24, -275), (24, -275), (66, -118), (-66, -118)], fill=STY["dress"])
    # head
    p.circle(0, hy, 60, fill=STY["skin"])
    # hair: cap + bun
    cap = Pen.ell_pts(0, hy, 63, 63, 185, 355, 30)
    cap += [(48, hy - 22), (20, hy - 30), (-10, hy - 24), (-40, hy - 12)]
    p.shape(cap, fill=STY["hair"])
    p.circle(6, hy - 82, 25, fill=STY["hair"])
    # face
    ink = STY["ink"]
    ey = hy + 8
    for ex in (-21, 21):
        if blink:
            p.line([(ex - 7, ey), (ex + 7, ey)], lw=4)
        elif face in ("shock", "panic"):
            p.circle(ex, ey, 11, fill=STY["eye_fill"], lw=3.5)
            c.new_path(); c.arc(ex, ey + 1, 5, 0, 6.3); c.set_source_rgba(*hexc(STY["pupil"])); c.fill()
        else:
            c.new_path(); c.arc(ex, ey, 5.5, 0, 6.3); c.set_source_rgba(*hexc(ink)); c.fill()
    if face == "happy":
        p.arc(0, hy + 24, 16, 20, 160, lw=4.5)
    elif face == "shock":
        p.ellipse(0, hy + 36, 8, 11, fill=STY["eye_fill"], lw=4)
    elif face == "panic":
        p.line([(-14, hy + 36), (-7, hy + 31), (0, hy + 36), (7, hy + 31), (14, hy + 36)], lw=4)
        p.line([(-32, ey - 20), (-12, ey - 14)], lw=4); p.line([(32, ey - 20), (12, ey - 14)], lw=4)
        # sweat drop
        dy = (t * 40) % 30
        p.shape([(68, hy - 20 + dy), (60, hy + 2 + dy), (68, hy + 10 + dy), (76, hy + 2 + dy)], fill="#8EC9F2", lw=3)
    else:
        p.line([(-9, hy + 34), (9, hy + 34)], lw=4.5)
    c.restore()


def small_phone(p, x, y, t, ring=True, s=1.0):
    c = p.c
    c.save()
    sh = 4 * math.sin(t * 2 * math.pi * 18) if ring else 0
    c.translate(x + sh, y); c.scale(s, s); c.rotate(math.radians(8 if ring else 0) * math.sin(t * 40))
    p.rrect(-26, -46, 52, 92, 11, fill=STY["phone"])
    p.rrect(-18, -36, 36, 64, 5, fill=STY["screen"] if "screen" in STY and STYLE in "DEF" else "#CDE7F7", lw=3)
    c.restore()
    if ring:
        k = int(t * 4) % 2
        for i, r in enumerate((52, 78)):
            if i <= k:
                p.arc(x + 4, y, r, -40, 40, lw=5, color=STY["accent"])
                p.arc(x - 4, y, r, 140, 220, lw=5, color=STY["accent"])


def side_table(p, x, y):
    p.rrect(x - 95, y - 14, 190, 18, 6, fill=STY["wood"])
    p.line([(x - 78, y + 4), (x - 78, y + 120)]); p.line([(x + 78, y + 4), (x + 78, y + 120)])


def big_phone(p, x, y, t, lt):
    """Close-up incoming call screen with red/green buttons; green one pulses then gets pressed."""
    c = p.c
    p.rrect(x - 190, y - 340, 380, 680, 46, fill=STY["phone"])
    p.rrect(x - 165, y - 300, 330, 590, 26, fill=STY["screen"], lw=4)
    # caller avatar
    p.circle(x, y - 160, 58, fill=STY["avatar"], lw=4)
    p.circle(x, y - 175, 20, fill=STY["avatar"], lw=4)
    p.arc(x, y - 125, 34, 200, 340, lw=4)
    # buttons
    p.circle(x - 85, y + 170, 48, fill=STY["red"])
    p.line([(x - 108, y + 170), (x - 62, y + 170)], lw=9, color="#FFFFFF" if STYLE not in "EF" else STY["ink"])
    pulse = 1 + 0.08 * math.sin(lt * 9)
    pressed = lt > 1.7
    r = 48 * (0.88 if pressed else pulse)
    p.circle(x + 85, y + 170, r, fill=STY["green"])
    # handset glyph
    p.arc(x + 85, y + 178, 20, 200, 340, lw=9, color="#FFFFFF" if STYLE not in "EF" else STY["ink"])
    if pressed:
        rr = 48 + (lt - 1.7) * 160
        if rr < 140:
            p.circle(x + 85, y + 170, rr, stroke=STY["green"], lw=6)
    else:
        # bobbing hand-drawn arrow pointing at green
        b = 12 * math.sin(lt * 7)
        ax, ay = x + 245, y + 300 + b
        p.line([(ax, ay), (x + 150, y + 225 + b)], lw=8, color=STY["spark"])
        p.line([(x + 150, y + 225 + b), (x + 190, y + 228 + b)], lw=8, color=STY["spark"])
        p.line([(x + 150, y + 225 + b), (x + 160, y + 262 + b)], lw=8, color=STY["spark"])


def certificate(p, x, y):
    p.rrect(x - 130, y - 80, 260, 160, 10, fill=STY["cert"])
    p.rrect(x - 116, y - 66, 232, 132, 6, stroke=STY["cert_line"], lw=3)
    p.circle(x + 82, y + 42, 16, fill=STY["seal"], lw=3)
    fn = {"B": "PatrickHand.ttf", "D": "CabinSketch.ttf", "E": "CourierPrime-Bold.ttf", "F": "Inter-ExtraBold.ttf",
          "G": "PermanentMarker.ttf", "H": "Bangers.ttf"}.get(STYLE, "Gelasio-Bold.ttf")
    label = pil_text_surface(["Phone", "Calls"], font(fn, 36 if STYLE != "H" else 40), STY["cert_ink"])
    p.c.set_source_surface(label, x - label.get_width() / 2, y - label.get_height() / 2 - 4); p.c.paint()


_LABELS = {}


def pil_text_surface(lines, f, color):
    key = (tuple(lines), f.path, f.size, color)
    if key not in _LABELS:
        im = Image.new("RGBA", (400, int(f.size * 1.15 * len(lines)) + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f); d.text(((400 - tw) / 2, 4 + i * f.size * 1.05), ln, font=f, fill=color)
        a = np.array(im).astype(np.float32); al = a[:, :, 3:4] / 255
        bgra = np.concatenate([a[:, :, [2, 1, 0]] * al, a[:, :, 3:4]], 2).astype(np.uint8)  # premultiplied
        data = bytearray(bgra.tobytes())
        _LABELS[key] = (cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), data)
    return _LABELS[key][0]


def sparkles(p, cx, cy, t):
    for i, (dx, dy) in enumerate(((-210, -230), (200, -260), (-240, -40), (235, -60), (-150, -340), (150, -370))):
        if (int(t * 5) + i) % 3 == 0:
            continue
        a = math.atan2(dy, dx)
        x0, y0 = cx + dx, cy + dy
        p.line([(x0, y0), (x0 + 26 * math.cos(a), y0 + 26 * math.sin(a))], lw=5,
               color=STY["spark"])


# ---------------------------------------------------------------- scenes
CY = 1010  # ground line of the illustration area


def draw_scene(p, sc, t, lt):
    blink = (int(t * 10) % 32) == 0
    if sc == 0:
        side_table(p, 650, CY - 120)
        small_phone(p, 650, CY - 185, t)
        person(p, 400, CY, 1.0, "shock", "down", t, blink)
    elif sc == 1:
        person(p, 470, CY, 1.12, "panic", "phone", t, blink)
        small_phone(p, 470 + 106 * 1.12, CY - 275 * 1.12, t, ring=True, s=1.05)
    elif sc == 2:
        big_phone(p, 540, CY - 290, t, lt)
    elif sc == 3:
        person(p, 540, CY, 1.1, "happy", "cert", t, blink)
        certificate(p, 540, CY - 220 * 1.1)
        sparkles(p, 540, CY - 220, t)


# ---------------------------------------------------------------- text helpers (PIL)
def font(name, size):
    return ImageFont.truetype(f"{FONTS}/{name}", size)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= maxw:
            cur = test
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def text_center(d, y, lines, f, fill, gap=1.15, stroke=0, sfill=None):
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y + i * f.size * gap), ln, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)


def ease_back(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# word timings for kinetic captions (C): proportional to word length
def words_timed(li):
    s, e = segs[li]["start"], segs[li]["end"]
    ws = LINES[li].split()
    tot = sum(len(w) + 2 for w in ws)
    out, acc = [], s
    for w in ws:
        d = (e - s) * (len(w) + 2) / tot
        out.append((w, acc, acc + d)); acc += d
    return out


WT = [words_timed(i) for i in range(len(LINES))]


def current_line(t):
    li = 0
    for i, sg in enumerate(segs):
        if t >= sg["start"] - 0.05:
            li = i
    return li


# ---------------------------------------------------------------- chalk texture
_CH = {}


def chalkify(img):
    a = np.asarray(img).astype(np.float32)
    bg = np.array(hexc(STY["bg"][0])[:3]) * 255
    if "n" not in _CH:
        rng = np.random.default_rng(11)
        n = rng.random((H // 2, W // 2)).astype(np.float32)
        _CH["n"] = np.kron(n, np.ones((2, 2), np.float32))[:, :, None]
    ink = np.clip(np.abs(a - bg).sum(2, keepdims=True) / 120, 0, 1)
    k = ink * np.clip(_CH["n"] * 0.75, 0, 0.6)
    return Image.fromarray((a * (1 - k) + bg * k).astype(np.uint8))


def caption_lines(d, text, f, maxw):
    return wrap(d, text, f, maxw)


# ---------------------------------------------------------------- frame
def render(fi):
    t = fi / FPS
    li = current_line(t)
    sc = SCENE_OF_LINE[li]
    first_line_of_sc = SCENE_OF_LINE.index(sc)
    t0 = segs[first_line_of_sc]["start"] - 0.05 if first_line_of_sc else 0
    lt = t - t0

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc(STY["bg"][sc])); c.paint()
    p = Pen(c, fi)

    if STYLE == "B":  # notebook paper
        c.set_line_width(2)
        for yy in range(140, H, 64):
            c.move_to(0, yy); c.line_to(W, yy); c.set_source_rgba(*hexc("#9CC3E6", 0.35)); c.stroke()
        c.move_to(110, 0); c.line_to(110, H); c.set_source_rgba(*hexc("#E57373", 0.45)); c.stroke()

    if STYLE == "D":  # chalk dust smudges on the board
        rng = np.random.default_rng(3)
        for _ in range(14):
            x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(80, 260)
            g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, 1, 1, 1, 0.05); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(g); c.arc(x, y, r, 0, 6.3); c.fill()
        c.set_source_rgba(*hexc("#6B4A2B")); c.rectangle(0, 0, W, 26); c.fill(); c.rectangle(0, H - 26, W, 26); c.fill()
    if STYLE == "E":  # blueprint grid + frame
        for step, a in ((40, 0.10), (200, 0.22)):
            c.set_line_width(1.5 if step == 40 else 2.5)
            for v in range(0, max(W, H), step):
                c.move_to(v, 0); c.line_to(v, H); c.move_to(0, v); c.line_to(W, v)
            c.set_source_rgba(1, 1, 1, a); c.stroke()
        c.set_line_width(4); c.rectangle(50, 150, W - 100, 1330); c.set_source_rgba(*hexc("#EAF4FF", 0.8)); c.stroke()
    if STYLE == "G":  # cork board
        c.set_source_rgba(*hexc("#C69C6D")); c.paint()
        rng = np.random.default_rng(5)
        for _ in range(2600):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            c.rectangle(x, y, 3, 3); c.set_source_rgba(0.35, 0.22, 0.1, rng.uniform(0.1, 0.35)); c.fill()
    if STYLE == "H":  # page with halftone + framed panel
        c.set_source_rgba(1, 1, 1, 1); c.paint()

    c.save()
    if STYLE == "F":  # slow cinematic push-in per scene
        s = 1 + 0.035 * lt
        c.translate(540, CY - 300); c.scale(s, s); c.translate(-540, -(CY - 300))
    if STYLE in "IJKM":
        c.restore(); c.save()
        c.set_source_rgba(*hexc(STY["wall"][sc])); c.paint()
        k = min(1, lt / 0.28); e = 1 - (1 - k) ** 3
        rot = [-2.0, 1.6, -1.2, 2.0][sc] * (0.4 if STYLE == "J" else 1)
        if STYLE == "J":  # slide in from the right
            c.translate(540 + (1 - e) * 900, 820)
        elif STYLE == "I":  # gentle drop + settle
            c.translate(540, 820 - (1 - e) * 60)
        else:
            c.translate(540, 820); s0 = 1.08 - 0.08 * e; c.scale(s0, s0)
        c.rotate(math.radians(rot))
        def sh(path, a=0.13, dx=10, dy=14):
            c.save(); c.translate(dx, dy); path(); c.set_source_rgba(0, 0, 0, a); c.fill(); c.restore()
        if STYLE == "I":
            sq = lambda: c.rectangle(-400, -400, 800, 800)
            sh(sq); sq(); c.set_source_rgba(*hexc(STY["bg"][sc])); c.fill()
            c.set_source_rgba(0, 0, 0, 0.05); c.rectangle(-400, -400, 800, 60); c.fill()
            fit = 0.74
        elif STYLE == "J":
            rc = lambda: c.rectangle(-440, -340, 880, 680)
            sh(rc); rc(); c.set_source_rgba(1, 1, 1, 1); c.fill()
            c.set_line_width(4); c.set_source_rgba(*hexc("#E57373", 0.8)); c.move_to(-440, -250); c.line_to(440, -250); c.stroke()
            c.set_line_width(2); c.set_source_rgba(*hexc("#8FB8DE", 0.5))
            for yy in range(-190, 340, 60):
                c.move_to(-440, yy); c.line_to(440, yy)
            c.stroke()
            fit = 0.68
            c.translate(0, 30)
        elif STYLE == "K":
            pr = lambda: c.rectangle(-380, -430, 760, 900)
            sh(pr, 0.18); pr(); c.set_source_rgba(1, 1, 1, 1); c.fill()
            c.rectangle(-340, -390, 680, 680); c.set_source_rgba(*hexc(STY["bg"][sc])); c.fill()
            for tx, ta in ((-300, -18), (300, 18)):  # tape
                c.save(); c.translate(tx, -430); c.rotate(math.radians(ta)); c.rectangle(-70, -22, 140, 44)
                c.set_source_rgba(*hexc("#F3E7C9", 0.85)); c.fill(); c.restore()
            fit = 0.62
        else:  # M torn paper
            rng = np.random.default_rng(sc + 21)
            pts = []
            for i in range(41): pts.append((-420 + i * 21, -420 + rng.uniform(-7, 7)))
            for i in range(41): pts.append((420 + rng.uniform(-7, 7), -420 + i * 21))
            for i in range(41): pts.append((420 - i * 21, 420 + rng.uniform(-9, 9)))
            for i in range(41): pts.append((-420 + rng.uniform(-7, 7), 420 - i * 21))
            def tp():
                c.move_to(*pts[0])
                for q in pts[1:]: c.line_to(*q)
                c.close_path()
            sh(tp, 0.15); tp(); c.set_source_rgba(*hexc(STY["bg"][sc])); c.fill()
            for tx, ty, ta in ((-400, -400, -40), (400, -400, 40)):
                c.save(); c.translate(tx, ty); c.rotate(math.radians(ta)); c.rectangle(-75, -24, 150, 48)
                c.set_source_rgba(*hexc("#F3E7C9", 0.8)); c.fill(); c.restore()
            fit = 0.76
        if STYLE == "K":
            c.translate(0, -50)
        c.scale(fit, fit); c.translate(-540, -(CY - 330))
    if STYLE == "G":  # sticky note slaps on, slightly rotated
        k = min(1, lt / 0.22); s = 1.25 - 0.25 * (1 - (1 - k) ** 3)
        rot = [-2.5, 2.0, -1.5, 2.5][sc]
        c.translate(540, 800); c.rotate(math.radians(rot)); c.scale(s, s)
        c.set_source_rgba(0, 0, 0, 0.28); c.rectangle(-400 + 14, -400 + 18, 800, 800); c.fill()
        c.set_source_rgba(*hexc(STY["bg"][sc])); c.rectangle(-400, -400, 800, 800); c.fill()
        c.set_source_rgba(0, 0, 0, 0.06); c.rectangle(-400, -400, 800, 70); c.fill()
        c.set_source_rgba(*hexc("#D33A3A")); c.arc(0, -365, 20, 0, 6.3); c.fill()  # push pin
        c.set_source_rgba(1, 1, 1, 0.5); c.arc(-6, -371, 6, 0, 6.3); c.fill()
        c.scale(0.78, 0.78); c.translate(-540, -(CY - 330))
    if STYLE == "H":
        px0, py0, px1, py1 = 70, 380, 1010, 1160
        c.set_source_rgba(*hexc(STY["bg"][sc])); c.rectangle(px0, py0, px1 - px0, py1 - py0); c.fill()
        c.save(); c.rectangle(px0, py0, px1 - px0, py1 - py0); c.clip()
        for yy in range(py0, py1, 22):  # halftone dots
            for xx in range(px0 + (11 if (yy // 22) % 2 else 0), px1, 22):
                rr = 2 + 5 * max(0, (yy - py0) / (py1 - py0) - 0.2)
                c.arc(xx, yy, rr, 0, 6.3); c.new_sub_path()
        c.set_source_rgba(0, 0, 0, 0.07); c.fill()
        if sc in (0, 1):  # speed lines burst
            for i in range(28):
                a = i * 6.283 / 28
                c.move_to(540 + 330 * math.cos(a), 700 + 330 * math.sin(a)); c.line_to(540 + 800 * math.cos(a), 700 + 800 * math.sin(a))
            c.set_line_width(3); c.set_source_rgba(0, 0, 0, 0.12); c.stroke()
        shake = 5 * math.sin(lt * 70) * max(0, 1 - lt / 0.25)
        c.translate(shake, 0)
        c.translate(540, 770); c.scale(0.92, 0.92); c.translate(-540, -(CY - 300))
    if STYLE == "C":
        s = ease_back(lt / 0.32) * (1 + 0.012 * lt)
        c.translate(540, CY - 250); c.scale(s, s); c.translate(-540, -(CY - 250))
        # big soft circle behind the action
        c.new_path(); c.arc(540, CY - 300, 400, 0, 6.3); c.set_source_rgba(1, 1, 1, 0.16); c.fill()
    draw_scene(p, sc, t, lt)
    if STYLE == "H":
        c.restore()
    c.restore()
    if STYLE == "H":
        c.set_line_width(12); c.set_source_rgba(0, 0, 0, 1); c.rectangle(70, 380, 940, 780); c.stroke()

    buf = surf.get_data()
    arr = np.ndarray((H, W, 4), np.uint8, buf)
    img = Image.fromarray(arr[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)

    if STYLE == "A":
        if sc == 0:
            text_center(d, 290, [BRAND], font("CourierPrime-Bold.ttf", 26), "#222222")
            text_center(d, 335, ["How to Answer", "a Phone Call"], font("Gelasio-Bold.ttf", 76), "#1A1A1A", 1.12)
        if li > 0:
            f = font("Inter-ExtraBold.ttf", 46)
            text_center(d, 1150, wrap(d, LINES[li], f, 780), f, "#141414", 1.22)

    elif STYLE == "B":
        if sc == 0:
            f = font("PatrickHand.ttf", 96)
            text_center(d, 330, ["How to Answer", "a Phone Call"], f, "#2A2420", 1.0)
            # scribble underline
        if li > 0:
            f = font("PatrickHand.ttf", 64)
            lines = wrap(d, LINES[li], f, 820)
            prog = min(1, (t - segs[li]["start"] + 0.05) / 0.35)
            for i, ln in enumerate(lines):
                tw = d.textlength(ln, font=f); y = 1170 + i * 80
                hl = Image.new("RGBA", img.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
                x0 = (W - tw) / 2 - 18
                hd.rounded_rectangle([x0, y + 14, x0 + (tw + 36) * prog, y + 74], 12, fill=(255, 226, 77, 170))
                img.paste(hl, (0, 0), hl)
                d = ImageDraw.Draw(img)
                d.text(((W - tw) / 2, y), ln, font=f, fill="#2A2420")

    elif STYLE == "C":
        if sc == 0:
            # tilted title sticker
            f = font("Poppins-Black.ttf", 84)
            lab = Image.new("RGBA", (900, 330), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rounded_rectangle([14, 14, 886, 316], 36, fill="#111111")
            ld.rounded_rectangle([0, 0, 872, 302], 36, fill="#FFFFFF", outline="#111111", width=8)
            for i, ln in enumerate(["HOW TO ANSWER", "A PHONE CALL"]):
                tw = ld.textlength(ln, font=f); ld.text(((872 - tw) / 2, 40 + i * 112), ln, font=f, fill="#111111")
            s = ease_back(t / 0.35)
            lab = lab.rotate(3, expand=True, resample=Image.BICUBIC)
            lw_, lh_ = max(1, int(lab.width * s)), max(1, int(lab.height * s))
            lab = lab.resize((lw_, lh_), Image.BICUBIC)
            img.paste(lab, (540 - lw_ // 2, 330 - lh_ // 2), lab); d = ImageDraw.Draw(img)
        if li > 0:
            # 1-3 word chunks, active word highlighted
            ws = WT[li]
            chunks, cur = [], []
            for w in ws:
                cur.append(w)
                if len(cur) == 3 or w[0][-1] in ",.?":
                    chunks.append(cur); cur = []
            if cur:
                chunks.append(cur)
            ch = chunks[0]
            for cc in chunks:
                if t >= cc[0][1] - 0.03:
                    ch = cc
            words = [w[0].upper() for w in ch]
            size = 96
            while True:
                f = font("Poppins-Black.ttf", size)
                space = d.textlength(" ", font=f)
                widths = [d.textlength(w, font=f) for w in words]
                total = sum(widths) + space * (len(words) - 1)
                if total <= 940 or size <= 60:
                    break
                size -= 4
            layer = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
            x = (W - total) / 2
            for (w, ws_, we_), wd, txt in zip(ch, widths, words):
                active = ws_ - 0.03 <= t < we_ + 0.25
                ld.text((x, 60), txt, font=f, fill="#FFE14D" if active else "#FFFFFF", stroke_width=12, stroke_fill="#111111")
                x += wd + space
            s = ease_back((t - ch[0][1]) / 0.18) * 0.15 + 0.85
            nw, nh = int(W * s), int(260 * s)
            layer = layer.resize((nw, nh), Image.BICUBIC)
            img.paste(layer, ((W - nw) // 2, 1210 - nh // 2 + 130), layer)
    elif STYLE == "D":
        if sc == 0:
            text_center(d, 270, [BRAND], font("Kalam.ttf", 34), "#E9C46A")
            text_center(d, 320, ["How to Answer", "a Phone Call"], font("CabinSketch.ttf", 92), "#F4F1E8", 1.05)
        if li > 0:
            f = font("Kalam.ttf", 58)
            text_center(d, 1150, wrap(d, LINES[li], f, 840), f, "#F4F1E8", 1.2)
        img = chalkify(img)
    elif STYLE == "E":
        fm = font("CourierPrime-Bold.ttf", 30)
        d.text((70, 100), BRAND + "  /  SECTION 01", font=fm, fill="#EAF4FF")
        d.text((W - 70 - d.textlength(f"FIG. {sc + 1}", font=fm), 100), f"FIG. {sc + 1}", font=fm, fill="#FFD166")
        if sc == 0:
            f = font("CourierPrime-Bold.ttf", 66)
            d.rectangle([110, 240, 970, 470], outline="#EAF4FF", width=4)
            d.line([110, 300, 970, 300], fill="#EAF4FF", width=3)
            d.text((130, 252), "PROCEDURE 01", font=font("CourierPrime-Bold.ttf", 34), fill="#FFD166")
            text_center(d, 318, ["HOW TO ANSWER", "A PHONE CALL"], f, "#EAF4FF", 1.05)
        if li > 0:
            f = font("CourierPrime-Bold.ttf", 50)
            lines = wrap(d, LINES[li], f, 860)
            n = int((t - segs[li]["start"] + 0.05) * 45)  # typewriter reveal
            shown = []
            for ln in lines:
                shown.append(ln[:max(0, n)]); n -= len(ln)
            text_center(d, 1170, shown, f, "#EAF4FF", 1.25)
    elif STYLE == "F":
        if sc == 0:
            text_center(d, 300, [" ".join(BRAND)], font("Inter-Bold.ttf", 24), "#5BF0A5")
            text_center(d, 350, ["How to Answer", "a Phone Call"], font("Inter-ExtraBold.ttf", 80), "#F2F2F2", 1.1)
        if li > 0:
            KEY = {1: {"stare"}, 2: {"green", "button?"}, 3: {"Congratulations."}, 4: {"phone", "calls."}}[li]
            f = font("Inter-ExtraBold.ttf", 52)
            lines = wrap(d, LINES[li], f, 820)
            a = min(1, (t - segs[li]["start"] + 0.05) / 0.25)
            for i, ln in enumerate(lines):
                ws = ln.split(" "); sp = d.textlength(" ", font=f)
                x = (W - d.textlength(ln, font=f)) / 2; y = 1160 + i * 66 + (1 - a) * 20
                for w in ws:
                    col = (91, 240, 165) if w in KEY else (242, 242, 242)
                    col = tuple(int(17 + (cc - 17) * a) for cc in col)
                    d.text((x, y), w, font=f, fill=col); x += d.textlength(w, font=f) + sp
    elif STYLE == "G":
        if sc == 0:
            lab = Image.new("RGBA", (860, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rectangle([10, 10, 850, 190], fill="#FFFFFF")
            f = font("PermanentMarker.ttf", 70)
            tw = ld.textlength("How to Answer a Call", font=f)
            ld.text(((860 - tw) / 2, 50), "How to Answer a Call", font=f, fill="#1A1A1A")
            ld.rectangle([330, 0, 530, 34], fill=(240, 230, 200, 200))  # tape
            lab = lab.rotate(1.5, expand=True, resample=Image.BICUBIC)
            img.paste(lab, (540 - lab.width // 2, 140), lab); d = ImageDraw.Draw(img)
        if li > 0:
            f = font("PermanentMarker.ttf", 54)
            lines = wrap(d, LINES[li], f, 820)
            hh = 40 + len(lines) * 72
            lab = Image.new("RGBA", (W, hh + 20), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rectangle([60, 10, W - 60, hh + 10], fill="#FFFFFF")
            for i, ln in enumerate(lines):
                tw = ld.textlength(ln, font=f); ld.text(((W - tw) / 2, 22 + i * 72), ln, font=f, fill="#1A1A1A")
            lab = lab.rotate(-1, resample=Image.BICUBIC)
            img.paste(lab, (0, 1300), lab); d = ImageDraw.Draw(img)
    elif STYLE in "IJKM":
        if sc == 0:
            text_center(d, 150, [BRAND], font("CourierPrime-Bold.ttf", 26), "#222222")
            text_center(d, 192, ["How to Answer", "a Phone Call"], font("Gelasio-Bold.ttf", 70), "#1A1A1A", 1.1)
        if STYLE == "K":
            ex = "Exhibit " + "ABCD"[sc]
            lab = pil_text_surface([ex], font("Kalam.ttf", 54), "#333333")
            # re-draw label onto PIL image, rotated with the photo
            f = font("Kalam.ttf", 54); li_ = Image.new("RGBA", (500, 90), (0, 0, 0, 0)); ld = ImageDraw.Draw(li_)
            ld.text(((500 - ld.textlength(ex, font=f)) / 2, 6), ex, font=f, fill="#333333")
            li_ = li_.rotate(-[-2.0, 1.6, -1.2, 2.0][sc], expand=True, resample=Image.BICUBIC)
            img.paste(li_, (540 - li_.width // 2, 1138 - li_.height // 2), li_); d = ImageDraw.Draw(img)
        if li > 0:
            f = font("Inter-ExtraBold.ttf", 46)
            lines = wrap(d, LINES[li], f, 800)
            y0 = {"I": 1290, "J": 1240, "K": 1330, "M": 1310}[STYLE]
            if STYLE == "M":  # taped white strip
                hh = 30 + len(lines) * 58
                lab = Image.new("RGBA", (W, hh + 60), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
                ld.rectangle([90, 20, W - 90, hh + 20], fill="#FFFFFF")
                ld.rectangle([470, 4, 610, 40], fill=(243, 231, 201, 210))
                for i, ln in enumerate(lines):
                    ld.text(((W - ld.textlength(ln, font=f)) / 2, 34 + i * 58), ln, font=f, fill="#141414")
                lab = lab.rotate(-0.8, resample=Image.BICUBIC)
                img.paste(lab, (0, y0 - 30), lab); d = ImageDraw.Draw(img)
            else:
                text_center(d, y0, lines, f, "#141414", 1.22)
    elif STYLE == "L":
        def sticky(img, lines, f, cy, rot, col, pad=34, lh=None):
            lh = lh or int(f.size * 1.25)
            tmp = ImageDraw.Draw(img)
            wmax = max(tmp.textlength(l, font=f) for l in lines)
            w_, h_ = int(wmax + pad * 2), int(len(lines) * lh + pad * 2 - (lh - f.size))
            lab = Image.new("RGBA", (w_ + 30, h_ + 30), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.rectangle([12, 14, w_ + 12, h_ + 14], fill=(0, 0, 0, 40))
            ld.rectangle([0, 0, w_, h_], fill=col)
            ld.rectangle([0, 0, w_, 22], fill=tuple(int(cc * 0.93) for cc in col))
            for i, ln in enumerate(lines):
                ld.text(((w_ - ld.textlength(ln, font=f)) / 2, pad + i * lh), ln, font=f, fill="#1A1A1A")
            lab = lab.rotate(rot, expand=True, resample=Image.BICUBIC)
            img.paste(lab, (540 - lab.width // 2, int(cy - lab.height / 2)), lab)
        if sc == 0:
            text_center(d, 150, [BRAND], font("CourierPrime-Bold.ttf", 26), "#222222")
            sticky(img, ["How to Answer", "a Phone Call"], font("PermanentMarker.ttf", 72), 330, 2, (255, 229, 102))
        if li > 0:
            f = font("PermanentMarker.ttf", 50)
            k = min(1, (t - segs[li]["start"] + 0.05) / 0.18)
            lines = wrap(d, LINES[li], f, 760)
            sticky(img, lines, f, 1230 - (1 - k) * 30, [-1.5, 1.2, -1.0, 1.5, -1.2][li], (255, 229, 102))
        d = ImageDraw.Draw(img)
    elif STYLE == "H":
        if sc == 0:
            f = font("Bangers.ttf", 112)
            for dx, col in ((8, "#111111"), (0, "#FFD60A")):
                text_center(d, 110 + dx, ["HOW TO ANSWER A"], f, col, stroke=6, sfill="#111111")
            f2 = font("Bangers.ttf", 128)
            for dx, col in ((8, "#111111"), (0, "#E63946")):
                text_center(d, 212 + dx, ["PHONE CALL!"], f2, col, stroke=6, sfill="#111111")
        if sc in (0, 1):  # sound effect
            fx = font("Bangers.ttf", 90)
            k = int(t * 4) % 2
            txt = "RING! RING!" if sc == 0 else "BZZZ!"
            pos = (650, 450) if sc == 0 else (600, 430)
            lab = Image.new("RGBA", (420, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(lab)
            ld.text((10, 10), txt, font=fx, fill="#FFD60A", stroke_width=6, stroke_fill="#111111")
            lab = lab.rotate(8 if k else 4, expand=True, resample=Image.BICUBIC)
            img.paste(lab, (pos[0] - 120, pos[1] - 60), lab); d = ImageDraw.Draw(img)
        if li > 0:
            f = font("ComicNeue.ttf", 48)
            lines = wrap(d, LINES[li].upper(), f, 820)
            hh = 30 + len(lines) * 60
            d.rectangle([100 + 8, 1130 + 8, 980 + 8, 1130 + hh + 8], fill="#111111")
            d.rectangle([100, 1130, 980, 1130 + hh], fill="#FFE45C", outline="#111111", width=6)
            text_center(d, 1146, lines, f, "#111111", 1.25)
    return img


import os
if os.environ.get("FRAMES"):
    for tt in os.environ["FRAMES"].split(","):
        render(int(float(tt) * FPS)).resize((540, 960)).save(f"{OUT}_{tt}.png")
    sys.exit()
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", VOICE, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
for fi in range(NF):
    ff.stdin.write(render(fi).tobytes())
ff.stdin.close(); ff.wait()
print("done", OUT, NF, "frames")
