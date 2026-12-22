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


# ---------------------------------------------------------------- characters (v2: smooth hand-drawn curves, modelled on the reference)
INK = "#222222"


def _cr(pts, closed):
    """Catmull-Rom spline -> list of cubic segments (p1, c1, c2, p2)."""
    n = len(pts)
    segs = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1 = pts[i]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        segs.append((p1, c1, c2, p2))
    return segs


def smooth(p, pts, fill=None, stroke=INK, lw=6, closed=True, alpha=1.0):
    c = p.c
    def path():
        c.new_path(); c.move_to(*pts[0])
        for _, c1, c2, p2 in _cr(pts, closed):
            c.curve_to(*c1, *c2, *p2)
        if closed:
            c.close_path()
    if fill:
        path(); c.set_source_rgba(*hexc(fill, alpha)); c.fill()
    if stroke:
        path(); c.set_source_rgba(*hexc(stroke, alpha)); c.set_line_width(lw)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


def _off(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def shadow(c, w=75):
    c.new_path(); c.save(); c.scale(1, 0.16); c.arc(0, 10 / 0.16, w, 0, 6.3); c.restore()
    c.set_source_rgba(0, 0, 0, 0.08); c.fill()


def face(p, cx, cy, kind="neutral", look=(0, 0), talk=False, blink=False, sep=18, alpha=1.0):
    lx, ly = look[0] * 4, look[1] * 3
    for ex in (-sep, sep):
        x, y = cx + ex + lx, cy + ly
        if blink:
            smooth(p, [(x - 7, y + 1), (x, y + 3), (x + 7, y + 1)], None, INK, 3.5, False, alpha)
        elif kind in ("shock", "panic"):
            p.c.new_path(); p.c.save(); p.c.translate(x, y); p.c.scale(1, 1.25); p.c.arc(0, 0, 8.5, 0, 6.3); p.c.restore()
            p.c.set_source_rgba(1, 1, 1, alpha); p.c.fill_preserve(); p.c.set_source_rgba(*hexc(INK, alpha)); p.c.set_line_width(3); p.c.stroke()
            p.c.new_path(); p.c.arc(x + lx * 0.4, y + 1, 4, 0, 6.3); p.c.set_source_rgba(*hexc(INK, alpha)); p.c.fill()
        elif kind == "happy":
            smooth(p, [(x - 7, y + 2), (x, y - 4), (x + 7, y + 2)], None, INK, 4, False, alpha)
        else:
            p.c.new_path(); p.c.save(); p.c.translate(x, y); p.c.scale(1, 1.4); p.c.arc(0, 0, 4.6, 0, 6.3); p.c.restore()
            p.c.set_source_rgba(*hexc(INK, alpha)); p.c.fill()
            if kind == "flat":  # heavy lids
                smooth(p, [(x - 9, y - 4), (x, y - 5), (x + 9, y - 4)], None, INK, 4, False, alpha)
    if kind == "suspicious":
        smooth(p, [(cx - sep - 10, cy - 20), (cx - sep, cy - 17), (cx - sep + 9, cy - 12)], None, INK, 4, False, alpha)
        smooth(p, [(cx + sep - 9, cy - 16), (cx + sep + 10, cy - 17)], None, INK, 4, False, alpha)
    if kind == "panic":
        smooth(p, [(cx - sep - 9, cy - 14), (cx - sep + 8, cy - 20)], None, INK, 3.5, False, alpha)
        smooth(p, [(cx + sep - 8, cy - 20), (cx + sep + 9, cy - 14)], None, INK, 3.5, False, alpha)
    my = cy + 30
    if talk or kind in ("shock", "talk"):
        p.c.new_path(); p.c.save(); p.c.translate(cx, my); p.c.scale(0.8, 1.05); p.c.arc(0, 0, 9, 0, 6.3); p.c.restore()
        p.c.set_source_rgba(1, 1, 1, alpha); p.c.fill_preserve(); p.c.set_source_rgba(*hexc(INK, alpha)); p.c.set_line_width(3.5); p.c.stroke()
    elif kind == "happy":
        smooth(p, [(cx - 13, my - 4), (cx, my + 6), (cx + 13, my - 4)], None, INK, 4, False, alpha)
    elif kind == "panic":
        smooth(p, [(cx - 12, my), (cx - 6, my - 4), (cx, my), (cx + 6, my - 4), (cx + 12, my)], None, INK, 3.5, False, alpha)
    elif kind == "suspicious":
        smooth(p, [(cx - 9, my + 1), (cx + 9, my - 2)], None, INK, 4, False, alpha)
    else:
        smooth(p, [(cx - 8, my), (cx, my + 1), (cx + 8, my)], None, INK, 4, False, alpha)


MUM_HAIR = [(-56, 44), (-64, 8), (-60, -30), (-42, -55), (-12, -65), (20, -62), (46, -48), (61, -20), (63, 14), (57, 44),
            (49, 36), (47, 6), (38, -18), (16, -26), (-8, -24), (-30, -14), (-44, 6), (-48, 36)]


def mum_head(p, x, y, s=1.0, face_kind="neutral", look=(0, 0), talk=False, alpha=1.0, blink=False, glasses=False):
    c = p.c
    c.save(); c.translate(x, y); c.scale(s, s)
    hair, dark = STY["hair"], "#7E4A22"
    p.c.new_path(); c.arc(-4, -86, 27, 0, 6.3)  # bun
    c.set_source_rgba(*hexc(hair, alpha)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, alpha)); c.set_line_width(6); c.stroke()
    smooth(p, [(-18, -94), (-6, -104), (8, -96)], None, dark, 3, False, alpha)
    c.new_path(); c.save(); c.scale(1, 1.06); c.arc(0, 0, 57, 0, 6.3); c.restore()
    c.set_source_rgba(1, 1, 1, alpha); c.fill_preserve(); c.set_source_rgba(*hexc(INK, alpha)); c.set_line_width(6); c.stroke()
    smooth(p, MUM_HAIR, hair, INK, 6, True, alpha)
    smooth(p, [(4, -27), (18, -44), (36, -52)], None, dark, 3, False, alpha)
    face(p, 0, 8, face_kind, look, talk, blink, 18, alpha)
    if glasses:
        for ex in (-18, 18):
            c.new_path(); c.arc(ex, 9, 14, 0, 6.3); c.set_source_rgba(*hexc(INK, alpha)); c.set_line_width(3.5); c.stroke()
        smooth(p, [(-4, 9), (0, 7), (4, 9)], None, INK, 3.5, False, alpha)
    c.restore()


MUM_ARMS = {
    "down": ([(-32, -252), (-56, -205), (-66, -152)], [(32, -252), (56, -205), (66, -152)]),
    "cert": ([(-30, -252), (-64, -212), (-98, -210)], [(30, -252), (64, -212), (98, -210)]),
    "point": ([(-32, -252), (-56, -205), (-66, -152)], [(30, -252), (64, -272), (96, -312)]),
    "hips": ([(-30, -252), (-62, -208), (-40, -172)], [(30, -252), (62, -208), (40, -172)]),
    "back": ([(-30, -252), (-42, -205), (-30, -170)], [(30, -252), (42, -205), (30, -170)]),
    "cheek": ([(-32, -252), (-56, -205), (-66, -152)], [(30, -252), (58, -222), (44, -300)]),
}
MUM_DRESS = [(-14, -278), (14, -278), (30, -270), (38, -248), (47, -205), (58, -155), (68, -118), (36, -110), (0, -107),
             (-36, -110), (-68, -118), (-58, -155), (-47, -205), (-38, -248), (-30, -270)]


def mum(p, x, y, s=1.0, face="neutral", pose="down", blink=False, lean=0.0, look=(0, 0), glasses=False, talk=False):
    c = p.c
    c.save(); c.translate(x, y); c.scale(s, s)
    if STY["shadow"]:
        shadow(c)
    smooth(p, [(-18, -112), (-20, -50), (-22, 0), (-40, 3)], None, INK, 5.5, False)
    smooth(p, [(18, -112), (20, -50), (22, 0), (40, 3)], None, INK, 5.5, False)
    c.save(); c.translate(0, -112); c.rotate(math.radians(lean)); c.translate(0, 112)
    la, ra = MUM_ARMS[pose]
    if pose in ("back",):
        smooth(p, la, None, INK, 5.5, False); smooth(p, ra, None, INK, 5.5, False)
    smooth(p, MUM_DRESS, STY["dress"], INK, 6)
    smooth(p, [(-12, -272), (0, -262), (12, -272)], None, "#465F88", 3, False)
    if pose not in ("back",):
        smooth(p, la, None, INK, 5.5, False); smooth(p, ra, None, INK, 5.5, False)
    mum_head(p, 0, -340, 1.0, face, look, talk, 1.0, blink, glasses)
    c.restore(); c.restore()


KID_HAIR = [(-52, 4), (-56, -26), (-40, -50), (-12, -60), (20, -58), (44, -44), (56, -20), (53, 4), (44, -8), (36, -20),
            (22, -14), (12, -26), (-2, -16), (-16, -26), (-28, -14), (-42, -18), (-47, -2)]
KID_TEE = [(-14, -140), (14, -140), (32, -134), (50, -120), (58, -98), (42, -90), (37, -100), (38, -50), (36, -2), (0, 2),
           (-36, -2), (-38, -50), (-37, -100), (-42, -90), (-58, -98), (-50, -120), (-32, -134)]


def kid(p, x, y, s=1.0, face="neutral", pose="phone", blink=False, look=(0, 0), seated=True, t=0.0, screen_fn=None):
    """The child: short dark hair, green t-shirt. (x, y) = hip on the seat (seated) or between the feet."""
    c = p.c
    c.save(); c.translate(x, y if seated else y - 122); c.scale(s, s)
    if not seated and STY["shadow"]:
        c.save(); c.translate(0, 122); shadow(c, 62); c.restore()
    smooth(p, [(-16, 14), (-18, 70), (-19, 120), (-36, 123)], None, INK, 5.5, False)
    smooth(p, [(16, 14), (18, 70), (19, 120), (36, 123)], None, INK, 5.5, False)
    smooth(p, [(-36, -6), (36, -6), (38, 20), (0, 24), (-38, 20)], STY["trousers"], INK, 5)
    smooth(p, KID_TEE, STY["kid_shirt"], INK, 6)
    if pose == "phone":
        tap = 3 * math.sin(t * 22)
        smooth(p, [(-50, -98), (-50, -64), (-16, -60)], None, INK, 5.5, False)
        smooth(p, [(50, -98), (50, -64), (16, -60 + tap)], None, INK, 5.5, False)
        p.rrect(-21, -114, 42, 68, 9, fill=STY["phone"], lw=4.5)
        p.rrect(-15, -107, 30, 52, 5, fill="#CDE7F7", lw=2.5)
        if screen_fn:
            screen_fn()
    elif pose == "cert":
        smooth(p, [(-50, -98), (-70, -80), (-94, -86)], None, INK, 5.5, False)
        smooth(p, [(50, -98), (70, -80), (94, -86)], None, INK, 5.5, False)
    else:
        smooth(p, [(-50, -98), (-52, -60), (-50, -26)], None, INK, 5.5, False)
        smooth(p, [(50, -98), (52, -60), (50, -26)], None, INK, 5.5, False)
    hc = -196
    c.new_path(); c.save(); c.translate(0, hc); c.scale(1, 1.03); c.arc(0, 0, 53, 0, 6.3); c.restore()
    c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(6); c.stroke()
    smooth(p, _off(KID_HAIR, 0, hc), STY["kid_hair"], INK, 6)
    globals()["face"](p, 0, hc + 12, face, look, False, blink, 17)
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
