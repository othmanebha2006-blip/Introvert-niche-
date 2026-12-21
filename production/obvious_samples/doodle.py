"""Style A ("Clean Doodle") drawing kit: the locked look of the obvious-advice series.

Import this from an episode file. Every shape is a cairo vector; text in pictures goes through
pil_text_surface() so it follows every cairo transform.
"""
import cairo, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONTS = os.environ.get("FONTS", os.path.join(os.path.dirname(__file__), "fonts"))
BRAND = "THE INTROVERT MANUAL"

STY = dict(
    lw=5.5, wob=0.0, boil=1, offset_fill=False,
    bg=["#F7EEF0", "#EEF2F4", "#EFF3EC", "#F2EEF6"],
    ink="#1E1E1E", skin="#FFFFFF", hair="#A3622F", dress="#5A77A6",
    phone="#3B3F4A", green="#6CBF7B", red="#D9645E", accent="#C9585E", paper="#FFFDF7",
    shadow=True, eye_fill="#FFFFFF", pupil="#1E1E1E", screen="#F4F7FB", wood="#D9B48F",
    kid_hair="#4A3427", kid_shirt="#8BAF86", trousers="#5B5F6B", sofa="#C9B7D9", sofa_dark="#B3A0C6",
    cert="#FFF3D6", cert_line="#C99A4E", seal="#E8B04B",
)


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


class Pen:
    def __init__(self, ctx):
        self.c = ctx

    @staticmethod
    def ell_pts(cx, cy, rx, ry, a0=0, a1=360, n=48):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    def _path(self, pts, closed):
        c = self.c
        c.new_path(); c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        if closed:
            c.close_path()

    def shape(self, pts, fill=None, stroke=True, closed=True, lw=None, alpha=1.0):
        c = self.c
        if fill:
            self._path(pts, closed); c.set_source_rgba(*hexc(fill, alpha)); c.fill()
        if stroke:
            self._path(pts, closed)
            c.set_source_rgba(*hexc(STY["ink"] if stroke is True else stroke, alpha))
            c.set_line_width(lw or STY["lw"])
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.stroke()

    def circle(self, cx, cy, r, fill=None, stroke=True, lw=None, alpha=1.0):
        self.shape(self.ell_pts(cx, cy, r, r)[:-1], fill, stroke, True, lw, alpha)

    def ellipse(self, cx, cy, rx, ry, fill=None, stroke=True, lw=None):
        self.shape(self.ell_pts(cx, cy, rx, ry)[:-1], fill, stroke, True, lw)

    def arc(self, cx, cy, r, a0, a1, lw=None, color=True):
        self.shape(self.ell_pts(cx, cy, r, r, a0, a1, 24), None, color, False, lw)

    def line(self, pts, lw=None, color=True, alpha=1.0):
        self.shape(pts, None, color, False, lw, alpha)

    def rrect(self, x, y, w, h, r, fill=None, stroke=True, lw=None, alpha=1.0):
        pts = []
        for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            pts += self.ell_pts(cx, cy, r, r, a, a + 90, 8)
        self.shape(pts, fill, stroke, True, lw, alpha)

    def dot(self, x, y, r, color=None):
        c = self.c
        c.new_path(); c.arc(x, y, r, 0, 6.3); c.set_source_rgba(*hexc(color or STY["ink"])); c.fill()


# ---------------------------------------------------------------- text
def font(name, size):
    return ImageFont.truetype(f"{FONTS}/{name}", size)


_LABELS = {}


def pil_text_surface(lines, f, color, width=None):
    key = (tuple(lines), f.path, f.size, color, width)
    if key not in _LABELS:
        tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        w = width or int(max(tmp.textlength(l, font=f) for l in lines) + 16)
        im = Image.new("RGBA", (w, int(f.size * 1.18 * len(lines)) + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f); d.text(((w - tw) / 2, 3 + i * f.size * 1.18), ln, font=f, fill=color)
        a = np.array(im).astype(np.float32); al = a[:, :, 3:4] / 255
        bgra = np.concatenate([a[:, :, [2, 1, 0]] * al, a[:, :, 3:4]], 2).astype(np.uint8)
        data = bytearray(bgra.tobytes())
        _LABELS[key] = (cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), data)
    return _LABELS[key][0]


def label(p, x, y, lines, fname="Inter-ExtraBold.ttf", size=30, color="#1E1E1E", alpha=1.0):
    """Centered text drawn in cairo space at (x, y)."""
    if isinstance(lines, str):
        lines = [lines]
    s = pil_text_surface(lines, font(fname, size), color)
    p.c.set_source_surface(s, x - s.get_width() / 2, y - s.get_height() / 2)
    p.c.paint_with_alpha(alpha)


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


def text_center(d, y, lines, f, fill, gap=1.15):
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y + i * f.size * gap), ln, font=f, fill=fill)


def ease_back(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def pop(p, cx, cy, k):
    """Scale-in around (cx, cy); call before drawing, restore after."""
    s = max(0.001, ease_back(k))
    p.c.save(); p.c.translate(cx, cy); p.c.scale(s, s); p.c.translate(-cx, -cy)


# ---------------------------------------------------------------- characters
def shadow(c, w=75):
    c.new_path(); c.save(); c.scale(1, 0.18); c.arc(0, 8 / 0.18, w, 0, 6.3); c.restore()
    c.set_source_rgba(0, 0, 0, 0.07); c.fill()


def eyes(p, hy, face, blink, look=(0, 0), sep=21):
    ey = hy + 8
    for ex in (-sep, sep):
        if blink:
            p.line([(ex - 7, ey), (ex + 7, ey)], lw=4)
        elif face in ("shock", "panic"):
            p.circle(ex, ey, 11, fill="#FFFFFF", lw=3.5)
            p.dot(ex + look[0] * 4, ey + 1 + look[1] * 4, 5)
        elif face == "flat":  # unimpressed: half-closed lids
            p.dot(ex + look[0] * 3, ey + 2 + look[1] * 3, 5.5)
            p.line([(ex - 10, ey - 3), (ex + 10, ey - 3)], lw=4)
        else:
            p.dot(ex + look[0] * 4, ey + look[1] * 4, 5.5)
    if face == "suspicious":
        p.line([(-32, ey - 22), (-10, ey - 16)], lw=4); p.line([(10, ey - 12), (32, ey - 12)], lw=4)


def mouth(p, hy, face, talk=False):
    if talk or face in ("shock", "talk"):
        p.ellipse(0, hy + 36, 8, 10 if talk else 11, fill="#FFFFFF", lw=4)
    elif face == "happy":
        p.arc(0, hy + 24, 16, 20, 160, lw=4.5)
    elif face == "panic":
        p.line([(-14, hy + 36), (-7, hy + 31), (0, hy + 36), (7, hy + 31), (14, hy + 36)], lw=4)
    elif face == "flat":
        p.line([(-12, hy + 36), (12, hy + 36)], lw=4.5)
    elif face == "suspicious":
        p.line([(-10, hy + 36), (10, hy + 33)], lw=4.5)
    else:
        p.line([(-9, hy + 34), (9, hy + 34)], lw=4.5)


def mum(p, x, y, s=1.0, face="neutral", pose="down", blink=False, lean=0.0, look=(0, 0), glasses=False, talk=False):
    """The mum (our main character): bun hair, blue dress. (x, y) = between the feet. lean = degrees, + leans right."""
    c = p.c
    c.save(); c.translate(x, y); c.scale(s, s)
    if STY["shadow"]:
        shadow(c)
    p.line([(-22, -120), (-26, 0), (-44, 0)])
    p.line([(22, -120), (26, 0), (44, 0)])
    c.save(); c.translate(0, -118); c.rotate(math.radians(lean)); c.translate(0, 118)
    if pose == "down":
        p.line([(-18, -255), (-58, -150)]); p.line([(18, -255), (58, -150)])
    elif pose == "cert":
        p.line([(-18, -255), (-70, -200), (-95, -205)]); p.line([(18, -255), (70, -200), (95, -205)])
    elif pose == "point":  # right arm points up-right (at a board)
        p.line([(-18, -255), (-58, -150)]); p.line([(18, -255), (90, -300)])
    elif pose == "hips":
        p.line([(-18, -255), (-62, -200), (-34, -160)]); p.line([(18, -255), (62, -200), (34, -160)])
    elif pose == "back":  # hands behind back
        p.line([(-18, -255), (-40, -170)]); p.line([(18, -255), (40, -170)])
    p.shape([(-24, -275), (24, -275), (66, -118), (-66, -118)], fill=STY["dress"])
    hy = -335
    p.circle(0, hy, 60, fill=STY["skin"])
    cap = Pen.ell_pts(0, hy, 63, 63, 185, 355, 30) + [(48, hy - 22), (20, hy - 30), (-10, hy - 24), (-40, hy - 12)]
    p.shape(cap, fill=STY["hair"])
    p.circle(6, hy - 82, 25, fill=STY["hair"])
    eyes(p, hy, face, blink, look)
    mouth(p, hy, face, talk)
    if glasses:
        for ex in (-21, 21):
            p.circle(ex, hy + 8, 15, lw=3.5)
        p.line([(-6, hy + 8), (6, hy + 8)], lw=3.5)
    c.restore(); c.restore()


def mum_head(p, x, y, s=1.0, face="neutral", look=(0, 0), talk=False, alpha=1.0):
    c = p.c
    c.save(); c.translate(x, y); c.scale(s, s)
    hy = 0
    p.circle(0, hy, 60, fill=STY["skin"], alpha=alpha)
    cap = Pen.ell_pts(0, hy, 63, 63, 185, 355, 30) + [(48, hy - 22), (20, hy - 30), (-10, hy - 24), (-40, hy - 12)]
    p.shape(cap, fill=STY["hair"], alpha=alpha)
    p.circle(6, hy - 82, 25, fill=STY["hair"], alpha=alpha)
    if alpha >= 1:
        eyes(p, hy, face, False, look); mouth(p, hy, face, talk)
    else:
        for ex in (-21, 21):
            c.new_path(); c.arc(ex + look[0] * 4, 8 + look[1] * 4, 5.5, 0, 6.3); c.set_source_rgba(*hexc(STY["ink"], alpha)); c.fill()
        p.line([(-9, 34), (9, 34)], lw=4.5, alpha=alpha)
    c.restore()


def kid(p, x, y, s=1.0, face="neutral", pose="phone", blink=False, look=(0, 0), seated=True, t=0.0, screen_fn=None):
    """The child: short dark hair, green t-shirt. (x, y) = hip point on the seat (seated) or between the feet."""
    c = p.c
    c.save(); c.translate(x, y if seated else y - 120); c.scale(s, s)
    if not seated and STY["shadow"]:
        c.save(); c.translate(0, 120); shadow(c, 65); c.restore()
    # legs
    p.shape([(-30, -4), (30, -4), (30, 18), (-30, 18)], fill=STY["trousers"], lw=4.5)
    p.line([(-16, 14), (-18, 120), (-34, 120)]); p.line([(16, 14), (18, 120), (34, 120)])
    # arms
    if pose == "phone":
        tap = 3 * math.sin(t * 22)
        p.line([(-30, -120), (-48, -60), (-12, -62)]); p.line([(30, -120), (48, -60), (14, -62 + tap)])
    elif pose == "cert":
        p.line([(-30, -120), (-62, -80), (-90, -86)]); p.line([(30, -120), (62, -80), (90, -86)])
    else:
        p.line([(-30, -120), (-48, -30)]); p.line([(30, -120), (48, -30)])
    # t-shirt
    p.shape([(-30, -132), (30, -132), (36, 0), (-36, 0)], fill=STY["kid_shirt"])
    if pose == "phone":
        p.rrect(-20, -112, 40, 66, 8, fill=STY["phone"], lw=4)
        p.rrect(-14, -105, 28, 50, 4, fill="#CDE7F7", lw=2.5)
        if screen_fn:
            screen_fn()
        p.line([(-12, -62), (-2, -62)], lw=5); p.line([(14, -62), (4, -62)], lw=5)
    hy = -190
    p.circle(0, hy, 55, fill=STY["skin"])
    hair = Pen.ell_pts(0, hy, 58, 58, 180, 360, 30) + [(56, hy - 8), (40, hy - 26), (26, hy - 14), (10, hy - 30), (-8, hy - 16),
                                                      (-26, hy - 30), (-40, hy - 14), (-56, hy - 8)]
    p.shape(hair, fill=STY["kid_hair"])
    eyes(p, hy, face, blink, look, sep=19)
    mouth(p, hy - 4, face)
    c.restore()


# ---------------------------------------------------------------- props
def sofa(p, x, y, w=420):
    """Sofa centred at x; y = top of the seat cushion."""
    p.rrect(x - w / 2, y - 150, w, 170, 30, fill=STY["sofa_dark"])
    p.rrect(x - w / 2 + 10, y, w - 20, 60, 18, fill=STY["sofa"])
    p.rrect(x - w / 2 - 40, y - 70, 70, 140, 26, fill=STY["sofa"])
    p.rrect(x + w / 2 - 30, y - 70, 70, 140, 26, fill=STY["sofa"])
    p.line([(x - w / 2 + 10, y + 60), (x - w / 2 + 10, y + 100)]); p.line([(x + w / 2 - 10, y + 60), (x + w / 2 - 10, y + 100)])


def bubble(p, x, y, lines, tail=(0, 60), size=30, k=1.0, think=False):
    """Speech bubble centred at (x, y). tail = offset of the tail tip from the centre."""
    if isinstance(lines, str):
        lines = [lines]
    s = pil_text_surface(lines, font("Inter-ExtraBold.ttf", size), "#1E1E1E")
    w, h = s.get_width() + 34, s.get_height() + 20
    pop(p, x + tail[0], y + tail[1], k)
    if think:
        p.ellipse(x, y, w / 2 + 24, h / 2 + 18, fill="#FFFFFF", lw=4.5)
        tx, ty = x + tail[0], y + tail[1]
        p.circle(x + tail[0] * 0.55, y + tail[1] * 0.62, 10, fill="#FFFFFF", lw=4)
        p.circle(tx, ty, 6, fill="#FFFFFF", lw=3.5)
    else:
        tx, ty = x + tail[0], y + tail[1]
        bx = max(x - w / 2 + 24, min(x + w / 2 - 50, tx - 12))
        p.rrect(x - w / 2, y - h / 2, w, h, 14, fill="#FFFFFF", lw=4.5)
        p.shape([(bx, y + h / 2 - 3), (bx + 26, y + h / 2 - 3), (tx, ty)], fill="#FFFFFF", stroke=False)
        p.line([(bx, y + h / 2), (tx, ty), (bx + 26, y + h / 2)], lw=4.5)
    p.c.set_source_surface(s, x - s.get_width() / 2, y - s.get_height() / 2); p.c.paint()
    p.c.restore()


def big_phone(p, x, y, w=380, h=680):
    """Phone close-up; returns the screen rect (x0, y0, w, h)."""
    p.rrect(x - w / 2, y - h / 2, w, h, 46, fill=STY["phone"])
    sx, sy, sw, sh = x - w / 2 + 24, y - h / 2 + 40, w - 48, h - 80
    p.rrect(sx, sy, sw, sh, 26, fill=STY["screen"], lw=4)
    return sx, sy, sw, sh


def chat_bubble(p, x, y, w, mine=False, h=46, k=1.0, text=None):
    pop(p, x + (w if mine else 0), y + h / 2, k)
    p.rrect(x, y, w, h, 18, fill="#CFE3FA" if mine else "#FFFFFF", lw=3.5)
    if text:
        label(p, x + w / 2, y + h / 2, text, "Inter-Bold.ttf", 22)
    else:
        for i in range(int((w - 30) / 46)):
            p.line([(x + 18 + i * 46, y + h / 2), (x + 52 + i * 46, y + h / 2)], lw=4, color="#B9BEC8")
    p.c.restore()


def tick(p, x, y, r=16, k=1.0, ok=True):
    pop(p, x, y, k)
    if ok:
        p.circle(x, y, r, fill="#E4F4E7", stroke="#6CBF7B", lw=3)
        p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], lw=3.5, color="#3F9B52")
    else:
        p.circle(x, y, r, fill="#FBE3E1", stroke="#D9645E", lw=3)
        p.line([(x - r * 0.4, y - r * 0.4), (x + r * 0.4, y + r * 0.4)], lw=3.5, color="#C94A43")
        p.line([(x - r * 0.4, y + r * 0.4), (x + r * 0.4, y - r * 0.4)], lw=3.5, color="#C94A43")
    p.c.restore()


def buzz(p, x, y, t, color=None):
    k = int(t * 4) % 2
    for i, r in enumerate((40, 62)):
        if i <= k:
            p.arc(x, y, r, -40, 40, lw=5, color=color or STY["accent"])
            p.arc(x, y, r, 140, 220, lw=5, color=color or STY["accent"])


def heart(p, x, y, r, fill="#E07A8B"):
    pts = [(x + r * 16 * math.sin(a) ** 3 / 16, y - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16)
           for a in np.linspace(0, 6.283, 60)]
    p.shape(pts, fill=fill, lw=4)


def cat_face(p, x, y, r, fill="#F2C48D"):
    p.shape([(x - r * 0.9, y - r * 0.3), (x - r * 0.75, y - r * 1.15), (x - r * 0.25, y - r * 0.8)], fill=fill, lw=4)
    p.shape([(x + r * 0.9, y - r * 0.3), (x + r * 0.75, y - r * 1.15), (x + r * 0.25, y - r * 0.8)], fill=fill, lw=4)
    p.ellipse(x, y, r, r * 0.85, fill=fill, lw=4)
    p.dot(x - r * 0.35, y - r * 0.1, r * 0.09); p.dot(x + r * 0.35, y - r * 0.1, r * 0.09)
    p.shape([(x - r * 0.1, y + r * 0.15), (x + r * 0.1, y + r * 0.15), (x, y + r * 0.27)], fill="#E07A8B", lw=3)
    for sgn in (-1, 1):
        for dy in (0.2, 0.35):
            p.line([(x + sgn * r * 0.3, y + r * dy), (x + sgn * r * 0.95, y + r * (dy - 0.08))], lw=3)


def certificate(p, x, y, text, w=300, h=170):
    p.rrect(x - w / 2, y - h / 2, w, h, 10, fill=STY["cert"])
    p.rrect(x - w / 2 + 14, y - h / 2 + 14, w - 28, h - 28, 6, stroke=STY["cert_line"], lw=3)
    p.circle(x + w / 2 - 48, y + h / 2 - 38, 16, fill=STY["seal"], lw=3)
    label(p, x, y - 6, text, "Gelasio-Bold.ttf", 44, "#5A3E12")


def sparkles(p, cx, cy, t, spread=1.0):
    for i, (dx, dy) in enumerate(((-210, -230), (200, -260), (-240, -40), (235, -60), (-150, -340), (150, -370))):
        if (int(t * 5) + i) % 3 == 0:
            continue
        a = math.atan2(dy, dx); x0, y0 = cx + dx * spread, cy + dy * spread
        p.line([(x0, y0), (x0 + 26 * math.cos(a), y0 + 26 * math.sin(a))], lw=5, color=STY["accent"])
