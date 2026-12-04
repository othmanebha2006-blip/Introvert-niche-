"""Every Scariest Team In NBA Explained, Part 1: Bulls 1996 -- NEW SCRIPT (2026-12-03), approved v4 style, 60 fps.
Timed to the user's narrator track (pauses compressed), v2 style (rig characters, metaphors, chunked captions).
usage: render_bulls1996.py <anton.ttf> <title.png> <namecard.png> <out.mp4> [stills t,.. sheet.jpg]"""
import sys, os, math, random, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vidkit as K
import rig_ref as rig
from vidkit import W, H, FPS, INK, GOLD, RED, WHITE, put, pop, POP8, stamp_pop, ease_out

K.set_font(sys.argv[1]); TITLE_IMG, NAME_IMG, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
END = 70.95
OFPS = int(os.environ.get('OFPS', 60))   # output frame rate; animation curves stay in 30 fps units
NF = int(END * OFPS)
BULLS = (206, 17, 65); BLK = (28, 28, 28); MAGIC = (0, 112, 192); SONICS = (0, 101, 58); SONY = (255, 194, 0)
WARR = (29, 66, 138); WGOLD = (255, 199, 44); GREY = (140, 146, 158); GREEN = (60, 170, 80)
DARK = (122, 82, 56); MID = (176, 120, 82)
GROUND = 1560

def bb(kit, trim, num, style, ear=DARK, numcol=WHITE, shorts=None):
    return dict(sport='bball', kit=kit, trim=trim, shorts=shorts or kit, num=num, numcol=numcol, style=style, ear=ear)
LOOK = {
    'jordan': bb(BULLS, BLK, 23, 'jordan'), 'jordan45': bb(BULLS, BLK, 45, 'jordan'),
    'pippen': bb(BULLS, BLK, 33, 'pippen'), 'rodman': bb(BULLS, BLK, 91, 'rodman'),
    'anderson': bb(MAGIC, BLK, 25, 'anderson'), 'magic2': bb(MAGIC, BLK, 32, 'pippen'), 'magic3': bb(MAGIC, BLK, 1, 'anderson'),
    'payton': bb(SONICS, SONY, 20, 'payton', numcol=SONY), 'kemp': bb(SONICS, SONY, 40, 'pippen', numcol=SONY),
    'kid': bb((48, 111, 216), WHITE, 4, 'kid', ear=rig.SKIN), 'curry': bb(WARR, WGOLD, 30, 'curry', ear=MID, numcol=WGOLD),
}
def L(name, **f): d = dict(LOOK[name]); d.update(f); return d

# ------------------------------------------------------------------ backgrounds
def arena(cols, seed=3, floor=True):
    rnd = random.Random(seed); im = Image.new('RGBA', (W, H), WHITE); g = ImageDraw.Draw(im)
    skins = [(250, 222, 196), (236, 190, 150), (196, 140, 100), (140, 92, 62), (110, 72, 50)]
    hairs = [(30, 25, 22), (90, 60, 40), (200, 160, 90), (30, 25, 22), None]
    top = 548
    for row in range(5):
        y = top + row * 44
        for k in range(-1, 26):
            x = k * 44 + (22 if row % 2 else 0) + rnd.randint(-4, 4)
            g.rounded_rectangle((x - 21, y + 22, x + 21, y + 66), 12, fill=rnd.choice(cols), outline=INK, width=3)
            g.ellipse((x - 15, y - 2, x + 15, y + 30), fill=rnd.choice(skins), outline=INK, width=3)
            h = rnd.choice(hairs)
            if h: g.chord((x - 16, y - 4, x + 16, y + 26), 180, 360, fill=h, outline=INK, width=3)
    g.rectangle((0, top + 5 * 44 + 8, W, H), fill=WHITE); g.rectangle((0, top + 224, W, top + 231), fill=INK)
    if floor: wood(g)
    return im
def wood(g):
    g.rectangle((0, 1480, W, H), fill=(226, 172, 112))
    for k in range(0, H - 1480, 34): g.line((0, 1480 + k, W, 1480 + k), fill=(210, 154, 96), width=2)
    rnd = random.Random(1)
    for k in range(0, H - 1480, 34):
        for _ in range(3):
            x = rnd.randint(0, W); g.line((x, 1480 + k, x, 1480 + k + 34), fill=(205, 150, 92), width=2)
    g.line((0, 1480, W, 1480), fill=INK, width=7)
    g.arc((150, 1500, 930, 2100), 180, 360, fill=WHITE, width=8)
def floor_only():
    im = Image.new('RGBA', (W, H), WHITE); wood(ImageDraw.Draw(im)); return im
BG = {'bulls': arena([BULLS, BULLS, BLK, WHITE, BLK]), 'magic': arena([MAGIC, MAGIC, WHITE, BLK], 5),
      'sonics': arena([SONICS, SONY, WHITE, BULLS], 8), 'white': Image.new('RGBA', (W, H), WHITE), 'floor': floor_only()}

# ------------------------------------------------------------------ props
S2 = 2
def basketball(d):
    im = Image.new('RGBA', (d * S2, d * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); D = d * S2; lw = max(2, int(D * 0.045))
    g.ellipse((lw, lw, D - lw, D - lw), fill=(242, 133, 40), outline=INK, width=lw)
    g.line((D / 2, lw, D / 2, D - lw), fill=INK, width=lw); g.line((lw, D / 2, D - lw, D / 2), fill=INK, width=lw)
    g.arc((-D * 0.42, D * 0.12, D * 0.38, D * 0.88), -62, 62, fill=INK, width=lw); g.arc((D * 0.62, D * 0.12, D * 1.42, D * 0.88), 118, 242, fill=INK, width=lw)
    return im.resize((d, d), Image.LANCZOS)
def hoop(w=360):
    h = int(w * 1.15); im = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2 * w / 360
    g.rounded_rectangle((20 * s, 0, 340 * s, 210 * s), int(10 * s), fill=WHITE, outline=INK, width=int(8 * s))
    g.rectangle((120 * s, 80 * s, 240 * s, 180 * s), outline=BULLS, width=int(8 * s))
    g.ellipse((95 * s, 200 * s, 265 * s, 240 * s), outline=(240, 100, 30), width=int(10 * s))
    for k in range(6):
        x0 = 100 * s + k * 32 * s; g.line((x0, 222 * s, 130 * s + k * 20 * s, 380 * s), fill=(200, 200, 200), width=int(4 * s))
        g.line((x0 + 32 * s, 222 * s, 110 * s + k * 20 * s, 380 * s), fill=(200, 200, 200), width=int(4 * s))
    return im.resize((w, h), Image.LANCZOS)
def bat(L_=300):
    im = Image.new('RGBA', (L_ * S2, 60 * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2
    g.polygon([(10 * s, 24 * s), (L_ * s - 30 * s, 8 * s), (L_ * s - 6 * s, 30 * s), (L_ * s - 30 * s, 52 * s), (10 * s, 36 * s)], fill=(196, 140, 80), outline=INK, width=4 * s)
    g.rectangle((10 * s, 22 * s, 70 * s, 38 * s), fill=BLK)
    return im.resize((L_, 60), Image.LANCZOS)
def gym():
    w, h = 640, 520; im = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2
    g.chord((20 * s, 40 * s, 620 * s, 760 * s), 180, 360, fill=WHITE, outline=INK, width=8 * s)
    for k in range(1, 6): g.arc((20 * s + k * 50 * s, 40 * s, 620 * s - k * 50 * s, 760 * s), 180, 360, fill=(215, 215, 220), width=5 * s)
    g.rectangle((20 * s, 396 * s, 620 * s, 500 * s), fill=(230, 230, 235), outline=INK, width=8 * s)
    g.rectangle((260 * s, 410 * s, 380 * s, 500 * s), fill=BLK)
    im = im.resize((w, h), Image.LANCZOS); t = K.text_sprite('GYM', K.ANTON, 90, BULLS); im.alpha_composite(t, ((w - t.width) // 2, 260))
    return im
def clapper(w=300):
    h = int(w * 0.8); im = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2 * w / 300
    g.rectangle((10 * s, 70 * s, 290 * s, 230 * s), fill=BLK, outline=INK, width=int(6 * s))
    g.polygon([(10 * s, 70 * s), (285 * s, 20 * s), (295 * s, 50 * s), (20 * s, 100 * s)], fill=WHITE, outline=INK)
    for k in range(5): g.polygon([(30 * s + k * 55 * s, 66 * s), (60 * s + k * 55 * s, 60 * s), (70 * s + k * 55 * s, 90 * s), (40 * s + k * 55 * s, 96 * s)], fill=BLK)
    im = im.resize((w, h), Image.LANCZOS); t = K.fit_text('SPACE JAM', K.ANTON, w - 40, 54, fill=WHITE); im.alpha_composite(t, ((w - t.width) // 2, int(h * 0.55)))
    return im
def crown(w=200):
    im = Image.new('RGBA', (w * S2, int(w * 0.75) * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2 * w / 200
    g.polygon([(10 * s, 140 * s), (10 * s, 40 * s), (55 * s, 90 * s), (100 * s, 15 * s), (145 * s, 90 * s), (190 * s, 40 * s), (190 * s, 140 * s)], fill=(250, 200, 50), outline=INK, width=int(7 * s))
    for x in (10, 100, 190): g.ellipse(((x - 12) * s, (28 if x != 100 else 4) * s, (x + 12) * s, (52 if x != 100 else 28) * s), fill=RED, outline=INK, width=int(4 * s))
    return im.resize((w, int(w * 0.75)), Image.LANCZOS)
def badge(txt='1ST TEAM', w=170):
    h = int(w * 1.15); im = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2 * w / 170
    g.polygon([(10 * s, 10 * s), (160 * s, 10 * s), (160 * s, 110 * s), (85 * s, 190 * s), (10 * s, 110 * s)], fill=(250, 200, 50), outline=INK, width=int(7 * s))
    im = im.resize((w, h), Image.LANCZOS); t = K.fit_text(txt, K.ANTON, w - 40, 44, fill=INK); im.alpha_composite(t, ((w - t.width) // 2, int(h * 0.3)))
    return im
def obrien(h=320):
    w = int(h * 0.6); im = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2 * h / 320
    gold, dk = (240, 196, 70), (180, 135, 40)
    g.polygon([(30 * s, 300 * s), (162 * s, 300 * s), (140 * s, 200 * s), (52 * s, 200 * s)], fill=gold, outline=INK, width=int(6 * s))
    g.rectangle((20 * s, 296 * s, 172 * s, 318 * s), fill=dk, outline=INK, width=int(5 * s))
    g.polygon([(50 * s, 150 * s), (142 * s, 150 * s), (128 * s, 205 * s), (64 * s, 205 * s)], fill=gold, outline=INK, width=int(5 * s))
    for k in range(4): g.line(((56 + k * 26) * s, 152 * s, (66 + k * 20) * s, 203 * s), fill=dk, width=int(3 * s))
    g.ellipse((46 * s, 30 * s, 146 * s, 130 * s), fill=gold, outline=INK, width=int(6 * s))
    g.line((96 * s, 32 * s, 96 * s, 128 * s), fill=dk, width=int(4 * s)); g.line((48 * s, 80 * s, 144 * s, 80 * s), fill=dk, width=int(4 * s))
    g.ellipse((60 * s, 48 * s, 80 * s, 64 * s), fill=(255, 240, 180))
    return im.resize((w, h), Image.LANCZOS)
def mvp_trophy(h=230, label='MVP'):
    im = obrien(h); t = K.fit_text(label, K.ANTON, im.width + 60, 44, fill=WHITE)
    p = K.rrect(t.width + 26, t.height + 16, 8, BULLS, INK, 3); p.alpha_composite(t, (13, 8))
    out = Image.new('RGBA', (max(im.width, p.width), im.height + p.height + 8), (0, 0, 0, 0))
    out.alpha_composite(im, ((out.width - im.width) // 2, 0)); out.alpha_composite(p, ((out.width - p.width) // 2, im.height + 8)); return out
def tile(txt, col, w=150):
    t = K.rrect(w, w, 18, col, INK, 6); s_ = K.fit_text(txt, K.ANTON, w - 30, 70, fill=WHITE); t.alpha_composite(s_, ((w - s_.width) // 2, (w - s_.height) // 2)); return t
def small_tile(col, w=82): return K.rrect(w, w, 12, col, INK, 4)
def broom(w=420):
    im = Image.new('RGBA', (w * S2, 200 * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = S2
    g.line((20 * s, 40 * s, 300 * s, 110 * s), fill=(170, 110, 60), width=16 * s)
    g.polygon([(280 * s, 70 * s), (410 * s, 60 * s), (410 * s, 190 * s), (300 * s, 160 * s)], fill=(240, 200, 90), outline=INK, width=6 * s)
    for k in range(5): g.line(((320 + k * 18) * s, 80 * s, (330 + k * 18) * s, 180 * s), fill=(200, 150, 60), width=3 * s)
    return im.resize((w, 200), Image.LANCZOS)
def speech(txt, w=420, sz=50):
    t = K.fit_text(txt, K.INTER_X, w - 50, sz, fill=INK); h = t.height + 64
    im = Image.new('RGBA', (w, h + 40), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((4, 4, w - 4, h), 36, fill=WHITE, outline=INK, width=6)
    g.polygon([(60, h - 6), (46, h + 34), (100, h - 6)], fill=WHITE); g.line((60, h - 2, 46, h + 34), fill=INK, width=6); g.line((46, h + 34, 100, h - 2), fill=INK, width=6)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2 + 2)); return im
def drop(d=34):
    im = Image.new('RGBA', (d * 2, d * 3), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.polygon([(d, 0), (d * 1.7, d * 1.7), (d * 0.3, d * 1.7)], fill=(150, 205, 245)); g.ellipse((d * 0.3, d * 1.1, d * 1.7, d * 2.5), fill=(150, 205, 245), outline=(40, 110, 180), width=4)
    g.line((d, 2, d * 1.68, d * 1.65), fill=(40, 110, 180), width=4); g.line((d, 2, d * 0.32, d * 1.65), fill=(40, 110, 180), width=4)
    return im.resize((d, int(d * 1.5)), Image.LANCZOS)
def anger(d=90):
    im = Image.new('RGBA', (d * S2, d * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); D = d * S2; w_ = int(D * 0.12)
    for a in (0, 90, 180, 270):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); cx, cy = D / 2 + c * D * 0.22, D / 2 + s_ * D * 0.22
        g.arc((cx - D * 0.2, cy - D * 0.2, cx + D * 0.2, cy + D * 0.2), a + 100, a + 260, fill=RED, width=w_)
    return im.resize((d, d), Image.LANCZOS)
def bars():
    w, h = 820, 760; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return im

# user-supplied images
TIMG = Image.open(TITLE_IMG).convert('RGBA'); NIMG = Image.open(NAME_IMG).convert('RGBA')
TITLE = TIMG.resize((W, int(TIMG.height * W / TIMG.width)), Image.LANCZOS)
NAMEC = NIMG.resize((W, int(NIMG.height * W / NIMG.width)), Image.LANCZOS)
def crop_card(box):
    sx = TIMG.width / 941; c = TIMG.crop(tuple(int(v * sx) for v in box)); return c
CARD = {'bulls': crop_card((63, 503, 464, 886)), 'warriors': crop_card((478, 503, 879, 886))}
CARDS = {k: v.resize((360, int(v.height * 360 / v.width)), Image.LANCZOS) for k, v in CARD.items()}
CARD_BIG = CARD['bulls'].resize((560, int(CARD['bulls'].height * 560 / CARD['bulls'].width)), Image.LANCZOS)

A = dict(ball=basketball(80), ball_s=basketball(60), hoop=hoop(), bat=bat(), gym=gym(), clap=clapper(), crown=crown(),
         badge=badge(), trophy=obrien(380), drop=drop(), anger=anger(), broom=broom(), spark=K.sparkle(48),
         impact=K.impact(240), mad_star=K.starburst(560), mad_txt=K.text_sprite('MAD', K.ANTON, 200, RED, stroke=8),
         cal95=K.calendar('MAR', '1995', 360), bubble=speech('"45 IS NOT 23."', 520, 58), vs=K.text_sprite('VS', K.ANTON, 150, RED, stroke=6),
         mvp=[mvp_trophy(230, 'MVP'), mvp_trophy(230, 'ALL-STAR MVP'), mvp_trophy(230, 'FINALS MVP')],
         sb_orl=K.scoreboard('CHI', 2, 'ORL', 4, BULLS, MAGIC, '1995 PLAYOFFS'))

# ------------------------------------------------------------------ v3: timing, continuity, life
SYNC = 0.017   # word times are forced-aligned to the audio; visuals land at most 1 output frame (60 fps) after the spoken word

CH_POP = [0.06, 0.48, 0.76, 0.95, 1.04, 1.04, 1.05, 1.04, 1.01, 1.0]
def land(dt):
    f = dt * FPS
    if f < 0: return None
    if f >= len(CH_POP) - 1: return (0, 1.0, 1.0)
    i = int(f); k = CH_POP[i] + (CH_POP[i + 1] - CH_POP[i]) * (f - i)
    return (0, k, k)
SHADOW = rig.shadow(160)
def _phase(name): return (sum(map(ord, name)) % 97) / 97 * 6.28
def ch(c, name, p, x, gy, sc=1.0, facing=1, t=None, t_in=None, face=None, tagtxt=None, tag_t=None, tagcol=RED,
       shadow=True, anchor='ground', rot=0, idle=True, t_out=None):
    face = dict(face or {})
    if t is not None and t_out is not None and t >= t_out: return None
    if t is not None and idle and face.get('eyes', 'open') in ('open', 'half', 'wide'):
        ph = _phase(name) * 0.6
        if ((t + ph) % 3.6) < 0.1: face['eyes'] = 'closed'     # reference blink: exactly 3 frames
    look = L(name, **face); yo, sx, sy = (hop_y(name, t) if (t is not None and os.environ.get('ENERGY')) else 0), 1.0, 1.0
    if t_in is not None:
        r = land(t - t_in)
        if r is None: return None
        yo, sx, sy = r; yo += hop_y(name, t) if os.environ.get('ENERGY') else 0
    sp, gr, hc, hp = rig.figure(p, look, sc, facing)
    if rot: sp = sp.rotate(rot, center=hp, resample=Image.BICUBIC)
    ax, ay = (gr if anchor == 'ground' else hp)
    if sx != 1 or sy != 1:
        cyp = (hc[1] + ay) / 2
        sp = sp.resize((max(1, int(sp.width * sx)), max(1, int(sp.height * sy))), Image.BICUBIC)
        hc = (hc[0] * sx, hc[1] * sy); yo += (cyp - ay) * (1 - sy); ax, ay = ax * sx, ay * sy
    ox, oy = int(x - ax), int(gy - ay + yo)
    if shadow and anchor == 'ground':
        s2 = SHADOW.resize((int(SHADOW.width * sc), int(SHADOW.height * sc))); c.alpha_composite(s2, (int(x - s2.width / 2), int(gy - s2.height / 2 + 4)))
    c.alpha_composite(sp, (ox, oy)); head = (ox + hc[0], oy + hc[1])
    if tagtxt and t is not None and (tag_t is None or t >= tag_t):
        put(c, K.tag(tagtxt, tagcol, 44, angle=-5), head[0] + 10, head[1] - rig.R * sc - 46, pop(t - (tag_t if tag_t is not None else (t_in or 0))))
    return head
def stars_orbit(c, t, head, r=90):
    for k in range(3): a = t * 5 + k * 2.1; put(c, A['spark'], head[0] + r * math.cos(a), head[1] - 120 + 22 * math.sin(a), 0.9)
def sweat(c, t, head, sc=1.0, side=1):
    f = (t * 1.6) % 1.0; put(c, A['drop'], head[0] + side * 105 * sc, head[1] - 40 * sc + 60 * f * sc, 0.9 * sc, alpha=1 - f * 0.6)
def puffs(c, t, head, sc=1.0):
    g = ImageDraw.Draw(c)
    for k in range(3):
        f = ((t * 1.8) + k / 3) % 1.0; x = head[0] - 70 * sc - 40 * f * sc; y = head[1] - 120 * sc - 90 * f * sc; r = (10 + 14 * f) * sc
        g.ellipse((x - r, y - r, x + r, y + r), fill=(205, 205, 210, int(255 * (1 - f))))
def ball_at(c, x, y, spin=0, sc=1.0): put(c, A['ball'], x, y, sc, rot=spin)
def count(c, t, t0, dur, target, y=1000, col=GOLD, size=360, x=540):
    if t < t0: return
    v = int(round(target * ease_out(min(1, (t - t0) / dur)))); put(c, K.text_sprite(str(v), K.ANTON, size, col), x, y, pop(t - t0))
POPW = [0.55, 0.9, 1.04, 1.0]
GROW = 0.16  # seconds for the line to glide wider when a word arrives
def word_line(words, font_px, color, maxw=960):
    txt = ' '.join(w for w, _ in words); f = K.F(K.ANTON, font_px)
    while f.getlength(txt) > maxw and font_px > 30: font_px -= 4; f = K.F(K.ANTON, font_px)
    sp = f.getlength(' '); out = []; x = 0
    for w, tt in words:
        wl = f.getlength(w); out.append((K.text_sprite(w, K.ANTON, font_px, color), x, wl, tt)); x += wl + sp
    return out, sp, font_px
def revealed_width(items, sp, t):
    wr = 0.0
    for k, (_, x, wl, tt) in enumerate(items):
        if t < tt: break
        e = ease_out(min(1, (t - tt) / GROW)); wr += (wl + (sp if k else 0)) * e
    return wr
def draw_words(c, items, sp, cx, cy, t):
    wr = revealed_width(items, sp, t); left = cx - wr / 2
    for spr, x, wl, tt in items:
        if t >= tt: put(c, spr, left + x + wl / 2, cy, pop(t - tt, POPW))
    return wr
def parse(spec): return [(w.rsplit('@', 1)[0].replace('_', ' '), float(w.rsplit('@', 1)[1])) for w in spec.split()]

# speech bubble that fills word by word
QUOTE = parse('"45@13.88 IS@14.56 NOT@14.72 23."@14.96')
def bubble(c, t, x, y, t0):
    w, h = 560, 150
    if t < t0: return
    s = pop(t - t0, POP8); box = Image.new('RGBA', (w, h + 40), (0, 0, 0, 0)); g = ImageDraw.Draw(box)
    g.rounded_rectangle((4, 4, w - 4, h), 40, fill=WHITE, outline=INK, width=6)
    g.polygon([(70, h - 6), (52, h + 34), (110, h - 6)], fill=WHITE); g.line((70, h - 2, 52, h + 34), fill=INK, width=6); g.line((52, h + 34, 110, h - 2), fill=INK, width=6)
    f = K.F(K.INTER_X, 58); full = ' '.join(wd for wd, _ in QUOTE); xx = (w - f.getlength(full)) / 2
    for wd, tt in QUOTE:
        if t >= tt: g.text((xx, h / 2 + 2), wd, font=f, fill=RED if wd in ('"45', '23."') else INK, anchor='lm')
        xx += f.getlength(wd + ' ')
    put(c, box, x, y, s)


def tiles_grid(c, t, t0, n, losses, dur, cols, gap, ycen, w=82, loss_times=None):
    rows = math.ceil(n / cols); x0 = 540 - (cols - 1) * gap / 2; y0 = ycen - (rows - 1) * gap / 2; wins = ls = 0
    for i in range(n):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap; tf = (loss_times or {}).get(i, t0 + dur * i / n)
        if t < tf: ImageDraw.Draw(c).rounded_rectangle((x - w / 2, y - w / 2, x + w / 2, y + w / 2), 12, outline=(215, 215, 215), width=4)
        else:
            put(c, small_tile(RED if i in losses else GREEN, w), x, y, pop(t - tf))
            if i in losses: ls += 1
            else: wins += 1
    return wins, ls

# ------------------------------------------------------------------ Bulls 1996 (new script, 2026-12-03), v4 style, 60 fps
PISTONS = (12, 70, 160); PRED = (200, 16, 46)
rig.HAIR.setdefault('rodman_old', dict(col=(22, 22, 26), kind='cap', a=(208, 332), r=4))
LOOK.update({'rodman_det': bb(PISTONS, PRED, 10, 'rodman_old'), 'rodman_black': bb(BULLS, BLK, 91, 'rodman_old')})
BG['pistons'] = arena([PISTONS, PISTONS, PRED, WHITE], 21)
CARDS['bulls_s'] = CARDS['bulls']

def schedule(t, t_bulls):
    w, h = 620, 760; im = K.rrect(w, h, 26, WHITE, INK, 8); g = ImageDraw.Draw(im)
    top = K.rrect(w, 130, 26, BLK, INK, 8); im.alpha_composite(top, (0, 0)); g = ImageDraw.Draw(im)
    g.text((w / 2, 66), 'SCHEDULE', font=K.F(K.ANTON, 70), fill=WHITE, anchor='mm')
    rows = [('NOV 2', 'vs LAKERS'), ('NOV 4', 'vs PACERS'), ('NOV 7', 'vs BULLS'), ('NOV 9', 'vs KNICKS'), ('NOV 11', 'vs HEAT')]
    for k, (d, o) in enumerate(rows):
        y = 190 + k * 115
        hot = o == 'vs BULLS' and t >= t_bulls
        if hot: g.rounded_rectangle((24, y - 46, w - 24, y + 46), 16, fill=BULLS, outline=INK, width=5)
        g.text((60, y), d, font=K.F(K.INTER_X, 40), fill=WHITE if hot else (120, 120, 120), anchor='lm')
        g.text((w - 60, y), o, font=K.F(K.ANTON, 56), fill=WHITE if hot else INK, anchor='rm')
        if k < len(rows) - 1: g.line((40, y + 57, w - 40, y + 57), fill=(225, 225, 225), width=3)
    return im
def contract(signed_f, name_on):
    w, h = 560, 720; im = K.rrect(w, h, 18, (252, 250, 240), INK, 8); g = ImageDraw.Draw(im)
    g.text((w / 2, 80), 'CONTRACT', font=K.F(K.ANTON, 76), fill=INK, anchor='mm')
    g.text((w / 2, 150), 'CHICAGO BULLS', font=K.F(K.INTER_X, 34), fill=BULLS, anchor='mm')
    for k in range(6): g.line((60, 230 + k * 48, w - 60 - (k % 3) * 40, 230 + k * 48), fill=(190, 190, 190), width=8)
    g.line((60, 610, w - 60, 610), fill=INK, width=5)
    if name_on: g.text((w / 2, 650), 'DENNIS RODMAN', font=K.F(K.INTER_X, 30), fill=(110, 110, 110), anchor='mm')
    if signed_f > 0:
        pts = [(80 + 380 * u, 585 - 30 * math.sin(u * 19) - 10 * math.sin(u * 7)) for u in [i / 60 for i in range(int(61 * min(1, signed_f)))]]
        if len(pts) > 1: g.line(pts, fill=(30, 60, 170), width=7, joint='curve')
    return im
def bomb(t, lit=True):
    w = 300; im = Image.new('RGBA', (w * 2, w * 2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = 2
    g.ellipse((40 * s, 80 * s, 260 * s, 300 * s), fill=(40, 40, 46), outline=INK, width=8 * s)
    g.ellipse((80 * s, 120 * s, 130 * s, 160 * s), fill=(110, 110, 120))
    g.rounded_rectangle((120 * s, 50 * s, 180 * s, 95 * s), 8 * s, fill=(70, 70, 76), outline=INK, width=6 * s)
    g.line([(150 * s, 50 * s), (165 * s, 20 * s), (190 * s, 8 * s)], fill=(160, 120, 70), width=7 * s, joint='curve')
    if lit:
        r = (14 + 5 * math.sin(t * 40)) * s; g.ellipse((190 * s - r, 8 * s - r, 190 * s + r, 8 * s + r), fill=(255, 170, 30))
        r2 = r * 0.5; g.ellipse((190 * s - r2, 8 * s - r2, 190 * s + r2, 8 * s + r2), fill=(255, 245, 160))
    return im.resize((w, w), Image.LANCZOS)
def qcard(w=360):
    im = K.rrect(w, w, 28, (150, 155, 165), INK, 9); t_ = K.text_sprite('?', K.ANTON, int(w * 0.62), WHITE, stroke=8)
    im.alpha_composite(t_, ((w - t_.width) // 2, (w - t_.height) // 2 - 10)); return im
A.update(cal96=K.calendar('', '1996', 380), cal_jan=K.calendar('JAN', '', 700), qcard=qcard(), qcard_s=qcard(300),
         trophies=[obrien(300), obrien(300), obrien(300)])


def beat(t, seq):
    """seq: [(time, value), ...] -> the last value whose time <= t (expression swaps exactly on the word)"""
    v = seq[0][1]
    for tt, val in seq:
        if t >= tt: v = val
    return v
CONF = dict(eyes='half', mouth='smirk', brows='angry')          # confident
HYPE = dict(eyes='happy', mouth='laugh', brows='happy')         # pumped
SHOCK = dict(eyes='wide', mouth='o', brows='worried')           # shocked
SCARED = dict(eyes='squeeze', mouth='teeth', brows='worried')   # scared

def s_title(c, t, ts): c.alpha_composite(TITLE, (0, (H - TITLE.height) // 2))
def s_name(c, t, ts): c.alpha_composite(NAMEC, (0, (H - NAMEC.height) // 2))
def s_imagine(c, t, ts):
    c.alpha_composite(BG['floor'])
    f = beat(t, [(0, rig.X('confident')), (6.08, rig.X('ecstatic'))])
    p = beat(t, [(0, rig.pose('crossed')), (6.08, rig.pose('fistpump'))])
    ch(c, 'kid', p, 540, GROUND, 1.1, t=t, t_in=4.575, face=f, tagtxt='YOU', tag_t=5)
    if t >= 6.08: put(c, K.tag('1996', BLK, 50, angle=6), 820, 880, pop(t - 6.08))
def s_schedule(c, t, ts):
    if t >= 7.68: put(c, schedule(t, 8.64), 610, 1060, 0.9 * pop(t - 7.68, POP8) * (1.0 + (0.04 * math.sin((t - 8.64) * 14) if 8.64 <= t < 8.9 else 0)))
    f = beat(t, [(0, rig.X('skeptical', gx=1)), (8.64, rig.X('shocked', gx=0.6))])
    p = beat(t, [(0, rig.pose('crossed')), (8.64, rig.pose('headgrab'))])
    h = ch(c, 'kid', p, 190, 1780, 0.8, t=t, face=f)
    if h and t >= 8.64: sweat(c, t, h, 0.8, -1)
def s_losing(c, t, ts):
    c.alpha_composite(BG['bulls'])
    f = beat(t, [(0, rig.X('sad', gy=0.6)), (10.04, rig.X('defeated', gy=0.8))])
    h = ch(c, 'kid', rig.pose('slump'), 540, 1700, 1.35, t=t, face=f)
    sweat(c, t, h, 1.35, 1)
    if t >= 10.04: put(c, K.stamp('LOSING', 110), 540, 1600, stamp_pop(t - 10.04))
def s_howmuch(c, t, ts):
    sb = K.scoreboard('YOU', '?', 'CHI', '?', GREY, BULLS, 'FINAL')
    if t >= 10.845: put(c, sb, 540, 900, pop(t - 10.845))
    ch(c, 'kid', rig.pose('shrug'), 540, 1750, 0.95, t=t, t_in=10.56, face=rig.X('sad'))
    if t >= 12: put(c, K.text_sprite('?', K.ANTON, 220, RED, stroke=8), 860, 1250, pop(t - 12, POP8) * (1 + 0.05 * math.sin(t * 8)))
def s_duo(c, t, ts):
    c.alpha_composite(BG['bulls'])
    fj = beat(t, [(0, rig.X('confident')), (14.125, rig.X('happy')), (14.505, rig.X('smug', gx=1))])
    pj = beat(t, [(0, rig.pose('crossed')), (14.125, rig.pose('fistpump')), (14.505, rig.pose('crossed'))])
    h = ch(c, 'jordan', pj, 330 if t >= 14.505 else 540, GROUND, 1.05, t=t, t_in=12.76, face=fj, tagtxt='JORDAN', tag_t=12.76)
    if h and t >= 14.125: put(c, A['crown'], h[0], h[1] - 230, pop(t - 14.125, POP8))
    if t >= 14.91:
        fp = beat(t, [(0, rig.X('happy', gx=-1)), (15.72, rig.X('ecstatic', gx=-1))])
        h2 = ch(c, 'pippen', rig.pose('pointL'), 780, GROUND, 1.0, t=t, t_in=14.91, face=fp, tagtxt='PIPPEN', tag_t=14.91)
        if h2 and t >= 15.72: put(c, K.tag('BEST SIDEKICK', RED, 46, angle=5), h2[0] + 40, h2[1] + 330, pop(t - 15.72))
def s_contract(c, t, ts):
    sf = 0 if t < 19.24 else (t - 19.24) / 0.5
    if t >= 17.84: put(c, contract(sf, t >= 19.88), 540, 1120, pop(t - 17.84, POP8))
    if t >= 17.28 and t < 17.84: put(c, K.text_sprite('!!!', K.ANTON, 300, RED, stroke=8), 540, 1100, pop(t - 17.28, POP8))
def s_badboy(c, t, ts):
    c.alpha_composite(BG['pistons'])
    f = beat(t, [(0, rig.X('determined')), (20.875, rig.X('furious'))])
    p = beat(t, [(0, rig.pose('lean')), (20.875, rig.pose('flex'))])
    ch(c, 'rodman_det', p, 540, GROUND, 1.1, t=t, t_in=20.44, face=f, tagtxt='RODMAN', tag_t=20.44)
    if t >= 20.875: put(c, K.stamp('BAD BOY', 110, angle=-8), 540, 1720, stamp_pop(t - 20.875))
def s_beating(c, t, ts):
    c.alpha_composite(BG['pistons'])
    hit = 22.52
    if t < hit:
        ch(c, 'jordan', rig.pose('hips'), 680, GROUND, 1.0, t=t, face=rig.X('confident', gx=-1))
    else:
        sit = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=6, y=0, x=0, tilt=8)
        h = ch(c, 'jordan', sit, 740, GROUND - 40, 1.0, t=t, anchor='hip', shadow=False, idle=False, face=rig.X('pain'))
        stars_orbit(c, t, h)
        if t < hit + 0.45: put(c, A['impact'], 610, 1150, pop(t - hit, POP8))
    ch(c, 'rodman_det', rig.pose('push') if t >= hit else rig.pose('lean'), 400 if t < hit else 470, GROUND, 1.05, t=t, idle=t >= hit + 0.3,
       face=rig.X('furious', gx=1) if t >= hit else rig.X('determined', gx=1))
    if t >= 23.085: put(c, K.tag('BULLS', BULLS, 46), 740, 900, pop(t - 23.085))
def s_jersey(c, t, ts):
    c.alpha_composite(BG['bulls'])
    green = t >= 25.46; jersey = t >= 24.48
    f = beat(t, [(0, rig.X('determined')), (24.48, rig.X('smug')), (25.46, rig.X('ecstatic'))])
    who = 'rodman' if green else ('rodman_black' if jersey else 'rodman_det')
    h = ch(c, who, rig.pose('flex') if green else rig.pose('crossed'), 540, GROUND, 1.12, t=t, t_in=23.48, face=f, tagtxt='RODMAN', tag_t=23.48)
    if h and green and t < 25.9:
        for k in range(5): a = k * 1.25 + t * 2; put(c, A['spark'], h[0] + 150 * math.cos(a), h[1] - 120 + 60 * math.sin(a), pop(t - 25.46 - 0.04 * k))
def s_explode(c, t, ts):
    c.alpha_composite(BG['bulls'])
    fj = beat(t, [(0, rig.X('skeptical', gx=1)), (27, rig.X('scared', gx=1)), (27.69, rig.X('ecstatic'))])
    fr_ = beat(t, [(0, rig.X('smug', gx=-1)), (27, rig.X('scared', gx=-1)), (27.69, rig.X('ecstatic'))])
    p = beat(t, [(0, rig.pose('crossed')), (27, rig.pose('headgrab')), (27.69, rig.pose('celebrate'))])
    ch(c, 'jordan', p, 230, GROUND, 0.95, t=t, face=fj)
    ch(c, 'rodman', p, 850, GROUND, 0.95, t=t, face=fr_)
    lit = t < 27.69
    shake = 10 * math.sin(t * 50) if 27 <= t < 27.515 else 0
    if t >= 27: put(c, bomb(t, lit), 540 + shake, 1300, pop(t - 27, POP8))
    if not lit:
        g = ImageDraw.Draw(c); fr = min(1, (t - 27.69) / 0.6)
        for k in range(3): r = 16 + 18 * fr; g.ellipse((640 - r + k * 14, 1160 - 90 * fr - r - k * 30, 640 + r + k * 14, 1160 - 90 * fr + r - k * 30), fill=(205, 205, 210, int(255 * (1 - fr))))
        put(c, K.stamp("IT DIDN'T", 100, angle=-8), 540, 960, stamp_pop(t - 27.69))
def s_rebound(c, t, ts):
    c.alpha_composite(BG['bulls'])
    put(c, A['hoop'], 540, 1000)
    dt = t - 28.48; jumping = 0 <= dt < 0.55
    jump = math.sin(min(1, dt / 0.55) * math.pi) * 260 if jumping else 0
    if jumping: p = rig.pose('up', y=-jump, th=(-12, 18), kb=(30, 50))
    elif dt >= 0.55: p = rig.pose('flex') if t >= 30.12 else rig.pose('up')
    else: p = rig.pose('lean')
    f = beat(t, [(0, rig.X('determined', gy=-1)), (28.95, rig.X('ecstatic')), (30.12, rig.X('smug'))])
    h = ch(c, 'rodman', p, 540, GROUND, 1.0, t=t, idle=not jumping, face=f)
    if 0 <= dt and t < 30.12: ball_at(c, h[0], h[1] - 210, sc=0.9)
    elif dt < 0: ball_at(c, 470 + 60 * math.sin(t * 6), 1020 - 80 * (t - 28.0), sc=0.9)
    if t >= 30.68: put(c, K.tag('#1 REBOUNDER', RED, 50, angle=-5), h[0], h[1] - 330, pop(t - 30.68))
def s_scorer(c, t, ts):
    c.alpha_composite(BG['bulls'])
    put(c, A['hoop'], 780, 1000)
    dt = t - 31.4; jumping = 0 <= dt < 0.6
    jump = math.sin(min(1, dt / 0.6) * math.pi) * 220 if jumping else 0
    p = rig.pose('up', y=-jump, th=(-14, 14), kb=(30, 30)) if jumping else (rig.pose('fistpump') if t >= 32.12 else rig.pose('hips' if dt >= 0.6 else 'chest'))
    h = ch(c, 'jordan', p, 400, GROUND, 1.05, t=t, idle=not jumping, face=beat(t, [(0, rig.X('confident', gx=1)), (31.4, rig.X('determined', gx=1)), (32.12, rig.X('ecstatic'))]))
    if 0 <= dt < 0.45: ball_at(c, h[0] + 60, h[1] - 220, sc=0.9)
    elif dt >= 0.45:
        f = min(1, (dt - 0.45) / 0.4); ball_at(c, h[0] + 60 + (780 - h[0] - 60) * f, h[1] - 220 - 200 * math.sin(f * math.pi) + (1050 - h[1] + 220) * f, sc=0.85)
    else: ball_at(c, 400 + 110, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
    if t >= 32.12: put(c, K.tag('#1 SCORER', RED, 50, angle=-5), 400, 760, pop(t - 32.12))
def s_alldef(c, t, ts):
    c.alpha_composite(BG['bulls'])
    for k, (n, x) in enumerate((('jordan', 240), ('pippen', 540), ('rodman', 840))):
        badge_t = 33.76 + 0.12 * k
        f = beat(t, [(0, rig.X('determined')), (34.56, rig.X('angry'))])
        h = ch(c, n, rig.pose('crossed'), x, GROUND, 0.95, t=t, t_in=32.72 + 0.12 * k, face=f)
        if h and t >= badge_t: put(c, A['badge'], x, h[1] - 250, pop(t - badge_t, POP8))
def s_noscore(c, t, ts):
    c.alpha_composite(BG['bulls'])
    put(c, A['hoop'], 780, 1000)
    ch(c, 'pippen', rig.pose('celebrate'), 700, GROUND, 1.0, t=t, face=rig.X('furious', gx=-1))
    fk = beat(t, [(0, rig.X('confident', gx=1)), (35.48, rig.X('shocked', gx=1))])
    ch(c, 'kid', rig.pose('up' if t >= 35.16 else 'hips'), 300, GROUND, 1.0, t=t, face=fk)
    if t >= 35.16:
        f = min(1, (t - 35.16) / 0.28); ball_at(c, 330 + 330 * f, 1100 - 160 * math.sin(f * math.pi * 0.8), sc=0.85)
    if t >= 35.48:
        put(c, A['impact'], 650, 1000, pop(t - 35.48, POP8) * 0.7)
        g = ImageDraw.Draw(c); s_ = pop(t - 35.50)
        g.line((780 - 170 * s_, 870, 780 + 170 * s_, 1130), fill=RED, width=24); g.line((780 + 170 * s_, 870, 780 - 170 * s_, 1130), fill=RED, width=24)
def s_nostop(c, t, ts):
    c.alpha_composite(BG['bulls'])
    if t < 36.72:
        x = 120 + 420 * ease_out((t - 36.185) / 0.64)
        ch(c, 'jordan', rig.run_pose(t * 22), x, GROUND, 1.0, t=t, idle=False, face=rig.X('determined', gx=1))
        ball_at(c, x + 110, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
        ch(c, 'kid', rig.pose('headgrab'), 840, GROUND, 0.95, t=t, face=rig.X('scared', gx=-1))
    else:
        sit = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=-6, y=0, x=0, tilt=-6)
        h = ch(c, 'kid', sit, 640, GROUND - 40, 0.95, t=t, anchor='hip', shadow=False, idle=False, face=rig.X('pain'))
        stars_orbit(c, t, h)
        ch(c, 'jordan', rig.pose('crossed'), 920, GROUND, 1.0, t=t, face=rig.X('mocking', gx=-1))
def s_41(c, t, ts):
    w, l = tiles_grid(c, t, 37.83, 44, {12, 27, 43}, 0.75, 8, 100, 1000)
    if t >= 37.83: put(c, K.text_sprite(f'{w}-{l}', K.ANTON, 200, INK), 540, 1460)
def s_18(c, t, ts):
    n = 0
    for i in range(18):
        x = 540 + ((i % 9) - 4) * 108; y = 960 + (i // 9) * 130; tf = 39.2 + 0.48 * i / 18
        if t >= tf: put(c, A['ball'], x, y, pop(t - tf)); n += 1
        else: ImageDraw.Draw(c).ellipse((x - 40, y - 40, x + 40, y + 40), outline=(215, 215, 215), width=4)
    put(c, K.text_sprite(str(n), K.ANTON, 260, RED), 540, 1400)
def s_january(c, t, ts):
    put(c, A['cal_jan'], 540, 1100, pop(t - 40.16))
    x0, y0 = 540 - 3 * 86, 990
    for i in range(14):
        tf = 40.7 + 0.6 * i / 14; x = x0 + (i % 7) * 86; y = y0 + (i // 7) * 110
        if t >= tf: put(c, A['ball_s'], x, y, pop(t - tf))
    if t >= 41.4: put(c, K.stamp('0 LOSSES', 110), 540, 1320, stamp_pop(t - 41.4))
def s_home(c, t, ts):
    if t >= 41.96: put(c, K.tag('HOME GAMES', BLK, 48, angle=0), 540, 660, pop(t - 41.96))
    tiles_grid(c, t, 41.96, 41, {18, 35}, 0.55, 7, 104, 1080, loss_times={18: 42.375, 35: 42.6})
    if t >= 43.11: put(c, K.stamp('ALL SEASON', 110), 540, 1110, stamp_pop(t - 43.11))
CRAZY = K.text_sprite('CRAZY', K.ANTON, 150, RED, stroke=7)
def s_crazy(c, t, ts):
    put(c, A['mad_star'], 540, 1000, pop(t - ts, POP8) * 1.05); put(c, CRAZY, 540, 1000, pop(t - 44.61, POP8))
def s_7210(c, t, ts):
    count(c, t, 45.105, 0.6, 72, 960, GOLD, 400)
    if t >= 45.84: put(c, K.text_sprite('WINS', K.ANTON, 90, INK), 540, 1240, pop(t - 45.84))
    if t >= 46.255: put(c, K.text_sprite('10 LOSSES', K.ANTON, 110, RED), 540, 1420, pop(t - 46.255))
def s_bars(c, t, ts):
    g = ImageDraw.Draw(c); base = 1560; y70 = base - (70 - 40) * 22
    for k, (lab, val, col, t0) in enumerate((('LAKERS \'72', 69, (150, 150, 160), 46.98), ('BULLS \'96', 72, BULLS, 47.64))):
        x = 360 + k * 360; f = min(1, max(0, (t - t0) / 0.45)); hgt = (val - 40) * 22 * ease_out(f)
        if f > 0:
            g.rounded_rectangle((x - 100, base - hgt, x + 100, base), 14, fill=col, outline=INK, width=6)
            put(c, K.text_sprite(str(int(round(40 + (val - 40) * ease_out(f)))), K.ANTON, 110, INK), x, base - hgt - 80)
            put(c, K.text_sprite(lab, K.ANTON, 54, INK), x, base + 50)
    if t >= 48.2:
        for x in range(120, int(120 + 860 * min(1, (t - 48.2) / 0.2)), 40): g.line((x, y70, x + 22, y70), fill=RED, width=8)
        put(c, K.text_sprite('70', K.ANTON, 80, RED), 110, y70 - 55, pop(t - 48.2))
def s_20yrs(c, t, ts):
    if t >= 49.32:
        v = int(round(1996 + 20 * ease_out(min(1, (t - 49.32) / 0.9)))); put(c, K.text_sprite(str(v), K.ANTON, 300, INK), 540, 960, pop(t - 49.32))
    if t >= 49.68: put(c, K.tag('20 YEARS', RED, 56), 540, 1180, pop(t - 49.68))
    if t >= 50.76:
        put(c, CARDS['bulls'], 540, 1480, 0.7 * pop(t - 50.76, POP8)); put(c, A['crown'], 540, 1290, 0.8 * pop(t - 50.86, POP8))
def s_po(c, t, ts):
    losses = {5, 9, 14}; lt = {5: 52.245, 9: 52.30, 14: 52.52}
    tiles_grid(c, t, 51.375, 18, losses, 0.9, 6, 120, 980, 100, loss_times=lt)
    if t >= 52.945: put(c, K.text_sprite('3', K.ANTON, 340, RED, stroke=8), 540, 1430, pop(t - 52.945, POP8))
def s_finals(c, t, ts):
    c.alpha_composite(BG['sonics'])
    fj = beat(t, [(0, rig.X('confident', gx=1)), (54.625, rig.X('ecstatic'))])
    ch(c, 'jordan', rig.pose('crossed') if t < 54.625 else rig.pose('fistpump'), 260, GROUND, 1.0, t=t, t_in=53.575, face=fj)
    if t >= 55.32:
        put(c, A['vs'], 540, 1180, pop(t - 55.32))
        ch(c, 'payton', rig.pose('headgrab'), 800, GROUND, 1.0, t=t, t_in=55.32, face=rig.X('shocked', gx=-1), tagtxt='SEATTLE', tagcol=SONICS)
    for k, tf in enumerate((54.625, 54.68, 54.88)):
        if t >= tf: put(c, tile(f'G{k + 1}', GREEN, 120), 540 + (k - 1) * 140, 860, pop(t - tf, POP8))
def s_series(c, t, ts):
    res = [('G1', GREEN, 55.85), ('G2', GREEN, 55.85), ('G3', GREEN, 55.85), ('HOME', GREEN, 56.68)]
    for k, (lab, col, tf) in enumerate(res):
        if t >= tf: put(c, tile(lab, col, 140), 540 + (k - 2.5) * 160, 980, pop(t - tf, POP8) if k >= 3 else 1.0)
    if t >= 56.68:
        put(c, K.tag('HOME', BLK, 50), 540 + 2.5 * 160, 840, pop(t - 56.68))
        ch(c, 'jordan', rig.pose('celebrate'), 540, GROUND + 60, 0.6, t=t, t_in=56.68, face=rig.X('ecstatic'))
def s_mvps(c, t, ts):
    c.alpha_composite(BG['bulls'])
    f = beat(t, [(0, rig.X('happy')), (58.88, rig.X('smug')), (59.92, rig.X('ecstatic'))])
    p = beat(t, [(0, rig.pose('fistpump')), (58.88, rig.pose('flex')), (59.92, rig.pose('celebrate'))])
    ch(c, 'jordan', p, 540, GROUND, 1.0, t=t, face=f, tagtxt='JORDAN', tag_t=57.04)
    for k, (tf, x, y) in enumerate(((57.65, 190, 960), (58.88, 540, 760), (59.92, 890, 960))):
        if t >= tf: put(c, A['mvp'][k], x, y, pop(t - tf, POP8))
LOSS_RS = {7, 16, 27, 33, 41, 50, 58, 64, 71, 79}; LOSS_PO = {87, 93, 98}
def s_100(c, t, ts):
    wins = 0
    for i in range(100):
        tf = 60.585 + 0.9 * i / 82 if i < 82 else 61.1 + 0.45 * (i - 82) / 18
        x = 540 + ((i % 10) - 4.5) * 76; y = 700 + (i // 10) * 76
        if t >= tf:
            lost = i in LOSS_RS or i in LOSS_PO
            put(c, small_tile(RED if lost else (GREEN if i < 82 else (255, 190, 40)), 62), x, y, pop(t - tf)); wins += 0 if lost else 1
        else: ImageDraw.Draw(c).rounded_rectangle((x - 31, y - 31, x + 31, y + 31), 10, outline=(215, 215, 215), width=3)
    if t >= 61.1: put(c, K.tag('PLAYOFFS', (200, 140, 20), 44, angle=0), 540, 1420, pop(t - 61.1))
    if t >= 61.585: put(c, K.text_sprite('87', K.ANTON, 200, GREEN, stroke=6, stroke_fill=INK), 400, 1610, pop(t - 61.585))
    if t >= 62.645: put(c, K.text_sprite('13', K.ANTON, 200, RED, stroke=6, stroke_fill=INK), 680, 1610, pop(t - 62.645))
    if t >= 62.645: put(c, K.text_sprite('-', K.ANTON, 200, INK), 540, 1600)
def s_titles(c, t, ts):
    for k, (yr, tf) in enumerate((('1996', 63.68), ('1997', 65.455), ('1998', 65.64))):
        if t >= tf:
            x = 540 + (k - 1) * 300; put(c, A['trophies'][k], x, 1150, pop(t - tf, POP8))
            put(c, K.tag(yr, BULLS if k == 0 else RED, 48), x, 1380, pop(t - tf - 0.05))
    if t >= 64.4 and t < 64.735: put(c, K.text_sprite('JUST THE START', K.ANTON, 90, RED), 540, 1560, pop(t - 64.4))
def s_honest(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'jordan', rig.pose('crossed'), 540, GROUND, 1.1, t=t, face=rig.X('confident'))
    if t >= 66.72: put(c, K.text_sprite('?', K.ANTON, 260, RED, stroke=8), h[0] + 230, h[1] - 180, pop(t - 66.72, POP8) * (1 + 0.05 * math.sin(t * 8)))
def s_cards(c, t, ts):
    if t >= 67.56: put(c, A['qcard'], 290, 1050, pop(t - 67.56, POP8))
    if t >= 67.84: put(c, K.text_sprite('TODAY', K.ANTON, 54, INK), 290, 1270, pop(t - 67.84))
    if t >= 68.26: put(c, A['vs'], 540, 1050, pop(t - 68.26))
    if t >= 68.495: put(c, CARDS['bulls'], 790, 1050, pop(t - 68.495, POP8))
    if t >= 68.8: put(c, K.text_sprite('BULLS 1996', K.ANTON, 54, BULLS), 790, 1270, pop(t - 68.8))
HAND = None; AVATAR = None
def s_outro(c, t, ts):
    global HAND, AVATAR
    if HAND is None:
        w = 190; im = Image.new('RGBA', (w * 2, int(w * 1.4) * 2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = 2 * w / 150; skin = (247, 200, 160)
        g.rounded_rectangle((40 * s, 0, 72 * s, 110 * s), int(16 * s), fill=skin, outline=INK, width=int(5 * s))
        g.rounded_rectangle((20 * s, 70 * s, 130 * s, 170 * s), int(30 * s), fill=skin, outline=INK, width=int(5 * s))
        g.rounded_rectangle((30 * s, 165 * s, 120 * s, 205 * s), int(8 * s), fill=(46, 111, 216), outline=INK, width=int(5 * s))
        HAND = im.resize((w, int(w * 1.4)), Image.LANCZOS)
        av = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); g = ImageDraw.Draw(av); g.ellipse((0, 0, 399, 399), fill=BULLS); g.ellipse((22, 22, 378, 378), fill=(255, 230, 230))
        sp, gr, hc, hp = rig.figure(rig.pose('stand'), L('jordan', eyes='half', mouth='smirk'), 0.7)
        hd = sp.crop((int(hc[0] - 120), int(hc[1] - 110), int(hc[0] + 120), int(hc[1] + 170)))
        m = Image.new('L', (400, 400), 0); ImageDraw.Draw(m).ellipse((22, 22, 378, 378), fill=255)
        lay = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); lay.alpha_composite(hd, (80, 70)); av.paste(lay, (0, 0), Image.composite(lay.getchannel('A'), Image.new('L', (400, 400), 0), m)); AVATAR = av
    put(c, AVATAR, 540, 760, pop(t - ts, POP8))
    t_tap = ts + 0.42; on = t >= t_tap
    b = K.pill('FOLLOWING', (255, 122, 47), 70) if on else K.pill('FOLLOW', RED, 70)
    put(c, b, 540, 1050, pop(t - ts - 0.05) * (0.93 if t_tap <= t < t_tap + 0.07 else 1.0))
    if t >= ts + 0.12:
        f = min(1, (t - ts - 0.12) * FPS / 6); put(c, HAND, 1250 - 560 * (1 - (1 - f) ** 3), 1230 + (18 if t_tap - 0.05 <= t < t_tap + 0.08 else 0))
    if on: put(c, CARDS['warriors'], 480, 1520, 0.62 * pop(t - t_tap - 0.12, POP8)); put(c, K.pill('PART 2', RED, 40), 590, 1410, pop(t - t_tap - 0.2))

SHOTS = [(0.0, 'title', s_title), (3.035, 'name', s_name), (4.575, 'imagine', s_imagine), (7.15, 'sched', s_schedule), (9.085, 'losing', s_losing),
         (10.465, 'score', s_howmuch), (12.355, 'duo', s_duo), (16.59, 'contract', s_contract), (20.325, 'det', s_badboy), (21.435, 'det', s_beating),
         (23.48, 'arena', s_jersey), (26.04, 'arena', s_explode), (28.1, 'arena', s_rebound), (31.02, 'arena', s_scorer), (32.595, 'arena', s_alldef),
         (34.89, 'arena2', s_noscore), (36.185, 'arena2', s_nostop), (37.22, 'stats', s_41), (38.86, 'stats', s_18), (40.01, 'jan', s_january),
         (41.78, 'home', s_home), (43.86, 'crazy', s_crazy), (45.105, 'n72', s_7210), (46.98, 'bars', s_bars), (49.025, 'yrs', s_20yrs),
         (51.11, 'po', s_po), (53.32, 'sonics', s_finals), (55.85, 'series', s_series), (57.04, 'mvp', s_mvps), (60.585, 'grid', s_100),
         (63.555, 'titles', s_titles), (66.39, 'honest', s_honest), (67.175, 'cards', s_cards), (69.95, 'outro', s_outro)]
CAPS = [
    ("IMAGINE@4.575 YOU'RE@5 AN@5.16 NBA@5.24 TEAM@5.72", INK, 'IN@5.96 1996@6.08', RED),
    ('YOU@7.15 CHECK@7.28', INK, 'THE@7.5 SCHEDULE@7.68', INK),
    ('YOU@8.16 SEE@8.32', INK, 'THE@8.52 BULLS@8.64', BULLS),
    ('YOU@9.085 ALREADY@9.32 KNOW@9.64', INK, "YOU'RE@9.84 LOSING@10.04", RED),
    ('THE@10.465 ONLY@10.56 QUESTION@10.845', INK, 'BY@11.555 HOW@11.72 MUCH?@12', RED),
    ('MICHAEL@12.355 JORDAN@12.76', BULLS, 'THE@13.24 BEST@13.37 PLAYER@13.625 ON@13.88 THE@14 PLANET@14.125', INK),
    ('SCOTTIE@14.505 PIPPEN@14.91', BULLS, 'THE@15.36 BEST@15.48 SIDEKICK@15.72 EVER@16.24', INK),
    ('AND@16.59 THEN...@16.76', INK, 'THE@17.12 CRAZIEST@17.28 MOVE@17.84 IN@18.08 NBA@18.2 HISTORY@18.68', RED),
    ('THEY@19.12 SIGNED@19.24', INK, 'DENNIS@19.52 RODMAN@19.88', BULLS),
    ('A@20.325 DETROIT@20.44', PISTONS, 'BAD@20.875 BOY@21.125', RED),
    ('THE@21.435 GUY@21.52 WHO@21.76 SPENT@21.965 YEARS@22.2', INK, 'BEATING@22.52 UP@22.84 THE@22.955 BULLS@23.085', RED),
    ('NOW@23.48 HE@23.72 WAS@23.84 WEARING@24', INK, 'THEIR@24.32 JERSEY@24.48', BULLS),
    ('WITH@24.955 BRIGHT@25.17', INK, 'GREEN@25.46 HAIR@25.72', (40, 160, 70)),
    ('EVERYONE@26.04 SAID@26.52', INK, 'IT@26.72 WOULD@26.84 EXPLODE@27', RED),
    ("IT@27.515 DIDN'T.@27.69", RED, None, None),
    ('RODMAN@28.1 GRABBED@28.48', BULLS, 'EVERY@28.84 REBOUND@29.08 IN@29.52 SIGHT@29.68', INK),
    ('HE@30.005 LED@30.12', INK, 'THE@30.32 WHOLE@30.44 LEAGUE@30.68', RED),
    ('JORDAN@31.02 LED@31.4 THE@31.6 LEAGUE@31.68', BULLS, 'IN@31.96 SCORING@32.12', RED),
    ('AND@32.595 ALL@32.72 THREE@32.99 MADE@33.24', INK, 'THE@33.44 ALL-DEFENSIVE@33.56 FIRST@34.28 TEAM@34.56', INK),
    ("SO@34.89 YOU@35.04 COULDN'T@35.16", INK, 'SCORE@35.48 ON@35.76 THEM@35.88', RED),
    ("AND@36.185 YOU@36.28 COULDN'T@36.4", INK, 'STOP@36.72 THEM@36.965', RED),
    ('THEY@37.22 STARTED@37.4', INK, '41@37.83 AND@38.36 3@38.53', RED),
    ('THEY@38.86 WON@39', INK, '18@39.2 STRAIGHT@39.68', RED),
    ('IN@40.01 JANUARY@40.16', INK, "THEY@40.7 DIDN'T@40.84 LOSE@41.12 ONCE@41.4", RED),
    ('AT@41.78 HOME@41.96', INK, '2@42.375 LOSSES@42.6', RED),
    ('ALL@43.11 SEASON.@43.36', INK, None, None),
    ("HERE'S@43.86 WHERE@44.08 IT@44.24 GETS@44.36 CRAZY@44.61", INK, None, None),
    ('72@45.105 WINS@45.84', INK, '10@46.255 LOSSES@46.52', RED),
    ('NOBODY@46.98 HAD@47.48 EVER@47.64', INK, 'WON@47.92 70@48.2 GAMES@48.64', RED),
    ('AND@49.025 FOR@49.16 20@49.32 YEARS@49.68', INK, 'NOBODY@50.06 WON@50.56 MORE@50.76', RED),
    ('IN@51.11 THE@51.24 PLAYOFFS@51.375', INK, 'THEY@51.86 LOST@52 3@52.245 GAMES@52.52', RED),
    ('3.@52.945', RED, None, None),
    ('IN@53.32 THE@53.44 FINALS@53.575', INK, 'THEY@54.08 WENT@54.2 UP@54.44 3-0@54.625 ON@55.2 SEATTLE@55.32', SONICS),
    ('THEN@55.85 FINISHED@56.085 THEM@56.36', INK, 'AT@56.52 HOME@56.68', RED),
    ('JORDAN@57.04 TOOK@57.44 MVP.@57.65', BULLS, None, None),
    ('ALL-STAR@58.365 MVP.@58.88', BULLS, None, None),
    ('FINALS@59.495 MVP.@59.92', BULLS, None, None),
    ('COUNTING@60.585 THE@60.96 PLAYOFFS@61.1', INK, '87@61.585 WINS@62.24 13@62.645 LOSSES@63.08', RED),
    ('AND@63.555 THIS@63.68 WAS@63.88', INK, 'JUST@64.045 THE@64.26 START@64.4', RED),
    ('THEY@64.735 WON@64.84 THE@65.08 NEXT@65.16', INK, 'TWO@65.455 TITLES@65.64 TOO@66.085', RED),
    ('SO@66.39 BE@66.56 HONEST...@66.72', INK, None, None),
    ('COULD@67.175 ANY@67.32 TEAM@67.56 TODAY@67.84', INK, 'BEAT@68.26 BULLS@68.495 1996?@68.8', BULLS),
    ('@69.95', None, None, None),
]

def build_caps():
    out = []
    for hs, hc, ps, pc in CAPS:
        if hs.startswith('@'): out.append((float(hs[1:]), None, None)); continue
        hw = parse(hs); items, sp, fp = word_line(hw, 176, hc, 840)
        pl = None
        if ps:
            pw = parse(ps); pitems, psp, pfp = word_line(pw, 62, WHITE, 800); pl = (pitems, psp, pfp, pc, pw[0][1])
        out.append((hw[0][1], (items, sp), pl))
    return out
CAPX = build_caps()

def frame_at(si, t):
    ts, grp, fn = SHOTS[si]
    c = Image.new('RGBA', (W, H), WHITE); fn(c, t, ts)
    ci = [i for i, cp in enumerate(CAPX) if cp[0] <= t + 1e-6]
    if ci:
        st, items, pl = CAPX[ci[-1]]
        if items: draw_words(c, items[0], items[1], W / 2, 290, t)
        if pl and t >= pl[4]:
            pitems, psp, pfp, pc, pt = pl; wr = revealed_width(pitems, psp, t)
            box = K.rrect(int(wr + 48), int(pfp * 1.25 + 22), 16, pc, K.darker(pc), 4)
            put(c, box, W / 2, 452, pop(t - pt)); draw_words(c, pitems, psp, W / 2, 452, t)
    # continuous camera per location group: eased push that never exceeds ~12%
    g0 = ts
    for j in range(si, -1, -1):
        if SHOTS[j][1] == grp: g0 = SHOTS[j][0]
        else: break
    dt = t - g0
    if grp == 'title': return _zoom(c, 1 + 0.035 * dt)          # reference: slow linear push on the grid
    z = 1 + 0.12 * (1 - math.exp(-dt / 2.6))
    out = _zoom(c, z)
    if si == 1 and (t - ts) * FPS < 7:  # reference transition: grid fades out while the name card pops in
        f = (t - ts) * FPS
        tc = Image.new('RGBA', (W, H), WHITE); s_title(tc, t, 0); grid = _zoom(tc, 1 + 0.035 * t)
        sc = pop(t - ts, POP8)
        base = Image.blend(Image.new('RGB', (W, H), WHITE), grid, 1 - f / 7)
        if sc > 0.02:
            nc = out.resize((int(W * sc), int(H * sc)), Image.BICUBIC)
            if sc < 1:
                m = nc.convert('L').point(lambda v: 255 if v < 238 else 0).filter(ImageFilter.MaxFilter(3))
                base.paste(nc, ((W - nc.width) // 2, (H - nc.height) // 2), m)
            else:
                ox, oy = (nc.width - W) // 2, (nc.height - H) // 2; base = nc.crop((ox, oy, ox + W, oy + H))
        out = base
    return out
def _zoom(c, z):
    c = c.convert('RGB')
    if z <= 1.0005: return c
    zw, zh = int(W * z), int(H * z); c = c.resize((zw, zh), Image.BICUBIC); ox, oy = (zw - W) // 2, int((zh - H) * 0.47)
    return c.crop((ox, oy, ox + W, oy + H))

TRANS = 5  # frames of dissolve between different locations
# optional time map for a re-recorded narration of the same script: WARP=anchors.json [(old_t, new_t), ...]
WARP = None
if os.environ.get('WARP'):
    import json as _json, bisect as _bis
    WARP = _json.load(open(os.environ['WARP']))
    _N = [p_[1] for p_ in WARP]; _O = [p_[0] for p_ in WARP]
    def warp_new_to_old(tn):
        if tn <= _N[0]: return _O[0] + (tn - _N[0])
        if tn >= _N[-1]: return _O[-1] + (tn - _N[-1])
        i = _bis.bisect_right(_N, tn) - 1; return _O[i] + (tn - _N[i]) * (_O[i + 1] - _O[i]) / (_N[i + 1] - _N[i])
    NF = int((END - _O[-1] + _N[-1]) * OFPS)

# ------------------------------------------------------------------ ENERGY PASS (2026-12-04): punch-ins, impact shake, hops
# (word time, strength, focus x, focus y) -- camera kicks toward the action on the strongest words
PUNCH = [(6.08, .10, 540, 1250), (8.64, .13, 330, 1350), (10.04, .09, 540, 1150), (12.76, .06, 540, 1250), (14.125, .11, 540, 1150),
         (15.72, .09, 760, 1250), (19.88, .07, 540, 1150), (20.875, .15, 540, 1200), (22.52, .13, 620, 1250), (25.46, .13, 540, 1150),
         (27, .11, 540, 1250), (27.69, .13, 540, 1150), (28.48, .08, 540, 1100), (32.12, .11, 420, 1200), (34.56, .09, 540, 1250),
         (35.48, .13, 650, 1150), (36.72, .09, 700, 1300), (38.53, .07, 540, 1300), (39.2, .07, 540, 1150), (41.4, .09, 540, 1250),
         (43.11, .09, 540, 1150), (44.61, .17, 540, 1000), (45.105, .11, 540, 1000), (48.2, .08, 540, 1150), (49.32, .07, 540, 1000),
         (52.945, .13, 540, 1300), (54.625, .11, 400, 1250), (56.68, .08, 540, 1300), (57.65, .09, 540, 1150), (58.88, .09, 540, 1150),
         (59.92, .11, 540, 1150), (61.585, .09, 540, 1500), (62.645, .07, 540, 1500), (65.455, .10, 540, 1200), (68.495, .11, 790, 1050)]
SHAKE = [20.875, 22.52, 27, 35.48, 44.61, 52.945]
HOPS = {'kid': [6.08], 'jordan': [14.125, 27.69, 32.12, 54.625, 56.68, 57.65, 59.92], 'pippen': [15.72], 'rodman': [25.46, 27.69]}
def _env(dt, rise=0.07, tau=0.42):
    if dt < 0: return 0.0
    if dt < rise: return ease_out(dt / rise)
    return math.exp(-(dt - rise) / tau)
def energy(img, t):
    z = 1.0; fx = 0.0; fy = 0.0; wsum = 0.0
    for tw, st, x, y in PUNCH:
        e = _env(t - tw)
        if e > 0.001: z += st * e; fx += (x - W / 2) * e * st; fy += (y - H / 2) * e * st; wsum += e * st
    dx = dy = 0.0
    for ts_ in SHAKE:
        dt = t - ts_
        if 0 <= dt < 0.32:
            a = 22 * (1 - dt / 0.32) ** 2; dx += a * math.sin(dt * 97 + ts_); dy += a * math.cos(dt * 83 + ts_ * 2)
    if z <= 1.0005 and abs(dx) < 0.5 and abs(dy) < 0.5: return img
    if wsum > 0: fx /= wsum; fy /= wsum
    zw, zh = int(W * z), int(H * z); big = img.resize((zw, zh), Image.BICUBIC)
    cxp = (W / 2 + fx * 0.85) * z; cyp = (H / 2 + fy * 0.85) * z     # keep the focus point near where it was, pulled toward centre
    ox = int(min(max(0, cxp - (W / 2 + fx * 0.85) + dx), zw - W)); oy = int(min(max(0, cyp - (H / 2 + fy * 0.85) + dy), zh - H))
    return big.crop((ox, oy, ox + W, oy + H))
def hop_y(name, t):
    for t0 in HOPS.get(name, ()):
        dt = t - t0
        if 0 <= dt < 0.30: return -70 * math.sin(math.pi * dt / 0.30)
    return 0.0

def render(n):
    t = max(0.0, n / OFPS - SYNC)
    if WARP: t = max(0.0, warp_new_to_old(t))
    si = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-6); ts, grp, _ = SHOTS[si]
    cur = frame_at(si, t)
    f = (t - ts) * FPS
    if si > 1 and f < TRANS and SHOTS[si - 1][1] != grp:
        prev = frame_at(si - 1, t); k = ease_out(f / TRANS)
        pz = prev.resize((int(W * (1 + 0.05 * k)), int(H * (1 + 0.05 * k))), Image.BICUBIC)
        ox, oy = (pz.width - W) // 2, (pz.height - H) // 2; prev = pz.crop((ox, oy, ox + W, oy + H))
        cur = Image.blend(prev, cur, k)
    if os.environ.get('ENERGY'): cur = energy(cur, t)   # energy pass rejected by the user; off by default
    return cur.tobytes()

if __name__ == '__main__':
    if len(sys.argv) > 5:
        times = [float(x) for x in sys.argv[5].split(',')]; w, h, cols = 216, 384, 8
        sheet = Image.new('RGB', (cols * w, ((len(times) + cols - 1) // cols) * (h + 16)), '#777'); d = ImageDraw.Draw(sheet)
        for k, tt in enumerate(times):
            im = Image.frombytes('RGB', (W, H), render(int(round((tt + SYNC) * OFPS)))).resize((w, h), Image.LANCZOS)
            x, y = (k % cols) * w, (k // cols) * (h + 16); sheet.paste(im, (x, y + 16)); d.text((x + 3, y + 2), f'{tt:.2f}s', fill='white')
        sheet.save(sys.argv[6]); print('stills ok'); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(OFPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, fr in enumerate(pool.imap(render, range(NF), chunksize=3)):
            ff.stdin.write(fr)
            if k % 300 == 0: print(k, flush=True)
    ff.stdin.close(); ff.wait(); print('done')
