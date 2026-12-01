# REJECTED by the user on 2026-12-01 (v6/v7 look). Kept for reference only. Approved style = v4/v5 (render_bulls1996_v3.py).
"""Shared drawing + motion kit for the "Every Scariest …" series.
Spec: STYLE_BIBLE_football_scariest_series.md (white bg, Anton headline + pill,
stick figures, hard cuts, 5-frame back-out pop, ~5%/s push-in)."""
import math, random
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SS = 2
INK = (18, 18, 18)
GOLD = (235, 195, 75)
RED = (212, 28, 46)   # reference text red (was 225,5,25: too saturated)
WHITE = (255, 255, 255)
ANTON = None
INTER = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
INTER_X = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'

def set_font(path):
    global ANTON; ANTON = path

_fc = {}
def F(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

# ------------------------------------------------------------------ text / ui
def text_sprite(txt, path, size, fill, stroke=0, stroke_fill=INK):
    f = F(path, size)
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    im = Image.new('RGBA', (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-l + 2, -t + 2), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def fit_text(txt, path, maxw, maxsize, minsize=36, **kw):
    s = maxsize
    while s > minsize:
        l, t, r, b = F(path, s).getbbox(txt)
        if r - l <= maxw: break
        s -= 4
    return text_sprite(txt, path, s, **kw)

def rrect(w, h, r, fill, outline=None, ow=0):
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((ow * SS // 2, ow * SS // 2, w * SS - 1 - ow * SS // 2, h * SS - 1 - ow * SS // 2), r * SS, fill=fill, outline=outline, width=ow * SS)
    return im.resize((w, h), Image.LANCZOS)

def darker(c, k=0.7): return tuple(int(v * k) for v in c[:3])

def pill(txt, bg, size=46, fg=WHITE, maxw=1000):
    # reference pills: heavy sans (not condensed), 9 px near-black outline, corner radius ~0.24 h
    t = fit_text(txt, INTER_X, maxw - 60, int(size * 0.92), 22, fill=fg)
    w, h = t.width + 60, t.height + 34
    p = rrect(w, h, int(h * 0.24), bg, INK, max(5, int(h * 0.09)))
    p.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return p

def headline(txt, col=INK):
    return fit_text(txt, ANTON, 960, 176, fill=col)

def stamp(txt, size=110, col=RED, angle=8):
    t = text_sprite(txt, ANTON, size, col)
    w, h = t.width + 60, t.height + 36
    im = rrect(w, h, 18, (255, 255, 255, 235), col, 10)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)

def tag(txt, bg=INK, size=42, angle=-6, fg=WHITE):
    # reference luggage tag: outlined body, punched hole on the left, heavy sans, tilted
    t = text_sprite(txt, INTER_X, int(size * 0.82), fg)
    h = t.height + 26; hole = int(h * 0.36); w = t.width + 44 + hole
    im = rrect(w, h, int(h * 0.22), bg, INK, max(4, int(h * 0.08)))
    g = ImageDraw.Draw(im); cx, cy = 14 + hole // 2, h // 2
    g.ellipse((cx - hole / 2, cy - hole / 2, cx + hole / 2, cy + hole / 2), fill=WHITE, outline=INK, width=max(3, int(h * 0.06)))
    im.alpha_composite(t, (hole + 26, (h - t.height) // 2))
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)

def strike(spr, col=RED):
    im = spr.copy(); g = ImageDraw.Draw(im)
    g.line((6, im.height * 0.62, im.width - 6, im.height * 0.38), fill=col, width=9)
    return im

# ------------------------------------------------------------------ icons
def football(d):
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); D = d * SS; lw = max(2, int(D * 0.05))
    g.ellipse((lw, lw, D - lw, D - lw), fill=WHITE, outline=INK, width=lw)
    c = D / 2; r = D * 0.17
    pent = [(c + r * math.cos(math.radians(-90 + 72 * k)), c + r * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    g.polygon(pent, fill=INK)
    for k in range(5):
        a = math.radians(-90 + 72 * k); px, py = c + D * 0.42 * math.cos(a), c + D * 0.42 * math.sin(a)
        g.line((pent[k], (c + D * 0.3 * math.cos(a), c + D * 0.3 * math.sin(a))), fill=INK, width=lw)
        g.ellipse((px - D * 0.09, py - D * 0.09, px + D * 0.09, py + D * 0.09), fill=INK)
    mask = Image.new('L', (D, D), 0); ImageDraw.Draw(mask).ellipse((lw, lw, D - lw, D - lw), fill=255)
    out = Image.new('RGBA', (D, D), (0, 0, 0, 0)); out.paste(im, (0, 0), mask)
    ImageDraw.Draw(out).ellipse((lw, lw, D - lw, D - lw), outline=INK, width=lw)
    return out.resize((d, d), Image.LANCZOS)

def goal(w=420, h=230):
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = SS
    g.rectangle((10 * s, 10 * s, (w - 10) * s, h * s), fill=(255, 255, 255, 120))
    for x in range(10, w - 10, 22): g.line((x * s, 10 * s, x * s, h * s), fill=(185, 185, 185), width=2 * s)
    for y in range(10, h, 22): g.line((10 * s, y * s, (w - 10) * s, y * s), fill=(185, 185, 185), width=2 * s)
    for box in ((0, 0, 16, h), (w - 16, 0, w, h), (0, 0, w, 16)):
        g.rectangle(tuple(v * s for v in box), fill=WHITE, outline=INK, width=4 * s)
    return im.resize((w, h), Image.LANCZOS)

def starburst(d, col=(255, 210, 60), pts=16, inner=0.62):
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); R = d * SS / 2
    poly = [(R + R * (0.96 if k % 2 == 0 else inner) * math.cos(math.pi * k / pts - math.pi / 2),
             R + R * (0.96 if k % 2 == 0 else inner) * math.sin(math.pi * k / pts - math.pi / 2)) for k in range(pts * 2)]
    g.polygon(poly, fill=col, outline=INK, width=8 * SS)
    return im.resize((d, d), Image.LANCZOS)

def impact(d=200, col=(255, 210, 60)):
    return starburst(d, col, 10, 0.45)

def sparkle(d=50):
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); D = d * SS; c = D / 2
    g.polygon([(c, 0), (c + D * 0.12, c - D * 0.12), (D, c), (c + D * 0.12, c + D * 0.12), (c, D), (c - D * 0.12, c + D * 0.12), (0, c), (c - D * 0.12, c - D * 0.12)], fill=WHITE, outline=INK, width=3 * SS)
    return im.resize((d, d), Image.LANCZOS)

def calendar(month, year, w=380):
    h = int(w * 1.05); im = rrect(w, h, 22, WHITE, INK, 8)
    top = rrect(w, int(h * 0.3), 22, RED, INK, 8); im.alpha_composite(top, (0, 0))
    for x in (w * 0.28, w * 0.72):
        ImageDraw.Draw(im).rounded_rectangle((x - 10, -2, x + 10, 40), 8, fill=INK)
    m = text_sprite(month, ANTON, int(w * 0.17), WHITE); im.alpha_composite(m, ((w - m.width) // 2, int(h * 0.15 - m.height / 2)))
    y = fit_text(year, ANTON, w - 50, int(w * 0.42), fill=INK); im.alpha_composite(y, ((w - y.width) // 2, int(h * 0.64 - y.height / 2)))
    return im

def flag(cols, w=420, h=280, horizontal=True):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im); n = len(cols)
    for k, c in enumerate(cols):
        if horizontal: g.rectangle((0, k * h / n, w, (k + 1) * h / n), fill=c)
        else: g.rectangle((k * w / n, 0, (k + 1) * w / n, h), fill=c)
    g.rectangle((0, 0, w - 1, h - 1), outline=INK, width=7)
    return im.rotate(-6, expand=True, resample=Image.BICUBIC)

def scoreboard(t1, s1, t2, s2, c1, c2, sub=None, w=680):
    h = 110; im = Image.new('RGBA', (w, h + 60), (0, 0, 0, 0))
    bar = rrect(w, h, 16, INK, INK, 9); im.alpha_composite(bar, (0, 0))
    for (txt, col, x0) in ((t1, c1, 10), (t2, c2, w - 230)):
        b = rrect(220, h - 20, 10, col); tt = fit_text(txt, ANTON, 200, 60, fill=WHITE)
        b.alpha_composite(tt, ((220 - tt.width) // 2, (h - 20 - tt.height) // 2)); im.alpha_composite(b, (x0, 10))
    sc = text_sprite(f'{s1} - {s2}', ANTON, 74, WHITE); im.alpha_composite(sc, ((w - sc.width) // 2, (h - sc.height) // 2))
    if sub:
        st = text_sprite(sub, ANTON, 34, INK); sb = rrect(st.width + 30, 50, 8, (255, 210, 60), INK, 3)
        sb.alpha_composite(st, (15, (50 - st.height) // 2)); im.alpha_composite(sb, ((w - sb.width) // 2, h - 6))
    return im

def cl_trophy(h=360):
    w = int(h * 1.1); im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = SS * h / 360
    silver, shade = (214, 220, 228), (160, 168, 180); lw = int(7 * s)
    cx = w * SS / 2
    for sx in (-1, 1):  # big ears
        g.ellipse((cx + sx * 95 * s - 75 * s, 40 * s, cx + sx * 95 * s + 75 * s, 230 * s), outline=INK, width=int(26 * s))
        g.ellipse((cx + sx * 95 * s - 75 * s, 40 * s, cx + sx * 95 * s + 75 * s, 230 * s), outline=silver, width=int(14 * s))
    g.polygon([(cx - 105 * s, 20 * s), (cx + 105 * s, 20 * s), (cx + 70 * s, 200 * s), (cx - 70 * s, 200 * s)], fill=silver, outline=INK, width=lw)
    g.ellipse((cx - 105 * s, 4 * s, cx + 105 * s, 40 * s), fill=shade, outline=INK, width=lw)
    g.rectangle((cx - 20 * s, 200 * s, cx + 20 * s, 270 * s), fill=silver, outline=INK, width=lw)
    g.rounded_rectangle((cx - 85 * s, 270 * s, cx + 85 * s, 350 * s), int(12 * s), fill=silver, outline=INK, width=lw)
    g.line((cx - 40 * s, 50 * s, cx - 30 * s, 180 * s), fill=WHITE, width=int(10 * s))
    return im.resize((w, h), Image.LANCZOS)

def brick_wall(w=700, h=460, broken=0.0, rnd_seed=3):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im); bw, bh = 100, 46
    rnd = random.Random(rnd_seed)
    for r in range(h // bh):
        off = 0 if r % 2 == 0 else -bw // 2
        for k in range(w // bw + 2):
            x = off + k * bw; y = r * bh
            dx = dy = 0; rot = 0
            dist = abs((x + bw / 2) - w / 2) / (w / 2) + abs((y + bh / 2) - h * 0.55) / h
            if broken > 0 and dist < 0.9:
                kick = broken * (1.1 - dist)
                dx = (x + bw / 2 - w / 2) * kick * 1.8 + rnd.uniform(-40, 40) * kick; dy = -kick * 200 + rnd.uniform(-60, 60) * kick
                if broken > 0.15 and dist < 0.45: continue
            g.rectangle((x + dx + 2, y + dy + 2, x + dx + bw - 2, y + dy + bh - 2), fill=(190, 80, 55), outline=INK, width=4)
    return im

def teacup(d=150):
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = SS * d / 150; lw = int(6 * s)
    g.ellipse((5 * s, 108 * s, 145 * s, 138 * s), fill=WHITE, outline=INK, width=lw)
    g.ellipse((100 * s, 40 * s, 150 * s, 95 * s), outline=INK, width=int(14 * s))
    g.ellipse((100 * s, 40 * s, 150 * s, 95 * s), outline=WHITE, width=int(6 * s))
    g.chord((20 * s, -10 * s, 120 * s, 120 * s), 0, 180, fill=WHITE, outline=INK, width=lw)
    g.line((25 * s, 55 * s, 115 * s, 55 * s), fill=INK, width=lw)
    g.ellipse((30 * s, 48 * s, 110 * s, 62 * s), fill=(150, 95, 55))
    return im.resize((d, d), Image.LANCZOS)

def ghost(d=220):
    im = Image.new('RGBA', (d * SS, int(d * 1.2) * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = SS * d / 220; lw = int(6 * s)
    pts = [(20 * s, 120 * s)]
    for k in range(7):
        pts.append(((20 + k * 30) * s, (250 if k % 2 == 0 else 225) * s))
    pts.append((200 * s, 120 * s))
    g.polygon(pts, fill=(255, 255, 255, 230), outline=INK, width=lw)
    g.ellipse((20 * s, 10 * s, 200 * s, 200 * s), fill=(255, 255, 255, 230), outline=INK, width=lw)
    g.rectangle((26 * s, 110 * s, 194 * s, 200 * s), fill=(255, 255, 255, 230))
    for x in (80, 140): g.ellipse(((x - 14) * s, 80 * s, (x + 14) * s, 120 * s), fill=INK)
    g.ellipse((95 * s, 135 * s, 125 * s, 170 * s), fill=INK)
    return im.resize((d, int(d * 1.2)), Image.LANCZOS)

def lockers(w=W, top=760, bottom=1500):
    im = Image.new('RGBA', (w, H), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rectangle((0, top, w, bottom), fill=(232, 236, 240))
    n = 7; lw_ = w / n
    for k in range(n):
        x = k * lw_
        g.rectangle((x + 8, top + 20, x + lw_ - 8, bottom - 150), fill=(150, 160, 175), outline=INK, width=5)
        for y in (top + 70, top + 95, top + 120): g.line((x + 40, y, x + lw_ - 40, y), fill=INK, width=4)
        g.rectangle((x + lw_ - 40, top + 300, x + lw_ - 26, top + 360), fill=INK)
    g.rectangle((0, bottom - 130, w, bottom - 95), fill=(190, 130, 80), outline=INK, width=5)
    g.rectangle((0, bottom, w, bottom + 6), fill=INK)
    g.rectangle((0, bottom + 6, w, 1700), fill=(205, 205, 210))
    return im

# ------------------------------------------------------------------ figures
def figure(kit=(200, 16, 46), trim=WHITE, num='', numcol=WHITE, hair='buzz', hair_col=INK, shorts=None, socks=None,
           kind='outfield', pose='hips', mood='happy', tall=1.0, wide=1.0, tache=False, face_col=WHITE, gloves=None):
    shorts = shorts or WHITE; socks = socks or kit
    w0, h0 = 440, 800
    im = Image.new('RGBA', (w0 * SS, h0 * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = SS
    def P(*xy): return [v * s for v in xy]
    lw = 8 * s; cx = 220
    body_top = 300; body_bot = body_top + 175 * tall
    shorts_bot = body_bot + 80 * tall; foot_y = shorts_bot + 170 * tall
    if kind == 'coat':
        shorts_bot = body_bot + 150 * tall; foot_y = shorts_bot + 110 * tall
    g.ellipse(P(cx - 110 * wide, foot_y + 8, cx + 110 * wide, foot_y + 36), fill=(225, 225, 225))
    # legs
    legs = [(-36 * wide, 0), (36 * wide, 0)]
    for k, (dx, _) in enumerate(legs):
        hipx = cx + dx; fx, fy = hipx, foot_y
        if pose == 'kick' and k == 1: fx, fy = hipx + 130, foot_y - 120
        if pose == 'run': fx = hipx + (70 if k else -60); fy = foot_y - (40 if k else 0)
        g.line(P(hipx, shorts_bot - 10, fx, fy - 6), fill=INK, width=lw)
        if kind != 'coat':
            # sock
            sx0 = hipx + (fx - hipx) * 0.45; sy0 = shorts_bot + (fy - shorts_bot) * 0.45
            g.line(P(sx0, sy0, fx, fy - 18), fill=INK, width=30 * s); g.line(P(sx0, sy0, fx, fy - 18), fill=socks, width=20 * s)
        g.ellipse(P(fx - 26 + (8 if k else -8), fy - 16, fx + 26 + (8 if k else -8), fy + 14), fill=INK)
    # arms
    sh = [(cx - 72 * wide, body_top + 28), (cx + 72 * wide, body_top + 28)]
    if pose == 'up': el = [(cx - 140 * wide, body_top - 40), (cx + 140 * wide, body_top - 40)]; hd = [(cx - 175 * wide, body_top - 150), (cx + 175 * wide, body_top - 150)]
    elif pose in ('down', 'kick', 'run'): el = [(cx - 105 * wide, body_top + 110), (cx + 105 * wide, body_top + 110)]; hd = [(cx - 120 * wide, body_bot + 20), (cx + 120 * wide, body_bot + 10)]
    elif pose == 'point': el = [(cx - 140 * wide, body_top + 105), (cx + 150 * wide, body_top - 10)]; hd = [(cx - 82 * wide, body_bot - 20), (cx + 205 * wide, body_top - 70)]
    elif pose == 'wide': el = [(cx - 150 * wide, body_top + 40), (cx + 150 * wide, body_top + 40)]; hd = [(cx - 210 * wide, body_top - 10), (cx + 210 * wide, body_top - 10)]
    else: el = [(cx - 138 * wide, body_top + 105), (cx + 138 * wide, body_top + 105)]; hd = [(cx - 82 * wide, body_bot - 20), (cx + 82 * wide, body_bot - 20)]
    armcol = kit if kind in ('keeper', 'coat') else INK
    for a, e, h in zip(sh, el, hd):
        if kind in ('keeper', 'coat'):
            g.line(P(*a, *e), fill=INK, width=30 * s, joint='curve'); g.line(P(*e, *h), fill=INK, width=30 * s)
            g.line(P(*a, *e), fill=armcol, width=20 * s, joint='curve'); g.line(P(*e, *h), fill=armcol, width=20 * s)
        else:
            g.line(P(*a, *e), fill=INK, width=lw, joint='curve'); g.line(P(*e, *h), fill=INK, width=lw)
        hr_ = 24 if gloves else 17
        g.ellipse(P(h[0] - hr_, h[1] - hr_, h[0] + hr_, h[1] + hr_), fill=gloves or face_col, outline=INK, width=5 * s)
    # shorts
    if kind != 'coat':
        g.rounded_rectangle(P(cx - 82 * wide, body_bot - 18, cx + 82 * wide, shorts_bot), 12 * s, fill=shorts, outline=INK, width=6 * s)
        g.line(P(cx, body_bot + 12, cx, shorts_bot), fill=INK, width=5 * s)
    # shirt / coat
    sw = 74 * wide
    if kind == 'coat':
        poly = [(cx - sw, body_top), (cx + sw, body_top), (cx + sw + 18, shorts_bot), (cx - sw - 18, shorts_bot)]
        g.polygon([(x * s, y * s) for x, y in poly], fill=kit, outline=INK, width=6 * s)
        g.polygon(P(cx - 30, body_top, cx + 30, body_top, cx, body_top + 70), fill=WHITE, outline=INK, width=4 * s)
        g.line(P(cx, body_top + 70, cx, shorts_bot), fill=INK, width=4 * s)
    else:
        sleeve = [] if kind == 'keeper' else None
        poly = [(cx - sw, body_top), (cx - sw - 46, body_top + 62), (cx - sw - 20, body_top + 92), (cx - sw + 4, body_top + 70),
                (cx - sw + 8, body_bot), (cx + sw - 8, body_bot), (cx + sw - 4, body_top + 70), (cx + sw + 20, body_top + 92),
                (cx + sw + 46, body_top + 62), (cx + sw, body_top)]
        g.polygon([(x * s, y * s) for x, y in poly], fill=kit, outline=INK, width=6 * s)
        g.polygon(P(cx - 34, body_top, cx + 34, body_top, cx, body_top + 34), fill=trim, outline=INK, width=4 * s)
        if num != '':
            nf = F(ANTON, int(86 * s * min(1.0, wide)))
            g.text((cx * s, (body_top + (body_bot - body_top) * 0.58) * s), str(num), font=nf, fill=numcol, anchor='mm', stroke_width=3 * s, stroke_fill=INK)
    # head
    hr = 118; hx, hy = cx, 175
    if hair == 'mop':
        g.ellipse(P(hx - hr - 14, hy - hr - 10, hx + hr + 14, hy + 60), fill=hair_col, outline=INK, width=6 * s)
    g.ellipse(P(hx - hr, hy - hr, hx + hr, hy + hr), fill=face_col, outline=INK, width=lw)
    if hair in ('buzz', 'side'):
        g.chord(P(hx - hr - 4, hy - hr - 6, hx + hr + 4, hy + hr), 192 if hair == 'buzz' else 200, 348 if hair == 'buzz' else 340, fill=hair_col, outline=INK, width=5 * s)
    elif hair in ('fro', 'mop', 'messy', 'quiff'):
        n = 9; top = [(hx - hr * 0.98, hy - 18)]
        for k in range(n + 1):
            a = math.pi + math.pi * k / n
            bump = {'fro': 26, 'mop': 26, 'messy': 30, 'quiff': 10}[hair] if k % 2 else 10
            if hair == 'quiff' and k in (5, 6, 7): bump = 46
            top.append((hx + (hr + bump) * math.cos(a), hy + (hr + bump) * math.sin(a) * 0.98))
        top.append((hx + hr * 0.98, hy - 18))
        g.polygon([(x * s, y * s) for x, y in top], fill=hair_col, outline=INK, width=5 * s)
        g.chord(P(hx - hr + 2, hy - hr + 2, hx + hr - 2, hy + hr), 195, 345, fill=hair_col)
    elif hair == 'bald':
        g.arc(P(hx - 70, hy - 98, hx - 10, hy - 50), 200, 280, fill=(205, 205, 205), width=7 * s)
    for sx in (-1, 1):
        ex = hx + sx * (hr + 2)
        g.ellipse(P(ex - 20, hy + 2, ex + 20, hy + 46), fill=face_col, outline=INK, width=6 * s)
    # face by mood
    for sx in (-1, 1):
        ex = hx + sx * 42
        if mood == 'shock':
            g.ellipse(P(ex - 16, hy - 2, ex + 16, hy + 38), fill=WHITE, outline=INK, width=5 * s); g.ellipse(P(ex - 7, hy + 10, ex + 7, hy + 26), fill=INK)
        else:
            g.ellipse(P(ex - 13, hy + 2, ex + 13, hy + 34), fill=INK); g.ellipse(P(ex - 6, hy + 6, ex + 2, hy + 14), fill=WHITE)
        if mood == 'angry': g.line(P(ex + 24 * sx, hy - 38, ex - 20 * sx, hy - 14), fill=INK, width=9 * s)
        elif mood == 'sad': g.line(P(ex + 22 * sx, hy - 20, ex - 20 * sx, hy - 36), fill=INK, width=7 * s)
        else: g.line(P(ex - 22, hy - 24, ex + 20, hy - 27), fill=INK, width=7 * s)
        g.ellipse(P(ex + sx * 26 - 22, hy + 46, ex + sx * 26 + 22, hy + 62), fill=(255, 150, 160) if mood == 'angry' else (255, 190, 200))
    g.arc(P(hx - 10, hy + 38, hx + 6, hy + 54), 270, 90, fill=INK, width=5 * s)
    if mood in ('angry', 'sad'): g.arc(P(hx - 30, hy + 76, hx + 30, hy + 106), 200, 340, fill=INK, width=7 * s)
    elif mood == 'shock': g.ellipse(P(hx - 16, hy + 66, hx + 16, hy + 102), fill=INK)
    else: g.arc(P(hx - 34, hy + 50, hx + 34, hy + 92), 20, 160, fill=INK, width=7 * s)
    if tache: g.rounded_rectangle(P(hx - 40, hy + 58, hx + 40, hy + 72), 7 * s, fill=hair_col, outline=INK, width=3 * s)
    im = im.resize((w0, h0), Image.LANCZOS)
    return im.crop(im.getbbox())

# ------------------------------------------------------------------ stages
def sunburst(tint, cx=540, cy=1150, n=28):
    im = Image.new('RGB', (W, H), WHITE); g = ImageDraw.Draw(im); R = 2400
    for k in range(0, n, 2):
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 0.55) / n
        g.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=tint)
    mask = Image.new('L', (W, H), 0); gm = ImageDraw.Draw(mask)
    for y in range(H): gm.line((0, y, W, y), fill=0 if y < 470 else min(255, int((y - 470) / 140 * 255)))
    out = Image.new('RGB', (W, H), WHITE); out.paste(im, (0, 0), mask)
    return out.convert('RGBA')

def stadium(cols, seed=7, pitch_top=1330):
    rnd = random.Random(seed)
    im = Image.new('RGB', (W, H), WHITE); g = ImageDraw.Draw(im)
    y0, y1 = 545, 770
    g.rectangle((0, y0, W, y1), fill=(240, 240, 240))
    pal = cols + [(250, 250, 250), (60, 60, 60), (240, 205, 170)]
    for row in range(7):
        for k in range(30):
            x = k * 38 + (19 if row % 2 else 0) + rnd.randint(-3, 3); y = y0 + 18 + row * 30 + rnd.randint(-2, 2)
            g.ellipse((x - 14, y - 14, x + 14, y + 14), fill=rnd.choice(pal), outline=(40, 40, 40), width=2)
    g.line((0, y1, W, y1), fill=INK, width=6)
    for k in range(8):
        g.rectangle((0, pitch_top + k * 50, W, pitch_top + (k + 1) * 50), fill=(114, 186, 90) if k % 2 == 0 else (126, 210, 102))
    g.line((0, pitch_top, W, pitch_top), fill=INK, width=5)
    return im.convert('RGBA')

def stands(cols, seed=5):
    """full stands of cartoon fans filling the stage"""
    rnd = random.Random(seed)
    im = Image.new('RGBA', (W, H), WHITE); g = ImageDraw.Draw(im)
    for row in range(12):
        y = 560 + row * 92
        for k in range(10):
            x = 54 + k * 108 + (54 if row % 2 else 0)
            c = cols[(k + row) % len(cols)]
            g.rounded_rectangle((x - 40, y + 30, x + 40, y + 100), 16, fill=c, outline=INK, width=4)
            g.ellipse((x - 32, y - 30, x + 32, y + 34), fill=WHITE, outline=INK, width=4)
            g.ellipse((x - 14, y - 2, x - 6, y + 10), fill=INK); g.ellipse((x + 6, y - 2, x + 14, y + 10), fill=INK)
    return im

# ------------------------------------------------------------------ cards
def club_card(fill, initials, name_col=WHITE, size=330, stripes=None, ring=None):
    c = rrect(size, size, 26, fill, INK, 9)
    if stripes:
        st = Image.new('RGBA', (size, size), (0, 0, 0, 0)); g = ImageDraw.Draw(st)
        for k in range(0, size, 60): g.rectangle((k, 0, k + 30, size), fill=stripes)
        mask = rrect(size, size, 26, WHITE).getchannel('A'); st.putalpha(Image.composite(st.getchannel('A'), Image.new('L', (size, size), 0), mask)); c.alpha_composite(st)
        c.alpha_composite(rrect(size, size, 26, (0, 0, 0, 0), INK, 9))
    # generic shield
    sh = Image.new('RGBA', (size * SS, size * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(sh); S_ = size * SS
    pts = [(S_ * 0.28, S_ * 0.16), (S_ * 0.72, S_ * 0.16), (S_ * 0.74, S_ * 0.52), (S_ * 0.5, S_ * 0.84), (S_ * 0.26, S_ * 0.52)]
    g.polygon(pts, fill=ring or (255, 215, 80), outline=INK, width=8 * SS)
    sh = sh.resize((size, size), Image.LANCZOS); c.alpha_composite(sh)
    t = fit_text(initials, ANTON, int(size * 0.36), int(size * 0.24), fill=INK)
    c.alpha_composite(t, ((size - t.width) // 2, int(size * 0.44 - t.height / 2)))
    return c

# ------------------------------------------------------------------ motion
POP5 = [0.35, 0.95, 1.08, 1.03, 1.0]
POP8 = [0.2, 0.62, 0.98, 1.10, 1.08, 1.02, 0.99, 1.0]
def pop(dt, keys=POP5):
    f = dt * FPS
    if f < 0: return 0
    if f >= len(keys) - 1: return 1.0
    i = int(f); return keys[i] + (keys[i + 1] - keys[i]) * (f - i)

def stamp_pop(dt):
    f = dt * FPS
    return 0 if f < 0 else 1.0 + max(0.0, 0.35 * (1 - f / 4))

def ease_out(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def put(canvas, spr, cx, cy, s=1.0, anchor='c', alpha=1.0, rot=0):
    if s <= 0.01 or alpha <= 0.01: return
    if abs(s - 1) > 0.003:
        spr = spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.BICUBIC)
    if rot: spr = spr.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1:
        spr = spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v: int(v * alpha)))
    x = int(cx - spr.width / 2)
    y = int(cy - spr.height / 2) if anchor == 'c' else int(cy - spr.height)
    if x >= W or y >= H or x + spr.width <= 0 or y + spr.height <= 0: return
    canvas.alpha_composite(spr, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))

def push_in(img, dt, rate=0.055):
    z = 1 + rate * dt - 0.006 * dt * dt
    img = img.convert('RGB')
    if z <= 1.0005: return img
    zw, zh = int(W * z), int(H * z)
    img = img.resize((zw, zh), Image.BICUBIC)
    ox, oy = (zw - W) // 2, int((zh - H) * 0.47)
    return img.crop((ox, oy, ox + W, oy + H))
