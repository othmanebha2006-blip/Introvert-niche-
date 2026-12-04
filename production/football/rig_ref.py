# rig_ref: character construction measured frame by frame from the reference videos (face kit, proportions, line weights).
# Our own procedural drawing in that style. Used by NBA episodes from 2026-12-03 (user: characters are the #1 priority).
"""v2 character rig, modelled on the reference video's character system.

white shaded head + skin ears + hugging glossy hair, sclera eyes with gaze, hair-coloured
tapered brows, mouth library, blurred blush; narrow shaded shirt with sleeve flaps,
tiny shorts, stick limbs with elbows/knees, black dot hands, thick black boot-socks.
Poses are joint angles (degrees, 0 = limb pointing straight down, + = toward screen-right)."""
import math, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

INK = (18, 18, 18)
WHITE = (255, 255, 255)
SKIN = (231, 211, 198)   # reference light ear (Messi, Rooney, 'you')
SS = 2
NUMFONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
_f = {}
def font(sz):
    if sz not in _f: _f[sz] = ImageFont.truetype(NUMFONT, sz)
    return _f[sz]

# ---------------------------------------------------------------- dimensions (scale 1.0, final px)
R = 100          # head radius
TORSO = 150      # hip -> neck
SHIRT_W = 82
UPPER_ARM = 78; FORE_ARM = 74
THIGH = 102; SHIN = 104
LW = 6           # limb stroke

HAIR = {
    'rooney':  dict(col=(122, 80, 48), kind='cap', a=(200, 340), r=7),
    'ronaldo': dict(col=(22, 22, 26), kind='swoosh', a=(192, 350), r=8),
    'tevez':   dict(col=(22, 22, 26), kind='spiky', a=(195, 345), r=6),
    'you':     dict(col=(70, 48, 32), kind='spiky', a=(195, 345), r=6),
    'rio':     dict(col=(22, 22, 26), kind='cap', a=(208, 332), r=4),
    'vidic':   dict(col=(60, 46, 36), kind='cap', a=(205, 335), r=4),
    'vds':     dict(col=(205, 205, 210), kind='bald', a=(0, 0), r=0),
    'fergie':  dict(col=(196, 196, 202), kind='thin', a=(212, 328), r=3),
    'james':   dict(col=(22, 22, 26), kind='cap', a=(206, 334), r=4),
    'scholes': dict(col=(214, 112, 48), kind='cap', a=(206, 334), r=4),
    'jordan':  dict(col=(22, 22, 26), kind='bald', a=(0, 0), r=0),
    'pippen':  dict(col=(22, 22, 26), kind='cap', a=(210, 330), r=3),
    'rodman':  dict(col=(70, 190, 80), kind='spiky', a=(195, 345), r=6),   # script: bright green hair
    'anderson': dict(col=(22, 22, 26), kind='cap', a=(208, 332), r=4),
    'payton':  dict(col=(22, 22, 26), kind='cap', a=(208, 332), r=3),
    'curry':   dict(col=(70, 48, 32), kind='cap', a=(200, 340), r=6),
    'kid':     dict(col=(90, 60, 40), kind='spiky', a=(195, 345), r=6),
}

# ---------------------------------------------------------------- head
def _tbrow(g, ex, ey, side, mood, col, s):
    L, t0, t1 = 34 * s, 10 * s, 5 * s
    ang = {'angry': 20, 'worried': -18, 'raised': -4, 'neutral': 4, 'happy': -6}.get(mood, 0)
    by = ey - (34 if mood != 'raised' else 44) * s
    # inner end is toward the face centre: side=-1 (left eye) inner is +x
    a = math.radians(ang)
    inner = (ex + side * -L / 2 * -1 * -1, 0)
    xi = ex - side * L / 2; xo = ex + side * L / 2
    yi = by + math.sin(a) * L / 2; yo = by - math.sin(a) * L / 2
    g.polygon([(xi, yi - t0 / 2), (xo, yo - t1 / 2), (xo, yo + t1 / 2), (xi, yi + t0 / 2)], fill=col)
    g.ellipse((xi - t0 / 2, yi - t0 / 2, xi + t0 / 2, yi + t0 / 2), fill=col)

def _eye(g, ex, ey, kind, gx, gy, s):
    lw = int(4 * s)
    if kind == 'happy':
        g.arc((ex - 14 * s, ey - 4 * s, ex + 14 * s, ey + 20 * s), 200, 340, fill=INK, width=int(5 * s)); return
    if kind == 'squeeze':
        d = 1 if ex > 0 else -1
        return
    if kind == 'closed':
        g.line((ex - 13 * s, ey + 6 * s, ex + 13 * s, ey + 6 * s), fill=INK, width=int(5 * s)); return
    rx, ry, pr = (15, 19, 9) if kind != 'wide' else (18, 23, 6)
    g.ellipse((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), fill=WHITE, outline=INK, width=lw)
    px, py = ex + gx * 6 * s, ey + (2 + gy * 6) * s
    g.ellipse((px - pr * s, py - pr * s, px + pr * s, py + pr * s), fill=INK)
    g.ellipse((px - 3 * s - 3 * s, py - 3 * s - 3 * s, px + 3 * s - 3 * s, py + 3 * s - 3 * s), fill=WHITE)
    if kind == 'half':
        g.chord((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), 180, 360, fill=WHITE)
        g.line((ex - rx * s, ey, ex + rx * s, ey), fill=INK, width=lw)

def _squeeze(g, ex, ey, side, s):
    w = int(5 * s); d = -side  # point toward centre
    g.line((ex - 12 * s * d, ey - 10 * s, ex + 10 * s * d, ey, ex - 12 * s * d, ey + 10 * s), fill=INK, width=w, joint='curve')

def _mouth(g, cx, cy, kind, s):
    w = int(5 * s); my = cy + 56 * s
    if kind == 'line': g.line((cx - 14 * s, my, cx + 14 * s, my), fill=INK, width=w)
    elif kind == 'smirk': g.arc((cx - 16 * s, my - 18 * s, cx + 22 * s, my + 6 * s), 25, 130, fill=INK, width=w)
    elif kind == 'smile': g.arc((cx - 22 * s, my - 22 * s, cx + 22 * s, my + 8 * s), 20, 160, fill=INK, width=w)
    elif kind == 'frown': g.arc((cx - 18 * s, my - 2 * s, cx + 18 * s, my + 22 * s), 205, 335, fill=INK, width=w)
    elif kind == 'o': g.ellipse((cx - 8 * s, my - 10 * s, cx + 8 * s, my + 10 * s), fill=INK)
    elif kind == 'laugh':
        box = (cx - 26 * s, my - 22 * s, cx + 26 * s, my + 26 * s)
        g.chord(box, 0, 180, fill=INK)
        g.chord((cx - 16 * s, my + 6 * s, cx + 16 * s, my + 30 * s), 180, 360, fill=(240, 120, 140))
        g.rectangle((cx - 20 * s, my, cx + 20 * s, my + 5 * s), fill=WHITE)
        g.chord(box, 0, 180, outline=INK, width=w)
    elif kind == 'teeth':
        g.rounded_rectangle((cx - 24 * s, my - 10 * s, cx + 24 * s, my + 12 * s), int(6 * s), fill=WHITE, outline=INK, width=int(4 * s))
        g.line((cx - 22 * s, my + 1 * s, cx + 22 * s, my + 1 * s), fill=INK, width=int(3 * s))
        for k in range(-2, 3): g.line((cx + k * 9 * s, my - 9 * s, cx + k * 9 * s, my + 11 * s), fill=INK, width=int(2 * s))
    elif kind == 'shout':
        g.ellipse((cx - 18 * s, my - 14 * s, cx + 18 * s, my + 22 * s), fill=INK)
        g.chord((cx - 12 * s, my + 4 * s, cx + 12 * s, my + 22 * s), 180, 360, fill=(240, 120, 140))

@lru_cache(maxsize=512)
def head(style, eyes='open', mouth='line', brows='neutral', gx=0.0, gy=0.0, scale=1.0, ear=SKIN):
    """returns RGBA head image (final px) and the centre offset."""
    s = SS * scale; pad = 70 * s; D = int(2 * R * s + 2 * pad)
    im = Image.new('RGBA', (D, D), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cx = cy = D / 2; r = R * s; lw = int(LW * s)
    hs = HAIR[style]; hcol = hs['col']
    # ears (skin), behind head
    for side in (-1, 1):
        ex = cx + side * (r - 4 * s)
        g.ellipse((ex - 17 * s, cy - 2 * s, ex + 17 * s, cy + 36 * s), fill=ear, outline=INK, width=int(4.5 * s))
        g.arc((ex - 8 * s, cy + 6 * s, ex + 8 * s, cy + 28 * s), 90 - side * 90 - 60, 90 - side * 90 + 60, fill=tuple(int(v * 0.8) for v in ear), width=int(3 * s))
    # head disc with soft shading (lower-right)
    disc = Image.new('RGBA', (D, D), (0, 0, 0, 0)); gd = ImageDraw.Draw(disc)
    gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(226, 228, 234))
    hl = Image.new('L', (D, D), 0); ImageDraw.Draw(hl).ellipse((cx - r - 14 * s, cy - r - 16 * s, cx + r - 22 * s, cy + r - 24 * s), fill=255)
    hl = hl.filter(ImageFilter.GaussianBlur(12 * s))
    white = Image.new('RGBA', (D, D), (255, 255, 255, 255))
    disc = Image.composite(white, disc, Image.composite(hl, Image.new('L', (D, D), 0), disc.getchannel('A')))
    mask = Image.new('L', (D, D), 0); ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    disc.putalpha(mask); im.alpha_composite(disc)
    g = ImageDraw.Draw(im)
    # blush (soft)
    bl = Image.new('RGBA', (D, D), (0, 0, 0, 0)); gb = ImageDraw.Draw(bl)
    for side in (-1, 1):
        bx = cx + side * 52 * s; gb.ellipse((bx - 17 * s, cy + 30 * s, bx + 17 * s, cy + 44 * s), fill=(255, 160, 175, 120))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(4 * s))); g = ImageDraw.Draw(im)
    g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=lw)
    # hair
    k = hs['kind']
    if k != 'bald':
        rr = r + hs['r'] * s; a0, a1 = hs['a']
        g.chord((cx - rr, cy - rr, cx + rr, cy + rr), a0, a1, fill=hcol, outline=INK, width=int(4.5 * s))
        if k == 'swoosh':  # pompadour: volume rising toward the front-right, curl tip
            pts = []
            for ang in range(a0, a1 + 1, 4):
                f = max(0.0, (ang - 230) / (a1 - 230)); lift = 30 * s * math.sin(min(1, f * 1.25) * math.pi * 0.62)
                pts.append((cx + (rr + lift) * math.cos(math.radians(ang)), cy + (rr + lift * 1.1) * math.sin(math.radians(ang))))
            pts.append((cx + rr * 0.97, cy - rr * 0.2))
            g.polygon(pts, fill=hcol, outline=INK, width=int(4.5 * s))
        if k == 'spiky':
            for ang in range(a0 + 8, a1 - 4, 16):
                t = math.radians(ang); b1 = math.radians(ang - 9); b2 = math.radians(ang + 9)
                tip = (cx + (rr + 26 * s) * math.cos(t), cy + (rr + 26 * s) * math.sin(t))
                g.polygon([(cx + (rr - 4 * s) * math.cos(b1), cy + (rr - 4 * s) * math.sin(b1)), tip, (cx + (rr - 4 * s) * math.cos(b2), cy + (rr - 4 * s) * math.sin(b2))], fill=hcol, outline=INK)
            g.chord((cx - rr + 3 * s, cy - rr + 3 * s, cx + rr - 3 * s, cy + rr - 3 * s), a0 + 2, a1 - 2, fill=hcol)
        # gloss highlight
        g.arc((cx - r * 0.62, cy - r - 4 * s, cx + r * 0.25, cy - r * 0.45), 205, 262, fill=(255, 255, 255, 200) if k != 'thin' else (250, 250, 250), width=int(6 * s))
    else:
        g.arc((cx - r * 0.6, cy - r * 0.95, cx, cy - r * 0.4), 205, 260, fill=(215, 215, 220), width=int(7 * s))
    # face
    bcol = hcol
    for side in (-1, 1):
        ex, ey = cx + side * 34 * s, cy + 4 * s
        _tbrow(g, ex, ey, side, brows, bcol, s)
        if eyes == 'squeeze': _squeeze(g, ex, ey, side, s)
        else: _eye(g, ex, ey, eyes, gx, gy, s)
    g.arc((cx - 2 * s, cy + 18 * s, cx + 14 * s, cy + 36 * s), 250, 110, fill=(110, 110, 110), width=int(3.5 * s))
    _mouth(g, cx, cy, mouth, s)
    out = im.resize((D // SS, D // SS), Image.LANCZOS)
    return out

# ---------------------------------------------------------------- body
def _rot(p, a, o=(0, 0)):
    c, s_ = math.cos(a), math.sin(a)
    return (o[0] + p[0] * c - p[1] * s_, o[1] + p[0] * s_ + p[1] * c)

def _seg(p, ang_deg, L):
    a = math.radians(ang_deg); return (p[0] + L * math.sin(a), p[1] + L * math.cos(a))

POSES = {
    'stand':   dict(ua=(-30, 30), fa=(34, -34), th=(-7, 7), kb=(0, 0)),
    'hips':    dict(ua=(-50, 50), fa=(118, -118), th=(-8, 8), kb=(0, 0)),
    'chest':   dict(ua=(-40, 40), fa=(128, -128), th=(-7, 7), kb=(0, 0)),
    'up':      dict(ua=(-128, 128), fa=(-18, 18), th=(-9, 9), kb=(0, 0), front_arm=True),
    'behind':  dict(ua=(-8, 8), fa=(30, -30), th=(-5, 5), kb=(0, 0)),
    'push':    dict(ua=(80, 95), fa=(5, -5), th=(-14, 10), kb=(0, 0), lean=12, front_arm=True),
    'point':   dict(ua=(-30, 100), fa=(34, -10), th=(-7, 7), kb=(0, 0), front_arm=True),
}

def pose(name, **over):
    p = dict(POSES[name]); p.update(dict(lean=0, y=0, x=0, tilt=0)); p.update(over); return p

def run_pose(ph, amp=1.0):
    s = math.sin(ph); c = math.cos(ph)
    return dict(ua=(40 * s * amp - 5, -40 * s * amp - 5), fa=(75, 75),
                th=(-38 * s * amp, 38 * s * amp), kb=(max(0, 70 * c) * amp + 10, max(0, -70 * c) * amp + 10),
                lean=10, y=-abs(math.sin(ph)) * 10 * amp, x=0, tilt=4, front_arm=True)

def figure(p, look, scale=1.0, facing=1):
    """p: pose dict. look: dict(style, kit, num, numcol, shorts, socks, eyes, mouth, brows, gx, gy, body='kit'|'suit').
    Returns (RGBA sprite, (anchor_x, anchor_y)) where anchor = point under the feet (ground)."""
    s = SS * scale
    W_, H_ = int(760 * s), int(860 * s)
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    hip = (W_ / 2 + p.get('x', 0) * s, H_ * 0.66 + p.get('y', 0) * s)
    lean = math.radians(p.get('lean', 0)); lw = int(LW * s)
    kit = look.get('kit', (220, 42, 30)); shade = tuple(int(v * 0.85) for v in kit)
    suit = look.get('body') == 'suit'
    bball = look.get('sport') == 'bball'; trim = look.get('trim', WHITE)
    neck = _rot((0, -TORSO * s), lean, hip)
    def body_pt(x, y): return _rot((x * s, y * s), lean, hip)
    sh_l, sh_r = body_pt(-SHIRT_W * 0.48, -TORSO + 14), body_pt(SHIRT_W * 0.48, -TORSO + 14)
    hp_l, hp_r = body_pt(-20, 14), body_pt(20, 14)
    ua, fa = p['ua'], p['fa']; th, kb = p['th'], p['kb']
    def arm(i, sh):
        el = _seg(sh, ua[i] + math.degrees(lean) * 0.5, UPPER_ARM * s); hd = _seg(el, ua[i] + fa[i], FORE_ARM * s)
        col = INK
        w_ = lw if not suit else int(18 * s)
        g.line((sh, el), fill=col, width=w_, joint='curve'); g.line((el, hd), fill=col, width=w_)
        g.ellipse((el[0] - w_ / 2, el[1] - w_ / 2, el[0] + w_ / 2, el[1] + w_ / 2), fill=col)
        g.ellipse((hd[0] - 11 * s, hd[1] - 11 * s, hd[0] + 11 * s, hd[1] + 11 * s), fill=INK)
        return el
    def leg(i, hp):
        kn = _seg(hp, th[i], THIGH * s)
        bend = -kb[i] if facing == 1 else kb[i]
        an = _seg(kn, th[i] + bend, SHIN * s)
        w_ = lw if not suit else int(20 * s)
        g.line((hp, kn), fill=INK, width=w_, joint='curve'); g.ellipse((kn[0] - w_ / 2, kn[1] - w_ / 2, kn[0] + w_ / 2, kn[1] + w_ / 2), fill=INK)
        g.line((kn, an), fill=INK, width=w_)
        # boot-sock: thick lower 45% of shin
        bs = (kn[0] + (an[0] - kn[0]) * 0.52, kn[1] + (an[1] - kn[1]) * 0.52)
        sock = look.get('socks', INK); fd = facing
        if bball:
            ss = (kn[0] + (an[0] - kn[0]) * 0.62, kn[1] + (an[1] - kn[1]) * 0.62)
            g.line((ss, an), fill=INK, width=int(20 * s)); g.line((ss, an), fill=sock if sock != INK else WHITE, width=int(13 * s))
            x0, x1 = min(an[0] - 14 * s, an[0] + 32 * s * fd), max(an[0] + 14 * s, an[0] + 32 * s * fd)
            g.rounded_rectangle((x0, an[1] - 14 * s, x1, an[1] + 12 * s), int(11 * s), fill=look.get('shoe', INK), outline=INK, width=int(3 * s))
            g.line((x0 + 4 * s, an[1] + 6 * s, x1 - 4 * s, an[1] + 6 * s), fill=WHITE, width=int(4 * s))
        else:
            bs = (kn[0] + (an[0] - kn[0]) * 0.20, kn[1] + (an[1] - kn[1]) * 0.20)
            g.line((bs, an), fill=INK, width=int(17 * s))
            g.line(((bs[0], bs[1] + 3.5 * s), an), fill=sock if sock != INK else (30, 30, 34), width=int(10 * s))
            od = -1 if i == 0 else 1   # toes point outward
            x0, x1 = min(an[0] - 6 * s, an[0] + 20 * s * od), max(an[0] + 6 * s, an[0] + 20 * s * od)
            g.rounded_rectangle((x0, an[1] - 8 * s, x1, an[1] + 10 * s), int(9 * s), fill=INK)
            g.line((x0 + 6 * s, an[1] - 3 * s, x1 - 6 * s, an[1] - 3 * s), fill=(70, 70, 74), width=int(3 * s))
        return an
    # draw order: back arm, legs, shorts, shirt, front arm, head
    arm(0, sh_l)
    if not p.get('front_arm', False): arm(1, sh_r)
    leg(0, hp_l); leg(1, hp_r)
    if bball:
        sh_poly = [body_pt(-SHIRT_W * 0.6, 0), body_pt(SHIRT_W * 0.6, 0), body_pt(SHIRT_W * 0.66, 66), body_pt(4, 66), body_pt(0, 48), body_pt(-4, 66), body_pt(-SHIRT_W * 0.66, 66)]
        g.polygon(sh_poly, fill=look.get('shorts', kit), outline=INK, width=int(4 * s))
    elif not suit:
        sh_poly = [body_pt(-SHIRT_W * 0.5, 4), body_pt(SHIRT_W * 0.5, 4), body_pt(SHIRT_W * 0.5, 34), body_pt(-SHIRT_W * 0.5, 34)]
        g.polygon(sh_poly, fill=look.get('shorts', WHITE), outline=INK, width=int(6.6 * s))
        g.line((body_pt(0, 18), body_pt(0, 34)), fill=INK, width=int(5 * s))
    # torso / shirt
    if suit:
        poly = [body_pt(-SHIRT_W * 0.55, -TORSO + 4), body_pt(SHIRT_W * 0.55, -TORSO + 4), body_pt(SHIRT_W * 0.55, 18), body_pt(-SHIRT_W * 0.55, 18)]
        g.polygon(poly, fill=INK)
    else:
        def rrect(x0, y0, x1, y1, rad, n=5):
            pts = []
            for (cx_, cy_, a0) in ((x1 - rad, y0 + rad, -90), (x1 - rad, y1 - rad, 0), (x0 + rad, y1 - rad, 90), (x0 + rad, y0 + rad, 180)):
                for k in range(n + 1):
                    a = math.radians(a0 + 90 * k / n); pts.append(body_pt(cx_ + rad * math.cos(a), cy_ + rad * math.sin(a)))
            return pts
        poly = rrect(-SHIRT_W / 2, -TORSO + 2, SHIRT_W / 2, 10, 9)
        g.polygon(poly, fill=kit)
        band = [p for p in rrect(SHIRT_W * 0.25, -TORSO + 2, SHIRT_W / 2, 10, 9)]
        g.polygon([body_pt(SHIRT_W * 0.25, -TORSO + 3), body_pt(SHIRT_W / 2 - 3, -TORSO + 3), body_pt(SHIRT_W / 2 - 3, 8), body_pt(SHIRT_W * 0.25, 8)], fill=shade)
        g.polygon(poly, outline=INK, width=int(6.6 * s))
        # basketball tank top = reference torso without sleeve flaps; no trim (reference kits never have trim)
        # sleeves follow the upper arms
        for i, sh in (() if bball else ((0, sh_l), (1, sh_r))):
            a = ua[i] + math.degrees(lean) * 0.5
            base = sh; tip = _seg(sh, a, 36 * s)
            nx, ny = math.cos(math.radians(a)), -math.sin(math.radians(a))
            pts = [(base[0] - nx * 17 * s, base[1] - ny * 17 * s), (base[0] + nx * 17 * s, base[1] + ny * 17 * s),
                   (tip[0] + nx * 13 * s, tip[1] + ny * 13 * s), (tip[0] - nx * 13 * s, tip[1] - ny * 13 * s)]
            g.polygon(pts, fill=kit, outline=INK, width=int(6.6 * s))
        num = str(look.get('num', ''))
        if num:
            c = body_pt(0, -TORSO * 0.45)
            g.text(c, num, font=font(int(36 * s)), fill=look.get('numcol', WHITE), anchor='mm')
    if p.get('front_arm', False): arm(1, sh_r)
    # head
    hd_img = head(look['style'], look.get('eyes', 'open'), look.get('mouth', 'line'), look.get('brows', 'neutral'),
                  round(look.get('gx', 0) * facing, 2), round(look.get('gy', 0), 2), round(scale * SS, 3), look.get('ear', SKIN))
    hc = _rot((0, -R * 0.93 * s), lean + math.radians(p.get('tilt', 0)), neck)
    if p.get('tilt', 0) or p.get('lean', 0):
        hd_img = hd_img.rotate(-p.get('tilt', 0) - p.get('lean', 0), resample=Image.BICUBIC)
    im.alpha_composite(hd_img, (int(hc[0] - hd_img.width / 2), int(hc[1] - hd_img.height / 2)))
    if facing == -1: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    out = im.resize((W_ // SS, H_ // SS), Image.LANCZOS)
    ground = (out.width / 2, (hip[1] + (THIGH + SHIN) * s + 10 * s) / SS - p.get('y', 0) * scale)
    hx = hip[0] / SS if facing == 1 else out.width - hip[0] / SS
    return out, ground, (hc[0] / SS if facing == 1 else out.width - hc[0] / SS, hc[1] / SS), (hx, hip[1] / SS)

def shadow(w=240, h=28):
    # reference: flat, sharp ellipse = black at ~17 % opacity (#D2D2D2 on white), no blur
    S2 = 4; im = Image.new('RGBA', ((w + 8) * S2, (h + 8) * S2), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((4 * S2, 4 * S2, (4 + w) * S2, (4 + h) * S2), fill=(0, 0, 0, 43))
    return im.resize((w + 8, h + 8), Image.LANCZOS)

# ---------------------------------------------------------------- v6 reference-measured head (finish/agent_character.md)
HEAD_LW = 8.6      # 0.043 D   (was 6)
BODY_LW = 6.6      # 0.033 D   (was 4-4.5)
EAR_LW = 6.0       # 0.030 D   (was 4.5)
FACE_DX = 10       # features shift toward the gaze side (3/4 view); 0 when looking straight

def _shade_disc(D, cx, cy, r_in, s):
    yy, xx = np.mgrid[0:D, 0:D].astype(np.float32)
    fx = (xx - cx) / r_in; fy = (yy - cy) / r_in
    d = np.hypot(fx + 0.30, fy + 0.35)
    L = 255 - 72 * np.clip(d - 0.80, 0, None)
    L = np.clip(L, 0, 255).astype(np.uint8)
    return Image.merge('RGBA', [Image.fromarray(L)] * 3 + [Image.new('L', (D, D), 255)])

def _eye2(g, ex, ey, kind, gx, gy, s):
    lw = int(4.2 * s)
    if kind == 'happy':
        g.arc((ex - 12 * s, ey - 4 * s, ex + 12 * s, ey + 16 * s), 200, 340, fill=INK, width=int(5 * s)); return
    if kind == 'closed':
        g.arc((ex - 12 * s, ey - 2 * s, ex + 12 * s, ey + 12 * s), 200, 340, fill=INK, width=int(5 * s)); return
    rx, ry = (11, 14.5) if kind != 'wide' else (13, 17)
    g.ellipse((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), fill=WHITE)
    prx, pry = 0.62 * rx, 0.66 * ry
    gxx = 0.6 + 0.4 * gx           # default gaze sits toward facing side, pupil touching the rim
    px = ex + gxx * (rx - prx - 1.5) * s; py = ey + (1.5 + gy * 3) * s
    g.ellipse((px - prx * s, py - pry * s, px + prx * s, py + pry * s), fill=INK)
    g.ellipse((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), outline=INK, width=lw)
    hx, hy = px - 0.35 * prx * s, py - 0.40 * pry * s; hr = 2.3 * s
    g.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=WHITE)
    if kind == 'half':
        g.chord((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), 180, 360, fill=WHITE)
        g.line((ex - rx * s, ey, ex + rx * s, ey), fill=INK, width=lw)

def _brow2(g, ex, ey, side, mood, col, s):
    L_, t = 33 * s, 8.4 * s
    ang = {'angry': 18, 'worried': -16, 'raised': -4, 'neutral': 0, 'happy': -6}.get(mood, 0)
    by = ey - (28 if mood != 'raised' else 36) * s
    a = math.radians(ang)
    pts = []
    for k in range(9):
        u = -0.5 + k / 8
        x = ex + u * L_ * side     # u=-.5 is the inner end (toward the nose)
        y = by + math.sin(a) * (-u) * L_ - 4 * s * (1 - (2 * u) ** 2)   # slight arch
        pts.append((x, y))
    g.line(pts, fill=col, width=int(t), joint='curve')
    for p in (pts[0], pts[-1]): g.ellipse((p[0] - t / 2, p[1] - t / 2, p[0] + t / 2, p[1] + t / 2), fill=col)

def _mouth2(g, cx, cy, kind, s):
    w = int(5.5 * s); my = cy + 36 * s
    if kind == 'line':
        g.line((cx - 16 * s, my, cx + 16 * s, my), fill=INK, width=w)
        for x in (cx - 16 * s, cx + 16 * s): g.ellipse((x - w / 2, my - w / 2, x + w / 2, my + w / 2), fill=INK)
    else:
        _mouth(g, cx, cy - 20 * s, kind, s)

@lru_cache(maxsize=512)
def head2(style, eyes='open', mouth='line', brows='neutral', gx=0.0, gy=0.0, scale=1.0, ear=SKIN):
    s = SS * scale; pad = 70 * s; D = int(2 * R * s + 2 * pad)
    im = Image.new('RGBA', (D, D), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cx = cy = D / 2; r = R * s; lw = HEAD_LW * s; r_in = r - lw
    hs = HAIR[style]; hcol = hs['col']
    for side in (-1, 1):   # ears: plain D shape, no inner detail
        ex = cx + side * (r - 2 * s)
        g.ellipse((ex - 14 * s, cy - 6 * s, ex + 14 * s, cy + 28 * s), fill=ear, outline=INK, width=int(EAR_LW * s))
    disc = _shade_disc(D, cx, cy, r_in, s)
    mask = Image.new('L', (D, D), 0); ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    disc.putalpha(mask); im.alpha_composite(disc); g = ImageDraw.Draw(im)
    fcx = cx + FACE_DX * gx * s
    bl = Image.new('RGBA', (D, D), (0, 0, 0, 0)); gb = ImageDraw.Draw(bl)
    for side in (-1, 1):
        bx = fcx + side * 44 * s; byy = cy + 16 * s
        gb.ellipse((bx - 12 * s, byy - 6 * s, bx + 12 * s, byy + 6 * s), fill=(255, 150, 170, 110))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(2.2 * s))); g = ImageDraw.Draw(im)
    g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=int(lw))
    k = hs['kind']
    if k == 'tufts':  # bald with two small hair crescents above the ears
        g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=int(HEAD_LW * s))
        for side in (-1, 1):  # reference: dark oval patches over the head edge, ear level up to the temple
            tx, ty = cx + side * r * 0.9, cy - r * 0.2
            g.ellipse((tx - 17 * s, ty - 38 * s, tx + 17 * s, ty + 38 * s), fill=hcol, outline=INK, width=int(4 * s))
    elif k != 'bald':
        rr = r + hs['r'] * s; a0, a1 = hs['a']
        a0, a1 = max(a0, 207), min(a1, 333)   # reference hairline sits above the brows (brows always visible)
        g.chord((cx - rr, cy - rr, cx + rr, cy + rr), a0, a1, fill=hcol, outline=INK, width=int(HEAD_LW * s))
        if k == 'spiky':
            for ang in range(a0 + 8, a1 - 4, 16):
                t = math.radians(ang); b1 = math.radians(ang - 9); b2 = math.radians(ang + 9)
                tip = (cx + (rr + 14 * s) * math.cos(t), cy + (rr + 14 * s) * math.sin(t))
                g.polygon([(cx + (rr - 4 * s) * math.cos(b1), cy + (rr - 4 * s) * math.sin(b1)), tip, (cx + (rr - 4 * s) * math.cos(b2), cy + (rr - 4 * s) * math.sin(b2))], fill=hcol, outline=INK, width=int(HEAD_LW * s))
            g.chord((cx - rr + 4 * s, cy - rr + 4 * s, cx + rr - 4 * s, cy + rr - 4 * s), a0 + 2, a1 - 2, fill=hcol)
        hl = tuple(int(c + (255 - c) * 0.47) for c in hcol)   # flat grey/tinted bar, not white
        g.arc((cx - r * 0.80, cy - r * 0.92, cx + r * 0.40, cy - r * 0.10), 215, 290, fill=hl, width=int(9 * s))
    fx = fcx
    for side in (-1, 1):
        ex, ey = fx + side * 29 * s, cy - 3 * s
        _brow2(g, ex, ey, side, brows, hcol if k != 'bald' else (60, 60, 60), s)
        if eyes == 'squeeze': _squeeze(g, ex, ey, side, s)
        else: _eye2(g, ex, ey, eyes, gx, gy, s)
    nx, ny = fx + 5 * s, cy + 10 * s   # small grey chevron nose
    g.line([(nx - 3 * s, ny - 7 * s), (nx + 4 * s, ny + 2 * s), (nx - 3 * s, ny + 5 * s)], fill=(150, 150, 150), width=int(3.4 * s), joint='curve')
    _mouth2(g, fx, cy, mouth, s)
    return im.resize((D // SS, D // SS), Image.LANCZOS)


head = head2
SHIRT_W = 69; THIGH = 85; SHIN = 85


# ---------------------------------------------------------------- v3 hand-drawn face kit (2026-12-03, user spec)
# Facial features are drawn as pen strokes with subtle, *stable* imperfections: the wobble is seeded per character
# and per feature (never per frame), so the lines never boil. Hair is an organic shape following the skull.
import hashlib
def _seed(*parts): return int(hashlib.md5('|'.join(map(str, parts)).encode()).hexdigest()[:8], 16)
def _noise(seed):
    r = np.random.RandomState(seed % (2 ** 31)); return r.uniform(0, 6.283, 4), r.uniform(0.6, 1.4, 4)
def _wob(u, ph, fr):  # smooth low-frequency wobble in [-1, 1]
    return (math.sin(2 * math.pi * fr[0] * u + ph[0]) * 0.6 + math.sin(2 * math.pi * (fr[1] + 1.3) * u + ph[1]) * 0.4)
def pen(g, pts, w, seed, amp, col=INK, taper=0.22):
    """hand-drawn stroke along pts: wobble perpendicular to the path + slight pressure variation, round ends"""
    if len(pts) < 2: return
    ph, fr = _noise(seed); n = len(pts); out = []
    for i, (x, y) in enumerate(pts):
        u = i / (n - 1)
        x0, y0 = pts[max(0, i - 1)]; x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
        nx_, ny_ = -dy / L, dx / L; o = amp * _wob(u, ph, fr)
        out.append((x + nx_ * o, y + ny_ * o))
    for i in range(n - 1):
        u = (i + 0.5) / (n - 1)
        press = 1 - taper * (abs(2 * u - 1) ** 2) + 0.08 * _wob(u, ph[::-1], fr)
        wi = max(1, w * press)
        g.line([out[i], out[i + 1]], fill=col, width=int(round(wi)))
        g.ellipse((out[i + 1][0] - wi / 2, out[i + 1][1] - wi / 2, out[i + 1][0] + wi / 2, out[i + 1][1] + wi / 2), fill=col)
    wi = w * (1 - taper); g.ellipse((out[0][0] - wi / 2, out[0][1] - wi / 2, out[0][0] + wi / 2, out[0][1] + wi / 2), fill=col)
def arcpts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / (n - 1))), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / (n - 1)))) for k in range(n)]
def blob(cx, cy, rx, ry, seed, amp, n=40):
    ph, fr = _noise(seed)
    return [(cx + (rx + amp * _wob(k / n, ph, fr)) * math.cos(2 * math.pi * k / n), cy + (ry + amp * _wob(k / n, ph, fr)) * math.sin(2 * math.pi * k / n)) for k in range(n)]

HAIRLINE = 0.44
def _hair_shape(cx, cy, r, s, kind, sd):
    """organic hair silhouette: crown follows the skull (+ soft irregular bulge), fringe is a gently uneven line"""
    ph, fr = _noise(sd); top = []
    a0, a1 = 196, 344
    for k in range(41):
        u = k / 40; a = math.radians(a0 + (a1 - a0) * u)
        bulge = (5 + 3 * _wob(u, ph, fr)) * s
        if kind == 'spiky':      # soft natural tufts, not a crown: rounded bumps of varying size
            bulge += (6 + 4 * _wob(u * 1.7, ph[::-1], fr)) * s * max(0.0, math.sin(u * math.pi * 7.0 + ph[2])) ** 2
        if kind == 'swoosh':     # quiff: extra volume rising toward the front
            bulge += 22 * s * max(0.0, math.sin(min(1, max(0, (u - 0.45) / 0.55)) * math.pi * 0.62))
        if kind == 'thin': bulge = (2 + 1.5 * _wob(u, ph, fr)) * s
        rr = r + bulge; top.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    # fringe: from right temple back to left temple, uneven, sitting well above the brows
    fringe = []
    for k in range(25):
        u = k / 24; x = cx + r * 0.93 - 2 * r * 0.93 * u
        base = cy - r * (HAIRLINE if kind != 'thin' else 0.62) - r * 0.06 * math.sin(math.pi * u)
        jag = (4 + 3 * _wob(u, ph[1:] if False else ph, fr)) * s * (1 if kind == 'spiky' else 0.45) * abs(math.sin(u * math.pi * 5 + ph[3]))
        fringe.append((x, base + jag))
    return top + fringe

def _eye3(g, ex, ey, kind, gx, gy, s, sd):
    w = 4.6 * s
    if kind in ('happy', 'closed'):  # down-facing arc, drawn by pen
        hgt = 10 if kind == 'happy' else 6
        pen(g, arcpts(ex, ey + 6 * s, 11 * s, hgt * s, 200, 340, 16), w * 1.05, sd, 0.5 * s); return
    rx, ry = (10.5, 13.5) if kind != 'wide' else (12, 15.5)
    outline = blob(ex, ey, rx * s, ry * s, sd, 0.7 * s)
    g.polygon(outline, fill=WHITE)
    prx, pry = 0.62 * rx, 0.66 * ry
    gxx = 0.6 + 0.4 * gx
    px = ex + gxx * (rx - prx - 1.4) * s; py = ey + (1.5 + gy * 3) * s
    g.polygon(blob(px, py, prx * s, pry * s, sd + 7, 0.45 * s), fill=INK)
    pen(g, outline + outline[:2], w, sd + 3, 0.35 * s, taper=0.08)
    hx, hy = px - 0.33 * prx * s, py - 0.40 * pry * s; hr = 2.0 * s     # one small highlight only
    g.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=WHITE)
    if kind == 'half':  # heavy upper lid
        g.chord((ex - rx * s - 1, ey - ry * s - 1, ex + rx * s + 1, ey + ry * s), 180, 360, fill=WHITE)
        pen(g, [(ex - rx * s, ey - 1 * s), (ex, ey - 2 * s), (ex + rx * s, ey - 0.5 * s)], w * 1.1, sd + 11, 0.5 * s)

def _squeeze3(g, ex, ey, side, s, sd):
    d = -side; w = 4.8 * s
    pen(g, [(ex - 11 * s * d, ey - 9 * s), (ex + 9 * s * d, ey + 1 * s), (ex - 11 * s * d, ey + 10 * s)], w, sd, 0.6 * s, taper=0.15)

def _brow3(g, ex, ey, side, mood, s, sd):
    L_ = 30 * s; t = 6.6 * s
    ang = {'angry': 20, 'worried': -17, 'raised': -4, 'neutral': 0, 'happy': -6}.get(mood, 0)
    by = ey - (26 if mood != 'raised' else 33) * s; a = math.radians(ang)
    pts = []
    for k in range(10):
        u = -0.5 + k / 9; x = ex + u * L_ * side
        y = by + math.sin(a) * (-u) * L_ - 3.5 * s * (1 - (2 * u) ** 2)
        pts.append((x, y))
    pen(g, pts, t, sd, 0.7 * s, taper=0.35)

def _nose3(g, nx, ny, s, sd):
    pen(g, [(nx - 2 * s, ny - 7 * s), (nx + 3.5 * s, ny + 1 * s), (nx - 2.5 * s, ny + 4.5 * s)], 3.4 * s, sd, 0.5 * s, col=(110, 110, 110), taper=0.3)

def _mouth3(g, cx, cy, kind, s, sd):
    my = cy + 36 * s; w = 5.2 * s
    if kind == 'line': pen(g, [(cx - 14 * s + 28 * s * k / 9, my + 0.6 * s * math.sin(k)) for k in range(10)], w, sd, 0.7 * s)
    elif kind == 'smirk': pen(g, arcpts(cx + 3 * s, my - 12 * s, 17 * s, 13 * s, 30, 128, 14), w, sd, 0.6 * s)
    elif kind == 'smile': pen(g, arcpts(cx, my - 14 * s, 19 * s, 15 * s, 22, 158, 16), w, sd, 0.6 * s)
    elif kind == 'frown': pen(g, arcpts(cx, my + 11 * s, 14 * s, 9 * s, 205, 335, 14), w, sd, 0.6 * s)
    elif kind == 'o':
        g.polygon(blob(cx, my, 6.5 * s, 8.5 * s, sd, 0.6 * s), fill=INK)
    elif kind in ('laugh', 'shout'):
        if kind == 'laugh': shape = arcpts(cx, my - 6 * s, 20 * s, 22 * s, 0, 180, 18) + [(cx - 20 * s, my - 6 * s)]
        else: shape = blob(cx, my + 2 * s, 13 * s, 16 * s, sd, 0.8 * s)
        g.polygon(shape, fill=INK)
        tg = arcpts(cx, my + (12 if kind == 'laugh' else 12) * s, 11 * s, 6 * s, 180, 360, 12) + arcpts(cx, my + 14 * s, 11 * s, 3 * s, 0, 180, 8)
        g.polygon(tg, fill=(232, 110, 128))
        pen(g, shape + shape[:2], w * 0.9, sd + 5, 0.4 * s, taper=0.05)
    elif kind == 'teeth':   # gritted teeth, kept simple
        box = [(cx - 19 * s, my - 7 * s), (cx + 19 * s, my - 6 * s), (cx + 18 * s, my + 8 * s), (cx - 18 * s, my + 7 * s)]
        g.polygon(box, fill=WHITE); pen(g, box + box[:2], w * 0.8, sd, 0.4 * s, taper=0.05)
        pen(g, [(cx - 17 * s, my + 0.5 * s), (cx + 17 * s, my + 1 * s)], w * 0.55, sd + 1, 0.3 * s, taper=0.1)

@lru_cache(maxsize=1024)
def head3(style, eyes='open', mouth='line', brows='neutral', gx=0.0, gy=0.0, scale=1.0, ear=SKIN):
    s = SS * scale; pad = 70 * s; D = int(2 * R * s + 2 * pad)
    im = Image.new('RGBA', (D, D), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cx = cy = D / 2; r = R * s; lw = HEAD_LW * s; r_in = r - lw
    hs = HAIR[style]; hcol = hs['col']; k = hs['kind']; sd = _seed(style)
    for side in (-1, 1):   # ears: small, rounded, simple
        ex = cx + side * (r - 1 * s)
        g.polygon(blob(ex, cy + 10 * s, 12 * s, 16 * s, sd + side, 0.6 * s), fill=ear)
        pen(g, arcpts(ex, cy + 10 * s, 12 * s, 16 * s, -80 if side > 0 else 100, 80 if side > 0 else 260, 14), EAR_LW * s * 0.85, sd + 2 + side, 0.4 * s, taper=0.1)
    disc = _shade_disc(D, cx, cy, r_in, s)
    mask = Image.new('L', (D, D), 0); ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    disc.putalpha(mask); im.alpha_composite(disc); g = ImageDraw.Draw(im)
    fcx = cx + FACE_DX * gx * s
    bl = Image.new('RGBA', (D, D), (0, 0, 0, 0)); gb = ImageDraw.Draw(bl)
    for side in (-1, 1):
        bx = fcx + side * 42 * s; byy = cy + 15 * s
        gb.ellipse((bx - 11 * s, byy - 5.5 * s, bx + 11 * s, byy + 5.5 * s), fill=(255, 160, 175, 95))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(2.0 * s))); g = ImageDraw.Draw(im)
    g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=int(lw))     # bold, clean head outline
    if k == 'tufts':
        for side in (-1, 1):
            g.polygon(blob(cx + side * r * 0.9, cy - r * 0.2, 16 * s, 36 * s, sd + side, 1.5 * s), fill=hcol)
    elif k != 'bald':
        shp = _hair_shape(cx, cy, r, s, k, sd)
        g.polygon(shp, fill=hcol)
        pen(g, shp + shp[:2], HEAD_LW * s * 0.82, sd + 9, 0.6 * s, taper=0.04)
        hl = tuple(int(c + (255 - c) * 0.45) for c in hcol)   # one simple flat highlight stroke
        pen(g, arcpts(cx - r * 0.12, cy - r * 0.05, r * 0.78, r * 0.86, 228, 262, 10), 6.5 * s, sd + 13, 0.4 * s, col=hl, taper=0.5)
    for side in (-1, 1):
        ex, ey = fcx + side * 28 * s, cy - 2 * s; fsd = _seed(style, 'eye', side)
        _brow3(g, ex, ey, side, brows, s, _seed(style, 'brow', side))
        if eyes == 'squeeze': _squeeze3(g, ex, ey, side, s, fsd)
        else: _eye3(g, ex, ey, eyes, gx, gy, s, fsd)
    _nose3(g, fcx + 5 * s, cy + 11 * s, s, _seed(style, 'nose'))
    _mouth3(g, fcx, cy, mouth, s, _seed(style, 'mouth', mouth))
    return im.resize((D // SS, D // SS), Image.LANCZOS)

head = head3


# ================================================================ v4 expressive face (2026-12-04)
# Designed face: clean strokes (no random wobble), eye shape driven by eyelids, dynamic brows, full mouth library.
SKIN_FACE = WHITE
def _clean(g, pts, w, col=INK, taper=0.25):
    pen(g, pts, w, 1, 0.0, col=col, taper=taper)

EYE_LIDS = {  # (inner_cut, outer_cut) = fraction of eye height hidden from the top at inner / outer corner
    'open': None, 'wide': None, 'shock': None,
    'angry': (0.55, 0.12), 'focus': (0.32, 0.08), 'sad': (0.10, 0.55), 'smug': (0.50, 0.50), 'tired': (0.62, 0.62),
}
def _eye4(g, ex, ey, kind, side, gx, gy, s):
    w = 4.6 * s
    if kind in ('happy', 'closed'):
        hgt = 11 if kind == 'happy' else 6
        _clean(g, arcpts(ex, ey + 7 * s, 12 * s, hgt * s, 200, 340, 18), w * 1.15); return
    if kind == 'squeeze':
        d = -side; _clean(g, [(ex - 11 * s * d, ey - 9 * s), (ex + 9 * s * d, ey + 1 * s), (ex - 11 * s * d, ey + 10 * s)], w * 1.1, taper=0.1); return
    big = kind in ('wide', 'shock')
    rx, ry = (13.5, 17.5) if big else (11.5, 15)
    g.ellipse((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), fill=WHITE)
    pr = 0.36 if kind == 'shock' else 0.64
    prx, pry = pr * rx, pr * ry * 1.05
    gxx = gx if kind == 'shock' else 0.45 + 0.55 * gx
    px = ex + gxx * (rx - prx - 2) * s; py = ey + (1.5 + gy * 4) * s
    g.ellipse((px - prx * s, py - pry * s, px + prx * s, py + pry * s), fill=INK)
    hr = (2.6 if not big else 2.2) * s; g.ellipse((px - 0.35 * prx * s - hr, py - 0.42 * pry * s - hr, px - 0.35 * prx * s + hr, py - 0.42 * pry * s + hr), fill=WHITE)
    lid = EYE_LIDS.get(kind)
    if lid:
        ci, co = lid; xi, xo = ex - side * rx * s, ex + side * rx * s     # inner corner is toward the nose
        yi = ey - ry * s + 2 * ry * s * ci; yo = ey - ry * s + 2 * ry * s * co
        top = ey - ry * s - 3 * s
        g.polygon([(xi - side * 2 * s, top), (xo + side * 2 * s, top), (xo + side * 2 * s, yo), (xi - side * 2 * s, yi)], fill=WHITE)
        g.ellipse((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), outline=INK, width=int(w))
        g.polygon([(xi - side * 3 * s, top - 4 * s), (xo + side * 3 * s, top - 4 * s), (xo + side * 3 * s, yo), (xi - side * 3 * s, yi)], fill=WHITE)
        _clean(g, [(xi, yi), (xo, yo)], w * 1.25, taper=0.05)
    else:
        g.ellipse((ex - rx * s, ey - ry * s, ex + rx * s, ey + ry * s), outline=INK, width=int(w))

BROWS = {  # (inner_y, outer_y, arch) relative to eye centre, in R100 units
    'neutral': (-27, -28, 3), 'angry': (-17, -33, 0), 'furious': (-12, -35, -2), 'worried': (-38, -24, 2),
    'raised': (-36, -35, 5), 'high': (-39, -38, 5), 'happy': (-34, -32, 4), 'focus': (-21, -30, 1),
}
def _brow4(g, ex, ey, side, mood, s, col):
    if mood == 'cocky': mood = 'neutral' if side < 0 else 'high'
    if mood == 'skeptic': mood = 'angry' if side < 0 else 'raised'
    yi, yo, arch = BROWS.get(mood, BROWS['neutral']); L_ = 30 * s
    pts = []
    for k in range(12):
        u = k / 11; x = ex + side * (-L_ / 2 + L_ * u); y = ey + (yi + (yo - yi) * u) * s - arch * s * math.sin(math.pi * u)
        pts.append((x, y))
    _clean(g, pts, (8.5 if mood != 'furious' else 10) * s, col=col, taper=0.45)

def _mouth4(g, cx, cy, kind, s):
    my = cy + 35 * s; w = 5.4 * s; TONG = (236, 112, 130)
    def filled(shape, teeth_top=False, teeth_bot=False, tongue=True):
        g.polygon(shape, fill=INK)
        xs = [p[0] for p in shape]; ys = [p[1] for p in shape]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        lay = Image.new('L', g.im.size if hasattr(g, 'im') else (1, 1), 0)
        if tongue: g.ellipse(((x0 + x1) / 2 - (x1 - x0) * 0.28, y1 - (y1 - y0) * 0.42, (x0 + x1) / 2 + (x1 - x0) * 0.28, y1 + (y1 - y0) * 0.05), fill=TONG)
        if teeth_top: g.rectangle((x0 + (x1 - x0) * 0.12, y0 + 2 * s, x1 - (x1 - x0) * 0.12, y0 + (y1 - y0) * 0.24), fill=WHITE)
        if teeth_bot: g.rectangle((x0 + (x1 - x0) * 0.18, y1 - (y1 - y0) * 0.22, x1 - (x1 - x0) * 0.18, y1 - 2 * s), fill=WHITE)
        _clean(g, shape + shape[:2], w * 0.95, taper=0.02)
    if kind == 'flat': _clean(g, [(cx - 13 * s, my), (cx + 13 * s, my)], w)
    elif kind == 'tight': _clean(g, [(cx - 14 * s, my + 2 * s), (cx - 9 * s, my), (cx + 9 * s, my), (cx + 14 * s, my + 2 * s)], w)
    elif kind == 'smile': _clean(g, arcpts(cx, my - 14 * s, 18 * s, 14 * s, 25, 155, 16), w)
    elif kind == 'smirk': _clean(g, [(cx - 13 * s, my + 1 * s), (cx - 2 * s, my + 2.5 * s), (cx + 8 * s, my + 0.5 * s), (cx + 15 * s, my - 6 * s)], w); _clean(g, [(cx + 15 * s, my - 6 * s), (cx + 18 * s, my - 3 * s)], w * 0.8)
    elif kind == 'frown': _clean(g, arcpts(cx, my + 12 * s, 14 * s, 9 * s, 205, 335, 14), w)
    elif kind == 'wavy': _clean(g, [(cx - 15 * s + 30 * s * u, my + 3 * s * math.sin(u * math.pi * 2.0) + 4 * s * (1 - math.sin(u * math.pi))) for u in [k / 13 for k in range(14)]], w)
    elif kind == 'side': _clean(g, [(cx - 2 * s, my + 2 * s), (cx + 15 * s, my - 2 * s)], w)
    elif kind == 'o': g.ellipse((cx - 6.5 * s, my - 8 * s, cx + 6.5 * s, my + 8 * s), fill=INK)
    elif kind == 'gasp': filled(arcpts(cx, my + 2 * s, 11 * s, 16 * s, 0, 360, 28))
    elif kind == 'grin': filled([(cx - 22 * s, my - 6 * s), (cx + 22 * s, my - 6 * s)] + arcpts(cx, my - 6 * s, 22 * s, 20 * s, 0, 180, 18)[::1][1:-1][::-1] [::-1], teeth_top=True)
    elif kind == 'laugh': filled([(cx - 24 * s, my - 9 * s), (cx + 24 * s, my - 9 * s)] + arcpts(cx, my - 9 * s, 24 * s, 27 * s, 0, 180, 20)[1:-1], teeth_top=True)
    elif kind == 'shout': filled(arcpts(cx, my + 4 * s, 15 * s, 18 * s, 0, 360, 28), teeth_top=True)
    elif kind == 'grimace':
        box = [(cx - 21 * s, my - 8 * s), (cx + 21 * s, my - 8 * s), (cx + 23 * s, my + 1 * s), (cx + 20 * s, my + 9 * s), (cx - 20 * s, my + 9 * s), (cx - 23 * s, my + 1 * s)]
        g.polygon(box, fill=WHITE); _clean(g, [(cx - 22 * s, my + 0.5 * s), (cx + 22 * s, my + 0.5 * s)], w * 0.6, taper=0.05)
        for k in (-2, -1, 0, 1, 2): _clean(g, [(cx + k * 8 * s, my - 7 * s), (cx + k * 8 * s, my + 8 * s)], w * 0.45, taper=0.0)
        _clean(g, box + box[:2], w * 0.95, taper=0.02)
    elif kind == 'cry': filled([(cx - 16 * s, my + 8 * s)] + arcpts(cx, my + 10 * s, 16 * s, 14 * s, 200, 340, 14) + [(cx + 16 * s, my + 8 * s)], tongue=False)

def _fx(g, cx, cy, r, s, fx):
    if 'vein' in fx:   # anger mark on the forehead
        vx, vy = cx + r * 0.52, cy - r * 0.55
        for a in (0, 90, 180, 270):
            ox, oy = 7 * s * math.cos(math.radians(a + 45)), 7 * s * math.sin(math.radians(a + 45))
            g.arc((vx + ox - 7 * s, vy + oy - 7 * s, vx + ox + 7 * s, vy + oy + 7 * s), a + 100, a + 260, fill=(220, 30, 40), width=int(4 * s))
    if 'blush' in fx:
        for side in (-1, 1): g.line((cx + side * 52 * s - 7 * s, cy + 14 * s, cx + side * 52 * s + 7 * s, cy + 8 * s), fill=(230, 90, 110), width=int(3 * s))
    if 'tears' in fx:
        for side in (-1, 1):
            tx = cx + side * 44 * s; g.polygon([(tx, cy + 6 * s), (tx - 6 * s, cy + 22 * s), (tx + 6 * s, cy + 22 * s)], fill=(120, 190, 245)); g.ellipse((tx - 6 * s, cy + 16 * s, tx + 6 * s, cy + 28 * s), fill=(120, 190, 245))

@lru_cache(maxsize=2048)
def head4(style, eyes='open', mouth='flat', brows='neutral', gx=0.0, gy=0.0, scale=1.0, ear=SKIN):
    fx = ''
    if '+' in mouth: mouth, fx = mouth.split('+', 1)
    s = SS * scale; pad = 70 * s; D = int(2 * R * s + 2 * pad)
    im = Image.new('RGBA', (D, D), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cx = cy = D / 2; r = R * s; lw = HEAD_LW * s; r_in = r - lw
    hs = HAIR[style]; hcol = hs['col']; k = hs['kind']; sd = _seed(style)
    for side in (-1, 1):
        ex = cx + side * (r - 1 * s)
        g.ellipse((ex - 13 * s, cy - 4 * s, ex + 13 * s, cy + 26 * s), fill=ear, outline=INK, width=int(EAR_LW * s))
    disc = _shade_disc(D, cx, cy, r_in, s)
    mask = Image.new('L', (D, D), 0); ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    disc.putalpha(mask); im.alpha_composite(disc); g = ImageDraw.Draw(im)
    fcx = cx + 14 * gx * s
    bl = Image.new('RGBA', (D, D), (0, 0, 0, 0)); gb = ImageDraw.Draw(bl)
    for side in (-1, 1):
        bx = fcx + side * 46 * s; gb.ellipse((bx - 12 * s, cy + 12 * s, bx + 12 * s, cy + 24 * s), fill=(255, 160, 175, 110))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(2.2 * s))); g = ImageDraw.Draw(im)
    g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=int(lw))
    if k not in ('bald', 'tufts'):
        shp = _hair_shape(cx, cy, r, s, k, sd)
        g.polygon(shp, fill=hcol); pen(g, shp + shp[:2], HEAD_LW * s * 0.85, sd + 9, 0.0, taper=0.03)
        hl = tuple(int(c + (255 - c) * 0.42) for c in hcol)
        _clean(g, arcpts(cx - r * 0.12, cy - r * 0.05, r * 0.78, r * 0.86, 230, 262, 10), 7 * s, col=hl, taper=0.5)
    browcol = (30, 26, 24)
    for side in (-1, 1):
        ex, ey = fcx + side * 31 * s, cy - 4 * s
        _brow4(g, ex, ey, side, brows, s, browcol)
        ek = eyes
        if eyes == 'skeptic': ek = 'angry' if side < 0 else 'open'
        _eye4(g, ex, ey, ek, side, gx, gy, s)
    nx, ny = fcx + 4 * s, cy + 12 * s
    _clean(g, [(nx - 2 * s, ny - 8 * s), (nx + 4 * s, ny + 1 * s), (nx - 3 * s, ny + 5 * s)], 3.6 * s, col=(95, 95, 95), taper=0.3)
    _mouth4(g, fcx + 2 * gx * s, cy, mouth, s)
    _fx(g, cx, cy, r, s, fx)
    return im.resize((D // SS, D // SS), Image.LANCZOS)
head = head4
HAIRLINE = 0.58   # v4 face: hairline sits higher so dynamic brows are always visible

# expression presets: (eyes, mouth, brows)
EXPR = {
    'neutral':   ('open', 'flat', 'neutral'),
    'confident': ('smug', 'smirk', 'cocky'),
    'smug':      ('smug', 'smirk', 'neutral'),
    'determined':('focus', 'tight', 'angry'),
    'angry':     ('angry', 'frown', 'angry'),
    'furious':   ('angry', 'shout+vein', 'furious'),
    'happy':     ('open', 'grin', 'happy'),
    'ecstatic':  ('happy', 'laugh', 'happy'),
    'shocked':   ('shock', 'gasp', 'high'),
    'scared':    ('shock', 'grimace', 'worried'),
    'pain':      ('squeeze', 'grimace', 'worried'),
    'sad':       ('sad', 'wavy', 'worried'),
    'defeated':  ('tired', 'frown', 'worried'),
    'skeptical': ('skeptic', 'side', 'skeptic'),
    'surprised': ('wide', 'o', 'raised'),
    'mocking':   ('happy', 'laugh', 'cocky'),
}
def X(name, **extra):
    e, m, b = EXPR[name]; d = dict(eyes=e, mouth=m, brows=b); d.update(extra); return d

# gesture / body-language poses (angles: 0 = limb down, + toward screen-right)
POSES.update({
    'crossed':  dict(ua=(-24, 24), fa=(118, -118), th=(-7, 7), kb=(0, 0), front_arm=True),
    'fistpump': dict(ua=(-50, 112), fa=(118, 64), th=(-8, 9), kb=(0, 0), front_arm=True, tilt=-4),
    'headgrab': dict(ua=(-112, 112), fa=(-48, 48), th=(-9, 9), kb=(0, 0), front_arm=True),
    'facepalm': dict(ua=(-20, 150), fa=(30, 92), th=(-7, 7), kb=(0, 0), front_arm=True, tilt=8),
    'shrug':    dict(ua=(-62, 62), fa=(-72, 72), th=(-8, 8), kb=(0, 0), tilt=-6),
    'pointR':   dict(ua=(-30, 96), fa=(34, -4), th=(-7, 7), kb=(0, 0), front_arm=True),
    'pointL':   dict(ua=(-96, 30), fa=(4, -34), th=(-7, 7), kb=(0, 0), front_arm=True),
    'chin':     dict(ua=(-12, 22), fa=(104, 158), th=(-7, 7), kb=(0, 0), front_arm=True, tilt=-6),
    'flex':     dict(ua=(-96, 96), fa=(-82, 82), th=(-10, 10), kb=(0, 0), front_arm=True),
    'slump':    dict(ua=(-6, 6), fa=(0, 0), th=(-5, 5), kb=(0, 0), lean=4, tilt=10),
    'lean':     dict(ua=(-40, 40), fa=(128, -128), th=(-12, 6), kb=(0, 12), lean=10),
    'celebrate':dict(ua=(-140, 140), fa=(-14, 14), th=(-14, 14), kb=(0, 0), front_arm=True, tilt=0),
})
