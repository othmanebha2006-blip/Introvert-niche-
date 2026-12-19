"""Tiny 2D animation engine for the psychology series (cairo + numpy + cv2).

World space = 1080x1920 at camera zoom 1. Angles in degrees: 0 = pointing down,
90 = pointing toward +x. Character pose angles are in "facing space" (positive = forward).
"""
import math, functools, os
import numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT_DIR = os.environ.get('FONT_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'))
def font_path(font):
    """'Nunito'/'Montserrat' = variable fonts ([wght]); 'Inter-Bold', 'JetBrainsMono-Bold' etc = static files."""
    for ext in ('[wght].ttf', '.otf', '.ttf'):
        p = os.path.join(FONT_DIR, font + ext)
        if os.path.exists(p): return p
    raise FileNotFoundError(font)

# ---------------------------------------------------------------- palette
def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

AMBER = '#FFB547'; AMBER_D = '#E08A1E'; CORAL = '#FF5E7E'; INK = '#0B0F1E'
NAVY0 = '#0A0E1C'; NAVY1 = '#121931'; NAVY2 = '#1B2444'; SKY = '#7FA7FF'
WHITE = '#F6F8FF'; SHADE = '#B8C1D8'; HAIR = '#1A1F38'; HAIR_RIM = '#7480B8'
# character sticker style
OUT = '#0B0B0D'; BODY = '#F6F7FB'; BODY_FAR = '#F6F7FB'; FACE = '#141416'; BLUSH = '#FF8FA3'; TONGUE = '#FF6F8A'
FRIEND_HAIR = '#6B4A3A'; CAP = '#3A4160'
OUTW = 4.6; LIMB_W = 23.8; TORSO_W = 29.0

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
def snap(t): t = clamp(t); return 1 - 2 ** (-10 * t) if t < 1 else 1.0          # 2-3 f travel, expo settle
def sine_io(t): t = clamp(t); return 0.5 - 0.5 * math.cos(math.pi * t)        # broad moves (~0.23 s)
def cubic_io(t):                                                              # expressive moves (~0.4 s)
    t = clamp(t); return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
def spring(t, t0, zeta=0.5, omega=17.0):
    """damped spring 0 -> 1 starting at t0 (0 before). small items z.40 w21, cards z.50 w17, banners z.65 w15.7, caption words z.30 w39"""
    if t < t0: return 0.0
    d = t - t0; wd = omega * math.sqrt(max(1e-6, 1 - zeta * zeta))
    return 1 - math.exp(-zeta * omega * d) * (math.cos(wd * d) + zeta * omega / wd * math.sin(wd * d))
# overlap: head and forearms trail the body by 1-2 frames
LAG = {'ht': 0.033, 'nf': 0.05, 'ff': 0.05, 'fll': 0.033, 'nll': 0.033}
def keys(t, kf, fn=ease):
    """kf: list of (time, value) with value float or dict; holds at ends."""
    if t <= kf[0][0]: return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t <= t1:
            u = fn((t - t0) / (t1 - t0)) if t1 > t0 else 1
            if isinstance(v0, dict):
                if t1 - t0 < 1e-6: return dict(v1)
                return {k: lerp(v0[k], v1.get(k, v0[k]), fn((t - t0 - LAG.get(k, 0)) / (t1 - t0))) for k in v0}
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
    fp = font_path(font); f = ImageFont.truetype(fp, int(size))
    if '[wght]' in fp:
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
        self.listen = 0.6      # seated/standing idle head bob amount (reference: +-7 px, 1.45 s period)
        self.sway = 1.0        # very slow body sway so holds are never frozen
        rng = __import__('random').Random(hash(kind) % 1000 + int(x))
        self.blinks = []; tb = rng.uniform(0.3, 2.0)
        while tb < 400: self.blinks.append(tb); tb += rng.uniform(2.0, 4.5)
        self.phase = rng.uniform(0, 6.28)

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
        hip = (self.x, self.y + (abs(math.sin(self.walk * 2 * math.pi)) * -3.5 * s * self.walk_amp))
        if self.walk_amp > 0: p['tor'] += 5 * self.walk_amp
        ph = self.phase
        p['tor'] += self.sway * 1.6 * math.sin(t * 2 * math.pi / 3.3 + ph)
        p['ht'] += self.listen * 2.5 * math.sin(t * 2 * math.pi / 1.45 + ph + 0.8)
        bob = self.listen * 5.5 * s / 1.3 * math.sin(t * 2 * math.pi / 1.45 + ph)
        # proportions measured on the reference (D = head diameter = 88 s): figure = 3.93 D tall
        T, UA, FA, TH, SH = 105 * s, 62 * s, 61 * s, 60 * s, 59 * s
        sh = add(hip, V(180 + p['tor'] * d, T + breath * s))
        neck = add(sh, V(180 + p['tor'] * d, (TORSO_W / 2) * s))
        head = add(sh, V(180 + (p['tor'] + p['ht'] * 0.35) * d, (TORSO_W / 2 + OUTW * 0.6 + 44) * s))
        head = (head[0], head[1] + bob)
        j = dict(hip=hip, sh=sh, head=head, neck=neck)
        # front-ness: a figure looking at camera spreads its arm/leg roots left-right (reference front view)
        fr = 1 - 0.75 * min(1, abs(self.look) * 1.4)
        fem = self.kind in ('her', 'friend')
        ka, kl = (0.25 if fem else 0.17) * 88 * s * fr, 0.10 * 88 * s * fr
        rx, ry = math.cos(math.radians(p['tor'] * d)), math.sin(math.radians(p['tor'] * d))
        for k, sg in (('far', -1), ('near', 1)):
            j[k + '_r'] = (sh[0] + sg * d * ka * rx, sh[1] + sg * d * ka * ry)
            j[k + 'l_r'] = (hip[0] + sg * d * kl * rx, hip[1] + sg * d * kl * ry)
        for k, u, f in (('far', 'fu', 'ff'), ('near', 'nu', 'nf')):
            e = add(j[k + '_r'], V(p[u] * d, UA)); j[k + '_e'] = e; j[k + '_h'] = add(e, V(p[f] * d, FA))
        for k, u, l in (('farl', 'flu', 'fll'), ('nearl', 'nlu', 'nll')):
            kn = add(j[k + '_r'], V(p[u] * d, TH)); j[k + '_k'] = kn; j[k + '_f'] = add(kn, V(p[l] * d, SH))
        j['R'] = 44 * s; j['ht'] = p['ht'] * d; j['p'] = p
        return j

    def ground(self, floor):
        """place feet on floor (standing / walking)"""
        j = self.joints(0)
        low = max(j['farl_f'][1], j['nearl_f'][1]) + LIMB_W * self.s / 2 + OUTW * self.s
        self.y += floor - low

    # drawing -------------------------------------------------------------
    # "sticker" style: every part = dark outline stroke (w + 2*OL) then flat white fill (w).
    # Parts are drawn back-to-front so near parts get an outline over far parts.
    _ol_override = None
    def OL(self): return self._ol_override if self._ol_override else OUTW * self.s

    def limb(self, ctx, pts, w, far=False, fill=None):
        s = self.s; ol = self.OL()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        def path():
            ctx.move_to(*pts[0])
            for q in pts[1:]: ctx.line_to(*q)
        path(); ctx.set_source_rgb(*hexc(OUT)[:3]); ctx.set_line_width(w + 2 * ol); ctx.stroke()
        path(); ctx.set_source_rgb(*hexc(fill or (BODY_FAR if far else BODY))[:3]); ctx.set_line_width(w); ctx.stroke()

    def draw(self, ctx, t):
        j = self.joints(t); s = self.s; d = self.d; w = LIMB_W * s
        fem = self.kind in ('her', 'friend')
        sitn = clamp(j['p']['nlu'] / 85.0)
        self.limb(ctx, [j['farl_r'], j['farl_k'], j['farl_f']], w)
        front_arm = fem and abs(self.look) < 0.45
        if not front_arm:
            self.limb(ctx, [j['far_r'], j['far_e'], j['far_h']], w); self.prop(ctx, t, 'far', j)
        if fem:
            if sitn < 0.5:
                self.limb(ctx, [j['nearl_r'], j['nearl_k'], j['nearl_f']], w); self.dress(ctx, j)
            else:
                self.dress(ctx, j); self.limb(ctx, [j['nearl_r'], j['nearl_k'], j['nearl_f']], w)
        else:
            self.limb(ctx, [j['nearl_r'], j['nearl_k'], j['nearl_f']], w)
            self.torso(ctx, j)
        if front_arm:
            self.limb(ctx, [j['far_r'], j['far_e'], j['far_h']], w); self.prop(ctx, t, 'far', j)
        # near arm goes over the head only when it is raised in front of the face
        hand_up = j['near_h'][1] < j['sh'][1] - 20 * s and abs(j['near_h'][0] - j['head'][0]) < 70 * s
        if not hand_up:
            self.limb(ctx, [j['near_r'], j['near_e'], j['near_h']], w)
            if not fem:  # shoulder patch: arm roots merge into the torso top (no seam)
                ctx.move_to(*j['far_r']); ctx.line_to(*j['near_r']); ctx.set_source_rgb(*hexc(BODY)[:3])
                ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        self.headdraw(ctx, t, j)
        if hand_up: self.limb(ctx, [j['near_r'], j['near_e'], j['near_h']], w)
        self.prop(ctx, t, 'near', j)

    def torso(self, ctx, j):
        s = self.s; hip, sh = j['hip'], j['sh']
        dx, dy = sh[0] - hip[0], sh[1] - hip[1]; L = math.hypot(dx, dy) or 1
        bot = (hip[0] - dx / L * 7.5 * s, hip[1] - dy / L * 7.5 * s)
        self.limb(ctx, [bot, sh], TORSO_W * s)

    def dress(self, ctx, j):
        s, d = self.s, self.d; R = j['R']; hip, sh = j['hip'], j['sh']
        sitn = clamp(j['p']['nlu'] / 85.0)
        ang = math.radians(j['p']['tor'] * d)
        ctx.save(); ctx.translate(*sh); ctx.rotate(-ang)
        top = -0.12 * R; waist = 1.35 * R; hem = lerp(3.2 * R, 2.55 * R, sitn)
        hw_t, hw_w, hw_h = 0.62 * R, 0.66 * R, lerp(0.86, 0.95, sitn) * R
        r = 0.30 * R
        ctx.new_path()
        ctx.move_to(-hw_t, top + r); ctx.arc(-hw_t + r, top + r, r, math.pi, 1.5 * math.pi)
        ctx.arc(hw_t - r, top + r, r, 1.5 * math.pi, 2 * math.pi)
        ctx.line_to(hw_w, waist); ctx.line_to(hw_h, hem - 0.1 * R); ctx.curve_to(hw_h, hem, hw_h * 0.6, hem + 0.05 * R, 0, hem + 0.05 * R)
        ctx.curve_to(-hw_h * 0.6, hem + 0.05 * R, -hw_h, hem, -hw_h, hem - 0.1 * R); ctx.line_to(-hw_w, waist); ctx.close_path()
        self._outl(ctx, BODY)
        ctx.move_to(-hw_w, waist); ctx.line_to(hw_w, waist)   # waist seam (ink, like the reference "A")
        ctx.set_source_rgb(*hexc(OUT)[:3]); ctx.set_line_width(0.13 * R); ctx.set_line_cap(cairo.LINE_CAP_BUTT); ctx.stroke()
        ctx.restore()

    def headdraw(self, ctx, t, j):
        s, d, R = self.s, self.d, j['R']; hx, hy = j['head']; e = self.expr
        ctx.save(); ctx.translate(hx, hy); ctx.rotate(math.radians(-j['ht'] * 0.6))
        f = clamp(self.look, -1, 1)
        self.hair_back(ctx, R, f)
        ctx.arc(0, 0, R, 0, 2 * math.pi)
        ctx.set_source_rgb(*hexc(OUT)[:3]); ctx.set_line_width(2 * self.OL()); ctx.stroke_preserve()
        ctx.set_source_rgb(*hexc(BODY)[:3]); ctx.fill()
        self.face(ctx, t, R, f, e)
        self.hair_front(ctx, R, f)
        ctx.restore()

    def _outl(self, ctx, fill, lw=None):
        ctx.set_source_rgb(*hexc(OUT)[:3]); ctx.set_line_width(lw or 2 * self.OL()); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
        ctx.set_source_rgb(*hexc(fill)[:3]); ctx.fill()

    def hair_back(self, ctx, R, f):
        k = self.kind; back = -1 if f >= 0 else 1   # back of the head is opposite to the look direction
        if k == 'her':   # bun: white outlined circle behind the head
            if abs(f) < 0.2: bx, by = back * 0.37 * R, -1.01 * R
            else: bx, by = back * 0.69 * R, -0.83 * R
            ctx.arc(bx, by, 0.40 * R, 0, 7); self._outl(ctx, BODY)
        elif k == 'friend':  # rigid leaf ponytail
            sx = back; fz = 1 - 0.2 * (1 - min(1, abs(f) * 2))
            ctx.save(); ctx.scale(sx * fz, 1)
            ctx.move_to(0.95 * R, -0.72 * R)
            ctx.curve_to(1.75 * R, -0.80 * R, 1.98 * R, 0.30 * R, 1.65 * R, 1.08 * R)
            ctx.curve_to(1.35 * R, 0.60 * R, 1.05 * R, 0.10 * R, 0.55 * R, -0.30 * R); ctx.close_path()
            ctx.restore(); self._outl(ctx, BODY)

    def hair_front(self, ctx, R, f):
        k = self.kind; back = -1 if f >= 0 else 1
        if k in ('her', 'friend'):   # scrunchie: tangent capsule on the head outline, no outline
            if k == 'her': ang = math.radians(20 if abs(f) < 0.2 else 40)
            else: ang = math.radians(52)
            px, py = back * math.sin(ang) * 1.0 * R, -math.cos(ang) * 1.0 * R
            col = AMBER if k == 'her' else CORAL
            ctx.save(); ctx.translate(px, py); ctx.rotate(math.atan2(py, px) + math.pi / 2)
            L, Th = 0.50 * R, 0.19 * R
            rrect(ctx, -L / 2, -Th / 2, L, Th, Th / 2); ctx.set_source_rgb(*hexc(col)[:3]); ctx.fill()
            rrect(ctx, -L / 2, 0, L, Th / 2, Th / 4); ctx.set_source_rgba(*hexc('#E0901F' if k == 'her' else '#D8466A')[:3], 0.8); ctx.fill()
            ctx.move_to(-L * 0.3, -Th * 0.22); ctx.line_to(L * 0.3, -Th * 0.22)
            ctx.set_source_rgba(1, 0.9, 0.7, 0.9); ctx.set_line_width(0.05 * R); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            ctx.restore()

    def face(self, ctx, t, R, f, e):
        # all sizes relative to head radius R; solid ink features, no catchlights (flat sticker look)
        cx = f * R * 0.30; cy = 0.0
        sp = R * 0.42 * (1 - 0.30 * abs(f))
        es = e.get('eye', 1.0)
        blink = any(0 <= t - b < 0.09 for b in self.blinks if b <= t)
        closed = e.get('closed', 0) or (blink and not e.get('noblink'))
        happy = e.get('happy', 0)
        gaze = e.get('gaze', f) * R * 0.05
        ink = hexc(FACE)[:3]; lw = R * 0.12 * getattr(self, 'fine', 1.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for side in (-1, 1):
            ex, ey = cx + side * sp, cy - R * 0.12
            er = R * 0.12 * es
            if happy:
                ctx.move_to(ex - er * 1.1, ey + er * 0.4); ctx.curve_to(ex - er * 0.6, ey - er * 1.1, ex + er * 0.6, ey - er * 1.1, ex + er * 1.1, ey + er * 0.4)
                ctx.set_source_rgb(*ink); ctx.set_line_width(lw); ctx.stroke()
            elif closed:
                ctx.move_to(ex - er, ey + 1); ctx.line_to(ex + er, ey + 1)
                ctx.set_source_rgb(*ink); ctx.set_line_width(lw * 0.9); ctx.stroke()
            else:
                sq = e.get('squint', 0)
                if e.get('iris'):   # close-up eyes: big dark-brown iris + pupil + catchlights
                    rr = er * 1.25
                    ctx.arc(ex + gaze, ey, rr, 0, 7); g = cairo.RadialGradient(ex + gaze, ey, 0, ex + gaze, ey, rr)
                    g.add_color_stop_rgb(0, *hexc('#7A4A22')[:3]); g.add_color_stop_rgb(0.75, *hexc('#3E2410')[:3]); g.add_color_stop_rgb(1, *hexc('#120A04')[:3])
                    ctx.set_source(g); ctx.fill()
                    ctx.arc(ex + gaze, ey, rr * (0.3 + 0.48 * e.get('pupil', 0)), 0, 7); ctx.set_source_rgb(0.01, 0.01, 0.02); ctx.fill()
                    ctx.arc(ex + gaze - rr * 0.32, ey - rr * 0.36, rr * 0.26, 0, 7); ctx.set_source_rgb(1, 1, 1); ctx.fill()
                    ctx.arc(ex + gaze + rr * 0.34, ey + rr * 0.3, rr * 0.11, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()
                else:
                    ctx.save(); ctx.translate(ex + gaze, ey); ctx.scale(0.92, 1.08 * (1 - 0.55 * sq))
                    ctx.arc(0, 0, er, 0, 7); ctx.restore(); ctx.set_source_rgb(*ink); ctx.fill()
                    if e.get('pupil'):
                        ctx.arc(ex + gaze - er * 0.3, ey - er * 0.35, er * 0.3 * (0.6 + e.get('pupil')), 0, 7); ctx.set_source_rgb(1, 1, 1); ctx.fill()
                if self.kind in ('her', 'friend') and not e.get('iris'):
                    ctx.move_to(ex + side * er * 0.8 + gaze, ey - er * 0.7); ctx.line_to(ex + side * er * 1.5 + gaze, ey - er * 1.25)
                    ctx.set_source_rgb(*ink); ctx.set_line_width(lw * 0.7); ctx.stroke()
            # brows: thick slightly curved strokes; brow>0 = worried (inner end up), <0 = angry
            ba = e.get('brow', 0)
            by = ey - R * 0.40 - e.get('lift', 0) * R * 0.12
            ctx.save(); ctx.translate(ex, by); ctx.rotate(math.radians(side * ba * 20))
            bw = R * 0.21
            ctx.move_to(-bw, R * 0.02); ctx.curve_to(-bw * 0.4, -R * 0.04, bw * 0.4, -R * 0.04, bw, R * 0.02)
            ctx.set_source_rgb(*ink); ctx.set_line_width(lw * 1.05); ctx.stroke(); ctx.restore()
        bl = e.get('blush', 0)
        if bl > 0:
            for side in (-1, 1):
                ctx.save(); ctx.translate(cx + side * sp * 1.3, cy + R * 0.24); ctx.scale(1, 0.55)
                ctx.arc(0, 0, R * 0.17, 0, 7); ctx.restore(); ctx.set_source_rgba(*hexc(BLUSH)[:3], 0.55 * bl); ctx.fill()
        m = e.get('mouth', 'smile'); mx, my = cx, cy + R * 0.40; u = R / 30.0
        ctx.set_source_rgb(*ink); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if m == 'smile':
            ctx.move_to(mx - 10 * u, my - 2 * u); ctx.curve_to(mx - 4 * u, my + 6 * u, mx + 4 * u, my + 6 * u, mx + 10 * u, my - 2 * u); ctx.stroke()
        elif m == 'soft':
            ctx.move_to(mx - 7 * u, my); ctx.curve_to(mx - 3 * u, my + 3.5 * u, mx + 3 * u, my + 3.5 * u, mx + 7 * u, my); ctx.stroke()
        elif m == 'flat':
            ctx.move_to(mx - 8 * u, my + 1 * u); ctx.line_to(mx + 8 * u, my + 1 * u); ctx.stroke()
        elif m == 'frown':
            ctx.move_to(mx - 9 * u, my + 4 * u); ctx.curve_to(mx - 3 * u, my - 3 * u, mx + 3 * u, my - 3 * u, mx + 9 * u, my + 4 * u); ctx.stroke()
        elif m == 'wavy':
            ctx.move_to(mx - 10 * u, my + 1 * u)
            for i in range(4): ctx.curve_to(mx - 10 * u + (i + 0.3) * 5 * u, my - 3 * u, mx - 10 * u + (i + 0.6) * 5 * u, my + 4 * u, mx - 10 * u + (i + 1) * 5 * u, my + 1 * u)
            ctx.stroke()
        elif m in ('grin', 'laugh'):
            hh = 10 if m == 'grin' else 13
            ctx.move_to(mx - 11 * u, my - 3 * u); ctx.curve_to(mx - 8 * u, my + hh * u, mx + 8 * u, my + hh * u, mx + 11 * u, my - 3 * u); ctx.close_path()
            ctx.fill_preserve(); ctx.save(); ctx.clip()
            ctx.arc(mx, my + hh * u, 7 * u, 0, 7); ctx.set_source_rgb(*hexc(TONGUE)[:3]); ctx.fill(); ctx.restore()
        elif m in ('o', 'yawn'):
            r = 5 if m == 'o' else 8.5
            ctx.save(); ctx.translate(mx, my + 2 * u); ctx.scale(1, 1.25 if m == 'yawn' else 1.15)
            ctx.arc(0, 0, r * u, 0, 7); ctx.restore(); ctx.fill()
        elif m == 'smirk':
            ctx.move_to(mx - 8 * u, my + 1 * u); ctx.curve_to(mx, my + 3 * u, mx + 5 * u, my + 1 * u, mx + 10 * u, my - 4 * u); ctx.stroke()

    def bust(self, ctx, t, cx, cy, D=470, ol=4.0):
        """close-up bust (reference v1 48-52 s): oval head (h/w 1.075), short neck, shoulder dome with soft
        radial shading + grey collar arc, lower-left head shading, thin fixed outline. (cx, cy) = head centre."""
        R = D / 2; ry = R * 1.075; ink = hexc(OUT)[:3]
        bob = self.listen * 6 * math.sin(t * 2 * math.pi / 1.45 + self.phase)
        cy = cy + bob
        # shoulders dome: upper half of an ellipse (rx 0.68 D, ry 0.62 D) with a flat bottom cut
        top = cy + ry + 0.10 * D; dcy = top + 0.62 * D
        ctx.save(); ctx.translate(cx, dcy); ctx.scale(0.68 * D, 0.62 * D); ctx.arc(0, 0, 1, math.pi, 2 * math.pi); ctx.restore(); ctx.close_path()
        g = cairo.RadialGradient(cx + 0.05 * D, top + 0.22 * D, 0.04 * D, cx, top + 0.3 * D, 0.72 * D)
        g.add_color_stop_rgb(0, 244 / 255, 244 / 255, 247 / 255); g.add_color_stop_rgb(0.75, 214 / 255, 215 / 255, 219 / 255); g.add_color_stop_rgb(1, 196 / 255, 197 / 255, 201 / 255)
        ctx.set_source_rgb(*ink); ctx.set_line_width(2 * ol); ctx.stroke_preserve(); ctx.set_source(g); ctx.fill()
        # collar arc
        ctx.move_to(cx - 0.24 * D, top + 0.03 * D); ctx.curve_to(cx - 0.12 * D, top + 0.13 * D, cx + 0.12 * D, top + 0.13 * D, cx + 0.24 * D, top + 0.03 * D)
        ctx.set_source_rgb(168 / 255, 168 / 255, 172 / 255); ctx.set_line_width(4); ctx.stroke()
        # neck
        nw, nh = 0.18 * D, 0.13 * D
        ctx.rectangle(cx - nw / 2, cy + ry - 0.08 * D, nw, nh + 0.08 * D)
        ctx.set_source_rgb(*ink); ctx.set_line_width(2 * ol); ctx.stroke_preserve(); ctx.set_source_rgb(*hexc(BODY)[:3]); ctx.fill()
        ctx.rectangle(cx + nw / 2 - 5, cy + ry - 0.02 * D, 5, nh); ctx.set_source_rgb(167 / 255, 167 / 255, 171 / 255); ctx.fill()
        # hair back (bun etc) uses circle-head coordinates
        f = clamp(self.look, -1, 1)
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, ry / R)
        self._ol_override = ol; self.hair_back(ctx, R, f); self._ol_override = None
        ctx.restore()
        # head oval
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, ry / R); ctx.arc(0, 0, R, 0, 7); ctx.restore()
        ctx.set_source_rgb(*ink); ctx.set_line_width(2 * ol); ctx.stroke_preserve()
        g = cairo.RadialGradient(cx + 0.12 * D, cy - 0.15 * D, 0.1 * D, cx + 0.05 * D, cy - 0.05 * D, 0.62 * D)
        g.add_color_stop_rgb(0, *hexc(BODY)[:3]); g.add_color_stop_rgb(0.7, *hexc(BODY)[:3]); g.add_color_stop_rgb(1, 211 / 255, 212 / 255, 216 / 255)
        ctx.set_source(g); ctx.fill()
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, ry / R)
        self.fine = 0.62; self.face(ctx, t, R, f, self.expr); self.fine = 1.0
        self._ol_override = ol; self.hair_front(ctx, R, f); self._ol_override = None
        ctx.restore()

    def prop(self, ctx, t, hand, j):
        name = self.held.get(hand)
        if not name: return
        h = j[hand + '_h']; s = self.s; d = self.d
        if name == 'cup': cup(ctx, h[0] + d * 4 * s, h[1] - 6 * s, s, d)
        elif name == 'menu': menu(ctx, h[0] + d * 14 * s, h[1] - 50 * s, s)
        elif name == 'phone': phone(ctx, h[0], h[1] - 18 * s, s, d)
        elif name == 'heart': heart(ctx, h[0] + d * 4 * s, h[1] - 8 * s, 22 * s)
        elif name == 'coffees': cup(ctx, h[0] - 10 * s, h[1] - 6 * s, s, d); cup(ctx, h[0] + 16 * s, h[1] - 2 * s, s, d)
        # hand nub on top of the prop, outlined
        ctx.arc(h[0], h[1], LIMB_W * s * 0.56, 0, 7); self._outl(ctx, BODY)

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
