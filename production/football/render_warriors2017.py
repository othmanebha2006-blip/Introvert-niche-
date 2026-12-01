"""Every Scariest Team In NBA Explained, Part 2: Warriors 2017 -- approved v4 style (same code as render_bulls1996_v3.py), output 60 fps.
Timed to the user's narrator track (pauses compressed), v2 style (rig characters, metaphors, chunked captions).
usage: render_bulls1996.py <anton.ttf> <title.png> <namecard.png> <out.mp4> [stills t,.. sheet.jpg]"""
import sys, os, math, random, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vidkit as K
import rig
from vidkit import W, H, FPS, INK, GOLD, RED, WHITE, put, pop, POP8, stamp_pop, ease_out

K.set_font(sys.argv[1]); TITLE_IMG, NAME_IMG, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
END = 65.95
OFPS = 60                      # output frame rate (animation curves stay defined in 30 fps units)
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
    'kid': bb(GREY, WHITE, 4, 'kid', ear=rig.SKIN), 'curry': bb(WARR, WGOLD, 30, 'curry', ear=MID, numcol=WGOLD),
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
SYNC = 0.033   # visuals land 1 frame after the aligner's word time (aligner runs ~40 ms early)

def land(dt):
    f = dt * FPS
    if f < 0: return None
    if f < 6: k = f / 6; return (-120 * (1 - k) ** 2, 1.0, 1.0)            # softer, eased drop
    if f < 11: k = (f - 6) / 5; return (0, 1.05 - 0.05 * k, 0.93 + 0.07 * k)  # gentle squash
    return (0, 1.0, 1.0)
SHADOW = rig.shadow(160)
def _phase(name): return (sum(map(ord, name)) % 97) / 97 * 6.28
def ch(c, name, p, x, gy, sc=1.0, facing=1, t=None, t_in=None, face=None, tagtxt=None, tag_t=None, tagcol=RED,
       shadow=True, anchor='ground', rot=0, idle=True, t_out=None):
    face = dict(face or {})
    if t is not None and t_out is not None and t >= t_out: return None
    if t is not None and idle:
        ph = _phase(name)
        if p.get('kb', (0, 0)) == (0, 0) or p in ():  # standing poses breathe
            p = dict(p); p['y'] = p.get('y', 0) - 3.5 * (0.5 + 0.5 * math.sin(t * 3.6 + ph))
            ua = list(p['ua']); ua[0] -= 2 * math.sin(t * 3.6 + ph); ua[1] += 2 * math.sin(t * 3.6 + ph); p['ua'] = tuple(ua)
        if face.get('eyes', 'open') in ('open', 'half', 'wide') and ((t + ph) % 2.9) < 0.1: face['eyes'] = 'closed'
    look = L(name, **face); yo, sx, sy = 0, 1.0, 1.0
    if t_in is not None:
        r = land(t - t_in)
        if r is None: return None
        yo, sx, sy = r
    sp, gr, hc, hp = rig.figure(p, look, sc, facing)
    if rot: sp = sp.rotate(rot, center=hp, resample=Image.BICUBIC)
    if sx != 1 or sy != 1:
        sp = sp.resize((int(sp.width * sx), int(sp.height * sy)), Image.BICUBIC); gr = (gr[0] * sx, gr[1] * sy); hc = (hc[0] * sx, hc[1] * sy); hp = (hp[0] * sx, hp[1] * sy)
    ax, ay = (gr if anchor == 'ground' else hp); ox, oy = int(x - ax), int(gy - ay + yo)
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
# ------------------------------------------------------------------ Warriors 2017 episode (v4 style, 60 fps)
OKC = (0, 125, 195); OKC_O = (239, 59, 36); CAVS = (134, 0, 56); CAVS_G = (253, 187, 48)
POR = (224, 58, 62); UTA = (0, 43, 92); SAS = (196, 206, 211); LAK = (85, 37, 131)
rig.HAIR.setdefault('durant', dict(col=(22, 22, 26), kind='cap', a=(208, 332), r=4))
rig.HAIR.setdefault('klay', dict(col=(22, 22, 26), kind='cap', a=(205, 335), r=6))
rig.HAIR.setdefault('draymond', dict(col=(22, 22, 26), kind='cap', a=(212, 328), r=3))
rig.HAIR.setdefault('lebron', dict(col=(22, 22, 26), kind='cap', a=(214, 326), r=2))
LOOK.update({
    'curry': bb(WARR, WGOLD, 30, 'curry', ear=MID, numcol=WGOLD), 'klay': bb(WARR, WGOLD, 11, 'klay', ear=MID, numcol=WGOLD),
    'draymond': bb(WARR, WGOLD, 23, 'draymond', numcol=WGOLD), 'durant': bb(WARR, WGOLD, 35, 'durant', numcol=WGOLD),
    'durant_okc': bb(OKC, OKC_O, 35, 'durant'), 'lebron': bb(CAVS, CAVS_G, 23, 'lebron', numcol=CAVS_G),
})
BG['gsw'] = arena([WARR, WARR, WGOLD, WHITE, BLK], 11); BG['okc'] = arena([OKC, OKC, OKC_O, WHITE], 12); BG['cavs'] = arena([CAVS, CAVS, CAVS_G, WHITE], 13)
CARD['lakers'] = crop_card((63, 968, 464, 1338))
CARDS = {k: v.resize((360, int(v.height * 360 / v.width)), Image.LANCZOS) for k, v in CARD.items()}
CARD_BIG = CARD['warriors'].resize((560, int(CARD['warriors'].height * 560 / CARD['warriors'].width)), Image.LANCZOS)
A.update(cal15=K.calendar('OCT', '2015', 380), mvp1=mvp_trophy(260, 'FINALS MVP'),
         sb_okc=K.scoreboard('OKC', 3, 'GSW', 1, OKC, WARR, '2016 WEST FINALS'))
def team_tile(txt, col, w=170, fg=WHITE):
    t_ = K.rrect(w, 110, 18, col, INK, 6); s_ = K.fit_text(txt, K.ANTON, w - 30, 70, fill=fg); t_.alpha_composite(s_, ((w - s_.width) // 2, (110 - s_.height) // 2)); return t_
def big_num(c, txt, t, t0, y=1050, col=GOLD, size=420):
    if t >= t0: put(c, K.text_sprite(txt, K.ANTON, size, col), 540, y, pop(t - t0))

def s_title(c, t, ts):
    c.alpha_composite(TITLE, (0, (H - TITLE.height) // 2))
def s_name(c, t, ts):
    c.alpha_composite(NAMEC, (0, (H - NAMEC.height) // 2))
def s_earlier(c, t, ts):
    put(c, A['cal15'], 540, 1080, pop(t - 4.56, POP8))
    if t >= 4.96: put(c, K.tag('1 YEAR EARLIER', BLK, 48, angle=6), 710, 820, pop(t - 4.96))
def s_24(c, t, ts):
    w, l = tiles_grid(c, t, 6.48, 24, set(), 0.7, 6, 108, 1000, 90)
    if t >= 6.48: put(c, K.text_sprite(f'{w}-0', K.ANTON, 200, INK), 540, 1480, pop(t - 6.48))
def s_73(c, t, ts): count(c, t, 7.96, 0.6, 73, 1050, GOLD, 440)
def s_bars(c, t, ts):
    g = ImageDraw.Draw(c); base = 1560
    for k, (lab, val, col, t0) in enumerate((('BULLS \'96', 72, BULLS, 9.60), ('WARRIORS \'16', 73, WARR, 9.12))):
        x = 360 + k * 360; f = min(1, max(0, (t - t0) / 0.45)); hgt = (val - 40) * 22 * ease_out(f)
        if f > 0:
            g.rounded_rectangle((x - 100, base - hgt, x + 100, base), 14, fill=col, outline=INK, width=6)
            put(c, K.text_sprite(str(int(round(40 + (val - 40) * ease_out(f)))), K.ANTON, 110, INK), x, base - hgt - 80)
            put(c, K.text_sprite(lab, K.ANTON, 54, INK), x, base + 50)
def s_reached(c, t, ts):
    draw = c.alpha_composite; draw(BG['gsw'])
    for k, (n, x, f) in enumerate((('klay', 260, dict()), ('curry', 540, dict(eyes='half', mouth='smirk')), ('draymond', 820, dict(brows='angry')))):
        ch(c, n, rig.pose('chest' if n != 'curry' else 'hips'), x, GROUND, 0.95, t=t, t_in=10.84 + 0.08 * k, face=f)
    if t >= 11.44: put(c, A['trophy'], 540, 900, 0.55 * pop(t - 11.44, POP8))
SERIES16 = [('G1', GREEN, 12.12), ('G2', GREEN, 12.32), ('G3', RED, 12.68), ('G4', GREEN, 12.84), ('G5', RED, 13.36), ('G6', RED, 13.46), ('G7', RED, 13.56)]
def s_series16(c, t, ts):
    for k, (lab, col, tf) in enumerate(SERIES16):
        if t >= tf: put(c, tile(lab, col, 120), 540 + (k - 3) * 136, 980, pop(t - tf, POP8))
    if 12.84 <= t < 13.36: put(c, K.text_sprite('3-1', K.ANTON, 200, INK), 540, 1340, pop(t - 12.84))
    if t >= 13.36: put(c, K.text_sprite('3-4', K.ANTON, 200, RED), 540, 1340, pop(t - 13.36))
    if t >= 13.68: put(c, K.stamp('BLEW IT', 120), 540, 1000, stamp_pop(t - 13.68))
def s_nobody(c, t, ts):
    if t >= 13.84: put(c, K.text_sprite('3-1', K.ANTON, 420, INK), 540, 1060, pop(t - 13.84))
    if t >= 15.44:
        g = ImageDraw.Draw(c); s_ = pop(t - 15.44)
        g.line((540 - 250 * s_, 900, 540 + 250 * s_, 1220), fill=RED, width=26); g.line((540 + 250 * s_, 900, 540 - 250 * s_, 1220), fill=RED, width=26)
    if t >= 16.12: put(c, K.stamp('FIRST EVER', 110, angle=-8), 540, 1420, stamp_pop(t - 16.12))
def s_laughed(c, t, ts):
    draw = c.alpha_composite; draw(BG['gsw'])
    h = ch(c, 'curry', rig.pose('chest'), 540, 1700, 1.35, t=t, face=dict(eyes='squeeze', mouth='frown', brows='worried'))
    sweat(c, t, h, 1.35, 1)
    for k, (x, y) in enumerate(((150, 860), (330, 820), (760, 840), (930, 880), (240, 1000), (860, 1010))):
        tf = 17.44 + 0.06 * k
        if t > tf: put(c, K.text_sprite('HA', K.ANTON, 70, RED), x, y + 8 * math.sin(t * 12 + k), pop(t - tf))
def s_what(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'curry', rig.pose('hips'), 540, GROUND, 1.1, t=t, face=dict(eyes='open', mouth='line', brows='raised', gx=0.5))
    if t >= 18.44: put(c, K.text_sprite('?', K.ANTON, 260, RED, stroke=8), h[0] + 230, h[1] - 180, pop(t - 18.44, POP8) * (1 + 0.05 * math.sin(t * 8)))
def s_thunder(c, t, ts):
    draw = c.alpha_composite; draw(BG['okc'])
    ch(c, 'durant_okc', rig.pose('hips'), 330, GROUND, 1.08, t=t, t_in=19.68, face=dict(eyes='half', mouth='smirk', gx=1), tagtxt='DURANT', tag_t=20.00)
    ch(c, 'curry', rig.pose('stand'), 780, GROUND, 0.95, t=t, t_in=20.44, face=dict(eyes='wide', mouth='o', brows='worried', gx=-1))
    if t >= 21.44: put(c, A['sb_okc'], 540, 1010, pop(t - 21.44))
def s_took(c, t, ts):
    draw = c.alpha_composite; draw(BG['gsw'])
    ch(c, 'curry', rig.pose('hips'), 300, GROUND, 0.95, t=t, face=dict(eyes='half', mouth='smirk', gx=1))
    ch(c, 'durant', rig.pose('up'), 760, GROUND, 1.08, t=t, t_in=22.72, face=dict(eyes='happy', mouth='laugh'), tagtxt='DURANT', tag_t=22.72)
SQUAD = [('curry', 190, 23.24, dict(eyes='half', mouth='smirk')), ('klay', 420, 23.76, dict()), ('draymond', 650, 24.20, dict(brows='angry')), ('durant', 885, 24.88, dict(eyes='half', mouth='smirk'))]
def s_squad(c, t, ts):
    draw = c.alpha_composite; draw(BG['gsw'])
    for k, (n, x, tin, f) in enumerate(SQUAD):
        h = ch(c, n, rig.pose('chest'), x, GROUND, 0.86 * (1.06 if n == 'durant' else 1), t=t, t_in=tin, face=f, tagtxt=n.upper() if t < 25.32 else None)
        if h and t >= 25.56 + 0.1 * k:
            put(c, A['spark'], h[0] - 80, h[1] - 150, pop(t - 25.56 - 0.1 * k) * (0.9 + 0.2 * math.sin(t * 8 + k)))
            put(c, A['spark'], h[0] + 85, h[1] - 120, pop(t - 25.6 - 0.1 * k) * (0.9 + 0.2 * math.sin(t * 7 + k)))
    if t >= 26.32: put(c, K.tag('ONE TEAM', RED, 54, angle=-3), 540, 860, pop(t - 26.32))
def s_unfair(c, t, ts):
    draw = c.alpha_composite; draw(BG['gsw'])
    for k, (n, x, _, f) in enumerate(SQUAD):
        ch(c, n, rig.pose('chest'), 150 + k * 160, GROUND, 0.78, t=t, face=dict(f, brows='angry'))
    h = ch(c, 'kid', rig.pose('stand'), 900, GROUND, 0.78, t=t, face=dict(eyes='wide', mouth='o', brows='worried', gx=-1))
    sweat(c, t, h, 0.78, 1); sweat(c, t + 0.5, h, 0.78, -1)
    if t >= 27.04: put(c, K.text_sprite('4 VS 1', K.ANTON, 140, RED, stroke=6), 540, 900, pop(t - 27.04))
def s_67(c, t, ts): count(c, t, 27.72, 0.5, 67, 1050, GOLD, 440)
def s_mad(c, t, ts):
    put(c, A['mad_star'], 540, 1000, pop(t - ts, POP8)); put(c, A['mad_txt'], 540, 1000, pop(t - ts - 0.05, POP8))
STANDS = K.stands([WARR, WGOLD, WHITE, WARR])
def s_playoffs(c, t, ts):
    c.alpha_composite(STANDS)
    if t >= 30.04: put(c, A['trophy'], 540, 1180, pop(t - 30.04, POP8))
SWEEPS = [('POR', POR, 30.56, 31.16, 780), ('UTA', UTA, 31.68, 32.24, 980), ('SAS', SAS, 32.72, 36.48, 1180)]
def s_sweeps(c, t, ts):
    for name, col, tn, tsw, y in SWEEPS:
        if t < tn: continue
        put(c, team_tile(name, col, fg=WHITE if name != 'SAS' else INK), 175, y, pop(t - tn, POP8))
        for k in range(4):
            tf = tsw + 0.06 * k
            if t >= tf: put(c, tile(f'G{k + 1}', GREEN, 100), 335 + k * 112, y, pop(t - tf))
        if t >= tsw + 0.25: put(c, K.stamp('SWEPT', 66, angle=-6), 905, y, stamp_pop(t - tsw - 0.25))
    if 34.08 <= t < 36.48:
        put(c, K.tag('UP BY 25 IN GAME 1', SAS if False else BLK, 44, angle=-4), 560, 1330, pop(t - 34.08))
def s_12(c, t, ts):
    w, l = tiles_grid(c, t, 36.84, 12, set(), 0.45, 6, 120, 980, 96)
    if t >= 37.52: put(c, K.text_sprite('12-0', K.ANTON, 220, INK), 540, 1330, pop(t - 37.52))
def s_lebron(c, t, ts):
    draw = c.alpha_composite; draw(BG['cavs'])
    ch(c, 'lebron', rig.pose('hips'), 540 if t < 39.92 else 320, GROUND, 1.08, t=t, t_in=39.20, face=dict(brows='angry', mouth='frown'), tagtxt='LEBRON', tag_t=39.20)
    if t >= 40.88:
        put(c, A['trophy'], 790, 1180, 0.6 * pop(t - 40.88, POP8)); put(c, K.tag('2016', RED, 50), 790, 900, pop(t - 41.12))
FIN17 = [('G1', 41.40, 42.08), ('G2', 42.52, 43.28), ('G3', 43.68, 44.48)]
def s_fin17(c, t, ts):
    for k, (lab, tg, tw) in enumerate(FIN17):
        x = 540 + (k - 1) * 220
        if t >= tg: put(c, tile(lab, GREEN if t >= tw else (190, 190, 190), 170), x, 1000, pop(t - tg, POP8))
        if t >= tw: put(c, K.tag('WIN', GREEN, 46, angle=-5), x, 1150, pop(t - tw))
def s_15(c, t, ts):
    n = 0
    for i in range(15):
        x = 540 + ((i % 5) - 2) * 150; y = 860 + (i // 5) * 150; tf = 44.84 + 0.5 * i / 15
        if t >= tf: put(c, A['ball'], x, y, pop(t - tf)); n += 1
        else: ImageDraw.Draw(c).ellipse((x - 40, y - 40, x + 40, y + 40), outline=(215, 215, 215), width=4)
    if t >= 44.84: put(c, K.text_sprite(str(n), K.ANTON, 240, RED), 540, 1420)
def s_nobody15(c, t, ts):
    if t >= 46.56: put(c, K.flag([(178, 34, 52), WHITE, (178, 34, 52), WHITE, (60, 59, 110)], 420, 260), 540, 900, pop(t - 46.56, POP8))
    if t >= 48.88: put(c, K.text_sprite('15-0', K.ANTON, 300, INK), 540, 1300, pop(t - 48.88))
    if t >= 49.44: put(c, K.stamp('FIRST EVER', 100, angle=-8), 540, 1560, stamp_pop(t - 49.44))
def s_durant30(c, t, ts):
    draw = c.alpha_composite; draw(BG['cavs'])
    ch(c, 'durant', rig.pose('hips'), 540, GROUND, 1.08, t=t, t_in=49.80, face=dict(eyes='half', mouth='smirk'), tagtxt='DURANT', tag_t=49.80)
    for k in range(5):
        tf = 50.52 + 0.3 * k
        if t >= tf: put(c, tile('30+', GOLD, 140), 540 + (k - 2) * 168, 1700, pop(t - tf, POP8))
def s_41(c, t, ts):
    if t >= 52.10: put(c, tile('G5', GREEN, 170), 540, 800, pop(t - 52.10, POP8))
    count(c, t, 52.80, 0.4, 41, 1150, GOLD, 380)
    if t >= 53.44: put(c, K.text_sprite('POINTS', K.ANTON, 90, INK), 540, 1430, pop(t - 53.44))
def s_16(c, t, ts):
    w, l = tiles_grid(c, t, 53.84, 17, {15}, 0.5, 6, 112, 1000, 96, loss_times={15: 54.96})
    if t >= 53.84: put(c, K.text_sprite(f'{w}-{l}', K.ANTON, 220, INK), 540, 1420, pop(t - 53.84))
def s_margin(c, t, ts):
    if t >= 55.64:
        for k in range(17):
            tf = 55.64 + 0.04 * k; x = 540 + ((k % 6) - 2.5) * 112; y = 760 + (k // 6) * 112
            if t >= tf: put(c, small_tile(GREEN, 96), x, y, pop(t - tf))
    if t >= 57.12:
        v = 13.5 * ease_out(min(1, (t - 57.12) / 0.4)); put(c, K.text_sprite(f'+{v:.1f}', K.ANTON, 300, GOLD), 540, 1330, pop(t - 57.12))
    if t >= 58.08: put(c, K.tag('PER GAME', BLK, 48), 540, 1530, pop(t - 58.08))
def s_mvp(c, t, ts):
    draw = c.alpha_composite; draw(BG['gsw'])
    ch(c, 'durant', rig.pose('up'), 540, GROUND, 1.0, t=t, face=dict(eyes='happy', mouth='laugh'), tagtxt='DURANT', tag_t=58.56)
    if t >= 59.48: put(c, A['mvp1'], 230, 960, pop(t - 59.48, POP8))
    if t >= 60.72: put(c, K.stamp('UNANIMOUS', 80, angle=-8), 540, 1700, stamp_pop(t - 60.72))
def s_honest(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'curry', rig.pose('hips'), 540, GROUND, 1.1, t=t, face=dict(eyes='half', mouth='smirk', gx=0.5))
    if t >= 61.44: put(c, K.text_sprite('?', K.ANTON, 260, RED, stroke=8), h[0] + 230, h[1] - 180, pop(t - 61.44, POP8) * (1 + 0.05 * math.sin(t * 8)))
def s_cards(c, t, ts):
    if t < 63.32: bx, bs = 540, 1.0
    else: f = ease_out((t - 63.32) / 0.35); bx, bs = 540 - 250 * f, 1.0 - 0.36 * f
    if t >= 62.00:
        put(c, CARD_BIG, bx, 1050, pop(t - 62.00, POP8) * bs)
        if t < 63.32:
            for k, (x, y) in enumerate(((170, 780), (910, 780), (170, 1330), (910, 1330))): put(c, A['spark'], x, y, 0.8 + 0.2 * math.sin(t * 8 + k))
    if t >= 63.80: put(c, A['vs'], 540, 1050, pop(t - 63.80))
    if t >= 63.96: put(c, CARDS['lakers'], 790, 1050, pop(t - 63.96, POP8))
    if t >= 64.36: put(c, K.text_sprite('LAKERS 2001', K.ANTON, 50, LAK), 790, 1270, pop(t - 64.36))
    if t >= 63.32: put(c, K.text_sprite('WARRIORS 2017', K.ANTON, 50, WARR), 290, 1270, pop(t - 63.32))
HAND = None; AVATAR = None
def s_outro(c, t, ts):
    global HAND, AVATAR
    if HAND is None:
        w = 190; im = Image.new('RGBA', (w * 2, int(w * 1.4) * 2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = 2 * w / 150; skin = (247, 200, 160)
        g.rounded_rectangle((40 * s, 0, 72 * s, 110 * s), int(16 * s), fill=skin, outline=INK, width=int(5 * s))
        g.rounded_rectangle((20 * s, 70 * s, 130 * s, 170 * s), int(30 * s), fill=skin, outline=INK, width=int(5 * s))
        g.rounded_rectangle((30 * s, 165 * s, 120 * s, 205 * s), int(8 * s), fill=(46, 111, 216), outline=INK, width=int(5 * s))
        HAND = im.resize((w, int(w * 1.4)), Image.LANCZOS)
        av = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); g = ImageDraw.Draw(av); g.ellipse((0, 0, 399, 399), fill=WARR); g.ellipse((22, 22, 378, 378), fill=(230, 236, 255))
        sp, gr, hc, hp = rig.figure(rig.pose('stand'), L('curry', eyes='half', mouth='smirk'), 0.7)
        hd = sp.crop((int(hc[0] - 120), int(hc[1] - 110), int(hc[0] + 120), int(hc[1] + 170)))
        m = Image.new('L', (400, 400), 0); ImageDraw.Draw(m).ellipse((22, 22, 378, 378), fill=255)
        lay = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); lay.alpha_composite(hd, (80, 70)); av.paste(lay, (0, 0), Image.composite(lay.getchannel('A'), Image.new('L', (400, 400), 0), m)); AVATAR = av
    put(c, AVATAR, 540, 760, pop(t - ts, POP8))
    t_tap = ts + 0.42; on = t >= t_tap
    b = K.pill('FOLLOWING', (255, 122, 47), 70) if on else K.pill('FOLLOW', RED, 70)
    put(c, b, 540, 1050, pop(t - ts - 0.05) * (0.93 if t_tap <= t < t_tap + 0.07 else 1.0))
    if t >= ts + 0.12:
        f = min(1, (t - ts - 0.12) * FPS / 6); put(c, HAND, 1250 - 560 * (1 - (1 - f) ** 3), 1230 + (18 if t_tap - 0.05 <= t < t_tap + 0.08 else 0))
    if on: put(c, CARDS['lakers'], 480, 1520, 0.62 * pop(t - t_tap - 0.12, POP8)); put(c, K.pill('PART 3', RED, 40), 590, 1410, pop(t - t_tap - 0.2))

SHOTS = [(0.0, 'title', s_title), (3.04, 'name', s_name), (4.56, 'cal', s_earlier), (5.40, 'g24', s_24), (7.56, 'n73', s_73),
         (9.12, 'bars', s_bars), (10.84, 'gsw1', s_reached), (11.92, 'ser16', s_series16), (13.84, 'nob', s_nobody),
         (16.56, 'laugh', s_laughed), (17.72, 'what', s_what), (18.64, 'okc', s_thunder), (22.16, 'gsw2', s_took),
         (23.24, 'gsw2', s_squad), (26.84, 'gsw2', s_unfair), (27.72, 'n67', s_67), (28.80, 'mad', s_mad), (29.88, 'stands', s_playoffs),
         (30.56, 'sweeps', s_sweeps), (36.84, 'g12', s_12), (38.36, 'cavs', s_lebron), (41.40, 'fin17', s_fin17), (44.84, 'b15', s_15),
         (45.96, 'n15', s_nobody15), (49.80, 'kd30', s_durant30), (52.10, 'g5', s_41), (53.84, 'g16', s_16), (55.24, 'margin', s_margin),
         (58.56, 'mvp', s_mvp), (61.04, 'honest', s_honest), (61.80, 'cards', s_cards), (64.90, 'outro', s_outro)]
CAPS = [
    ('ONE@4.56 YEAR@4.76 EARLIER...@4.96', INK, None, None),
    ('THEY@5.40 STARTED@5.60 THE@5.96 SEASON@6.12', INK, '24@6.48 AND@7.04 0@7.20', RED),
    ('THEY@7.56 WON@7.68', INK, '73@7.96 GAMES@8.72', RED),
    ('MORE@9.12 THAN@9.32 THE@9.48', INK, '72-WIN@9.60 BULLS@10.48', BULLS),
    ('THEY@10.84 REACHED@11.00', INK, 'THE@11.28 FINALS@11.44', INK),
    ('UP@11.92 3@12.12 GAMES@12.32', INK, 'TO@12.68 1@12.84', RED),
    ('AND@13.04 THEY@13.20 BLEW@13.36 IT.@13.68', RED, None, None),
    ('NOBODY@13.84 HAD@14.36 EVER@14.52', INK, 'BLOWN@14.76 A@15.08 3-1@15.20 LEAD@15.64 IN@15.92 THE@16.00 FINALS@16.12', RED),
    ('THE@16.56 WHOLE@16.72 INTERNET@16.96', INK, 'LAUGHED@17.44', RED),
    ('SO@17.72 WHAT@17.92 DID@18.08 THEY@18.28 DO?@18.44', INK, None, None),
    ('A@18.64 FEW@18.76 WEEKS@19.00 EARLIER@19.28', INK, "KEVIN@19.68 DURANT'S@20.00 THUNDER@20.44", OKC),
    ('HAD@20.84 THEM@21.00 DOWN@21.20', INK, '3-1@21.44 TOO@21.96', RED),
    ('SO@22.16 THEY@22.32 TOOK@22.48', INK, 'DURANT@22.72', WARR),
    ('CURRY.@23.24 KLAY.@23.76 DRAYMOND.@24.20 DURANT.@24.88', WARR, None, None),
    ('4@25.32 SUPERSTARS.@25.56', INK, 'ONE@26.32 TEAM.@26.56', RED),
    ("IT@26.84 WASN'T@27.04 FAIR.@27.36", RED, None, None),
    ('67@27.72 WINS@28.48', INK, None, None),
    ("HERE'S@28.80 WHERE@29.08 IT@29.24 GETS@29.36 MAD@29.64", INK, None, None),
    ('THE@29.88 PLAYOFFS@30.04', INK, None, None),
    ('PORTLAND.@30.56', POR, 'SWEPT@31.16', RED),
    ('UTAH.@31.68', UTA, 'SWEPT@32.24', RED),
    ('SAN@32.72 ANTONIO@32.96 WENT@33.56 UP@33.76', INK, 'BY@33.92 25@34.08 POINTS@34.76 IN@35.04 GAME@35.20 1@35.52', RED),
    ('AND@35.80 STILL@35.96 GOT@36.24', INK, 'SWEPT@36.48', RED),
    ('12@36.84 WINS.@37.16', INK, '0@37.52 LOSSES@37.96', RED),
    ('THEN@38.36 THE@38.56 FINALS.@38.68', INK, 'LEBRON@39.20 AGAIN@39.60', CAVS),
    ('THE@39.92 TEAM@40.12 THAT@40.32', INK, 'BEAT@40.48 THEM@40.72 LAST@40.88 YEAR@41.12', RED),
    ('GAME@41.40 1.@41.72', INK, 'WIN@42.08', GREEN),
    ('GAME@42.52 2.@42.92', INK, 'WIN@43.28', GREEN),
    ('GAME@43.68 3.@44.12', INK, 'WIN@44.48', GREEN),
    ('15@44.84 IN@45.40 A@45.56 ROW@45.68', INK, None, None),
    ('NO@45.96 TEAM@46.16 IN@46.40', INK, 'AMERICAN@46.56 SPORTS@47.12', RED),
    ('HAD@47.48 EVER@47.64 STARTED@47.92', INK, 'THE@48.28 PLAYOFFS@48.44 15-0@48.88', RED),
    ('DURANT@49.80 SCORED@50.04 30@50.52', WARR, 'IN@50.92 EVERY@51.12 SINGLE@51.36 GAME@51.76', RED),
    ('GAME@52.10 5.@52.40', INK, '41@52.80 POINTS@53.44', RED),
    ('16@53.84 WINS.@54.36', INK, '1@54.72 LOSS@54.96', RED),
    ('THEY@55.24 WON@55.44 EVERY@55.64 PLAYOFF@55.92 GAME@56.32', INK, 'BY@56.56 MORE@56.76 THAN@56.96 13@57.12 POINTS@57.60 ON@57.92 AVERAGE@58.08', RED),
    ('DURANT:@58.56 FINALS@58.96 MVP.@59.48', WARR, 'EVERY@60.00 SINGLE@60.32 VOTE@60.72', RED),
    ('SO@61.04 BE@61.24 HONEST...@61.44', INK, None, None),
    ('WERE@61.80 WARRIORS@62.00 2017@62.44', WARR, None, None),
    ('SCARIER@63.32 THAN@63.80', INK, "SHAQ'S@63.96 LAKERS?@64.36", LAK),
    ('@64.90', None, None, None),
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
