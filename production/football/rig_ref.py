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
