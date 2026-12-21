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
}[STYLE]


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
            p.circle(ex, ey, 11, fill="#FFFFFF", lw=3.5)
            c.new_path(); c.arc(ex, ey + 1, 5, 0, 6.3); c.set_source_rgba(*hexc(ink)); c.fill()
        else:
            c.new_path(); c.arc(ex, ey, 5.5, 0, 6.3); c.set_source_rgba(*hexc(ink)); c.fill()
    if face == "happy":
        p.arc(0, hy + 24, 16, 20, 160, lw=4.5)
    elif face == "shock":
        p.ellipse(0, hy + 36, 8, 11, fill="#FFFFFF", lw=4)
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
    p.rrect(-18, -36, 36, 64, 5, fill="#CDE7F7", lw=3)
    c.restore()
    if ring:
        k = int(t * 4) % 2
        for i, r in enumerate((52, 78)):
            if i <= k:
                p.arc(x + 4, y, r, -40, 40, lw=5, color=STY["accent"])
                p.arc(x - 4, y, r, 140, 220, lw=5, color=STY["accent"])


def side_table(p, x, y):
    p.rrect(x - 95, y - 14, 190, 18, 6, fill="#D9B48F")
    p.line([(x - 78, y + 4), (x - 78, y + 120)]); p.line([(x + 78, y + 4), (x + 78, y + 120)])


def big_phone(p, x, y, t, lt):
    """Close-up incoming call screen with red/green buttons; green one pulses then gets pressed."""
    c = p.c
    p.rrect(x - 190, y - 340, 380, 680, 46, fill=STY["phone"])
    p.rrect(x - 165, y - 300, 330, 590, 26, fill="#F4F7FB", lw=4)
    # caller avatar
    p.circle(x, y - 160, 58, fill="#E9DFF5", lw=4)
    p.circle(x, y - 175, 20, fill="#FFFFFF", lw=4)
    p.arc(x, y - 125, 34, 200, 340, lw=4)
    # buttons
    p.circle(x - 85, y + 170, 48, fill=STY["red"])
    p.line([(x - 108, y + 170), (x - 62, y + 170)], lw=9, color="#FFFFFF")
    pulse = 1 + 0.08 * math.sin(lt * 9)
    pressed = lt > 1.7
    r = 48 * (0.88 if pressed else pulse)
    p.circle(x + 85, y + 170, r, fill=STY["green"])
    # handset glyph
    p.arc(x + 85, y + 178, 20, 200, 340, lw=9, color="#FFFFFF")
    if pressed:
        rr = 48 + (lt - 1.7) * 160
        if rr < 140:
            p.circle(x + 85, y + 170, rr, stroke=STY["green"], lw=6)
    else:
        # bobbing hand-drawn arrow pointing at green
        b = 12 * math.sin(lt * 7)
        ax, ay = x + 245, y + 300 + b
        p.line([(ax, ay), (x + 150, y + 225 + b)], lw=8, color=STY["accent"] if STYLE != "C" else "#FFFFFF")
        p.line([(x + 150, y + 225 + b), (x + 190, y + 228 + b)], lw=8, color=STY["accent"] if STYLE != "C" else "#FFFFFF")
        p.line([(x + 150, y + 225 + b), (x + 160, y + 262 + b)], lw=8, color=STY["accent"] if STYLE != "C" else "#FFFFFF")


def certificate(p, x, y):
    p.rrect(x - 130, y - 80, 260, 160, 10, fill="#FFF3D6")
    p.rrect(x - 116, y - 66, 232, 132, 6, stroke="#C99A4E", lw=3)
    p.circle(x + 82, y + 42, 16, fill="#E8B04B", lw=3)


def sparkles(p, cx, cy, t):
    for i, (dx, dy) in enumerate(((-210, -230), (200, -260), (-240, -40), (235, -60), (-150, -340), (150, -370))):
        if (int(t * 5) + i) % 3 == 0:
            continue
        a = math.atan2(dy, dx)
        x0, y0 = cx + dx, cy + dy
        p.line([(x0, y0), (x0 + 26 * math.cos(a), y0 + 26 * math.sin(a))], lw=5,
               color=STY["accent"] if STYLE != "C" else "#FFFFFF")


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

    c.save()
    if STYLE == "C":
        s = ease_back(lt / 0.32) * (1 + 0.012 * lt)
        c.translate(540, CY - 250); c.scale(s, s); c.translate(-540, -(CY - 250))
        # big soft circle behind the action
        c.new_path(); c.arc(540, CY - 300, 400, 0, 6.3); c.set_source_rgba(1, 1, 1, 0.16); c.fill()
    draw_scene(p, sc, t, lt)
    c.restore()

    buf = surf.get_data()
    arr = np.ndarray((H, W, 4), np.uint8, buf)
    img = Image.fromarray(arr[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)

    # certificate label (text)
    if sc == 3:
        cy = CY - 220 * 1.1
        if STYLE == "C":
            s = ease_back(lt / 0.32) * (1 + 0.012 * lt)
            cy = (CY - 250) + (cy - (CY - 250)) * s
        f = font("PatrickHand.ttf" if STYLE == "B" else "Gelasio-Bold.ttf", 34)
        text_center(d, cy - 40, ["Phone", "Calls"], f, "#5A3E12", 1.05)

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
