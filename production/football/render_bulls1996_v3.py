"""Every Scariest Team In NBA Explained, Part 1: Bulls 1996 -- v3 (word-synced captions, continuous camera, dissolves, idle life).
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
END = 60.75
OFPS = int(os.environ.get('OFPS', FPS))   # output frame rate; animation curves stay in 30 fps units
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

# ------------------------------------------------------------------ shots  (c, t, ts)
def s_title(c, t, ts):
    # user's grid image exactly as supplied: no element animation (camera zoom is applied in frame_at)
    c.alpha_composite(TITLE, (0, (H - TITLE.height) // 2))
def s_name(c, t, ts):
    c.alpha_composite(NAMEC, (0, (H - NAMEC.height) // 2))
def s_didnt(c, t, ts):
    c.alpha_composite(BG['bulls'])
    sit = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=-6, y=0, x=0, tilt=-6)
    h = ch(c, 'kid', sit, 320, GROUND - 40, 0.95, t=t, t_in=4.48, anchor='hip', shadow=False, idle=False, face=dict(eyes='wide', mouth='o', brows='worried', gx=0.6))
    if h: stars_orbit(c, t, h)
    h2 = ch(c, 'jordan', rig.pose('hips'), 760, GROUND, 1.05, t=t, t_in=4.56, face=dict(eyes='half', mouth='smirk', gx=-1))
    if h2: ball_at(c, h2[0] + 150, GROUND - 40, sc=0.9)
def s_embarrassed(c, t, ts):
    c.alpha_composite(BG['bulls'])
    h = ch(c, 'kid', rig.pose('chest'), 540, 1700, 1.35, t=t, face=dict(eyes='squeeze', mouth='frown', brows='worried'))
    g = ImageDraw.Draw(c)
    for side in (-1, 1): g.ellipse((h[0] + side * 70 - 40, h[1] + 30, h[0] + side * 70 + 40, h[1] + 70), fill=(255, 120, 130, 150))
    sweat(c, t, h, 1.35, 1); sweat(c, t + 0.5, h, 1.35, -1)
    for k, (x, y) in enumerate(((150, 860), (330, 820), (760, 840), (930, 880))):
        if t > ts + 0.08 * k: put(c, K.text_sprite('HA', K.ANTON, 70, RED), x, y + 8 * math.sin(t * 12 + k), pop(t - ts - 0.08 * k))
def s_earlier(c, t, ts):
    if t >= 6.44: put(c, A['cal95'], 540, 1080, pop(t - 6.44, POP8))
    if t >= 6.92: put(c, K.tag('1 YEAR EARLIER', BLK, 48, angle=6), 700, 820, pop(t - 6.92))
def s_baseball(c, t, ts):
    c.alpha_composite(BG['floor'])
    dt = t - ts; x = 160 + 380 * ease_out(min(1, dt / 0.9))
    walking = dt < 0.9
    p = rig.run_pose(t * 12, 0.45) if walking else rig.pose('stand')
    ch(c, 'jordan45', p, x, GROUND, 1.1, t=t, idle=not walking, face=dict(eyes='open', mouth='smile', gx=1))
    if t >= 7.84: put(c, K.tag('JORDAN', BULLS, 46), x + 10, GROUND - 860, pop(t - 7.84))
    if t < 8.80: put(c, A['bat'], x + 120, GROUND - 330, 1.0, rot=60)
    else:
        f = min(1, (t - 8.80) / 0.5); put(c, A['bat'], x + 120 + 500 * f, GROUND - 330 - 300 * math.sin(f * math.pi * 0.8), 1.0, rot=60 - 700 * f)
        ball_at(c, x + 150, GROUND - 240, sc=0.9 * pop(t - 8.85, POP8))
def s_45(c, t, ts):
    h = ch(c, 'jordan45', rig.pose('stand'), 540, 2120, 2.1, t=t, face=dict(eyes='open', mouth='line'))
    if t >= 9.96:
        g = ImageDraw.Draw(c); r = 170 * pop(t - 9.96, POP8) * (1 + 0.04 * math.sin((t - ts) * 9)); cy = h[1] + 405
        g.ellipse((540 - r, cy - r * 0.8, 540 + r, cy + r * 0.8), outline=(255, 210, 50), width=14)
def s_orlando(c, t, ts):
    if t >= 10.80: put(c, A['sb_orl'], 540, 820, pop(t - 10.80))
    knocked = t >= 11.32
    h = ch(c, 'jordan45', rig.pose('stand', lean=-8 if knocked else 0, tilt=-6 if knocked else 0), 540, GROUND + 80, 1.05, t=t,
           face=dict(eyes='squeeze' if knocked and t < 11.6 else 'open', mouth='frown', brows='worried', gy=0.6))
    if knocked and t < 11.62: put(c, A['impact'], h[0] - 120, h[1] + 20, 0.6 * pop(t - 11.32, POP8))
    if t >= 11.72: put(c, K.stamp('OUT', 130), 820, 1180, stamp_pop(t - 11.72))
def s_steal(c, t, ts):
    c.alpha_composite(BG['magic'])
    ts_ = 12.68; dt = t - ts; jx = 330; stolen = t >= ts_
    ch(c, 'jordan45', rig.pose('up') if stolen else rig.run_pose(t * 6, 0.25), jx, GROUND, 1.0, t=t, idle=stolen,
       face=dict(eyes='wide' if stolen else 'open', mouth='o' if stolen else 'line', brows='raised' if stolen else 'neutral', gx=1))
    ax = 900 - 330 * ease_out(min(1, dt / 0.75)) if not stolen else 570 + 260 * ease_out((t - ts_) / 0.6)
    ch(c, 'anderson', rig.run_pose(t * 21, 0.8) if t < ts_ + 0.6 else rig.pose('hips'), ax, GROUND, 1.0, t=t, idle=t >= ts_ + 0.6,
       facing=-1 if not stolen else 1, face=dict(eyes='half', mouth='smirk', gx=-1 if not stolen else 1), tagtxt='ANDERSON', tag_t=12.16, tagcol=MAGIC)
    bx = (jx + 110) if not stolen else (ax + 110)
    ball_at(c, bx, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
def s_said(c, t, ts):
    ch(c, 'anderson', rig.pose('hips'), 360, GROUND + 40, 1.3, t=t, face=dict(eyes='half', mouth='smirk' if t < 13.88 else 'laugh', gx=1))
    bubble(c, t, 720, 860, 13.88)
def s_mistake(c, t, ts):
    h = ch(c, 'jordan45', rig.pose('stand'), 540, 2400, 2.2, t=t, face=dict(eyes='half', mouth='line', brows='angry'))
    if t >= 15.88: put(c, A['anger'], h[0] + 190, h[1] - 170, pop(t - 15.88, POP8) * (1 + 0.08 * math.sin(t * 14)))
def s_gym(c, t, ts):
    c.alpha_composite(BG['floor'])
    if t >= 17.12:  # dome rises out of the floor on "gym"
        f = ease_out((t - 17.12) / 0.35); g_ = A['gym']; cut = g_.crop((0, 0, g_.width, max(1, int(g_.height * f))))
        c.alpha_composite(cut, (540 - g_.width // 2 + 120, int(1480 - g_.height * f)))
    ch(c, 'jordan', rig.pose('hips'), 220, GROUND, 0.95, t=t, t_in=16.36, face=dict(eyes='half', mouth='smirk', gx=1))
    if t >= 17.60: put(c, A['clap'], 830, 820, pop(t - 17.60, POP8), rot=8 * math.sin(min(1, (t - 17.6) * 4) * math.pi))
    if t >= 17.96:
        for k, (x, y) in enumerate(((480, 900), (980, 1090), (640, 760))): put(c, A['spark'], x, y, pop(t - 17.96 - 0.05 * k))
def s_trained(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'jordan', rig.run_pose(t * 24), 540, GROUND, 1.15, t=t, idle=False, face=dict(eyes='squeeze' if t > 19.28 else 'open', mouth='teeth', brows='angry', gx=1))
    puffs(c, t, h, 1.15); sweat(c, t, h, 1.15, 1)
    if t >= 19.28: sweat(c, t + 0.5, h, 1.15, -1)
    g = ImageDraw.Draw(c)
    for k in range(4):
        y = 1080 + k * 90; x0 = 160 - ((t * 900 + k * 130) % 260); g.line((x0, y, x0 + 160, y), fill=(200, 200, 205), width=8)
def s_bulls_arena(c, t, ts):
    """one continuous scene 19.72-26.48: Rodman arrives, rebounds, trio, all-defensive"""
    c.alpha_composite(BG['bulls'])
    if t < 21.44:  # Jordan waits, Rodman lands on his name
        ch(c, 'jordan', rig.pose('hips'), 300, GROUND, 0.95, t=t, face=dict(eyes='half', mouth='smirk', gx=1))
        ch(c, 'rodman', rig.pose('stand'), 760, GROUND, 1.05, t=t, t_in=20.68, face=dict(mouth='laugh', brows='angry', gx=-0.5), tagtxt='RODMAN', tag_t=21.04)
    elif t < 22.88:  # rebound
        put(c, A['hoop'], 540, 1000)
        dt = t - 21.84; jumping = 0 <= dt < 0.55
        jump = math.sin(min(1, dt / 0.55) * math.pi) * 260 if jumping else 0
        p = rig.pose('up', y=-jump, th=(-12, 18), kb=(30, 50)) if jumping else (rig.pose('up') if dt >= 0.55 else rig.pose('chest'))
        h = ch(c, 'rodman', p, 540, GROUND, 1.0, t=t, idle=not jumping, face=dict(mouth='teeth' if jumping else 'laugh', brows='angry', gy=-1 if dt < 0.55 else 0))
        if dt >= 0: ball_at(c, h[0], h[1] - 210, sc=0.9)
        else: ball_at(c, 470 + 60 * math.sin(t * 6), 1020 - 80 * (t - 21.44), sc=0.9)
        if t >= 22.44: put(c, A['crown'], h[0] - 10, h[1] - 300, pop(t - 22.44, POP8))
    else:  # trio + all-defensive badges
        for k, (n, x, tin, f) in enumerate((('jordan', 240, 22.88, dict(eyes='half', mouth='smirk')), ('pippen', 540, 23.36, dict(brows='angry')),
                                            ('rodman', 840, 23.88, dict(mouth='laugh', brows='angry')))):
            h = ch(c, n, rig.pose('chest'), x, GROUND, 0.95, t=t, t_in=tin, face=f, tagtxt=n.upper() if t < 24.48 else None)
            if h and t >= 25.20 + 0.12 * k: put(c, A['badge'], x, h[1] - 250, pop(t - 25.20 - 0.12 * k, POP8))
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
def s_41(c, t, ts):
    w, l = tiles_grid(c, t, 27.08, 44, {12, 27, 43}, 0.85, 8, 100, 1000)
    if t >= 27.08: put(c, K.text_sprite(f'{w}-{l}', K.ANTON, 200, INK), 540, 1460)
def s_18(c, t, ts):
    n = 0
    for i in range(18):
        x = 540 + ((i % 9) - 4) * 108; y = 960 + (i // 9) * 130; tf = 28.16 + 0.75 * i / 18
        if t >= tf: put(c, A['ball'], x, y, pop(t - tf)); n += 1
        else: ImageDraw.Draw(c).ellipse((x - 40, y - 40, x + 40, y + 40), outline=(215, 215, 215), width=4)
    put(c, K.text_sprite(str(n), K.ANTON, 260, RED), 540, 1400)
def s_january(c, t, ts):
    put(c, A['cal_jan'], 540, 1100, pop(t - 29.44))
    x0, y0 = 540 - 3 * 86, 990
    for i in range(14):
        tf = 30.00 + 0.45 * i / 14; x = x0 + (i % 7) * 86; y = y0 + (i // 7) * 110
        if t >= tf: put(c, A['ball_s'], x, y, pop(t - tf))
    if t >= 30.64: put(c, K.text_sprite('14-0', K.ANTON, 170, RED, stroke=6, stroke_fill=WHITE), 540, 1300, pop(t - 30.64))
def s_home(c, t, ts):
    if t >= 31.12: put(c, K.tag('HOME GAMES', BLK, 48, angle=0), 540, 660, pop(t - 31.12))
    w, l = tiles_grid(c, t, 31.12, 41, {18, 35}, 0.9, 7, 104, 1080, loss_times={18: 31.60, 35: 31.92})
    if t >= 32.36: put(c, K.stamp('ALL SEASON', 110), 540, 1110, stamp_pop(t - 32.36))
def s_72(c, t, ts): count(c, t, 33.04, 0.7, 72, 1050, GOLD, 440)
def s_bars(c, t, ts):
    g = ImageDraw.Draw(c); base = 1560; y70 = base - (70 - 40) * 22
    for k, (lab, val, col, t0) in enumerate((('LAKERS \'72', 69, (150, 150, 160), 34.16), ('BULLS \'96', 72, BULLS, 34.68))):
        x = 360 + k * 360; f = min(1, max(0, (t - t0) / 0.45)); hgt = (val - 40) * 22 * ease_out(f)
        if f > 0:
            g.rounded_rectangle((x - 100, base - hgt, x + 100, base), 14, fill=col, outline=INK, width=6)
            put(c, K.text_sprite(str(int(round(40 + (val - 40) * ease_out(f)))), K.ANTON, 110, INK), x, base - hgt - 80)
            put(c, K.text_sprite(lab, K.ANTON, 54, INK), x, base + 50)
    if t >= 35.40:
        f = pop(t - 35.40)
        for x in range(120, int(120 + 860 * min(1, (t - 35.40) / 0.2)), 40): g.line((x, y70, x + 22, y70), fill=RED, width=8)
        put(c, K.text_sprite('70', K.ANTON, 80, RED), 110, y70 - 55, f)
def s_mad(c, t, ts):
    put(c, A['mad_star'], 540, 1000, pop(t - ts, POP8)); put(c, A['mad_txt'], 540, 1000, pop(t - ts - 0.05, POP8))
STANDS = K.stands([BULLS, BLK, WHITE, BULLS])
def s_playoffs(c, t, ts):
    c.alpha_composite(STANDS)
    if t >= 37.12: put(c, A['trophy'], 540, 1180, pop(t - 37.12, POP8))
def s_orl_again(c, t, ts):
    c.alpha_composite(BG['magic'])
    if t < 38.60:
        for k, (n, x) in enumerate((('magic2', 260), ('anderson', 540), ('magic3', 820))):
            ch(c, n, rig.pose('chest'), x, GROUND, 0.95, t=t, t_in=37.64 + 0.07 * k, face=dict(brows='angry'))
    else:  # push in on Anderson on his name
        h = ch(c, 'anderson', rig.pose('chest'), 540, GROUND + 60, 1.25, t=t, face=dict(eyes='wide', mouth='line', brows='worried', gx=-0.6))
        sweat(c, t, h, 1.25, 1)
        if t >= 39.44: sweat(c, t + 0.4, h, 1.25, -1)
        put(c, K.tag('ANDERSON', MAGIC, 48), h[0] + 10, h[1] - 175, pop(t - 38.88))
def s_swept(c, t, ts):
    names = ('magic2', 'anderson', 'magic3', 'magic2')
    if t >= 40.24:
        f = min(1, (t - 40.24) / 0.55); bx = -200 + 1300 * ease_out(f); put(c, A['broom'], bx, 1330)
        for k, n in enumerate(names):
            x0 = 230 + k * 210; fk = max(0, min(1, (bx - x0 + 250) / 300))
            ch(c, n, rig.pose('up') if fk > 0 else rig.pose('stand'), x0 + 700 * fk, GROUND + 60 - 500 * fk, 0.55, t=t, idle=fk == 0,
               face=dict(eyes='squeeze' if fk > 0 else 'wide', mouth='o', brows='worried'), rot=-200 * fk, shadow=fk == 0)
    else:
        for k, n in enumerate(names): ch(c, n, rig.pose('stand'), 230 + k * 210, GROUND + 60, 0.55, t=t, t_in=39.92 + 0.05 * k, face=dict(eyes='wide', mouth='o', brows='worried'))
    for k in range(4):
        tf = 40.76 + 0.08 * k
        if t >= tf: put(c, tile(f'G{k + 1}', GREEN), 540 + (k - 1.5) * 190, 860, pop(t - tf, POP8))
    if t >= 41.04: put(c, K.stamp('SWEPT', 120), 540, 1080, stamp_pop(t - 41.04))
def s_lastgame(c, t, ts):
    c.alpha_composite(BG['magic'])
    if t >= 41.64: put(c, tile('G4', GREEN, 170), 540, 860, pop(t - 41.64, POP8))
    dt = t - 42.68
    if t >= 42.24:
        jumping = 0 <= dt < 0.5; jump = math.sin(dt / 0.5 * math.pi) * 200 if jumping else 0
        p = rig.pose('up', y=-jump, th=(-14, 14), kb=(30, 30)) if jumping else (rig.pose('hips') if dt >= 0.5 else rig.pose('chest'))
        h = ch(c, 'jordan', p, 540, GROUND, 1.0, t=t, t_in=42.24, idle=not jumping, face=dict(eyes='half', mouth='smirk'))
        if h and 0 <= dt < 0.45: ball_at(c, h[0] + 60, h[1] - 220, sc=0.9)
        elif h and dt >= 0.45: ball_at(c, h[0] + 60 + 900 * (dt - 0.45), h[1] - 220 - 600 * (dt - 0.45), sc=0.8)
def s_45pts(c, t, ts):
    count(c, t, 43.12, 0.3, 45, 1000, GOLD, 480)
    if t >= 43.44: put(c, K.text_sprite('POINTS', K.ANTON, 90, INK), 540, 1330, pop(t - 43.44))
def s_23(c, t, ts):
    h = ch(c, 'jordan', rig.pose('stand'), 540, 2120, 2.1, t=t, face=dict(eyes='half', mouth='smirk'))
    if t >= 44.44:
        g = ImageDraw.Draw(c); r = 170 * pop(t - 44.44, POP8) * (1 + 0.04 * math.sin(t * 9)); cy = h[1] + 405
        g.ellipse((540 - r, cy - r * 0.8, 540 + r, cy + r * 0.8), outline=(255, 210, 50), width=14)
def s_finals(c, t, ts):
    c.alpha_composite(BG['sonics'])
    ch(c, 'jordan', rig.pose('hips'), 260, GROUND, 1.0, t=t, t_in=45.12, face=dict(eyes='half', mouth='smirk', gx=1))
    if t >= 45.88:
        put(c, A['vs'], 540, 1180, pop(t - 45.88))
        ch(c, 'payton', rig.pose('chest'), 800, GROUND, 1.0, t=t, t_in=45.88, face=dict(brows='angry', gx=-1), tagtxt='SEATTLE', tagcol=SONICS)
def s_series(c, t, ts):
    res = [('G1', GREEN, 47.00), ('G2', GREEN, 47.20), ('G3', GREEN, 47.60), ('G4', RED, 47.84), ('G5', RED, 48.04), ('G6', GREEN, 48.84)]
    for k, (lab, col, tf) in enumerate(res):
        if t >= tf: put(c, tile(lab, col, 140), 540 + (k - 2.5) * 160, 980, pop(t - tf, POP8))
    if t >= 48.84: put(c, K.tag('HOME', BLK, 50), 540 + 2.5 * 160, 840, pop(t - 48.84))
    if t >= 48.68: ch(c, 'jordan', rig.pose('up'), 540, GROUND + 60, 0.6, t=t, t_in=48.68, face=dict(eyes='happy', mouth='laugh'))
def s_mvps(c, t, ts):
    c.alpha_composite(BG['bulls'])
    ch(c, 'jordan', rig.pose('up'), 540, GROUND, 1.0, t=t, face=dict(eyes='happy', mouth='laugh'), tagtxt='JORDAN', tag_t=49.12)
    for k, (tf, x, y) in enumerate(((49.84, 190, 960), (50.88, 540, 760), (51.96, 890, 960))):
        if t >= tf: put(c, A['mvp'][k], x, y, pop(t - tf, POP8))
LOSS_RS = {7, 16, 27, 33, 41, 50, 58, 64, 71, 79}; LOSS_PO = {87, 93, 98}
def s_100(c, t, ts):
    wins = 0
    for i in range(100):
        tf = 52.48 + 1.25 * i / 82 if i < 82 else 53.84 + 0.55 * (i - 82) / 18
        x = 540 + ((i % 10) - 4.5) * 76; y = 700 + (i // 10) * 76
        if t >= tf:
            lost = i in LOSS_RS or i in LOSS_PO
            put(c, small_tile(RED if lost else (GREEN if i < 82 else (255, 190, 40)), 62), x, y, pop(t - tf)); wins += 0 if lost else 1
        else: ImageDraw.Draw(c).rounded_rectangle((x - 31, y - 31, x + 31, y + 31), 10, outline=(215, 215, 215), width=3)
    if t >= 53.0: put(c, K.tag('PLAYOFFS', (200, 140, 20), 44, angle=0), 540, 1420, pop(t - 53.0))
    if t >= 53.84: put(c, K.text_sprite(f'{max(72, wins)}', K.ANTON, 220, GREEN, stroke=6, stroke_fill=INK), 540, 1610, pop(t - 53.84))
def s_honest(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'jordan', rig.pose('hips'), 540, GROUND, 1.1, t=t, face=dict(eyes='half', mouth='smirk', gx=0.5))
    if t >= 55.76: put(c, K.text_sprite('?', K.ANTON, 260, RED, stroke=8), h[0] + 230, h[1] - 180, pop(t - 55.76, POP8) * (1 + 0.05 * math.sin(t * 8)))
def s_cards(c, t, ts):
    sc_ = 1.0
    if t < 57.76: bx, bs = 540, 1.0
    else: f = ease_out((t - 57.76) / 0.35); bx, bs = 540 - 250 * f, 1.0 - 0.36 * f
    if t >= 56.36:
        put(c, CARD_BIG, bx, 1050, pop(t - 56.36, POP8) * bs)
        if t < 57.76:
            for k, (x, y) in enumerate(((170, 780), (910, 780), (170, 1330), (910, 1330))): put(c, A['spark'], x, y, 0.8 + 0.2 * math.sin(t * 8 + k))
    if t >= 58.12: put(c, A['vs'], 540, 1050, pop(t - 58.12))
    if t >= 58.32: put(c, CARDS['warriors'], 790, 1050, pop(t - 58.32, POP8))
    if t >= 58.72: put(c, K.text_sprite('WARRIORS 2017', K.ANTON, 50, WARR), 790, 1270, pop(t - 58.72))
    if t >= 57.76: put(c, K.text_sprite('BULLS 1996', K.ANTON, 50, BULLS), 290, 1270, pop(t - 57.76))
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

A['cal_jan'] = K.calendar('JAN', '', 700)
# (start, group, drawer). Same group = same location: camera keeps pushing, no transition.
SHOTS = [(0.0, 'title', s_title), (2.88, 'name', s_name), (4.48, 'court', s_didnt), (5.52, 'court', s_embarrassed), (6.24, 'cal', s_earlier),
         (7.40, 'floor', s_baseball), (9.32, 'close45', s_45), (10.56, 'white', s_orlando), (11.92, 'magic', s_steal), (13.36, 'magic', s_said),
         (15.60, 'mistake', s_mistake), (16.36, 'floor2', s_gym), (18.48, 'floor2', s_trained), (19.72, 'arena', s_bulls_arena),
         (26.48, 'stats', s_41), (28.16, 'stats', s_18), (29.44, 'jan', s_january), (30.92, 'home', s_home), (33.04, 'num', s_72),
         (34.16, 'bars', s_bars), (35.84, 'mad', s_mad), (36.96, 'stands', s_playoffs), (37.64, 'magic2', s_orl_again), (39.72, 'sweep', s_swept),
         (41.36, 'magic3', s_lastgame), (43.12, 'num2', s_45pts), (43.76, 'close23', s_23), (45.12, 'sonics', s_finals), (46.48, 'series', s_series),
         (49.12, 'mvp', s_mvps), (52.48, 'grid', s_100), (55.40, 'honest', s_honest), (56.16, 'cards', s_cards), (59.72, 'outro', s_outro)]
# captions: words revealed exactly as spoken (text@time). Each chunk: headline spec, colour, pill spec, pill colour
CAPS = [
    ("THEY@4.48 DIDN'T@4.64 BEAT@4.92 YOU@5.20", INK, 'THEY@5.36 EMBARRASSED@5.52 YOU@6.08', RED),
    ('BUT@6.24 ONE@6.44 YEAR@6.64 EARLIER...@6.92', INK, None, None),
    ('MICHAEL@7.40 JORDAN@7.84', BULLS, 'CAME@8.28 BACK@8.48 FROM@8.64 BASEBALL@8.80', INK),
    ('WEARING@9.32 NUMBER@9.60 45@9.96', INK, None, None),
    ('AND@10.56 ORLANDO@10.80', MAGIC, 'KNOCKED@11.32 HIM@11.60 OUT@11.72', RED),
    ('NICK@11.92 ANDERSON@12.16', MAGIC, 'STOLE@12.68 THE@12.96 BALL@13.12', INK),
    ('AND@13.36 SAID...@13.56', INK, None, None),
    ('BIG@15.60 MISTAKE.@15.88', RED, None, None),
    ('JORDAN@16.36 BUILT@16.76 A@17.00 GYM@17.12', INK, 'ON@17.36 THE@17.48 SPACE@17.60 JAM@17.96 SET@18.20', INK),
    ('AND@18.48 TRAINED@18.64', INK, 'LIKE@19.00 A@19.16 MADMAN@19.28', RED),
    ('THEN@19.72 THE@19.92 BULLS@20.00 ADDED@20.32', INK, 'DENNIS@20.68 RODMAN@21.04', BULLS),
    ('THE@21.44 BEST@21.56 REBOUNDER@21.84', INK, 'ALIVE@22.44', RED),
    ('JORDAN.@22.88 PIPPEN.@23.36 RODMAN.@23.88', BULLS, None, None),
    ('ALL@24.48 THREE@24.68 ON@24.96 THE@25.08', INK, 'ALL-DEFENSIVE@25.20 FIRST@26.00 TEAM@26.24', INK),
    ('THEY@26.48 STARTED@26.68', INK, '41@27.08 AND@27.72 3@27.88', RED),
    ('18@28.16 WINS@28.60 IN@28.92 A@29.04 ROW@29.16', INK, None, None),
    ('JANUARY?@29.44', INK, '14@30.00 AND@30.48 0@30.64', RED),
    ('AT@30.92 HOME@31.12', INK, 'THEY@31.40 LOST@31.60 TWICE@31.92', RED),
    ('ALL@32.36 SEASON.@32.56', INK, None, None),
    ('72@33.04 WINS@33.80', INK, None, None),
    ('NOBODY@34.16 HAD@34.68 EVER@34.84', INK, 'WON@35.12 70@35.40', RED),
    ("HERE'S@35.84 WHERE@36.16 IT@36.32 GETS@36.44 MAD@36.68", INK, None, None),
    ('THE@36.96 PLAYOFFS@37.12', INK, None, None),
    ('ORLANDO@37.64 AGAIN.@38.24', MAGIC, None, None),
    ('NICK@38.60 ANDERSON@38.88 AGAIN.@39.44', MAGIC, None, None),
    ('THE@39.72 BULLS@39.92 SWEPT@40.24 THEM@40.60', INK, '4@40.76 -@40.90 0@41.04', RED),
    ('IN@41.36 THE@41.52 LAST@41.64 GAME@41.92', INK, 'JORDAN@42.24 SCORED...@42.68', BULLS),
    ('FORTY-FIVE.@43.12', BULLS, None, None),
    ('WEARING@43.76 NUMBER@44.12 23@44.44', INK, None, None),
    ('THE@45.12 FINALS.@45.28', INK, 'SEATTLE@45.88', SONICS),
    ('THE@46.48 BULLS@46.68 WIN@47.00', INK, 'THE@47.20 FIRST@47.36 THREE@47.60', RED),
    ('THEN@47.84 THEY@48.04 FINISH@48.20 IT@48.56', INK, 'AT@48.68 HOME@48.84', RED),
    ('JORDAN:@49.12 MVP.@49.84', BULLS, None, None),
    ('ALL-STAR@50.32 MVP.@50.88', BULLS, None, None),
    ('FINALS@51.44 MVP.@51.96', BULLS, None, None),
    ('COUNTING@52.48 THE@52.88 PLAYOFFS@53.00', INK, '87@53.84 OF@54.48 100@54.60 GAMES@55.04', RED),
    ('SO@55.40 BE@55.60 HONEST...@55.76', INK, None, None),
    ('WAS@56.16 BULLS@56.36 1996@56.72', BULLS, None, None),
    ('SCARIER@57.76 THAN@58.12', INK, 'WARRIORS@58.32 2017?@58.72', WARR),
    ('', None, None, None),
]
CAPS[-1] = ('@59.72', None, None, None)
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
