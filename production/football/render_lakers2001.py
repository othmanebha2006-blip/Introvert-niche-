"""Every Scariest Team In NBA Explained, Part 2: Lakers 2001 (2026-12-05), approved v4 style, 60 fps, forced-aligned sync.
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
END = 70.65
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

# ------------------------------------------------------------------ Lakers 2001 (Part 2, 2026-12-05), approved v4 style, 60 fps
# every time below is a forced-aligned word onset (production/nba/lakers2001/word_times_forced_aligned.json)
LAL = (85, 37, 131); LGOLD = (253, 185, 39); PHI = (28, 28, 34); PRED = (200, 16, 46); PGOLD = (250, 196, 60)
POR = (206, 17, 38); SAC = (91, 43, 130); SAS = (70, 74, 82)
rig.HAIR.setdefault('iverson', dict(col=(22, 22, 26), kind='cap', a=(208, 332), r=3))
rig.HAIR.setdefault('shaq', dict(col=(22, 22, 26), kind='bald', a=(0, 0), r=0))
rig.HAIR.setdefault('kobe', dict(col=(22, 22, 26), kind='cap', a=(204, 336), r=5))
rig.HAIR.setdefault('lue', dict(col=(22, 22, 26), kind='cap', a=(210, 330), r=2))
LOOK.update({
    'iverson': bb(PHI, PRED, 3, 'iverson', numcol=PGOLD), 'shaq': bb(LGOLD, LAL, 34, 'shaq', numcol=LAL),
    'kobe': bb(LGOLD, LAL, 8, 'kobe', numcol=LAL), 'lue': bb(LGOLD, LAL, 10, 'lue', numcol=LAL),
    'opp': bb(GREY, WHITE, 5, 'pippen'), 'opp2': bb((112, 118, 132), WHITE, 12, 'payton'),
})
BG['lakers'] = arena([LAL, LGOLD, LAL, WHITE], 11)
BG['sixers'] = arena([PHI, PRED, WHITE, (0, 60, 140)], 13)
CARD['lakers'] = crop_card((63, 968, 464, 1338)); CARD['warriors'] = crop_card((478, 503, 879, 886))
CARDS = {k: v.resize((360, int(v.height * 360 / v.width)), Image.LANCZOS) for k, v in CARD.items()}
SIT = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=6, y=0, x=0, tilt=8)
PRAY = dict(ua=(-28, 28), fa=(150, -150), th=(-7, 7), kb=(0, 0), front_arm=True, tilt=6)
STEP = dict(ua=(-40, 50), fa=(10, 30), th=(-8, 50), kb=(0, -30), lean=4)
A.update(qcard_s=None, vs=K.text_sprite('VS', K.ANTON, 150, RED, stroke=6),
         fmvp=mvp_trophy(250, 'FINALS MVP'), fmvp2=mvp_trophy(210, 'FINALS MVP'), crown=crown())
def qcard(w=300):
    im = K.rrect(w, w, 28, (150, 155, 165), INK, 9); t_ = K.text_sprite('?', K.ANTON, int(w * 0.62), WHITE, stroke=8)
    im.alpha_composite(t_, ((w - t_.width) // 2, (w - t_.height) // 2 - 10)); return im
A['qcard_s'] = qcard(260)

def beat(t, seq):
    """seq: [(time, value), ...] -> the last value whose time <= t (expression swaps exactly on the word)"""
    v = seq[0][1]
    for tt, val in seq:
        if t >= tt: v = val
    return v
def X(n, **k): return rig.X(n, **k)
def P(n, **k): return rig.pose(n, **k)
def ruler(c, x, y_top, y_bot, f, col=INK):
    """height marker that grows upward from the floor; f = 0..1"""
    g = ImageDraw.Draw(c); yt = y_bot - (y_bot - y_top) * ease_out(min(1, max(0, f)))
    if f <= 0: return
    g.line((x, y_bot, x, yt), fill=col, width=8)
    for y in (y_bot, yt): g.line((x - 26, y, x + 26, y), fill=col, width=8)
def zzz(c, t, x, y):
    for k in range(3):
        f = ((t * 0.9) + k / 3) % 1.0
        put(c, K.text_sprite('Z', K.ANTON, int(46 + 30 * f), (90, 110, 200), stroke=4), x + 60 * f + 26 * k, y - 140 * f, 1.0, alpha=1 - f * 0.7)
def broom_sweep(c, t, t0, x, y):
    dt = t - t0
    if 0 <= dt < 0.45: put(c, A['broom'], x - 170 + 380 * ease_out(dt / 0.45), y + 30, 0.62, rot=-8)
def slots(c, t, n, cols, gap, ycen, w, spec):
    """spec(i) -> (time, colour, label) or None for an empty slot (outline drawn from time 'outline_t')"""
    rows = math.ceil(n / cols); x0 = 540 - (cols - 1) * gap / 2; y0 = ycen - (rows - 1) * gap / 2
    for i in range(n):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap; tf, col, lab, ot = spec(i)
        if tf is not None and t >= tf:
            sp = small_tile(col, w)
            if lab: s_ = K.fit_text(lab, K.ANTON, w - 20, int(w * 0.55), fill=WHITE); sp.alpha_composite(s_, ((w - s_.width) // 2, (w - s_.height) // 2))
            put(c, sp, x, y, pop(t - tf))
        elif ot is not None and t >= ot:
            ImageDraw.Draw(c).rounded_rectangle((x - w / 2, y - w / 2, x + w / 2, y + w / 2), 12, outline=LGOLD if ot > 0 else (215, 215, 215), width=6)

def s_title(c, t, ts): c.alpha_composite(TITLE, (0, (H - TITLE.height) // 2))
def s_name(c, t, ts): c.alpha_composite(NAMEC, (0, (H - NAMEC.height) // 2))

# 4.49 Imagine you're Allen Iverson. You're six feet tall. You're the MVP.
def s_imagine(c, t, ts):
    c.alpha_composite(BG['sixers'])
    f = beat(t, [(0, X('confident')), (6.25, X('skeptical', gy=-1)), (6.71, X('determined')), (7.35, X('ecstatic'))])
    p = beat(t, [(0, P('crossed')), (6.25, P('hips')), (7.35, P('fistpump'))])
    h = ch(c, 'iverson', p, 430, GROUND, 1.0, t=t, t_in=5.08, face=f, tagtxt='IVERSON', tag_t=5.38, tagcol=PRED)
    if h and t >= 6.25:
        top = h[1] - rig.R * 1.0 - 10; ruler(c, 660, top, GROUND, (t - 6.25) / 0.3)
        if t >= 6.48: put(c, K.tag('6 FT', PHI, 50, angle=-4), 780, (top + GROUND) / 2, pop(t - 6.48))
    if t >= 7.35: put(c, A['mvp'][0], 860, 1000, pop(t - 7.35, POP8))

# 8.07 And you're about to play the Lakers in the Finals.
def s_meet(c, t, ts):
    c.alpha_composite(BG['floor'])
    f = beat(t, [(0, X('confident', gx=1)), (9.04, X('determined', gx=1))])
    p = beat(t, [(0, P('hips')), (9.04, P('lean'))])
    ch(c, 'iverson', p, 280, GROUND, 1.0, t=t, face=f)
    if t >= 9.04: put(c, CARDS['lakers'], 760, 1060, pop(t - 9.04, POP8))
    if t >= 9.66: put(c, K.tag('NBA FINALS', LAL, 52, angle=4), 760, 1290, pop(t - 9.66))

# 10.15 Shaquille O'Neal. Seven foot one. Over three hundred pounds.
def s_shaq(c, t, ts):
    c.alpha_composite(BG['lakers'])
    fs = beat(t, [(0, X('confident', gx=-1)), (11.23, X('smug', gx=-1)), (13.03, X('mocking', gx=-1))])
    ps = beat(t, [(0, P('crossed')), (13.03, P('flex'))])
    h = ch(c, 'shaq', ps, 640, GROUND, 1.32, t=t, t_in=10.15, face=fs, tagtxt='SHAQ', tag_t=10.60, tagcol=LAL)
    fi = beat(t, [(0, X('surprised', gy=-1, gx=1)), (11.23, X('shocked', gy=-1, gx=1)), (12.42, X('scared', gx=1))])
    pi = beat(t, [(0, P('stand')), (11.23, P('stand')), (12.42, P('headgrab'))])
    hi = ch(c, 'iverson', pi, 190, GROUND, 0.82, t=t, face=fi)
    if hi and t >= 12.42: sweat(c, t, hi, 0.82, -1)
    if h and t >= 11.23:
        top = h[1] - rig.R * 1.32 - 10; ruler(c, 960, top, GROUND, (t - 11.23) / 0.4)
        if t >= 11.71: put(c, K.tag("7'1\"", LAL, 56, angle=5), 960, top - 60, pop(t - 11.71))
    if t >= 12.42: put(c, K.text_sprite('300+', K.ANTON, 150, RED, stroke=7), 300, 760, pop(t - 12.42, POP8))
    if t >= 13.03: put(c, K.tag('LBS', INK, 50, angle=-6), 300, 870, pop(t - 13.03))

# 13.46 Nobody could guard him.
def s_guard(c, t, ts):
    c.alpha_composite(BG['lakers'])
    hit = 14.12
    fs = beat(t, [(0, X('determined', gx=-1)), (hit, X('mocking', gx=-1))])
    ch(c, 'shaq', P('push') if t < hit else P('flex'), 660, GROUND, 1.32, t=t, face=fs)
    if t < hit:
        ch(c, 'opp', P('push'), 330, GROUND, 0.95, t=t, t_in=13.46, face=X('determined', gx=1))
    else:
        h = ch(c, 'opp', SIT, 260, GROUND - 40, 0.95, t=t, anchor='hip', shadow=False, idle=False, face=X('pain'))
        stars_orbit(c, t, h)
        if t < hit + 0.45: put(c, A['impact'], 430, 1150, pop(t - hit, POP8))

# 14.69 So teams just fouled him and prayed.
def s_foul(c, t, ts):
    c.alpha_composite(BG['lakers'])
    fs = beat(t, [(0, X('confident')), (15.35, X('angry')), (15.99, X('skeptical', gx=-1))])
    ch(c, 'shaq', P('crossed'), 540, GROUND, 1.25, t=t, face=fs)
    fo = beat(t, [(0, X('determined')), (15.35, X('furious')), (15.99, X('scared', gy=-1))])
    po = beat(t, [(0, P('lean')), (15.35, P('push')), (15.99, PRAY)])
    ch(c, 'opp', po, 210, GROUND, 0.92, t=t, t_in=14.80, face=dict(fo, gx=fo.get('gx', 1)))
    ch(c, 'opp2', po, 870, GROUND, 0.92, t=t, t_in=14.86, face=dict(fo, gx=fo.get('gx', -1)))
    if t >= 15.35 and t < 15.99: put(c, K.stamp('FOUL!', 120, angle=-8), 540, 820, stamp_pop(t - 15.35))
    if t >= 15.99:
        for k, x in enumerate((210, 870)): put(c, A['spark'], x + 70 * math.cos(t * 3 + k * 3), 820 + 20 * math.sin(t * 4 + k), pop(t - 15.99 - 0.05 * k))

# 16.42 Next to him? A twenty-two year old Kobe Bryant.
def s_kobe(c, t, ts):
    c.alpha_composite(BG['lakers'])
    fs = beat(t, [(0, X('confident', gx=1)), (18.11, X('smug', gx=1))])
    ch(c, 'shaq', P('crossed'), 320, GROUND, 1.2, t=t, face=fs)
    if 16.84 <= t < 18.11: put(c, A['qcard_s'], 770, 1150, pop(t - 16.84, POP8))
    if t >= 18.11:
        ch(c, 'kobe', P('hips'), 770, GROUND, 1.02, t=t, t_in=18.11, face=X('confident', gx=-1), tagtxt='KOBE', tag_t=18.11, tagcol=LAL)
    if t >= 17.96: put(c, K.tag('22 YEARS OLD', RED, 48, angle=4), 770, 820, pop(t - 17.96))

# 18.86 They didn't even like each other. It didn't matter.
def s_dislike(c, t, ts):
    c.alpha_composite(BG['lakers'])
    fs = beat(t, [(0, X('smug', gx=1)), (19.47, X('angry', gx=1)), (20.64, X('confident'))])
    fk = beat(t, [(0, X('confident', gx=-1)), (19.47, X('furious', gx=-1)), (20.64, X('confident'))])
    p = beat(t, [(0, P('crossed')), (20.64, P('fistpump'))])
    hs = ch(c, 'shaq', p, 320, GROUND, 1.2, t=t, face=fs)
    hk = ch(c, 'kobe', beat(t, [(0, P('hips')), (19.47, P('crossed')), (20.64, P('fistpump'))]), 770, GROUND, 1.02, t=t, face=fk)
    if 19.47 <= t < 20.64:
        put(c, A['anger'], hs[0] + 110, hs[1] - 120, pop(t - 19.47, POP8)); put(c, A['anger'], hk[0] - 100, hk[1] - 110, pop(t - 19.6, POP8))
        g = ImageDraw.Draw(c); x0, y0 = 545, 1000; s_ = pop(t - 19.47)
        g.line([(x0, y0 - 120 * s_), (x0 - 30, y0 - 20), (x0 + 20, y0), (x0 - 10, y0 + 110 * s_)], fill=(250, 200, 40), width=18, joint='curve')
    if t >= 20.64:
        for k in range(5): a = k * 1.25 + t * 2; put(c, A['spark'], 545 + 160 * math.cos(a), 1050 + 60 * math.sin(a), pop(t - 20.64 - 0.04 * k))

# 21.04 In the playoffs they swept Portland. Then Sacramento. Then San Antonio, the number one seed.
SWEEP = [('POR', POR, 22.41, 780), ('SAC', SAC, 23.62, 1030), ('SAS', SAS, 25.05, 1280)]
def s_sweep(c, t, ts):
    c.alpha_composite(BG['floor'])
    for lab, col, tf, y in SWEEP:
        if t >= tf:
            put(c, tile(lab, col, 200), 330, y, pop(t - tf, POP8))
            broom_sweep(c, t, tf, 330, y)
            if t >= tf + 0.3: put(c, K.stamp('SWEPT', 80, angle=-8), 580, y, stamp_pop(t - tf - 0.3))
    if t >= 26.52: put(c, K.tag('#1 SEED', RED, 46, angle=-4), 330, 1420, pop(t - 26.52))
    sweeps = [tf for _, _, tf, _ in SWEEP]
    fs = X('confident', gx=-1)
    for tf in sweeps:
        if tf <= t < tf + 0.5: fs = X('mocking', gx=-1)
    ch(c, 'shaq', P('crossed'), 880, 1660, 0.92, t=t, face=fs)

# 26.94 Eleven wins. Zero losses. Four more wins, and it's the first perfect playoff run ever.
def run_spec(over_t=None):
    def f(i):
        if i < 11: return (26.94 + 0.46 * i / 11, GREEN, None, None)
        if i == 11 and over_t is not None: return (over_t, RED, 'L', 0.1)
        return (None, None, None, 28.84)
    return f
def s_run(c, t, ts):
    slots(c, t, 15, 5, 150, 900, 124, run_spec())
    if t >= 26.94: put(c, K.text_sprite('11', K.ANTON, 220, GREEN, stroke=6), 400, 1320, pop(t - 26.94, POP8))
    if t >= 27.83:
        put(c, K.text_sprite('-', K.ANTON, 220, INK), 540, 1310); put(c, K.text_sprite('0', K.ANTON, 220, RED, stroke=6), 680, 1320, pop(t - 27.83, POP8))
    if t >= 28.84: put(c, K.tag('4 MORE', LGOLD, 48, angle=0, fg=INK), 840, 640, pop(t - 28.84))
    if t >= 30.42: put(c, K.stamp('PERFECT', 120, angle=-8), 540, 900, stamp_pop(t - 30.42))
    if t >= 31.52: put(c, K.tag('FIRST EVER', RED, 56), 540, 1520, pop(t - 31.52))

# 31.89 And now... it's your turn.
def s_turn(c, t, ts):
    c.alpha_composite(BG['lakers'])
    ch(c, 'shaq', P('crossed'), 790, GROUND, 1.2, t=t, face=X('confident', gx=-1))
    f = beat(t, [(0, X('neutral', gx=1)), (32.96, X('determined', gx=1))])
    ch(c, 'iverson', beat(t, [(0, P('stand')), (32.96, P('lean'))]), 300, GROUND, 0.95, t=t, t_in=32.13, face=f, tagtxt='YOU', tag_t=32.65, tagcol=PRED)

CRAZY = K.text_sprite('CRAZY', K.ANTON, 150, RED, stroke=7)
def s_crazy(c, t, ts):
    put(c, A['mad_star'], 540, 1000, pop(t - ts, POP8) * 1.05); put(c, CRAZY, 540, 1000, pop(t - 34.01, POP8))

# 34.45 Game one. On their court.
def s_game1(c, t, ts):
    if t >= 34.74: put(c, tile('GAME 1', PRED, 300), 540, 920, pop(t - 34.74, POP8))
    if t >= 35.51:
        put(c, CARDS['lakers'], 540, 1390, 0.75 * pop(t - 35.51, POP8))
        put(c, K.tag('THEIR COURT', LAL, 46, angle=-4), 540, 1180, pop(t - 35.51))

# 35.87 You score forty-eight points.
def s_score48(c, t, ts):
    c.alpha_composite(BG['floor']); put(c, A['hoop'], 800, 1000)
    dt = t - 36.08; jumping = 0 <= dt < 0.6
    jump = math.sin(min(1, dt / 0.6) * math.pi) * 200 if jumping else 0
    p = P('up', y=-jump, th=(-14, 14), kb=(30, 30)) if jumping else (P('fistpump') if t >= 36.97 else P('chest'))
    f = beat(t, [(0, X('confident', gx=1)), (36.08, X('determined', gx=1)), (36.97, X('ecstatic'))])
    h = ch(c, 'iverson', p, 380, GROUND, 1.0, t=t, idle=not jumping, face=f)
    if 0 <= dt < 0.4: ball_at(c, h[0] + 60, h[1] - 210, sc=0.9)
    elif dt >= 0.4:
        k = min(1, (dt - 0.4) / 0.4); ball_at(c, h[0] + 60 + (800 - h[0] - 60) * k, h[1] - 210 - 200 * math.sin(k * math.pi) + (1060 - h[1] + 210) * k, sc=0.85)
    else: ball_at(c, 380 + 110, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
    count(c, t, 36.38, 0.35, 48, 760, PRED, 260, 330)
    if t >= 36.97: put(c, K.tag('POINTS', INK, 50, angle=-4), 330, 900, pop(t - 36.97))

# 37.45 You hit the shot, and step right over Tyronn Lue.
def s_step(c, t, ts):
    c.alpha_composite(BG['lakers']); put(c, A['hoop'], 820, 980)
    shot = 37.96; fall = 38.26; step = 38.40
    if t < fall:
        ch(c, 'lue', P('celebrate') if t >= shot - 0.15 else P('hips'), 640, GROUND, 0.95, t=t, face=X('determined', gx=-1))
    else:
        h = ch(c, 'lue', dict(SIT, tilt=-10, lean=-8), 770, GROUND - 40, 0.95, t=t, anchor='hip', shadow=False, idle=False, face=X('pain'))
        if h and t >= 39.25: put(c, K.tag('TYRONN LUE', LAL, 44, angle=5), h[0] + 60, h[1] + 230, pop(t - 39.25))
    if t < step:
        dt = t - shot; jumping = 0 <= dt < 0.5; jump = math.sin(min(1, dt / 0.5) * math.pi) * 180 if jumping else 0
        p = P('up', y=-jump, th=(-14, 14), kb=(30, 30)) if (jumping or t >= shot) else P('chest')
        h = ch(c, 'iverson', p, 360, GROUND, 1.0, t=t, idle=not jumping, face=X('determined', gx=1))
        if t < shot: ball_at(c, h[0] + 60, h[1] - 210, sc=0.9)
        else:
            k = min(1, (t - shot) / 0.4); ball_at(c, h[0] + 60 + (820 - h[0] - 60) * k, h[1] - 210 - 220 * math.sin(k * math.pi) + (1040 - h[1] + 210) * k, sc=0.85)
    else:
        if t < step + 0.4: put(c, A['impact'], 700, 1350, 0.6 * pop(t - step, POP8))
        ch(c, 'iverson', STEP, 560, GROUND, 1.0, t=t, face=X('mocking', gx=1, gy=1))

# 39.96 Overtime. You win.
def s_ot(c, t, ts):
    won = t >= 40.88
    sb = K.scoreboard('PHI', 107 if won else '?', 'LAL', 101 if won else '?', PRED, LAL, 'OVERTIME')
    put(c, sb, 540, 860, pop(t - 39.96) * (1 + (0.05 if 40.88 <= t < 40.96 else 0)))
    if won:
        ch(c, 'iverson', P('celebrate'), 540, 1780, 0.95, t=t, t_in=40.88, face=X('ecstatic'))
        put(c, K.stamp('WIN', 110, col=GREEN, angle=-8), 820, 1180, stamp_pop(t - 40.88))

# 41.19 The perfect run is over.
def s_over(c, t, ts):
    slots(c, t, 15, 5, 150, 960, 124, run_spec(over_t=42.16) if True else None)
    if t >= 41.31:
        put(c, K.tag('PERFECT RUN', GREEN, 56), 540, 680, pop(t - 41.31))
        if t >= 42.16:
            g = ImageDraw.Draw(c); s_ = min(1, (t - 42.16) / 0.12); g.line((330, 680, 330 + 420 * s_, 680), fill=RED, width=16)
    if t >= 42.16: put(c, K.stamp('OVER', 130, angle=-8), 540, 1400, stamp_pop(t - 42.16))

# 42.57 You did what nobody else could.
def s_nobody(c, t, ts):
    c.alpha_composite(BG['sixers'])
    f = beat(t, [(0, X('confident')), (43.28, X('smug')), (43.98, X('ecstatic'))])
    p = beat(t, [(0, P('crossed')), (43.28, P('flex')), (43.98, P('celebrate'))])
    h = ch(c, 'iverson', p, 540, GROUND, 1.12, t=t, face=f, tagtxt='IVERSON', tag_t=42.57, tagcol=PRED)
    if h and t >= 43.28:
        for k in range(5): a = k * 1.25 + t * 2; put(c, A['spark'], h[0] + 170 * math.cos(a), h[1] - 110 + 60 * math.sin(a), pop(t - 43.28 - 0.04 * k))

# 44.29 But later, you said it yourself... you just woke up a sleeping giant.
def s_giant(c, t, ts):
    c.alpha_composite(BG['lakers'])
    fi = beat(t, [(0, X('neutral', gx=1)), (45.38, X('sad', gx=1)), (47.25, X('shocked', gx=1, gy=-1))])
    pi = beat(t, [(0, P('hips')), (45.38, P('shrug')), (47.25, P('headgrab'))])
    hi = ch(c, 'iverson', pi, 250, GROUND, 0.9, t=t, face=fi)
    if hi and t >= 47.25: sweat(c, t, hi, 0.9, -1)
    if t >= 46.89:
        awake = t >= 47.25
        if not awake:
            h = ch(c, 'shaq', P('slump'), 760, GROUND, 1.1, t=t, t_in=46.89, idle=False, face=dict(eyes='closed', mouth='flat', brows='neutral'))
            if h: zzz(c, t, h[0] + 70, h[1] - 120)
        else:
            sc = 1.1 + 0.3 * ease_out(min(1, (t - 47.25) / 0.2))
            if t < 47.7: put(c, A['mad_star'], 760, 1150, 0.8 * pop(t - 47.25, POP8))
            h = ch(c, 'shaq', P('flex'), 760, GROUND, sc, t=t, face=X('furious', gx=-1))

# 47.73 Shaq went off.
def s_shaqoff(c, t, ts):
    c.alpha_composite(BG['lakers'])
    if t >= 48.16: put(c, A['mad_star'], 540, 1050, pop(t - 48.16, POP8) * 1.15)
    f = beat(t, [(0, X('determined')), (48.16, X('furious'))])
    h = ch(c, 'shaq', beat(t, [(0, P('lean')), (48.16, P('flex'))]), 540, GROUND, 1.35, t=t, t_in=47.73, face=f)
    if h and t >= 48.16: puffs(c, t, h, 1.35)

# 48.45 Thirty-three points and almost sixteen rebounds a night.
def s_stats(c, t, ts):
    count(c, t, 48.45, 0.4, 33, 760, LAL, 260, 300)
    if t >= 49.02: put(c, K.tag('POINTS', INK, 50, angle=-4), 300, 910, pop(t - 49.02))
    if t >= 49.64: put(c, K.tag('ALMOST', GREY, 40, angle=4), 780, 610, pop(t - 49.64))
    if t >= 49.88: put(c, K.text_sprite('16', K.ANTON, 260, LAL), 780, 760, pop(t - 49.88, POP8))
    if t >= 50.41: put(c, K.tag('REBOUNDS', INK, 50, angle=4), 780, 910, pop(t - 50.41))
    if t >= 50.96: put(c, K.tag('A NIGHT', RED, 56, angle=0), 540, 1060, pop(t - 50.96))
    f = beat(t, [(0, X('confident')), (49.02, X('happy')), (50.41, X('ecstatic'))])
    p = beat(t, [(0, P('crossed')), (49.02, P('fistpump')), (50.41, P('flex'))])
    ch(c, 'shaq', p, 540, 1900, 0.95, t=t, face=f)

# 51.22 The Lakers won the next four games.
def s_next4(c, t, ts):
    res = [('G1', RED, ts), ('G2', GREEN, 52.40), ('G3', GREEN, 52.46), ('G4', GREEN, 52.52), ('G5', GREEN, 52.63)]
    for k, (lab, col, tf) in enumerate(res):
        if t >= tf: put(c, tile(lab, col, 150), 540 + (k - 2) * 180, 860, pop(t - tf, POP8) if k else 1.0)
    f = beat(t, [(0, X('confident')), (51.72, X('ecstatic'))])
    p = beat(t, [(0, P('crossed')), (51.72, P('celebrate'))])
    ch(c, 'shaq', p, 330, 1800, 1.0, t=t, t_in=51.32, face=f)
    ch(c, 'kobe', p, 760, 1800, 0.9, t=t, t_in=51.38, face=f)

# 53.12 Fifteen wins. One loss.
def s_151(c, t, ts):
    def spec(i):
        if i == 11: return (54.32, RED, None, 0)
        j = i if i < 11 else i - 1
        return (53.12 + 0.47 * j / 14, GREEN, None, 0)
    slots(c, t, 16, 8, 112, 980, 96, spec)
    w = sum(1 for i in range(16) if i != 11 and t >= spec(i)[0]); l = 1 if t >= 54.32 else 0
    if t >= 53.12: put(c, K.text_sprite(f'{w}-{l}' if t >= 54.02 else f'{w}', K.ANTON, 220, INK), 540, 1360)

# 54.78 The best playoff record in history, at the time.
def s_best(c, t, ts):
    if t >= 54.94:
        put(c, K.text_sprite('15-1', K.ANTON, 300, LAL, stroke=8), 540, 840, pop(t - 54.94, POP8))
        put(c, A['crown'], 540, 600, pop(t - 55.0, POP8))
    if t >= 55.55: put(c, K.tag('PLAYOFF RECORD', INK, 50), 540, 1040, pop(t - 55.55))
    if t >= 56.05: put(c, K.stamp('IN HISTORY', 100, angle=-6), 540, 1200, stamp_pop(t - 56.05))
    if t >= 56.91: put(c, K.tag('*AT THE TIME', GREY, 40, angle=4), 800, 1330, pop(t - 56.91))
    f = beat(t, [(0, X('ecstatic')), (56.91, X('smug', gx=1))])
    ch(c, 'shaq', P('celebrate') if t < 56.91 else P('crossed'), 300, 1880, 0.85, t=t, face=f)
    ch(c, 'kobe', P('celebrate') if t < 56.91 else P('crossed'), 780, 1880, 0.78, t=t, face=dict(f, gx=-1) if t >= 56.91 else f)

# 57.24 It stood for sixteen years.
def s_stood(c, t, ts):
    if t >= 57.4: put(c, CARDS['lakers'], 540, 1420, 0.7 * pop(t - 57.4, POP8)); put(c, A['crown'], 540, 1230, 0.8 * pop(t - 57.5, POP8))
    if t >= 57.90:
        v = int(round(2001 + 16 * ease_out(min(1, (t - 57.90) / 0.5)))); put(c, K.text_sprite(str(v), K.ANTON, 300, INK), 540, 880, pop(t - 57.90))
    if t >= 58.40: put(c, K.tag('16 YEARS', RED, 56), 540, 1080, pop(t - 58.40))

# 58.81 And that one loss? At home.
def s_home(c, t, ts):
    c.alpha_composite(BG['lakers'])
    if t >= 59.42: put(c, tile('L', RED, 220), 720, 1000, pop(t - 59.42, POP8))
    if t >= 60.11: put(c, K.tag('AT HOME', LAL, 52, angle=-5), 720, 1180, pop(t - 60.11))
    fs = beat(t, [(0, X('neutral')), (59.42, X('sad', gx=1)), (60.11, X('angry', gx=1))])
    ch(c, 'shaq', P('crossed') if t < 59.42 else P('slump'), 300, GROUND, 1.15, t=t, face=fs)

# 60.48 On the road, they never lost once.
def s_road(c, t, ts):
    if t >= 60.76: put(c, K.tag('ON THE ROAD', INK, 52), 540, 700, pop(t - 60.76))
    slots(c, t, 8, 4, 160, 960, 130, lambda i: (60.76 + 0.5 * i / 8, GREEN, 'W', 0))
    if t >= 61.60: put(c, K.stamp('NEVER LOST', 110, col=GREEN, angle=-8), 540, 960, stamp_pop(t - 61.60))
    if t >= 61.95: put(c, K.text_sprite('8-0', K.ANTON, 220, GREEN, stroke=6), 540, 1360, pop(t - 61.95, POP8))

# 62.40 Shaq: Finals MVP. Again.
def s_fmvp(c, t, ts):
    c.alpha_composite(BG['lakers'])
    f = beat(t, [(0, X('confident')), (63.23, X('happy')), (64.08, X('ecstatic'))])
    p = beat(t, [(0, P('crossed')), (63.23, P('fistpump')), (64.08, P('celebrate'))])
    ch(c, 'shaq', p, 540, GROUND, 1.15, t=t, t_in=62.40, face=f, tagtxt='SHAQ', tag_t=62.40, tagcol=LAL)
    if t >= 63.23: put(c, A['fmvp'], 860, 920, pop(t - 63.23, POP8))
    if t >= 64.08:
        put(c, A['fmvp2'], 210, 960, pop(t - 64.08, POP8)); put(c, K.tag('AGAIN', RED, 50, angle=-6), 210, 760, pop(t - 64.08))

# 64.41 So be honest...
def s_honest(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'shaq', P('crossed'), 540, GROUND, 1.2, t=t, face=X('confident'))
    if t >= 64.80: put(c, K.text_sprite('?', K.ANTON, 260, RED, stroke=8), h[0] + 250, h[1] - 180, pop(t - 64.80, POP8) * (1 + 0.05 * math.sin(t * 8)))

# 65.23 were Lakers 2001 scarier than Bulls 1996?
def s_cards(c, t, ts):
    if t >= 65.40: put(c, CARDS['lakers'], 290, 980, pop(t - 65.40, POP8))
    if t >= 65.83: put(c, K.text_sprite('LAKERS 2001', K.ANTON, 54, LAL), 290, 1200, pop(t - 65.83))
    if t >= 66.75: put(c, K.tag('SCARIER?', RED, 46, angle=-5), 290, 760, pop(t - 66.75))
    if t >= 67.16: put(c, A['vs'], 540, 980, pop(t - 67.16))
    if t >= 67.36: put(c, CARDS['bulls'], 790, 980, pop(t - 67.36, POP8))
    if t >= 67.66: put(c, K.text_sprite('BULLS 1996', K.ANTON, 54, BULLS), 790, 1200, pop(t - 67.66))
    if t >= 65.40: ch(c, 'shaq', P('crossed'), 290, 1840, 0.72, t=t, t_in=65.40, face=X('confident', gx=1))
    if t >= 67.36: ch(c, 'jordan', P('crossed'), 790, 1840, 0.72, t=t, t_in=67.36, face=X('confident', gx=-1))

HAND = None; AVATAR = None
def s_outro(c, t, ts):
    global HAND, AVATAR
    if HAND is None:
        w = 190; im = Image.new('RGBA', (w * 2, int(w * 1.4) * 2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = 2 * w / 150; skin = (247, 200, 160)
        g.rounded_rectangle((40 * s, 0, 72 * s, 110 * s), int(16 * s), fill=skin, outline=INK, width=int(5 * s))
        g.rounded_rectangle((20 * s, 70 * s, 130 * s, 170 * s), int(30 * s), fill=skin, outline=INK, width=int(5 * s))
        g.rounded_rectangle((30 * s, 165 * s, 120 * s, 205 * s), int(8 * s), fill=(46, 111, 216), outline=INK, width=int(5 * s))
        HAND = im.resize((w, int(w * 1.4)), Image.LANCZOS)
        av = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); g = ImageDraw.Draw(av); g.ellipse((0, 0, 399, 399), fill=LAL); g.ellipse((22, 22, 378, 378), fill=(255, 240, 200))
        sp, gr, hc, hp = rig.figure(rig.pose('stand'), L('shaq', **X('confident')), 0.7)
        hd = sp.crop((int(hc[0] - 120), int(hc[1] - 110), int(hc[0] + 120), int(hc[1] + 170)))
        m = Image.new('L', (400, 400), 0); ImageDraw.Draw(m).ellipse((22, 22, 378, 378), fill=255)
        lay = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); lay.alpha_composite(hd, (80, 70)); av.paste(lay, (0, 0), Image.composite(lay.getchannel('A'), Image.new('L', (400, 400), 0), m)); AVATAR = av
    put(c, AVATAR, 540, 760, pop(t - ts, POP8))
    t_tap = ts + 0.42; on = t >= t_tap
    b = K.pill('FOLLOWING', (255, 122, 47), 70) if on else K.pill('FOLLOW', RED, 70)
    put(c, b, 540, 1050, pop(t - ts - 0.05) * (0.93 if t_tap <= t < t_tap + 0.07 else 1.0))
    if t >= ts + 0.12:
        f = min(1, (t - ts - 0.12) * FPS / 6); put(c, HAND, 1250 - 560 * (1 - (1 - f) ** 3), 1230 + (18 if t_tap - 0.05 <= t < t_tap + 0.08 else 0))
    if on: put(c, CARDS['warriors'], 480, 1520, 0.62 * pop(t - t_tap - 0.12, POP8)); put(c, K.pill('PART 3', RED, 40), 590, 1410, pop(t - t_tap - 0.2))

SHOTS = [(0.0, 'title', s_title), (3.04, 'name', s_name), (4.49, 'imagine', s_imagine), (8.07, 'meet', s_meet),
         (10.15, 'lal', s_shaq), (13.46, 'lal', s_guard), (14.69, 'lal', s_foul), (16.42, 'lal2', s_kobe), (18.86, 'lal2', s_dislike),
         (21.04, 'sweep', s_sweep), (26.94, 'run', s_run), (31.89, 'turn', s_turn), (33.26, 'crazy', s_crazy), (34.45, 'g1', s_game1),
         (35.87, 'court', s_score48), (37.45, 'court', s_step), (39.96, 'ot', s_ot), (41.19, 'run2', s_over), (42.57, 'ivy', s_nobody),
         (44.29, 'giant', s_giant), (47.73, 'off', s_shaqoff), (48.45, 'stats', s_stats), (51.22, 'series', s_next4), (53.12, 'rec', s_151),
         (54.78, 'best', s_best), (57.24, 'yrs', s_stood), (58.81, 'home', s_home), (60.48, 'road', s_road), (62.40, 'fmvp', s_fmvp),
         (64.41, 'honest', s_honest), (65.23, 'cards', s_cards), (69.05, 'outro', s_outro)]
CAPS = [
    ("IMAGINE@4.49 YOU'RE@4.92", INK, 'ALLEN@5.08 IVERSON@5.38', PRED),
    ("YOU'RE@5.98 6@6.25 FEET@6.48 TALL@6.71", INK, None, None),
    ("YOU'RE@7.05 THE@7.22 MVP@7.35", INK, None, None),
    ("AND@8.07 YOU'RE@8.12 ABOUT@8.38 TO@8.62 PLAY@8.71", INK, 'THE@8.90 LAKERS@9.04 IN@9.43 THE@9.50 FINALS@9.66', LAL),
    ("SHAQUILLE@10.15 O'NEAL@10.60", LAL, None, None),
    ('7@11.23 FOOT@11.56 1@11.71', INK, 'OVER@12.12 300@12.42 POUNDS@13.03', RED),
    ('NOBODY@13.46 COULD@13.99 GUARD@14.12 HIM@14.37', INK, None, None),
    ('SO@14.69 TEAMS@14.80 JUST@15.10', INK, 'FOULED@15.35 HIM@15.60 AND@15.85 PRAYED@15.99', RED),
    ('NEXT@16.42 TO@16.71 HIM?@16.84', INK, None, None),
    ('A@17.11 22@17.20 YEAR@17.80 OLD@17.96', INK, 'KOBE@18.11 BRYANT@18.48', LAL),
    ("THEY@18.86 DIDN'T@19.00 EVEN@19.20", INK, 'LIKE@19.47 EACH@19.70 OTHER@19.86', RED),
    ("IT@20.21 DIDN'T@20.34 MATTER.@20.64", INK, None, None),
    ('IN@21.04 THE@21.16 PLAYOFFS@21.27', INK, 'THEY@21.82 SWEPT@22.00 PORTLAND@22.41', POR),
    ('THEN@22.94 THEY@23.12 SWEPT@23.24', INK, 'SACRAMENTO@23.62', SAC),
    ('THEN@24.36 THEY@24.53 SWEPT@24.68', INK, 'SAN@25.05 ANTONIO@25.18 THE@25.86 #1@26.05 SEED@26.52', SAS),
    ('11@26.94 WINS@27.40', INK, '0@27.83 LOSSES@28.32', RED),
    ('4@28.84 MORE@29.08 WINS@29.27', INK, None, None),
    ("AND@29.66 IT'S@29.72 THE@29.91 FIRST@30.09", INK, 'PERFECT@30.42 PLAYOFF@30.88 RUN@31.23 EVER@31.52', GREEN),
    ('AND@31.89 NOW...@32.13', INK, "IT'S@32.47 YOUR@32.65 TURN@32.96", PRED),
    ("HERE'S@33.26 WHERE@33.49 IT@33.60 GETS@33.71 CRAZY@34.01", INK, None, None),
    ('GAME@34.45 1@34.74', INK, 'ON@35.08 THEIR@35.28 COURT@35.51', LAL),
    ('YOU@35.87 SCORE@36.08', INK, '48@36.38 POINTS@36.97', RED),
    ('YOU@37.45 HIT@37.60 THE@37.77 SHOT@37.96', INK, 'AND@38.26 STEP@38.40 RIGHT@38.76 OVER@38.95 TYRONN@39.25 LUE@39.69', LAL),
    ('OVERTIME.@39.96', INK, 'YOU@40.65 WIN@40.88', PRED),
    ('THE@41.19 PERFECT@41.31 RUN@41.80', INK, 'IS@41.99 OVER@42.16', RED),
    ('YOU@42.57 DID@42.80 WHAT@43.06', INK, 'NOBODY@43.28 ELSE@43.70 COULD@43.98', PRED),
    ('BUT@44.29 LATER...@44.49', INK, 'YOU@44.95 SAID@45.17 IT@45.28 YOURSELF@45.38', INK),
    ('YOU@45.90 JUST@46.05 WOKE@46.22 UP@46.48', INK, 'A@46.68 SLEEPING@46.89 GIANT@47.25', LAL),
    ('SHAQ@47.73 WENT@47.95 OFF@48.16', LAL, None, None),
    ('33@48.45 POINTS@49.02', INK, 'AND@49.40 ALMOST@49.64 16@49.88 REBOUNDS@50.41 A@50.79 NIGHT@50.96', LAL),
    ('THE@51.22 LAKERS@51.32 WON@51.72', LAL, 'THE@51.91 NEXT@52.05 4@52.40 GAMES@52.63', GREEN),
    ('15@53.12 WINS@53.59', INK, '1@54.02 LOSS@54.32', RED),
    ('THE@54.78 BEST@54.94 PLAYOFF@55.24 RECORD@55.55', INK, 'IN@55.94 HISTORY@56.05 AT@56.60 THE@56.73 TIME@56.91', LAL),
    ('IT@57.24 STOOD@57.40 FOR@57.68', INK, '16@57.90 YEARS@58.40', RED),
    ('AND@58.81 THAT@58.95 1@59.16 LOSS?@59.42', INK, 'AT@59.85 HOME@60.11', RED),
    ('ON@60.48 THE@60.64 ROAD@60.76', INK, 'THEY@61.13 NEVER@61.32 LOST@61.60 ONCE@61.95', GREEN),
    ('SHAQ@62.40', LAL, 'FINALS@62.81 MVP@63.23', LAL),
    ('AGAIN.@64.08', RED, None, None),
    ('SO@64.41 BE@64.64 HONEST...@64.80', INK, None, None),
    ('WERE@65.23 LAKERS@65.40 2001@65.83', LAL, 'SCARIER@66.75 THAN@67.16 BULLS@67.36 1996?@67.66', BULLS),
    ('@69.05', None, None, None),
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
