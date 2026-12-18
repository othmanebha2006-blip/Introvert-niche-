"""Tiny 2D animation engine for the psychology series (cairo + numpy + cv2).

World space = 1080x1920 at camera zoom 1. Angles in degrees: 0 = pointing down,
90 = pointing toward +x. Character pose angles are in "facing space" (positive = forward).
"""
import math, functools, os
import numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT_DIR = os.environ.get('FONT_DIR', '/tmp/claude-0/s/364516040362/scratchpad/fonts')

# ---------------------------------------------------------------- palette
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

AMBER = '#FFB547'; AMBER_D = '#E08A1E'; CORAL = '#FF5E7E'; INK = '#0B0F1E'
NAVY0 = '#0A0E1C'; NAVY1 = '#121931'; NAVY2 = '#1B2444'; SKY = '#7FA7FF'
WHITE = '#F6F8FF'; SHADE = '#B8C1D8'; HAIR = '#1A1F38'; HAIR_RIM = '#7480B8'

# ---------------------------------------------------------------- easing / tweens
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def ease(t):  # smooth in-out
    t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3
def back_out(t, s=1.9):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def prog(t, t0, dur): return clamp((t - t0) / dur) if dur > 0 else float(t >= t0)
def pop(t, t0, dur=0.28):  # 0 -> overshoot -> 1 scale
    return back_out(prog(t, t0, dur)) if t >= t0 else 0.0
def win(t, t0, t1, fin=0.2, fout=0.2):  # visibility envelope
    if t < t0 or t > t1: return 0.0
    return min(ease(prog(t, t0, fin)), ease(1 - prog(t, t1 - fout, fout)))
def keys(t, kf, fn=ease):
    """kf: list of (time, value) with value float or dict; holds at ends."""
    if t <= kf[0][0]: return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t <= t1:
            u = fn((t - t0) / (t1 - t0)) if t1 > t0 else 1
            if isinstance(v0, dict):
                return {k: lerp(v0[k], v1.get(k, v0[k]), u) for k in v0}
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
            return lerp(v0, v1, u)
    return kf[-1][1]

def V(a, l):  # vector from angle
    r = math.radians(a); return (math.sin(r) * l, math.cos(r) * l)
def add(p, q): return (p[0] + q[0], p[1] + q[1])

# ---------------------------------------------------------------- cairo <-> numpy
def new_surface(w=W, h=H): return cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
def surf_np(s):
    s.flush(); return np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data())
def np_surface(arr):
    arr = np.ascontiguousarray(arr)
    _KEEP.append(arr)
    if len(_KEEP) > 64: del _KEEP[:32]
    return cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, arr.shape[1], arr.shape[0])
_KEEP = []
def over(dst, src):  # premultiplied BGRA float32 over
    a = src[..., 3:4] / 255.0
    dst[..., :3] = src[..., :3] + dst[..., :3] * (1 - a)
    return dst

# ---------------------------------------------------------------- text
@functools.lru_cache(maxsize=4096)
def text_img(txt, size, weight='Black', color=WHITE, font='Nunito', track=0, shadow=True, stroke=0):
    f = ImageFont.truetype(f'{FONT_DIR}/{font}[wght].ttf', int(size))
    try: f.set_variation_by_name(weight)
    except Exception: pass
    w = 0; widths = []
    for ch in txt:
        cw = f.getlength(ch); widths.append(cw); w += cw + track
    w = int(w - track + size * 0.6) + 8; h = int(size * 1.6) + 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = size * 0.3; col = tuple(int(c * 255) for c in hexc(color)[:3])
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); xx = x
        for ch, cw in zip(txt, widths):
            sd.text((xx, size * 0.18 + size * 0.06), ch, font=f, fill=(0, 0, 8, 170)); xx += cw + track
        arr = np.array(sh); arr[..., 3] = cv2.GaussianBlur(arr[..., 3], (0, 0), size * 0.09)
        im = Image.fromarray(arr)
        d = ImageDraw.Draw(im)
    if stroke:
        xx = x
        for ch, cw in zip(txt, widths):
            d.text((xx, size * 0.18), ch, font=f, fill=(11, 15, 30, 255), stroke_width=stroke, stroke_fill=(11, 15, 30, 255)); xx += cw + track
    for ch, cw in zip(txt, widths):
        d.text((x, size * 0.18), ch, font=f, fill=col + (255,)); x += cw + track
    arr = np.array(im).astype(np.float32)
    a = arr[..., 3:4] / 255.0
    bgra = np.dstack([arr[..., 2:3] * a, arr[..., 1:2] * a, arr[..., 0:1] * a, arr[..., 3:4]]).astype(np.uint8)
    return bgra

def text_w(txt, size, weight='Black', font='Nunito', track=0):
    return text_img(txt, size, weight, WHITE, font, track, False).shape[1] - size * 0.6 - 8

def draw_text(ctx, txt, x, y, size, color=WHITE, weight='Black', align='c', alpha=1.0, scale=1.0,
              font='Nunito', track=0, shadow=True, rot=0.0, stroke=0):
    if alpha <= 0.003 or scale <= 0.01: return
    arr = text_img(txt, int(size), weight, color, font, track, shadow, stroke)
    s = np_surface(arr.copy()); h, w = arr.shape[:2]
    ox = {'c': w / 2, 'l': size * 0.3, 'r': w - size * 0.3}[align]
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale)
    ctx.set_source_surface(s, -ox, -h / 2); ctx.paint_with_alpha(alpha); ctx.restore()

# ---------------------------------------------------------------- shapes
def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def soft_shadow(ctx, x, y, w, h, r, spread=26, alpha=0.5, dy=14):
    for i in range(10, 0, -1):
        e = spread * i / 10
        rrect(ctx, x - e, y - e + dy, w + 2 * e, h + 2 * e, r + e)
        ctx.set_source_rgba(0, 0, 0.02, alpha * 0.09 * (1 - i / 11)); ctx.fill()

def glass(ctx, x, y, w, h, r=34, alpha=1.0, border=AMBER, border_a=0.0, fill_a=0.82):
    if alpha <= 0: return
    ctx.save(); ctx.push_group()
    soft_shadow(ctx, x, y, w, h, r)
    rrect(ctx, x, y, w, h, r)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc('#232C52', fill_a)[:3], fill_a); g.add_color_stop_rgba(1, *hexc('#121833')[:3], fill_a)
    ctx.set_source(g); ctx.fill_preserve()
    g2 = cairo.LinearGradient(0, y, 0, y + h)
    g2.add_color_stop_rgba(0, 1, 1, 1, 0.30); g2.add_color_stop_rgba(0.5, 1, 1, 1, 0.07); g2.add_color_stop_rgba(1, 1, 1, 1, 0.12)
    ctx.set_source(g2); ctx.set_line_width(2.2); ctx.stroke()
    if border_a > 0:
        rrect(ctx, x, y, w, h, r); ctx.set_source_rgba(*hexc(border)[:3], border_a); ctx.set_line_width(3.5); ctx.stroke()
    # top sheen
    rrect(ctx, x + 3, y + 3, w - 6, min(h * 0.45, 90), r - 3)
    g3 = cairo.LinearGradient(0, y, 0, y + min(h * 0.45, 90)); g3.add_color_stop_rgba(0, 1, 1, 1, 0.07); g3.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(g3); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def scale_about(ctx, cx, cy, s):
    s = max(s, 1e-3); ctx.translate(cx, cy); ctx.scale(s, s); ctx.translate(-cx, -cy)

def glow_dot(ctx, x, y, r, color=AMBER, a=1.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    c = hexc(color); g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.55 * a); g.add_color_stop_rgba(0.35, c[0], c[1], c[2], 0.22 * a)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def heart_path(ctx, x, y, s):
    ctx.move_to(x, y + s * 0.9)
    ctx.curve_to(x - s * 1.25, y + s * 0.05, x - s * 0.95, y - s * 0.95, x, y - s * 0.35)
    ctx.curve_to(x + s * 0.95, y - s * 0.95, x + s * 1.25, y + s * 0.05, x, y + s * 0.9); ctx.close_path()

def heart(ctx, x, y, s, color=CORAL, a=1.0, glow=True):
    if a <= 0: return
    if glow: glow_dot(ctx, x, y, s * 3.2, color, a)
    heart_path(ctx, x, y, s)
    g = cairo.LinearGradient(x, y - s, x, y + s)
    c = hexc(color); g.add_color_stop_rgba(0, min(1, c[0] + .15), min(1, c[1] + .25), min(1, c[2] + .25), a); g.add_color_stop_rgba(1, c[0] * .8, c[1] * .6, c[2] * .7, a)
    ctx.set_source(g); ctx.fill()
    ctx.arc(x - s * 0.42, y - s * 0.3, s * 0.16, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.6 * a); ctx.fill()

def sparkle(ctx, x, y, s, a=1.0, color=AMBER):
    ctx.save(); ctx.translate(x, y)
    ctx.move_to(0, -s); ctx.curve_to(0, 0, 0, 0, s, 0); ctx.curve_to(0, 0, 0, 0, 0, s); ctx.curve_to(0, 0, 0, 0, -s, 0); ctx.curve_to(0, 0, 0, 0, 0, -s)
    ctx.set_source_rgba(*hexc(color)[:3], a); ctx.fill(); ctx.restore()

def sweat(ctx, x, y, s, a=1.0):
    ctx.move_to(x, y - s); ctx.curve_to(x + s * 0.8, y, x + s * 0.7, y + s * 0.9, x, y + s * 0.9)
    ctx.curve_to(x - s * 0.7, y + s * 0.9, x - s * 0.8, y, x, y - s); ctx.close_path()
    ctx.set_source_rgba(*hexc('#9CC3FF')[:3], a); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.5 * a); ctx.set_line_width(1.5); ctx.stroke()

# ---------------------------------------------------------------- characters
BASE = dict(tor=0, ht=0, fu=-6, ff=-2, nu=8, nf=4, flu=-4, fll=-1, nlu=5, nll=1)
SIT = dict(BASE, flu=86, fll=6, nlu=90, nll=8)

class Char:
    def __init__(self, kind, x, y, s=1.0, d=1):
        self.kind, self.x, self.y, self.s, self.d = kind, x, y, s, d
        self.pose = dict(BASE); self.look = 0.0 * d; self.expr = {}; self.held = {}  # hand -> prop name
        self.blink_seed = hash(kind) % 7 * 0.37; self.walk = 0.0; self.walk_amp = 0.0
        self.squash = 0.0

    # geometry ------------------------------------------------------------
    def joints(self, t):
        p = dict(self.pose); d = self.d; s = self.s
        if self.walk_amp > 0:  # walk cycle overlay
            ph = self.walk * 2 * math.pi; a = self.walk_amp
            p['nlu'] += 26 * a * math.sin(ph); p['flu'] -= 26 * a * math.sin(ph)
            p['nll'] += -14 * a * max(0, math.cos(ph)) + 26 * a * math.sin(ph) * 0.4 - 8 * a
            p['fll'] += -14 * a * max(0, -math.cos(ph)) - 26 * a * math.sin(ph) * 0.4 - 8 * a
            p['nu'] -= 22 * a * math.sin(ph); p['fu'] += 22 * a * math.sin(ph)
            p['nf'] = p['nu'] + 14 * a; p['ff'] = p['fu'] + 14 * a
        breath = math.sin(t * 2 * math.pi / 3.4 + self.blink_seed) * 0.8
        hip = (self.x, self.y + (abs(math.sin(self.walk * 2 * math.pi)) * -7 * s * self.walk_amp))
        T, UA, FA, TH, SH = 116 * s, 60 * s, 56 * s, 72 * s, 70 * s
        sh = add(hip, V(180 + p['tor'] * d, T + breath * s))
        neck = add(sh, V(180 + (p['tor'] + p['ht'] * 0.3) * d, 14 * s))
        head = add(sh, V(180 + (p['tor'] + p['ht'] * 0.5) * d, (14 + 44) * s))
        j = dict(hip=hip, sh=sh, head=head, neck=neck)
        for k, u, f in (('far', 'fu', 'ff'), ('near', 'nu', 'nf')):
            e = add(sh, V(p[u] * d, UA)); j[k + '_e'] = e; j[k + '_h'] = add(e, V(p[f] * d, FA))
        for k, u, l in (('farl', 'flu', 'fll'), ('nearl', 'nlu', 'nll')):
            kn = add(hip, V(p[u] * d, TH)); j[k + '_k'] = kn; j[k + '_f'] = add(kn, V(p[l] * d, SH))
        j['R'] = 44 * s; j['ht'] = p['ht'] * d; j['p'] = p
        return j

    def ground(self, floor):
        """place feet on floor (standing / walking)"""
        j = self.joints(0)
        low = max(j['farl_f'][1], j['nearl_f'][1]) + 12 * self.s
        self.y += floor - low

    # drawing -------------------------------------------------------------
    def limb(self, ctx, pts, w, far=False):
        s = self.s
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        def path(dx, dy):
            ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
            for q in pts[1:]: ctx.line_to(q[0] + dx, q[1] + dy)
        path(0, 0); ctx.set_source_rgba(*hexc('#8E98B5' if far else SHADE)[:3], 1); ctx.set_line_width(w); ctx.stroke()
        path(-1.6 * s, -1.8 * s); ctx.set_source_rgba(*hexc('#D7DCEB' if far else WHITE)[:3], 1); ctx.set_line_width(w - 6.5 * s); ctx.stroke()

    def draw(self, ctx, t):
        j = self.joints(t); s = self.s; d = self.d; w = 23 * s
        far = self.kind in ()
        # far arm + far leg
        self.limb(ctx, [j['hip'], j['farl_k'], j['farl_f']], w, True)
        self.foot(ctx, j['farl_f'], True)
        self.limb(ctx, [j['sh'], j['far_e'], j['far_h']], w * 0.92, True)
        self.prop(ctx, t, 'far', j)
        # torso
        if self.kind in ('her', 'friend'):
            self.limb(ctx, [j['nearl_k'], j['nearl_f']], w); self.limb(ctx, [j['hip'], j['nearl_k']], w)
            self.foot(ctx, j['nearl_f'])
            self.dress(ctx, j)
        else:
            self.limb(ctx, [j['hip'], j['nearl_k'], j['nearl_f']], w); self.foot(ctx, j['nearl_f'])
            self.limb(ctx, [j['hip'], j['sh']], 30 * s)
            if self.kind in ('guyB', 'guyC', 'him'): self.shirt(ctx, j)
        self.headdraw(ctx, t, j)
        self.limb(ctx, [j['sh'], j['near_e'], j['near_h']], w * 0.95)
        self.prop(ctx, t, 'near', j)

    def foot(self, ctx, f, far=False):
        s = self.s; d = self.d
        ctx.save(); ctx.translate(f[0] + d * 6 * s, f[1] + 2 * s); ctx.scale(1, 0.55)
        ctx.arc(0, 0, 15 * s, 0, 7); ctx.restore()
        ctx.set_source_rgba(*hexc('#2A3152' if far else '#38406A')[:3], 1); ctx.fill()

    def shirt(self, ctx, j):
        s = self.s; col = {'him': '#F6F8FF', 'guyB': '#9AA6C8', 'guyC': '#C9A27A'}[self.kind]
        if self.kind == 'him':
            # small amber chest pocket accent = his identity mark
            mid = (lerp(j['sh'][0], j['hip'][0], 0.32) + self.d * 7 * s, lerp(j['sh'][1], j['hip'][1], 0.32))
            ctx.set_source_rgba(*hexc(AMBER)[:3], 0.95); rrect(ctx, mid[0] - 6 * s, mid[1] - 5 * s, 12 * s, 10 * s, 3 * s); ctx.fill()
            return
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(*j['sh']); ctx.line_to(*add(j['hip'], (0, -6 * s)))
        ctx.set_source_rgba(*hexc(col)[:3], 1); ctx.set_line_width(36 * s); ctx.stroke()

    def dress(self, ctx, j):
        s, d = self.s, self.d; hip, sh = j['hip'], j['sh']
        sitn = clamp(j['p']['nlu'] / 85.0)
        kn = j['nearl_k']
        back = add(hip, (lerp(-d * 40, -d * 30, sitn) * s, lerp(56, 16, sitn) * s))
        front = add(lerp_pt(hip, kn, 0.85), (d * lerp(36, 6, sitn) * s, lerp(4, 16, sitn) * s))
        waist = add(hip, V(180 + j['p']['tor'] * d, 34 * s))
        col = '#FFFFFF' if self.kind == 'her' else '#F3D9E2'
        ctx.move_to(*add(sh, (-d * 13 * s, 2 * s))); ctx.line_to(*add(sh, (d * 13 * s, 2 * s)))
        ctx.line_to(*add(waist, (d * 18 * s, 0))); ctx.curve_to(*add(waist, (d * 30 * s, 20 * s)), *front, *front)
        ctx.line_to(*back); ctx.curve_to(*add(waist, (-d * 28 * s, 22 * s)), *add(waist, (-d * 18 * s, 0)), *add(waist, (-d * 18 * s, 0)))
        ctx.close_path()
        g = cairo.LinearGradient(sh[0] - d * 30 * s, 0, sh[0] + d * 40 * s, 0)
        g.add_color_stop_rgb(0, *hexc('#C4CBE0')[:3]); g.add_color_stop_rgb(1, *hexc(col)[:3])
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*hexc('#AAB3CF')[:3], 1); ctx.set_line_width(1.6 * s); ctx.stroke()
        # waist band in her accent
        acc = AMBER if self.kind == 'her' else CORAL
        ctx.move_to(*add(waist, (-d * 17 * s, 0))); ctx.line_to(*add(waist, (d * 18 * s, 0)))
        ctx.set_source_rgba(*hexc(acc)[:3], 0.9); ctx.set_line_width(5 * s); ctx.stroke()

    def headdraw(self, ctx, t, j):
        s, d, R = self.s, self.d, j['R']; hx, hy = j['head']; e = self.expr
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(math.radians(-j['ht'] * 0.6))
        f = clamp(self.look, -1, 1)
        self.hair_back(ctx, R, f)
        g = cairo.RadialGradient(-R * 0.35, -R * 0.4, R * 0.1, 0, 0, R * 1.05)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.65, *hexc('#EEF1FA')[:3]); g.add_color_stop_rgb(1, *hexc('#BCC4DA')[:3])
        ctx.arc(0, 0, R, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
        self.face(ctx, t, R, f, e)
        self.hair_front(ctx, R, f)
        ctx.restore()

    def hair_back(self, ctx, R, f):
        k = self.kind
        if k == 'her':
            bx, by = -f * R * 0.55, -R * 0.98
            ctx.arc(bx, by, R * 0.43, 0, 7); hair_fill(ctx, R)
            ctx.save(); ctx.translate(bx * 0.92, by + R * 0.33); ctx.scale(1, 0.42)
            ctx.arc(0, 0, R * 0.36, 0, 7); ctx.restore(); ctx.set_source_rgba(*hexc(AMBER)[:3], 1); ctx.fill()
        if k == 'friend':
            ctx.move_to(-R * 1.08, -R * 0.1); ctx.curve_to(-R * 1.2, R * 0.6, -R * 1.0, R * 0.95, -R * 0.62, R * 0.92)
            ctx.line_to(R * 0.62, R * 0.92); ctx.curve_to(R * 1.0, R * 0.95, R * 1.2, R * 0.6, R * 1.08, -R * 0.1)
            ctx.close_path(); hair_fill(ctx, R, '#5B3A35')

    def hair_front(self, ctx, R, f):
        k = self.kind
        if k == 'him':
            ox = f * R * 0.28
            ctx.move_to(-R * 1.02, -R * 0.05)
            ctx.curve_to(-R * 1.08, -R * 1.05, R * 0.9, -R * 1.35, R * 1.04, -R * 0.15)
            ctx.curve_to(R * 0.8, -R * 0.62 + 0 * ox, R * 0.25 + ox, -R * 0.62, ox - R * 0.05, -R * 0.48)
            ctx.curve_to(ox - R * 0.35, -R * 0.75, -R * 0.62, -R * 0.55, -R * 1.02, -R * 0.05)
            ctx.close_path(); hair_fill(ctx, R)
            ctx.move_to(-R * 0.4, -R * 0.86); ctx.curve_to(-R * 0.05, -R * 1.02, R * 0.3, -R * 0.98, R * 0.55, -R * 0.82)
            ctx.set_source_rgba(1, 1, 1, 0.28); ctx.set_line_width(R * 0.08); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        elif k in ('her', 'friend'):
            col = HAIR if k == 'her' else '#5B3A35'
            ox = f * R * 0.3
            ctx.move_to(-R * 1.03, R * 0.05)
            ctx.curve_to(-R * 1.1, -R * 1.2, R * 1.1, -R * 1.2, R * 1.03, R * 0.05)
            ctx.curve_to(R * 0.85, -R * 0.45, ox + R * 0.5, -R * 0.6, ox + R * 0.05, -R * 0.52)
            ctx.curve_to(ox - R * 0.4, -R * 0.62, -R * 0.85, -R * 0.45, -R * 1.03, R * 0.05)
            ctx.close_path(); hair_fill(ctx, R, col)
            ctx.move_to(-R * 0.45, -R * 0.83); ctx.curve_to(-R * 0.1, -R * 1.0, R * 0.25, -R * 0.98, R * 0.5, -R * 0.85)
            ctx.set_source_rgba(1, 1, 1, 0.25); ctx.set_line_width(R * 0.08); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            if k == 'friend':
                ctx.arc(-R * 0.62 + ox * 0.5, -R * 0.62, R * 0.13, 0, 7); ctx.set_source_rgba(*hexc(CORAL)[:3], 1); ctx.fill()
        elif k == 'guyB':  # cap
            ctx.arc(0, -R * 0.15, R * 1.02, math.pi * 1.05, math.pi * 1.95); ctx.close_path(); hair_fill(ctx, R, '#3B4566')
            ctx.move_to(f * R * 0.2 - R * 0.2, -R * 0.42); ctx.line_to(f * R * 0.2 + R * 1.25 * (1 if f >= 0 else -1) * 0.9, -R * 0.36)
            ctx.set_source_rgba(*hexc('#3B4566')[:3], 1); ctx.set_line_width(R * 0.16); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        elif k == 'guyC':  # spikes
            ctx.move_to(-R * 1.0, -R * 0.2)
            for i in range(7):
                a0 = math.pi * (1.05 + i * 0.13); r1 = R * (1.35 if i % 2 == 0 else 1.0)
                ctx.line_to(math.cos(a0) * r1, math.sin(a0) * r1 - R * 0.05)
            ctx.line_to(R * 1.0, -R * 0.2); ctx.close_path(); hair_fill(ctx, R, '#6A4A2E')

    def face(self, ctx, t, R, f, e):
        cx = f * R * 0.36; cy = R * 0.08
        sp = R * 0.34 * (1 - 0.3 * abs(f))
        es = e.get('eye', 1.0)
        # blink
        bt = (t + self.blink_seed) % 3.7
        closed = e.get('closed', 0) or (bt < 0.13 and not e.get('noblink'))
        happy = e.get('happy', 0)
        gaze = e.get('gaze', f) * R * 0.05
        for side in (-1, 1):
            ex, ey = cx + side * sp, cy - R * 0.04
            if happy:
                ctx.move_to(ex - 7 * self.s, ey + 2 * self.s); ctx.curve_to(ex - 4 * self.s, ey - 7 * self.s, ex + 4 * self.s, ey - 7 * self.s, ex + 7 * self.s, ey + 2 * self.s)
                ctx.set_source_rgb(*hexc(INK)[:3]); ctx.set_line_width(3.6 * self.s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            elif closed:
                ctx.move_to(ex - 6 * self.s, ey + 1); ctx.line_to(ex + 6 * self.s, ey + 1)
                ctx.set_source_rgb(*hexc(INK)[:3]); ctx.set_line_width(3.2 * self.s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            else:
                sq = e.get('squint', 0)
                ctx.save(); ctx.translate(ex + gaze, ey); ctx.scale(1, 1 - 0.55 * sq)
                ctx.arc(0, 0, 6.6 * self.s * es, 0, 7); ctx.restore(); ctx.set_source_rgb(*hexc(INK)[:3]); ctx.fill()
                pup = e.get('pupil', 0)
                if e.get('iris'):
                    rr = 6.6 * self.s * es
                    ctx.arc(ex + gaze, ey, rr, 0, 7); g = cairo.RadialGradient(ex + gaze, ey, 0, ex + gaze, ey, rr)
                    g.add_color_stop_rgb(0, *hexc('#8A5A2B')[:3]); g.add_color_stop_rgb(0.8, *hexc('#4A2E16')[:3]); g.add_color_stop_rgb(1, *hexc('#1B1208')[:3])
                    ctx.set_source(g); ctx.fill()
                    ctx.arc(ex + gaze, ey, rr * (0.28 + 0.5 * pup), 0, 7); ctx.set_source_rgb(0.01, 0.01, 0.02); ctx.fill()
                elif pup:
                    ctx.arc(ex + gaze, ey, 6.6 * self.s * es * (0.35 + 0.5 * pup), 0, 7); ctx.set_source_rgba(0.02, 0.02, 0.05, 1); ctx.fill()
                ctx.arc(ex + gaze - 2.0 * self.s * es, ey - 2.6 * self.s * es, 2.2 * self.s * es, 0, 7); ctx.set_source_rgb(1, 1, 1); ctx.fill()
                ctx.arc(ex + gaze + 2.2 * self.s * es, ey + 2.2 * self.s * es, 1.0 * self.s * es, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
                if self.kind in ('her', 'friend'):  # lash
                    ctx.move_to(ex + side * 5 * self.s + gaze, ey - 5 * self.s); ctx.line_to(ex + side * 9.5 * self.s + gaze, ey - 8.5 * self.s)
                    ctx.set_source_rgb(*hexc(INK)[:3]); ctx.set_line_width(2.4 * self.s); ctx.stroke()
            # brows
            ba = e.get('brow', 0) * side  # + = worried (inner up)
            by = ey - R * 0.33 - e.get('lift', 0) * R * 0.12
            ctx.save(); ctx.translate(ex, by); ctx.rotate(math.radians(-ba * 18))
            ctx.move_to(-6.5 * self.s, 0); ctx.line_to(6.5 * self.s, 0)
            ctx.set_source_rgb(*hexc(INK)[:3]); ctx.set_line_width(3.8 * self.s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke(); ctx.restore()
        # blush
        bl = e.get('blush', 0)
        if bl > 0:
            for side in (-1, 1):
                ctx.save(); ctx.translate(cx + side * sp * 1.35, cy + R * 0.2); ctx.scale(1, 0.55)
                ctx.arc(0, 0, R * 0.17, 0, 7); ctx.restore(); ctx.set_source_rgba(*hexc(CORAL)[:3], 0.45 * bl); ctx.fill()
        # mouth
        m = e.get('mouth', 'smile'); mx, my = cx, cy + R * 0.38; sc = self.s
        ctx.set_source_rgb(*hexc(INK)[:3]); ctx.set_line_width(3.4 * sc); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if m == 'smile':
            ctx.move_to(mx - 9 * sc, my - 2 * sc); ctx.curve_to(mx - 4 * sc, my + 5 * sc, mx + 4 * sc, my + 5 * sc, mx + 9 * sc, my - 2 * sc); ctx.stroke()
        elif m == 'soft':
            ctx.move_to(mx - 6 * sc, my); ctx.curve_to(mx - 3 * sc, my + 3 * sc, mx + 3 * sc, my + 3 * sc, mx + 6 * sc, my); ctx.stroke()
        elif m == 'flat':
            ctx.move_to(mx - 7 * sc, my + 1 * sc); ctx.line_to(mx + 7 * sc, my + 1 * sc); ctx.stroke()
        elif m == 'frown':
            ctx.move_to(mx - 8 * sc, my + 4 * sc); ctx.curve_to(mx - 3 * sc, my - 2 * sc, mx + 3 * sc, my - 2 * sc, mx + 8 * sc, my + 4 * sc); ctx.stroke()
        elif m == 'wavy':
            ctx.move_to(mx - 9 * sc, my + 1 * sc)
            for i in range(4): ctx.curve_to(mx - 9 * sc + (i + 0.3) * 4.5 * sc, my - 3 * sc, mx - 9 * sc + (i + 0.6) * 4.5 * sc, my + 4 * sc, mx - 9 * sc + (i + 1) * 4.5 * sc, my + 1 * sc)
            ctx.stroke()
        elif m in ('grin', 'laugh'):
            hh = 9 if m == 'grin' else 12
            ctx.move_to(mx - 11 * sc, my - 3 * sc); ctx.curve_to(mx - 8 * sc, my + hh * sc, mx + 8 * sc, my + hh * sc, mx + 11 * sc, my - 3 * sc); ctx.close_path()
            ctx.fill_preserve(); ctx.save(); ctx.clip()
            ctx.arc(mx, my + hh * sc, 7 * sc, 0, 7); ctx.set_source_rgba(*hexc(CORAL)[:3], 1); ctx.fill(); ctx.restore()
        elif m in ('o', 'yawn'):
            r = 4.5 if m == 'o' else 8
            ctx.save(); ctx.translate(mx, my + 2 * sc); ctx.scale(1, 1.25 if m == 'yawn' else 1.15)
            ctx.arc(0, 0, r * sc, 0, 7); ctx.restore(); ctx.fill()
        elif m == 'smirk':
            ctx.move_to(mx - 7 * sc, my + 1 * sc); ctx.curve_to(mx, my + 3 * sc, mx + 5 * sc, my + 1 * sc, mx + 9 * sc, my - 4 * sc); ctx.stroke()

    def prop(self, ctx, t, hand, j):
        name = self.held.get(hand)
        if not name: return
        h = j[hand + '_h']; s = self.s; d = self.d
        if name == 'cup': cup(ctx, h[0] + d * 4 * s, h[1] - 6 * s, s, d)
        elif name == 'menu': menu(ctx, h[0] + d * 14 * s, h[1] - 50 * s, s)
        elif name == 'phone': phone(ctx, h[0], h[1] - 18 * s, s, d)
        elif name == 'heart': heart(ctx, h[0] + d * 4 * s, h[1] - 8 * s, 22 * s)
        elif name == 'coffees': cup(ctx, h[0] - 10 * s, h[1] - 6 * s, s, d); cup(ctx, h[0] + 16 * s, h[1] - 2 * s, s, d)
        # hand on top
        ctx.arc(h[0], h[1], 12.5 * s, 0, 7); ctx.set_source_rgb(*hexc(WHITE)[:3]); ctx.fill()

def lerp_pt(a, b, u): return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))

def hair_fill(ctx, R, col=HAIR):
    g = cairo.LinearGradient(0, -R * 1.3, 0, R)
    c = hexc(col); g.add_color_stop_rgb(0, min(1, c[0] * 1.25 + .03), min(1, c[1] * 1.25 + .03), min(1, c[2] * 1.2 + .05)); g.add_color_stop_rgb(1, c[0] * .75, c[1] * .75, c[2] * .8)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*hexc(HAIR_RIM)[:3], 0.8); ctx.set_line_width(R * 0.045); ctx.stroke()

# ---------------------------------------------------------------- props
def cup(ctx, x, y, s=1.0, d=1):
    ctx.move_to(x - 12 * s, y - 16 * s); ctx.line_to(x + 12 * s, y - 16 * s); ctx.line_to(x + 10 * s, y + 10 * s)
    ctx.curve_to(x + 9 * s, y + 14 * s, x - 9 * s, y + 14 * s, x - 10 * s, y + 10 * s); ctx.close_path()
    ctx.set_source_rgb(*hexc('#F1E6D6')[:3]); ctx.fill()
    ctx.arc(x + d * 13 * s, y - 3 * s, 6 * s, 0, 7); ctx.set_source_rgb(*hexc('#E0D2BE')[:3]); ctx.set_line_width(3.5 * s); ctx.stroke()
    ctx.rectangle(x - 12 * s, y - 7 * s, 24 * s, 6 * s); ctx.set_source_rgb(*hexc(AMBER_D)[:3]); ctx.fill()

def steam(ctx, x, y, t, s=1.0, a=0.6):
    for i in range(2):
        ph = t * 1.3 + i * 0.5; u = ph % 1
        ctx.move_to(x + (i * 10 - 5) * s, y - u * 30 * s)
        ctx.curve_to(x + (i * 10 - 5 + 6) * s, y - (u * 30 + 10) * s, x + (i * 10 - 5 - 6) * s, y - (u * 30 + 18) * s, x + (i * 10 - 5) * s, y - (u * 30 + 28) * s)
        ctx.set_source_rgba(1, 1, 1, a * (1 - u) * 0.6); ctx.set_line_width(3 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()

def menu(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.05)
    rrect(ctx, -34 * s, -46 * s, 68 * s, 92 * s, 6 * s); ctx.set_source_rgb(*hexc('#E9DFCF')[:3]); ctx.fill()
    rrect(ctx, -34 * s, -46 * s, 68 * s, 18 * s, 6 * s); ctx.set_source_rgb(*hexc(AMBER_D)[:3]); ctx.fill()
    for i in range(4):
        ctx.rectangle(-24 * s, (-16 + i * 13) * s, (40 - (i % 2) * 12) * s, 4 * s); ctx.set_source_rgba(0.3, 0.25, 0.2, 0.5); ctx.fill()
    ctx.restore()

def phone(ctx, x, y, s=1.0, d=1, glow=True):
    if glow: glow_dot(ctx, x, y, 60 * s, SKY, 0.8)
    rrect(ctx, x - 14 * s, y - 24 * s, 28 * s, 48 * s, 6 * s); ctx.set_source_rgb(*hexc('#141A2E')[:3]); ctx.fill()
    rrect(ctx, x - 11 * s, y - 20 * s, 22 * s, 40 * s, 4 * s); ctx.set_source_rgb(*hexc(SKY)[:3]); ctx.fill()

# ---------------------------------------------------------------- furniture
def table(ctx, x, floor, s=1.0, top=AMBER_D):
    ty = floor - 150 * s
    ctx.move_to(x, ty); ctx.line_to(x, floor - 10 * s); ctx.set_source_rgb(*hexc('#3A3550')[:3]); ctx.set_line_width(9 * s); ctx.stroke()
    ctx.save(); ctx.translate(x, floor - 6 * s); ctx.scale(1, 0.22); ctx.arc(0, 0, 44 * s, 0, 7); ctx.restore(); ctx.set_source_rgb(*hexc('#2C2840')[:3]); ctx.fill()
    rrect(ctx, x - 92 * s, ty - 10 * s, 184 * s, 16 * s, 8 * s)
    g = cairo.LinearGradient(0, ty - 10 * s, 0, ty + 6 * s); g.add_color_stop_rgb(0, *hexc('#C98A4B')[:3]); g.add_color_stop_rgb(1, *hexc('#7A4B26')[:3])
    ctx.set_source(g); ctx.fill()
    return ty - 10 * s

def chair(ctx, x, floor, s=1.0, d=1):
    seat = floor - 112 * s
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); c = hexc('#4B4468')
    ctx.set_source_rgb(*c[:3]); ctx.set_line_width(7 * s)
    ctx.move_to(x - d * 30 * s, seat); ctx.line_to(x - d * 34 * s, floor - 4 * s); ctx.stroke()
    ctx.move_to(x + d * 30 * s, seat); ctx.line_to(x + d * 34 * s, floor - 4 * s); ctx.stroke()
    ctx.move_to(x - d * 34 * s, seat); ctx.line_to(x - d * 40 * s, seat - 120 * s); ctx.stroke()
    rrect(ctx, x - 40 * s, seat - 5 * s, 80 * s, 11 * s, 5 * s); ctx.set_source_rgb(*hexc('#5E5680')[:3]); ctx.fill()
    return seat

# ---------------------------------------------------------------- post FX
def make_vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.6)) ** 2)
    v = 1 - 0.55 * np.clip(r - 0.55, 0, 1) ** 1.4
    return v[..., None].astype(np.float32)

def add_glow(img_f, mask_src, strength=0.9, k=0.25, sigma=18):
    small = cv2.resize(mask_src, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma)
    big = cv2.resize(small, (img_f.shape[1], img_f.shape[0]), interpolation=cv2.INTER_LINEAR)
    img_f[..., :3] += big[..., :3] * strength
    return img_f
