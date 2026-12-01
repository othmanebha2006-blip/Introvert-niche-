"""Every Scariest Team In NBA Explained, Part 1: Bulls 1996.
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
NF = int(END * FPS)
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

# ------------------------------------------------------------------ character helper
def land(dt):
    f = dt * FPS
    if f < 0: return None
    if f < 4: return (-170 * (1 - f / 4) ** 2, 1.0, 1.0)
    if f < 8: k = (f - 4) / 4; return (0, 1.07 - 0.07 * k, 0.9 + 0.1 * k)
    return (0, 1.0, 1.0)
SHADOW = rig.shadow(160)
def ch(c, name, p, x, gy, sc=1.0, facing=1, t=None, t_in=None, face=None, tagtxt=None, tag_t=None, tagcol=RED, shadow=True, anchor='ground', rot=0):
    look = L(name, **(face or {})); yo, sx, sy = 0, 1.0, 1.0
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
        put(c, K.tag(tagtxt, tagcol, 44, angle=-5), head[0] + 10, head[1] - rig.R * sc - 46, pop(t - (tag_t or t_in or 0)))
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
    v = int(round(target * min(1, max(0, (t - t0) / dur)))); put(c, K.text_sprite(str(v), K.ANTON, size, col), x, y, pop(t - t0))
def hold_ball(look_head, c, sc=1.0): pass

# ------------------------------------------------------------------ shots
def s_title(c, t, ts):
    c.alpha_composite(TITLE, (0, (H - TITLE.height) // 2))
    if t >= 2.32: put(c, K.pill('PART 1', RED, 48), 540, 548, pop(t - 2.32))
def s_name(c, t, ts):
    c.alpha_composite(NAMEC, (0, (H - NAMEC.height) // 2))
def s_didnt(c, t, ts):
    c.alpha_composite(BG['bulls'])
    sit = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=-6, y=0, x=0, tilt=-6)
    h = ch(c, 'kid', sit, 320, GROUND - 40, 0.95, anchor='hip', shadow=False, face=dict(eyes='wide', mouth='o', brows='worried', gx=0.6)); stars_orbit(c, t, h)
    h2 = ch(c, 'jordan', rig.pose('hips'), 760, GROUND, 1.05, t=t, t_in=ts, face=dict(eyes='half', mouth='smirk', gx=-1))
    if h2: ball_at(c, h2[0] + 150, GROUND - 40, sc=0.9)
def s_embarrassed(c, t, ts):
    c.alpha_composite(BG['bulls'])
    h = ch(c, 'kid', rig.pose('chest'), 540, 1700, 1.35, face=dict(eyes='squeeze', mouth='frown', brows='worried'))
    g = ImageDraw.Draw(c)
    for side in (-1, 1): g.ellipse((h[0] + side * 70 - 40, h[1] + 30, h[0] + side * 70 + 40, h[1] + 70), fill=(255, 120, 130, 150))
    sweat(c, t, h, 1.35, 1); sweat(c, t + 0.5, h, 1.35, -1)
    for k, (x, y) in enumerate(((150, 860), (330, 820), (760, 840), (930, 880))):
        if t > ts + 0.1 * k: put(c, K.text_sprite('HA', K.ANTON, 70, RED), x, y + 8 * math.sin(t * 12 + k), pop(t - ts - 0.1 * k))
def s_earlier(c, t, ts):
    put(c, A['cal95'], 540, 1080, pop(t - ts, POP8))
    if t >= 6.92: put(c, K.tag('1 YEAR EARLIER', BLK, 48, angle=6), 700, 820, pop(t - 6.92))
def s_baseball(c, t, ts):
    c.alpha_composite(BG['floor'])
    dt = t - ts; x = 160 + 380 * min(1, dt / 0.8)
    walking = dt < 0.8
    p = rig.run_pose(t * 12, 0.45) if walking else rig.pose('stand')
    h = ch(c, 'jordan45', p, x, GROUND, 1.1, face=dict(eyes='open', mouth='smile', gx=1))
    if t < 8.80: put(c, A['bat'], x + 120, GROUND - 330, 1.0, rot=60)
    else:
        f = min(1, (t - 8.80) / 0.5); put(c, A['bat'], x + 120 + 500 * f, GROUND - 330 - 300 * math.sin(f * math.pi * 0.8), 1.0, rot=60 - 700 * f)
        ball_at(c, x + 150, GROUND - 240, sc=0.9 * pop(t - 8.85, POP8))
    if t >= 8.28: put(c, K.tag('BASEBALL', (40, 80, 160), 46, angle=-6), 320, 760, pop(t - 8.80))
def s_45(c, t, ts):
    h = ch(c, 'jordan45', rig.pose('stand'), 540, 2120, 2.1, face=dict(eyes='open', mouth='line'))
    pulse = 1 + 0.05 * math.sin((t - ts) * 9)
    if t >= 9.96:
        g = ImageDraw.Draw(c); r = 170 * pop(t - 9.96, POP8) * pulse; cy = h[1] + 405
        g.ellipse((540 - r, cy - r * 0.8, 540 + r, cy + r * 0.8), outline=(255, 210, 50), width=14)
def s_orlando(c, t, ts):
    put(c, A['sb_orl'], 540, 820, pop(t - ts))
    h = ch(c, 'jordan45', rig.pose('stand'), 540, GROUND + 80, 1.05, face=dict(eyes='open', mouth='frown', brows='worried', gy=0.6))
    if t >= 11.32: put(c, K.stamp('OUT', 130), 820, 1180, stamp_pop(t - 11.32))
def s_steal(c, t, ts):
    c.alpha_composite(BG['magic'])
    ts_ = 12.68; dt = t - ts
    jx = 330
    jface = dict(eyes='wide' if t > ts_ else 'open', mouth='o' if t > ts_ else 'line', brows='raised' if t > ts_ else 'neutral', gx=1)
    ch(c, 'jordan45', rig.pose('stand') if t < ts_ else rig.pose('wide' if False else 'up'), jx, GROUND, 1.0, face=jface)
    ax = 900 - 330 * min(1, dt / 0.75) if t < ts_ + 0.1 else 570 + 260 * ease_out((t - ts_ - 0.1) / 0.6)
    ch(c, 'anderson', rig.run_pose(t * 21, 0.8) if t < ts_ + 0.7 else rig.pose('hips'), ax, GROUND, 1.0, facing=-1 if t < ts_ else 1,
       face=dict(eyes='half', mouth='smirk', gx=-1 if t < ts_ else 1))
    if t < ts_: ball_at(c, jx + 110, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
    else: ball_at(c, ax + 110, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
    if t >= ts_: put(c, K.tag('STOLEN', MAGIC, 46), 700, 980, pop(t - ts_ - 0.15))
def s_said(c, t, ts):
    h = ch(c, 'anderson', rig.pose('hips'), 360, GROUND + 40, 1.3, face=dict(eyes='half', mouth='smirk' if t < 13.88 else 'laugh', gx=1))
    if t >= 13.88: put(c, A['bubble'], 720, 860, pop(t - 13.88, POP8))
def s_mistake(c, t, ts):
    h = ch(c, 'jordan45', rig.pose('stand'), 540, 2400, 2.2, face=dict(eyes='half', mouth='line', brows='angry'))
    put(c, A['anger'], h[0] + 190, h[1] - 170, pop(t - ts - 0.15, POP8) * (1 + 0.08 * math.sin(t * 14)))
def s_gym(c, t, ts):
    c.alpha_composite(BG['floor'])
    put(c, A['gym'], 540, 1250, pop(t - ts, POP8))
    if t >= 17.60: put(c, A['clap'], 790, 860, pop(t - 17.60, POP8), rot=8 * math.sin(min(1, (t - 17.6) * 4) * math.pi))
    for k, (x, y) in enumerate(((240, 840), (420, 760), (980, 1040))):
        if t > 17.96: put(c, A['spark'], x, y, pop(t - 17.96 - 0.05 * k))
def s_trained(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'jordan', rig.run_pose(t * 24), 540, GROUND, 1.15, face=dict(eyes='squeeze' if t > 19.0 else 'open', mouth='teeth', brows='angry', gx=1))
    puffs(c, t, h, 1.15); sweat(c, t, h, 1.15, 1); sweat(c, t + 0.5, h, 1.15, -1)
    g = ImageDraw.Draw(c)
    for k in range(4):
        y = 1080 + k * 90; x0 = 160 - ((t * 900 + k * 130) % 260); g.line((x0, y, x0 + 160, y), fill=(200, 200, 205), width=8)
def s_rodman(c, t, ts):
    c.alpha_composite(BG['bulls'])
    ch(c, 'jordan', rig.pose('hips'), 240, GROUND, 0.9, face=dict(eyes='half', mouth='smirk', gx=1))
    ch(c, 'pippen', rig.pose('chest'), 480, GROUND, 0.9, face=dict(brows='neutral', gx=1))
    ch(c, 'rodman', rig.pose('stand'), 790, GROUND, 1.05, t=t, t_in=20.68, face=dict(mouth='laugh', brows='angry', gx=-0.5), tagtxt='RODMAN')
def s_rebound(c, t, ts):
    c.alpha_composite(BG['bulls'])
    put(c, A['hoop'], 540, 1000)
    dt = t - ts; jump = math.sin(min(1, dt / 0.55) * math.pi) * 260 if dt < 0.55 else 0
    up = rig.pose('up', y=-jump, th=(-12, 18), kb=(30, 50)) if dt < 0.55 else rig.pose('up')
    h = ch(c, 'rodman', up, 540, GROUND, 1.0, face=dict(mouth='teeth' if dt < 0.55 else 'laugh', brows='angry', gy=-1 if dt < 0.55 else 0))
    if h: ball_at(c, h[0], h[1] - 210, sc=0.9)
    if t >= 22.44: put(c, A['crown'], h[0] - 10, h[1] - 300, pop(t - 22.44, POP8))
def s_trio(c, t, ts):
    c.alpha_composite(BG['bulls'])
    ch(c, 'jordan', rig.pose('hips'), 240, GROUND, 0.95, t=t, t_in=22.88, face=dict(eyes='half', mouth='smirk'), tagtxt='JORDAN')
    ch(c, 'pippen', rig.pose('chest'), 540, GROUND, 0.95, t=t, t_in=23.36, face=dict(brows='angry'), tagtxt='PIPPEN')
    ch(c, 'rodman', rig.pose('stand'), 840, GROUND, 0.95, t=t, t_in=23.88, face=dict(mouth='laugh', brows='angry'), tagtxt='RODMAN')
def s_alldef(c, t, ts):
    c.alpha_composite(BG['bulls'])
    for k, (n, x, f) in enumerate((('jordan', 240, dict(eyes='half', mouth='smirk')), ('pippen', 540, dict(brows='angry')), ('rodman', 840, dict(mouth='laugh', brows='angry')))):
        h = ch(c, n, rig.pose('chest'), x, GROUND, 0.95, face=f)
        if t >= 25.40 + 0.12 * k: put(c, A['badge'], x, h[1] - 250, pop(t - 25.40 - 0.12 * k, POP8))
def tiles_grid(c, t, t0, n, losses, dur, cols, gap, ycen, w=82):
    rows = math.ceil(n / cols); x0 = 540 - (cols - 1) * gap / 2; y0 = ycen - (rows - 1) * gap / 2
    for i in range(n):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap; tf = t0 + dur * i / n
        if t < tf: ImageDraw.Draw(c).rounded_rectangle((x - w / 2, y - w / 2, x + w / 2, y + w / 2), 12, outline=(205, 205, 205), width=4)
        else: put(c, small_tile(RED if i in losses else GREEN, w), x, y, pop(t - tf))
def s_41(c, t, ts):
    tiles_grid(c, t, ts + 0.1, 44, {9, 20, 33}, 1.2, 8, 100, 1000)
    w = sum(1 for i in range(44) if t >= ts + 0.1 + 1.2 * i / 44 and i not in (9, 20, 33)); l = sum(1 for i in (9, 20, 33) if t >= ts + 0.1 + 1.2 * i / 44)
    put(c, K.text_sprite(f'{w}-{l}', K.ANTON, 200, INK), 540, 1460)
def s_18(c, t, ts):
    for i in range(18):
        x = 540 + ((i % 9) - 4) * 108; y = 960 + (i // 9) * 130; tf = ts + 0.1 + 0.8 * i / 18
        if t >= tf: put(c, A['ball'], x, y, pop(t - tf))
        else: ImageDraw.Draw(c).ellipse((x - 40, y - 40, x + 40, y + 40), outline=(205, 205, 205), width=4)
    count(c, t, ts + 0.1, 0.8, 18, 1400, RED, 260)
def s_january(c, t, ts):
    cal = K.calendar('JAN', '', 700); put(c, cal, 540, 1100, pop(t - ts))
    x0, y0 = 540 - 3 * 86, 990
    for i in range(14):
        tf = 30.00 + 0.7 * i / 14; x = x0 + (i % 7) * 86; y = y0 + (i // 7) * 110
        if t >= tf: put(c, A['ball_s'], x, y, pop(t - tf))
    if t >= 30.64: put(c, K.text_sprite('14-0', K.ANTON, 170, RED, stroke=6, stroke_fill=WHITE), 540, 1300, pop(t - 30.64))
def s_home(c, t, ts):
    put(c, K.tag('HOME GAMES', BLK, 48, angle=0), 540, 660, pop(t - ts))
    tiles_grid(c, t, ts + 0.1, 41, {17, 33}, 1.0, 7, 104, 1080)
    if t >= 32.36: put(c, K.stamp('ALL SEASON', 110), 540, 1110, stamp_pop(t - 32.36))
def s_72(c, t, ts): count(c, t, ts + 0.05, 0.85, 72, 1050, GOLD, 440)
def s_bars(c, t, ts):
    g = ImageDraw.Draw(c); base = 1560
    for k, (lab, val, col, t0) in enumerate((('LAKERS \'72', 69, (150, 150, 160), ts + 0.1), ('BULLS \'96', 72, BULLS, ts + 0.35))):
        x = 360 + k * 360; f = min(1, max(0, (t - t0) / 0.5)); hgt = (val - 40) * 22 * ease_out(f)
        if f > 0:
            g.rounded_rectangle((x - 100, base - hgt, x + 100, base), 14, fill=col, outline=INK, width=6)
            put(c, K.text_sprite(str(int(round(40 + (val - 40) * ease_out(f)))), K.ANTON, 110, INK), x, base - hgt - 80)
            put(c, K.text_sprite(lab, K.ANTON, 54, INK), x, base + 50)
    y70 = base - (70 - 40) * 22
    for x in range(120, 980, 40): g.line((x, y70, x + 22, y70), fill=RED, width=7)
    put(c, K.text_sprite('70', K.ANTON, 70, RED), 120, y70 - 50)
    if t >= 35.12: put(c, K.tag('NEVER WON 70', RED, 50), 380, y70 - 190, pop(t - 35.12))
def s_mad(c, t, ts):
    put(c, A['mad_star'], 540, 1000, pop(t - ts, POP8)); put(c, A['mad_txt'], 540, 1000, pop(t - ts - 0.05, POP8))
def s_playoffs(c, t, ts):
    c.alpha_composite(K.stands([BULLS, BLK, WHITE, BULLS]))
    put(c, A['trophy'], 540, 1180, pop(t - ts, POP8))
def s_orl_again(c, t, ts):
    c.alpha_composite(BG['magic'])
    for k, (n, x) in enumerate((('magic2', 260), ('anderson', 540), ('magic3', 820))):
        ch(c, n, rig.pose('chest'), x, GROUND, 0.95, t=t, t_in=ts + 0.08 * k, face=dict(brows='angry'))
def s_and_again(c, t, ts):
    c.alpha_composite(BG['magic'])
    h = ch(c, 'anderson', rig.pose('chest'), 540, GROUND + 60, 1.25, face=dict(eyes='wide', mouth='line', brows='worried', gx=-0.6))
    sweat(c, t, h, 1.25, 1); sweat(c, t + 0.4, h, 1.25, -1)
    put(c, K.tag('ANDERSON', MAGIC, 48), h[0] + 10, h[1] - 175, pop(t - ts))
def s_swept(c, t, ts):
    for k in range(4):
        tf = ts + 0.15 + 0.18 * k; put(c, tile(f'G{k + 1}', GREEN), 540 + (k - 1.5) * 190, 900, pop(t - tf, POP8))
    if t >= 40.10:
        f = min(1, (t - 40.10) / 0.6); put(c, A['broom'], -200 + 1300 * f, 1330)
        for k, n in enumerate(('magic2', 'anderson', 'magic3', 'magic2')):
            x0 = 230 + k * 210; fk = max(0, min(1, (-200 + 1300 * f - x0 + 250) / 300))
            ch(c, n, rig.pose('up'), x0 + 700 * fk, GROUND + 60 - 500 * fk, 0.55, face=dict(eyes='squeeze', mouth='o'), rot=-200 * fk, shadow=fk == 0)
    else:
        for k, n in enumerate(('magic2', 'anderson', 'magic3', 'magic2')):
            ch(c, n, rig.pose('stand'), 230 + k * 210, GROUND + 60, 0.55, face=dict(eyes='wide', mouth='o', brows='worried'))
    if t >= 40.76: put(c, K.stamp('SWEPT', 120), 540, 1130, stamp_pop(t - 40.76))
def s_lastgame(c, t, ts):
    c.alpha_composite(BG['magic'])
    put(c, tile('G4', GREEN, 170), 540, 860, pop(t - ts, POP8))
    dt = t - 42.24
    if dt >= 0:
        jump = math.sin(min(1, dt / 0.5) * math.pi) * 200 if dt < 0.5 else 0
        h = ch(c, 'jordan', rig.pose('up', y=-jump, th=(-14, 14), kb=(30, 30)) if dt < 0.5 else rig.pose('hips'), 540, GROUND, 1.0, face=dict(eyes='half', mouth='smirk'))
        if dt < 0.45: ball_at(c, h[0] + 60, h[1] - 220, sc=0.9)
    else:
        ch(c, 'jordan', rig.pose('stand'), 540, GROUND, 1.0, face=dict(eyes='open', mouth='line'))
def s_45pts(c, t, ts):
    count(c, t, ts, 0.5, 45, 1000, GOLD, 480); put(c, K.text_sprite('POINTS', K.ANTON, 90, INK), 540, 1330, pop(t - ts - 0.2))
def s_23(c, t, ts):
    h = ch(c, 'jordan', rig.pose('stand'), 540, 2120, 2.1, face=dict(eyes='half', mouth='smirk'))
    g = ImageDraw.Draw(c); r = 170 * pop(t - 44.44, POP8) * (1 + 0.05 * math.sin(t * 9)); cy = h[1] + 405
    if t >= 44.44: g.ellipse((540 - r, cy - r * 0.8, 540 + r, cy + r * 0.8), outline=(255, 210, 50), width=14)
    if t >= 44.84: put(c, K.strike(K.tag('45', BLK, 60)), 250, 820, pop(t - 44.84))
def s_finals(c, t, ts):
    c.alpha_composite(BG['sonics'])
    ch(c, 'jordan', rig.pose('hips'), 260, GROUND, 1.0, face=dict(eyes='half', mouth='smirk', gx=1))
    put(c, A['vs'], 540, 1180, pop(t - 45.88))
    if t >= 45.88:
        ch(c, 'payton', rig.pose('chest'), 800, GROUND, 1.0, t=t, t_in=45.88, face=dict(brows='angry', gx=-1), tagtxt='SEATTLE', tagcol=SONICS)
def s_series(c, t, ts):
    res = [('G1', GREEN, 47.36), ('G2', GREEN, 47.46), ('G3', GREEN, 47.60), ('G4', RED, 48.05), ('G5', RED, 48.25), ('G6', GREEN, 48.84)]
    for k, (lab, col, tf) in enumerate(res):
        if t >= tf: put(c, tile(lab, col, 140), 540 + (k - 2.5) * 160, 940, pop(t - tf, POP8))
    if t >= 48.84:
        put(c, K.tag('HOME', BLK, 50), 540 + 2.5 * 160, 800, pop(t - 48.84))
        put(c, A['trophy'], 540, 1380, pop(t - 48.95, POP8))
def s_mvps(c, t, ts):
    c.alpha_composite(BG['bulls'])
    ch(c, 'jordan', rig.pose('up'), 540, GROUND, 1.0, face=dict(eyes='happy', mouth='laugh'))
    for k, (tf, x, y) in enumerate(((49.84, 190, 960), (50.88, 540, 760), (51.96, 890, 960))):
        if t >= tf: put(c, A['mvp'][k], x, y, pop(t - tf, POP8))
def s_100(c, t, ts):
    n = 0; losses = {8, 19, 27, 38, 44, 52, 61, 66, 73, 81, 88, 93, 97}
    for i in range(100):
        tf = 53.84 + 1.1 * i / 100; x = 540 + ((i % 10) - 4.5) * 76; y = 700 + (i // 10) * 76
        if t >= tf:
            put(c, small_tile(RED if i in losses else GREEN, 62), x, y, pop(t - tf)); n += 0 if i in losses else 1
        else: ImageDraw.Draw(c).rounded_rectangle((x - 31, y - 31, x + 31, y + 31), 10, outline=(210, 210, 210), width=3)
    put(c, K.text_sprite(f'{n}', K.ANTON, 220, GREEN, stroke=6, stroke_fill=INK), 540, 1560)
def s_honest(c, t, ts):
    c.alpha_composite(BG['floor'])
    ch(c, 'jordan', rig.pose('hips'), 280, GROUND, 1.0, face=dict(eyes='half', mouth='smirk', gx=1))
    put(c, A['vs'], 540, 1180, pop(t - ts - 0.1))
    ch(c, 'curry', rig.pose('chest'), 800, GROUND, 1.0, t=t, t_in=ts + 0.15, face=dict(mouth='smile', gx=-1))
def s_card(c, t, ts):
    put(c, CARD_BIG, 540, 1050, pop(t - ts, POP8))
    for k, (x, y) in enumerate(((170, 780), (910, 780), (170, 1330), (910, 1330))): put(c, A['spark'], x, y, 0.8 + 0.2 * math.sin(t * 8 + k))
def s_vs(c, t, ts):
    put(c, CARDS['bulls'], 290, 1050, pop(t - ts)); put(c, K.text_sprite('BULLS 1996', K.ANTON, 50, BULLS), 290, 1270, pop(t - ts))
    if t >= 58.32:
        put(c, A['vs'], 540, 1050, pop(t - 58.32)); put(c, CARDS['warriors'], 790, 1050, pop(t - 58.40)); put(c, K.text_sprite('WARRIORS 2017', K.ANTON, 50, WARR), 790, 1270, pop(t - 58.40))
HAND = None
def s_outro(c, t, ts):
    global HAND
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
    lay = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); lay.alpha_composite(hd, (80, 70)); av.paste(lay, (0, 0), Image.composite(lay.getchannel('A'), Image.new('L', (400, 400), 0), m))
    put(c, av, 540, 760, pop(t - ts, POP8))
    t_tap = ts + 0.42; on = t >= t_tap
    b = K.pill('FOLLOWING', (255, 122, 47), 70) if on else K.pill('FOLLOW', RED, 70)
    put(c, b, 540, 1050, pop(t - ts - 0.05) * (0.93 if t_tap <= t < t_tap + 0.07 else 1.0))
    if t >= ts + 0.12:
        f = min(1, (t - ts - 0.12) * FPS / 5); put(c, HAND, 1250 - 560 * (1 - (1 - f) ** 3), 1230 + (18 if t_tap - 0.05 <= t < t_tap + 0.08 else 0))
    if on:
        put(c, CARDS['warriors'], 480, 1520, 0.62 * pop(t - t_tap - 0.12, POP8)); put(c, K.pill('PART 2', RED, 40), 590, 1410, pop(t - t_tap - 0.2))

SHOTS = [(0.0, s_title), (2.88, s_name), (4.48, s_didnt), (5.52, s_embarrassed), (6.24, s_earlier), (7.40, s_baseball), (9.32, s_45),
         (10.56, s_orlando), (11.92, s_steal), (13.36, s_said), (15.60, s_mistake), (16.36, s_gym), (18.48, s_trained), (19.72, s_rodman),
         (21.44, s_rebound), (22.88, s_trio), (24.48, s_alldef), (26.48, s_41), (28.16, s_18), (29.44, s_january), (30.92, s_home),
         (33.04, s_72), (34.16, s_bars), (35.84, s_mad), (36.96, s_playoffs), (37.64, s_orl_again), (38.60, s_and_again), (39.72, s_swept),
         (41.36, s_lastgame), (43.12, s_45pts), (43.76, s_23), (45.12, s_finals), (46.48, s_series), (49.12, s_mvps), (52.48, s_100),
         (55.40, s_honest), (56.16, s_card), (57.76, s_vs), (59.72, s_outro)]
CAPS = [(4.48, "THEY DIDN'T BEAT YOU", INK, 'THEY EMBARRASSED YOU', 5.36, RED), (6.24, 'BUT ONE YEAR EARLIER...', INK, None, 0, None),
        (7.40, 'MICHAEL JORDAN', BULLS, 'CAME BACK FROM BASEBALL', 8.28, INK), (9.32, 'WEARING NUMBER 45', INK, None, 0, None),
        (10.56, 'AND ORLANDO', MAGIC, 'KNOCKED HIM OUT', 11.32, RED), (11.92, 'NICK ANDERSON', MAGIC, 'STOLE THE BALL', 12.68, INK),
        (13.36, 'AND SAID', INK, None, 0, None), (15.60, 'BIG MISTAKE.', RED, None, 0, None),
        (16.36, 'JORDAN BUILT A GYM', INK, 'ON THE SPACE JAM SET', 17.48, INK), (18.48, 'AND TRAINED', INK, 'LIKE A MADMAN', 19.00, RED),
        (19.72, 'THEN THE BULLS ADDED', INK, 'DENNIS RODMAN', 20.68, BULLS), (21.44, 'THE BEST REBOUNDER', INK, 'ALIVE', 22.44, RED),
        (22.88, 'JORDAN. PIPPEN. RODMAN.', BULLS, None, 0, None), (24.48, 'ALL THREE ON THE', INK, 'ALL-DEFENSIVE FIRST TEAM', 25.40, INK),
        (26.48, 'THEY STARTED', INK, '41 AND 3', 27.08, RED), (28.16, '18 WINS IN A ROW', INK, None, 0, None),
        (29.44, 'JANUARY?', INK, '14 AND 0', 30.00, RED), (30.92, 'AT HOME', INK, 'THEY LOST TWICE', 31.40, RED),
        (32.36, 'ALL SEASON.', INK, None, 0, None), (33.04, '72 WINS', INK, None, 0, None), (34.16, 'NOBODY HAD EVER', INK, 'WON 70', 35.12, RED),
        (35.84, "HERE'S WHERE IT GETS MAD", INK, None, 0, None), (36.96, 'THE PLAYOFFS', INK, None, 0, None),
        (37.64, 'ORLANDO AGAIN.', MAGIC, None, 0, None), (38.60, 'NICK ANDERSON AGAIN.', MAGIC, None, 0, None),
        (39.72, 'THE BULLS SWEPT THEM', INK, '4-0', 40.76, RED), (41.36, 'IN THE LAST GAME', INK, 'JORDAN SCORED...', 42.24, BULLS),
        (43.12, 'FORTY-FIVE.', BULLS, None, 0, None), (43.76, 'WEARING NUMBER 23', INK, None, 0, None),
        (45.12, 'THE FINALS.', INK, 'SEATTLE', 45.88, SONICS), (46.48, 'THE BULLS WIN', INK, 'THE FIRST THREE', 47.20, RED),
        (47.84, 'THEN THEY FINISH IT', INK, 'AT HOME', 48.68, RED), (49.12, 'JORDAN: MVP.', BULLS, None, 0, None),
        (50.32, 'ALL-STAR MVP.', BULLS, None, 0, None), (51.44, 'FINALS MVP.', BULLS, None, 0, None),
        (52.48, 'COUNTING THE PLAYOFFS', INK, '87 OF 100 GAMES', 53.84, RED), (55.40, 'SO BE HONEST...', INK, None, 0, None),
        (56.16, 'WAS BULLS 1996', BULLS, None, 0, None), (57.76, 'SCARIER THAN', INK, 'WARRIORS 2017?', 58.32, WARR), (59.72, None, None, None, 0, None)]
HLS = [((K.headline(c[1], c[2]) if c[1] else None), (K.pill(c[3], c[5], 62) if c[3] else None)) for c in CAPS]

def render(n):
    t = n / FPS
    si = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-6); ts = SHOTS[si][0]
    c = Image.new('RGBA', (W, H), WHITE); SHOTS[si][1](c, t, ts)
    if si == 1:  # name card pops over the fading title grid
        f = (t - ts) * FPS
        if f < 7:
            base = Image.new('RGBA', (W, H), WHITE); gh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s_title(gh, t, 0)
            gh.putalpha(gh.getchannel('A').point(lambda v: int(v * (1 - f / 7)))); base.alpha_composite(gh)
            sc = pop(t - ts, POP8); nc = c.resize((int(W * sc), int(H * sc)), Image.BICUBIC) if sc > 0.02 else None
            if nc: base.alpha_composite(nc, ((W - nc.width) // 2, (H - nc.height) // 2), (max(0, (nc.width - W) // 2), max(0, (nc.height - H) // 2)))
            c = base
    ci = [i for i, cp in enumerate(CAPS) if cp[0] <= t + 1e-6]
    if ci:
        i = ci[-1]; hl, pl = HLS[i]
        if hl is not None: put(c, hl, W / 2, 290, pop(t - CAPS[i][0]))
        if pl is not None and t >= CAPS[i][4]: put(c, pl, W / 2, 452, pop(t - CAPS[i][4]))
    return K.push_in(c, t - ts, 0.03 if si <= 1 else 0.05).tobytes()

if __name__ == '__main__':
    if len(sys.argv) > 5:
        times = [float(x) for x in sys.argv[5].split(',')]; w, h, cols = 216, 384, 8
        sheet = Image.new('RGB', (cols * w, ((len(times) + cols - 1) // cols) * (h + 16)), '#777'); d = ImageDraw.Draw(sheet)
        for k, tt in enumerate(times):
            im = Image.frombytes('RGB', (W, H), render(int(round(tt * FPS)))).resize((w, h), Image.LANCZOS)
            x, y = (k % cols) * w, (k // cols) * (h + 16); sheet.paste(im, (x, y + 16)); d.text((x + 3, y + 2), f'{tt:.2f}s', fill='white')
        sheet.save(sys.argv[6]); print('stills ok'); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, fr in enumerate(pool.imap(render, range(NF), chunksize=3)):
            ff.stdin.write(fr)
            if k % 300 == 0: print(k, flush=True)
    ff.stdin.close(); ff.wait(); print('done')
