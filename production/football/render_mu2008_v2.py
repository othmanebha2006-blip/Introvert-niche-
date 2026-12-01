"""Ep3 Man United 2008, v2 (first 31.7 s preview), rebuilt from the reference analysis:
rigged characters with joint animation, a visual metaphor per line, 2-3 word headline + pill
chunking, in-sentence cuts, mini-people crowd strip, ground line at 77% height.
usage: render_mu2008_v2.py <anton.ttf> <out.mp4> [stills t,t,.. sheet.jpg]"""
import sys, os, math, random, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vidkit as K
import rig
from vidkit import W, H, FPS, INK, GOLD, RED, WHITE, put, pop, POP8, stamp_pop, ease_out

K.set_font(sys.argv[1]); OUT = sys.argv[2]
END = 31.66
NF = int(END * FPS)
UTD = (218, 41, 28); BLUE = (40, 90, 200); PORTS = (30, 70, 170); ORANGE = (245, 140, 30); KEEPGREEN = (40, 160, 70)
BARCA = (165, 5, 75); BARCA_N = (0, 40, 110); MADRID = (5, 75, 155); CITY = (108, 171, 221)
GROUND = 1560          # feet line for main characters (pitch top at 1480)

LOOK = {
    'rooney':  dict(style='rooney', kit=UTD, num=10),
    'ronaldo': dict(style='ronaldo', kit=UTD, num=7),
    'tevez':   dict(style='tevez', kit=UTD, num=32),
    'you':     dict(style='you', kit=BLUE, num=4, socks=BLUE, shorts=WHITE),
    'defender': dict(style='james', kit=PORTS, num=5, socks=PORTS),
    'james':   dict(style='james', kit=ORANGE, num=1, socks=ORANGE, shorts=INK),
    'rio':     dict(style='rio', kit=UTD, num=5),
    'vidic':   dict(style='vidic', kit=UTD, num=15),
    'vds':     dict(style='vds', kit=KEEPGREEN, num=1, socks=KEEPGREEN, shorts=INK),
    'fergie':  dict(style='fergie', body='suit'),
}
def L(name, **face): d = dict(LOOK[name]); d.update(face); return d

# ------------------------------------------------------------------ backgrounds
def crowd_stadium(cols, seed=4):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (W, H), WHITE); g = ImageDraw.Draw(im)
    skins = [(250, 222, 196), (236, 190, 150), (196, 140, 100), (140, 92, 62)]
    hairs = [(30, 25, 22), (90, 60, 40), (200, 160, 90), (30, 25, 22), None]
    top = 548
    for row in range(5):
        y = top + row * 44
        for k in range(-1, 26):
            x = k * 44 + (22 if row % 2 else 0) + rnd.randint(-4, 4)
            c = rnd.choice(cols)
            g.rounded_rectangle((x - 21, y + 22, x + 21, y + 66), 12, fill=c, outline=INK, width=3)
            sk = rnd.choice(skins); g.ellipse((x - 15, y - 2, x + 15, y + 30), fill=sk, outline=INK, width=3)
            h = rnd.choice(hairs)
            if h: g.chord((x - 16, y - 4, x + 16, y + 26), 180, 360, fill=h, outline=INK, width=3)
    g.rectangle((0, 548 + 5 * 44 + 8, W, H), fill=WHITE)
    g.rectangle((0, top + 5 * 44 + 4, W, top + 5 * 44 + 11), fill=INK)
    for k in range(8):
        y0 = 1480 + k * 64; g.rectangle((0, y0, W, y0 + 64), fill=(124, 204, 108) if k % 2 == 0 else (108, 188, 92))
    g.rectangle((0, 1476, W, 1484), fill=INK)
    return im

def pitch_only():
    im = Image.new('RGBA', (W, H), WHITE); g = ImageDraw.Draw(im)
    for k in range(8):
        y0 = 1480 + k * 64; g.rectangle((0, y0, W, y0 + 64), fill=(124, 204, 108) if k % 2 == 0 else (108, 188, 92))
    g.rectangle((0, 1476, W, 1484), fill=INK)
    return im

BG = {}
BG['utd'] = crowd_stadium([UTD, UTD, WHITE, INK, (250, 210, 60)])
BG['ports'] = crowd_stadium([PORTS, PORTS, WHITE, (250, 210, 60), INK], seed=8)
BG['white'] = Image.new('RGBA', (W, H), WHITE)

# ------------------------------------------------------------------ props
def formation_board(w=620, h=880):
    im = K.rrect(w, h, 26, (64, 148, 78), (130, 86, 50), 18); g = ImageDraw.Draw(im); m = 46; lw = 6
    g.rectangle((m, m, w - m, h - m), outline=WHITE, width=lw); g.line((m, h / 2, w - m, h / 2), fill=WHITE, width=lw)
    g.ellipse((w / 2 - 80, h / 2 - 80, w / 2 + 80, h / 2 + 80), outline=WHITE, width=lw)
    for y0, d in ((m, 1), (h - m, -1)):
        g.rectangle((w / 2 - 150, min(y0, y0 + d * 130), w / 2 + 150, max(y0, y0 + d * 130)), outline=WHITE, width=lw)
        g.rectangle((w / 2 - 70, min(y0, y0 + d * 55), w / 2 + 70, max(y0, y0 + d * 55)), outline=WHITE, width=lw)
    return im
def dot(col=WHITE, r=30, ring=None, num=None):
    im = Image.new('RGBA', (r * 4, r * 4), (0, 0, 0, 0)); g = ImageDraw.Draw(im); c = r * 2
    if ring: g.ellipse((c - r - 16, c - r - 16, c + r + 16, c + r + 16), outline=ring, width=10)
    g.ellipse((c - r, c - r, c + r, c + r), fill=col, outline=INK, width=5)
    if num: g.text((c, c), num, font=rig.font(int(r * 1.1)), fill=INK, anchor='mm')
    return im
FORMATION = [(0.5, 0.88), (0.2, 0.72), (0.4, 0.74), (0.6, 0.74), (0.8, 0.72), (0.25, 0.55), (0.5, 0.58), (0.75, 0.55)]

def rating_card(w=520):
    h = int(w * 1.32); S2 = 2
    im = Image.new('RGBA', (w * S2, h * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(im); W2, H2 = w * S2, h * S2
    pts = [(W2 * 0.12, 0), (W2 * 0.88, 0), (W2, H2 * 0.1), (W2, H2 * 0.8), (W2 / 2, H2), (0, H2 * 0.8), (0, H2 * 0.1)]
    g.polygon(pts, fill=(150, 110, 40)); inner = [(x * 0.94 + W2 * 0.03, y * 0.95 + H2 * 0.02) for x, y in pts]
    g.polygon(inner, fill=(232, 196, 108))
    im = im.resize((w, h), Image.LANCZOS); g = ImageDraw.Draw(im)
    g.text((60, 40), '99', font=K.F(K.ANTON, 120), fill=(70, 50, 20)); g.text((70, 180), 'RW', font=K.F(K.ANTON, 50), fill=(70, 50, 20))
    sp, gr, hc, hp = rig.figure(rig.pose('chest'), L('ronaldo', eyes='half', mouth='smirk'), 1.05)
    bust = sp.crop((int(hc[0] - 175), int(hc[1] - 150), int(hc[0] + 175), int(hc[1] + 245))); im.alpha_composite(bust, (int(w * 0.6 - 175), int(h * 0.585 - 395)))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((w * 0.12, h * 0.58, w * 0.88, h * 0.69), 10, fill=(70, 50, 20))
    g.text((w / 2, h * 0.635), 'RONALDO', font=K.F(K.ANTON, 64), fill=(250, 230, 170), anchor='mm')
    g.text((w / 2, h * 0.75), '97 PAC   99 SHO   96 PHY', font=K.F(K.INTER, 30), fill=(70, 50, 20), anchor='mm')
    return im

def ice_tag(txt):
    t = K.text_sprite(txt, K.ANTON, 50, WHITE); w, h = t.width + 50, t.height + 28
    im = K.rrect(w, h, 12, (120, 200, 245), (40, 120, 190), 5); im.alpha_composite(t, (25, (h - t.height) // 2))
    g = ImageDraw.Draw(im)
    for k in range(3): g.line((12 + k * 9, 8, 6 + k * 9, 18), fill=WHITE, width=3)
    return im.rotate(-6, expand=True, resample=Image.BICUBIC)

def speech(txt, w=320):
    t = K.fit_text(txt, K.INTER_X, w - 50, 46, fill=INK); h = t.height + 60
    im = Image.new('RGBA', (w, h + 40), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((4, 4, w - 4, h), 36, fill=WHITE, outline=INK, width=6)
    g.polygon([(50, h - 4), (40, h + 34), (90, h - 4)], fill=WHITE, outline=INK); g.line((52, h - 3, 88, h - 3), fill=WHITE, width=8)
    g.line((50, h - 2, 40, h + 34), fill=INK, width=6); g.line((40, h + 34, 90, h - 2), fill=INK, width=6)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2 + 2)); return im

def drop(d=34):
    im = Image.new('RGBA', (d * 2, d * 3), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.polygon([(d, 0), (d * 1.7, d * 1.7), (d * 0.3, d * 1.7)], fill=(150, 205, 245)); g.ellipse((d * 0.3, d * 1.1, d * 1.7, d * 2.5), fill=(150, 205, 245), outline=(40, 110, 180), width=4)
    g.line((d, 2, d * 1.68, d * 1.65), fill=(40, 110, 180), width=4); g.line((d, 2, d * 0.32, d * 1.65), fill=(40, 110, 180), width=4)
    return im.resize((d, int(d * 1.5)), Image.LANCZOS)

A = dict(ball=K.football(84), ball_s=K.football(54), goal=K.goal(), goal_big=K.goal(760, 400), impact=K.impact(260),
         spark=K.sparkle(48), board=formation_board(), card=rating_card(), drop=drop(), ghost=K.ghost(240),
         frozen=ice_tag('FROZEN'), bubble=speech('YOUR MUM?!'), mad=None)
CARDS = {'barca': K.club_card(BARCA, 'FCB', stripes=BARCA_N), 'madrid': K.club_card(MADRID, 'RMA', ring=WHITE),
         'utd': K.club_card(UTD, 'MUFC'), 'city': K.club_card(CITY, 'MCFC', ring=WHITE)}
BIG_UTD = K.club_card(UTD, 'MUFC', size=540)
LABELS = {'barca': 'Barcelona 2011', 'madrid': 'Real Madrid 2017', 'utd': 'Man United 2008', 'city': 'Man City 2023'}

# ------------------------------------------------------------------ character placement
def land(dt):
    f = dt * FPS
    if f < 0: return None
    if f < 4: return (-170 * (1 - f / 4) ** 2, 1.0, 1.0)
    if f < 8: k = (f - 4) / 4; return (0, 1.07 - 0.07 * k, 0.9 + 0.1 * k)
    return (0, 1.0, 1.0)

SHADOW = rig.shadow(160)
def ch(c, name, p, x, gy, sc=1.0, facing=1, t=None, t_in=None, face=None, tagtxt=None, tag_t=None, tagcol=RED, shadow=True, anchor='ground', rot=0):
    look = L(name, **(face or {}))
    yo, sx, sy = 0, 1.0, 1.0
    if t_in is not None:
        r = land(t - t_in)
        if r is None: return None
        yo, sx, sy = r
    sp, gr, hc, hp = rig.figure(p, look, sc, facing)
    if rot:
        sp = sp.rotate(rot, center=hp, resample=Image.BICUBIC)
    if sx != 1 or sy != 1:
        nw, nh = int(sp.width * sx), int(sp.height * sy)
        sp = sp.resize((nw, nh), Image.BICUBIC); gr = (gr[0] * sx, gr[1] * sy); hc = (hc[0] * sx, hc[1] * sy); hp = (hp[0] * sx, hp[1] * sy)
    ax, ay = (gr if anchor == 'ground' else hp)
    ox, oy = int(x - ax), int(gy - ay + yo)
    if shadow and anchor == 'ground':
        s2 = SHADOW.resize((int(SHADOW.width * sc), int(SHADOW.height * sc)))
        c.alpha_composite(s2, (int(x - s2.width / 2), int(gy - s2.height / 2 + 4)))
    c.alpha_composite(sp, (ox, oy))
    head = (ox + hc[0], oy + hc[1])
    if tagtxt and t is not None and (tag_t is None or t >= tag_t):
        put(c, K.tag(tagtxt, tagcol, 44, angle=-5), head[0] + 10, head[1] - rig.R * sc - 46, pop(t - (tag_t or t_in or 0)))
    return head

def stars_orbit(c, t, head, r=90):
    for k in range(3):
        a = t * 5 + k * 2.1; put(c, A['spark'], head[0] + r * math.cos(a), head[1] - 120 + 22 * math.sin(a), 0.9)
def sweat(c, t, head, sc=1.0, side=1):
    f = (t * 1.6) % 1.0
    put(c, A['drop'], head[0] + side * 105 * sc, head[1] - 40 * sc + 60 * f * sc, 0.9 * sc, alpha=1 - f * 0.6)
def puffs(c, t, head, sc=1.0):
    g = ImageDraw.Draw(c)
    for k in range(3):
        f = ((t * 1.8) + k / 3) % 1.0
        x = head[0] - 70 * sc - 40 * f * sc; y = head[1] - 120 * sc - 90 * f * sc; r = (10 + 14 * f) * sc
        g.ellipse((x - r, y - r, x + r, y + r), fill=(205, 205, 210, int(255 * (1 - f))))

def ball_at(c, x, y, spin=0, sc=1.0): put(c, A['ball'], x, y, sc, rot=spin)

# ------------------------------------------------------------------ shots   (c, t, ts)
def s_title(c, t, ts):
    put(c, K.text_sprite('Every Scariest Team', K.INTER_X, 66, INK), W / 2, 330)
    put(c, K.text_sprite('In Football Explained', K.INTER_X, 66, INK), W / 2, 410)
    for k, tm in enumerate(['barca', 'madrid', 'utd', 'city']):
        cx = 540 + (-190 if k % 2 == 0 else 190); cy = 690 + (k // 2) * 470
        put(c, CARDS[tm], cx, cy); put(c, K.text_sprite(LABELS[tm], K.INTER, 40, INK), cx, cy + 205)
    if t >= 2.40: put(c, K.pill('PART 3', RED, 44), 540, 478, pop(t - 2.40))

def s_namecard(c, t, ts): put(c, BIG_UTD, 540, 950, pop(t - ts, POP8))

def s_team(c, t, ts):
    c.alpha_composite(BG['utd'])
    ch(c, 'ronaldo', rig.pose('hips', lean=-5), 640, GROUND - 20, 0.95, t=t, t_in=ts + 0.12, face=dict(eyes='half', mouth='smirk'))
    ch(c, 'tevez', rig.pose('stand', lean=-8), 830, GROUND - 10, 0.95, t=t, t_in=ts + 0.24, face=dict(mouth='laugh', brows='angry', gx=-1))
    ch(c, 'rooney', rig.pose('chest'), 400, GROUND, 1.02, t=t, t_in=ts, face=dict(brows='angry', mouth='line'))

def s_beatyou(c, t, ts):
    c.alpha_composite(BG['utd'])
    sit = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=-6, y=0, x=0, tilt=-6)
    h = ch(c, 'you', sit, 340, GROUND - 40, 0.95, anchor='hip', face=dict(eyes='wide', mouth='o', brows='worried', gx=0.6), shadow=False)
    stars_orbit(c, t, h)
    ch(c, 'rooney', rig.pose('hips'), 760, GROUND, 1.05, t=t, t_in=ts, face=dict(eyes='half', mouth='smirk', gx=-1))

def s_soul(c, t, ts):
    h = ch(c, 'you', rig.pose('stand'), 540, 1700, 1.3, face=dict(eyes='wide', mouth='o', brows='worried'))
    tg = 7.98
    if t >= tg:
        f = ease_out((t - tg) / 0.45); bob = 10 * math.sin((t - tg) * 5)
        put(c, A['ghost'], h[0], h[1] - 40 - 200 * f + bob, 0.55 + 0.45 * f, alpha=min(1, (t - tg) * 5))

def s_board(c, t, ts):
    b = A['board']; put(c, b, 540, 1060, pop(t - ts))
    if t - ts > 0.15:
        x0, y0 = 540 - b.width / 2, 1060 - b.height / 2
        for k, (fx, fy) in enumerate(FORMATION):
            put(c, dot(), x0 + fx * b.width, y0 + fy * b.height, pop(t - ts - 0.15 - 0.02 * k))
        ts7 = 8.72
        if t >= ts7:
            pulse = 1 + 0.06 * math.sin((t - ts7) * 10)
            put(c, dot((255, 214, 64), 40, ring=(255, 214, 64), num='7'), x0 + 0.5 * b.width, y0 + 0.2 * b.height, pop(t - ts7, POP8) * pulse)

def s_card(c, t, ts):
    put(c, A['card'], 540, 1080, pop(t - ts, POP8))
    if t >= 9.20: put(c, K.tag('AGE 23', RED, 54, angle=8), 760, 760, pop(t - 9.20))

def s_tally(c, t, ts):
    cols, rows, gap = 7, 6, 104; x0 = 540 - (cols - 1) * gap / 2; y0 = 720
    n = 0
    for i in range(42):
        tf = ts + 0.06 + 0.62 * i / 42
        x, y = x0 + (i % cols) * gap, y0 + (i // cols) * gap
        if t >= tf:
            n += 1; put(c, A['ball_s'], x, y, pop(t - tf) * 1.5)
        else:
            ImageDraw.Draw(c).ellipse((x - 38, y - 38, x + 38, y + 38), outline=(200, 200, 200), width=4)
    put(c, K.text_sprite(str(n), K.ANTON, 260, RED), 540, 1500)

def s_wing(c, t, ts):
    c.alpha_composite(BG['utd'])
    dt = t - ts; x = 170 + 520 * ease_out(dt / 0.7) if dt < 0.7 else 690
    passed = dt > 0.45
    ch(c, 'defender', rig.pose('stand', lean=-4 if not passed else 6), 640, GROUND - 30, 0.95,
       face=dict(eyes='wide', mouth='o', brows='worried', gx=-1 if not passed else 1), facing=-1)
    ph = t * 21
    p = rig.run_pose(ph) if dt < 0.7 else rig.pose('stand')
    ch(c, 'ronaldo', p, x, GROUND, 1.0, face=dict(brows='angry', mouth='line', gx=1))
    ball_at(c, x + 90, GROUND - 26, spin=-dt * 900, sc=0.8)

def s_freekick(c, t, ts):
    c.alpha_composite(BG['ports'])
    put(c, A['goal'], 930, 1500, 0.72, 'b'); ch(c, 'james', rig.pose('stand'), 930, 1480, 0.5, face=dict(eyes='open', mouth='line'))
    for k, x in enumerate((540, 600, 660)):
        ch(c, 'defender', rig.pose('chest'), x, GROUND - 40, 0.78, face=dict(eyes='squeeze' if t > 14.2 else 'wide', mouth='teeth' if t > 14.2 else 'o', brows='worried'))
    tk = 13.68
    if t < tk - 0.18: p = rig.pose('stand')
    elif t < tk: p = dict(ua=(-60, 30), fa=(20, -20), th=(-10, -40), kb=(0, 60), lean=-8, y=0, x=0, tilt=0, front_arm=True)
    elif t < tk + 0.25: p = dict(ua=(-70, 60), fa=(10, -10), th=(-6, 70), kb=(0, 10), lean=-14, y=-6, x=0, tilt=-6, front_arm=True)
    else: p = dict(ua=(-40, 40), fa=(10, -10), th=(-5, 25), kb=(0, 20), lean=-4, y=0, x=0, tilt=0, front_arm=True)
    ch(c, 'ronaldo', p, 230, GROUND, 1.0, face=dict(brows='angry', mouth='teeth' if tk <= t < tk + 0.4 else 'line', gx=1))
    if t < tk: ball_at(c, 330, GROUND - 26, sc=0.8)
    else:
        f = min(1, (t - tk) / 1.0)
        x = 330 + (930 - 330) * f; y = GROUND - 26 - 520 * math.sin(math.pi * min(1, f * 0.9)) * (1 - f * 0.4) + (1270 - (GROUND - 26)) * f * f
        x += 34 * math.sin(f * 34) * (1 - f * 0.4)
        ball_at(c, x, y, spin=-f * 900, sc=0.75)

def s_james(c, t, ts):
    c.alpha_composite(BG['ports'])
    put(c, A['goal_big'], 540, 1560, 1.0, 'b')
    face = dict(eyes='wide', mouth='o', brows='raised', gx=1 if t > 16.1 else 0)
    ch(c, 'james', rig.pose('stand'), 540, 1560, 1.0, face=face)
    tb = 16.05
    if t >= tb:
        f = min(1, (t - tb) / 0.35); ball_at(c, 1100 - 330 * f, 1000 + 180 * f, spin=-f * 500, sc=0.9)
    if t >= 16.40:
        put(c, K.text_sprite('DIVE', K.ANTON, 90, INK), 300, 900, pop(t - 16.40))
        g = ImageDraw.Draw(c); s = pop(t - 16.52)
        if s > 0: g.line((300 - 90 * s, 830, 300 + 90 * s, 980), fill=RED, width=16); g.line((300 + 90 * s, 830, 300 - 90 * s, 980), fill=RED, width=16)

def s_frozen(c, t, ts):
    c.alpha_composite(BG['ports'])
    put(c, A['goal_big'], 540, 1560, 1.0, 'b')
    ch(c, 'james', rig.pose('stand'), 540, 1560, 1.0, face=dict(eyes='wide', mouth='line', brows='raised', gx=1, gy=0.4 if t > 17.7 else 0))
    ball_at(c, 770, 1180 + (1440 - 1180) * min(1, max(0, (t - 17.9) / 0.4)) ** 2, sc=0.9)
    if t >= 17.08: put(c, A['frozen'], 330, 960, pop(t - 17.08))

def s_nextto(c, t, ts):
    c.alpha_composite(BG['white'])
    mv = ease_out((t - 19.30) / 0.25) if t > 19.30 else 0
    ch(c, 'ronaldo', rig.pose('hips'), 540 - 300 * mv, GROUND, 1.0 - 0.1 * mv, face=dict(eyes='half', mouth='smirk'))
    ch(c, 'rooney', rig.pose('chest'), 560, GROUND, 1.05, t=t, t_in=19.36, face=dict(brows='angry', mouth='frown'), tagtxt='ROONEY')
    ch(c, 'tevez', rig.pose('stand'), 840, GROUND, 1.0, t=t, t_in=20.00, face=dict(brows='angry', mouth='laugh', gx=-1), tagtxt='TEVEZ')

def s_lunatics(c, t, ts):
    c.alpha_composite(BG['white'])
    for name, x, ph0, face in (('rooney', 380, 0, dict(brows='angry', mouth='laugh', gx=1)), ('tevez', 720, 1.7, dict(brows='angry', mouth='laugh', eyes='happy'))):
        h = ch(c, name, rig.run_pose(t * 21 + ph0), x, GROUND, 1.08, face=face)
        puffs(c, t + ph0, h, 1.08); sweat(c, t + ph0 * 0.3, h, 1.08)

def s_wall(c, t, ts):
    c.alpha_composite(BG['white'])
    tb = 22.04; br = 0 if t < tb else min(1, (t - tb) / 0.35)
    x = 150 + (520 - 150) * min(1, (t - ts) / (tb - ts)) if t < tb else 520 + 220 * ease_out((t - tb) / 0.5)
    wall = K.brick_wall(760, 560, br)
    if t < tb: ch(c, 'rooney', rig.run_pose(t * 21), x, GROUND, 1.05, face=dict(brows='angry', mouth='teeth', gx=1))
    put(c, wall, 600, GROUND + 6 - wall.height / 2)
    if t >= tb:
        ch(c, 'rooney', rig.run_pose(t * 21), x, GROUND, 1.05, face=dict(brows='angry', mouth='laugh', gx=1))
        put(c, A['impact'], 600, 1150, pop(t - tb, POP8) * (1 - min(1, (t - tb) / 0.5) * 0.4))

def s_loose(c, t, ts):
    c.alpha_composite(BG['utd'])
    dt = t - ts; bx = 620 + 260 * dt
    ball_at(c, bx, GROUND - 26, spin=-dt * 700, sc=0.85)
    for name, x0, ph0 in (('tevez', 160, 1.7), ('rooney', 380, 0)):
        h = ch(c, name, rig.run_pose(t * 21 + ph0), x0 + 230 * dt, GROUND, 0.98, face=dict(brows='angry', mouth='laugh', gx=1))
        sweat(c, t + ph0, h, 0.98)

def s_collide(c, t, ts):
    c.alpha_composite(BG['utd'])
    dt = t - ts; f = min(1, dt / 0.2)
    ball_at(c, 540, GROUND - 26, sc=0.85)
    ch(c, 'rooney', rig.run_pose(t * 21) if f < 1 else rig.pose('up', lean=-10), 230 + 230 * f, GROUND, 1.0, face=dict(brows='angry', mouth='teeth' if f >= 1 else 'laugh', eyes='squeeze' if f >= 1 else 'open'))
    ch(c, 'tevez', rig.run_pose(t * 21 + 2) if f < 1 else rig.pose('up', lean=10), 850 - 230 * f, GROUND, 1.0, facing=-1, face=dict(brows='angry', mouth='teeth' if f >= 1 else 'laugh', eyes='squeeze' if f >= 1 else 'open'))
    if f >= 1: put(c, A['impact'], 540, 1000, pop(dt - 0.2, POP8))

def s_gotpast(c, t, ts):
    c.alpha_composite(BG['utd'])
    sit = dict(ua=(-30, 30), fa=(20, -20), th=(86, 92), kb=(0, 0), lean=-4, y=0, x=0, tilt=-8)
    for name, x in (('rooney', 230), ('tevez', 400)):
        h = ch(c, name, sit, x, 1440, 0.55, anchor='hip', shadow=False, face=dict(eyes='squeeze', mouth='frown', brows='worried'))
        stars_orbit(c, t + x, h, 55)
    h = ch(c, 'you', rig.pose('stand'), 760, GROUND + 60, 1.12, face=dict(eyes='wide', mouth='line', brows='worried', gx=-0.8))
    ball_at(c, 860, GROUND + 34, sc=0.85); sweat(c, t, h, 1.12, -1); sweat(c, t + 0.4, h, 1.12, 1)

def s_rvv(c, t, ts):
    c.alpha_composite(BG['utd'])
    ch(c, 'rio', rig.pose('chest'), 220, GROUND, 0.92, t=t, t_in=24.96, face=dict(brows='angry'), tagtxt='RIO')
    ch(c, 'vidic', rig.pose('chest'), 520, GROUND, 0.95, t=t, t_in=25.96, face=dict(brows='angry', mouth='frown'), tagtxt='VIDIC')
    ch(c, 'vds', rig.pose('stand'), 830, GROUND, 0.98, t=t, t_in=26.48, face=dict(mouth='smile'), tagtxt='VAN DER SAR')

def s_header(c, t, ts):
    c.alpha_composite(BG['utd'])
    th = 27.64
    if t < th - 0.2: p = rig.pose('stand')
    elif t < th: p = rig.pose('stand', lean=-12, tilt=-10)
    elif t < th + 0.25: p = rig.pose('stand', lean=14, tilt=12)
    else: p = rig.pose('hips')
    h = ch(c, 'vidic', p, 540, GROUND, 1.12, face=dict(brows='angry', mouth='teeth' if t > 28.5 else 'line', eyes='squeeze' if th <= t < th + 0.3 else 'open', gy=-1 if t < th else 0))
    if t < th:
        f = (t - ts) / (th - ts); ball_at(c, 1100 - (1100 - h[0] - 30) * f, 620 + (h[1] - 150 - 620) * f, spin=-f * 400)
    else:
        f = min(1, (t - th) / 0.45); ball_at(c, h[0] + 20 - 700 * f, h[1] - 150 - 500 * f + 300 * f * f, spin=f * 700)
        if t - th < 0.5: put(c, A['impact'], h[0] + 10, h[1] - 150, pop(t - th, POP8) * 0.8)
    if t >= 28.60: put(c, A['bubble'], 840, 960, pop(t - 28.60, POP8))

def s_touchline(c, t, ts):
    c.alpha_composite(BG['utd'])
    h = ch(c, 'fergie', rig.pose('behind'), 380, GROUND, 1.12, face=dict(brows='angry', mouth='line', gx=0.6))
    if t >= 30.48: put(c, K.tag('SIR ALEX', RED, 50, angle=-5), h[0] + 270, h[1] - 60, pop(t - 30.48))
    if t >= 31.12:
        for k, (x, y) in enumerate(((180, 820), (600, 880), (620, 1260), (140, 1300))):
            put(c, A['spark'], x, y, pop(t - 31.12 - 0.05 * k) * (0.8 + 0.2 * math.sin(t * 9 + k)))

SHOTS = [(0.0, s_title), (3.10, s_namecard), (5.18, s_team), (6.82, s_beatyou), (7.54, s_soul), (8.46, s_board), (9.02, s_card),
         (10.74, s_tally), (12.58, s_wing), (13.26, s_freekick), (15.10, s_james), (16.70, s_frozen), (18.62, s_nextto),
         (20.46, s_lunatics), (21.34, s_wall), (22.58, s_loose), (23.34, s_collide), (23.76, s_gotpast), (24.94, s_rvv),
         (27.22, s_header), (29.46, s_touchline)]
CAPS = [(3.10, 'MAN UNITED 2008', UTD, None, 0, None), (5.18, 'MAN UNITED 2008', UTD, None, 0, None),
        (6.82, "THEY DIDN'T BEAT YOU", INK, None, 0, None), (7.54, 'THEY TOOK', INK, 'YOUR SOUL', 7.94, RED),
        (8.46, 'UP FRONT', INK, None, 0, None), (9.02, '23 YEAR OLD', INK, 'RONALDO', 10.18, RED),
        (10.74, '42 GOALS', INK, 'IN ONE SEASON', 11.70, RED), (12.58, 'FROM THE WING', INK, None, 0, None),
        (13.26, 'HIS FREE KICKS', INK, 'WOBBLED SO MUCH', 14.02, RED), (15.10, 'DAVID JAMES', INK, "DIDN'T EVEN DIVE", 15.86, INK),
        (16.70, 'HE JUST STOOD THERE', INK, 'AND WATCHED IT GO IN', 17.54, RED), (18.62, 'NEXT TO HIM', INK, None, 0, None),
        (20.46, 'TWO LUNATICS', INK, None, 0, None), (21.34, "WHO'D RUN THROUGH", INK, 'A BRICK WALL', 21.94, RED),
        (22.58, 'FOR A LOOSE BALL', INK, None, 0, None), (23.34, 'IF YOU SOMEHOW', INK, 'GOT PAST THEM?', 24.14, INK),
        (24.94, 'RIO. VIDIC. VAN DER SAR.', INK, None, 0, None),
        (27.22, 'VIDIC HEADED BALLS', INK, "LIKE THEY'D INSULTED HIS MUM", 28.18, RED),
        (29.46, 'ON THE TOUCHLINE', INK, 'SIR ALEX FERGUSON', 30.46, RED)]
HLS = [(K.headline(c[1], c[2]), K.pill(c[3], c[5], 62) if c[3] else None) for c in CAPS]

def render(n):
    t = n / FPS
    si = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-6); ts = SHOTS[si][0]
    c = Image.new('RGBA', (W, H), WHITE)
    SHOTS[si][1](c, t, ts)
    if si == 1 and (t - ts) * FPS < 7:
        gh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s_title(gh, t, 0)
        gh.putalpha(gh.getchannel('A').point(lambda v: int(v * (1 - (t - ts) * FPS / 7))))
        base = Image.new('RGBA', (W, H), WHITE); base.alpha_composite(gh); base.alpha_composite(c); c = base
    ci = [i for i, cp in enumerate(CAPS) if cp[0] <= t + 1e-6]
    if ci:
        i = ci[-1]; hl, pl = HLS[i]
        put(c, hl, W / 2, 290, pop(t - CAPS[i][0]))
        if pl is not None and t >= CAPS[i][4]: put(c, pl, W / 2, 452, pop(t - CAPS[i][4]))
    return K.push_in(c, t - ts, 0.033 if si == 0 else 0.05).tobytes()

if __name__ == '__main__':
    if len(sys.argv) > 3:
        times = [float(x) for x in sys.argv[3].split(',')]; w, h, cols = 216, 384, 8
        sheet = Image.new('RGB', (cols * w, ((len(times) + cols - 1) // cols) * (h + 16)), '#777'); d = ImageDraw.Draw(sheet)
        for k, tt in enumerate(times):
            im = Image.frombytes('RGB', (W, H), render(int(round(tt * FPS)))).resize((w, h), Image.LANCZOS)
            x, y = (k % cols) * w, (k // cols) * (h + 16); sheet.paste(im, (x, y + 16)); d.text((x + 3, y + 2), f'{tt:.2f}s', fill='white')
        sheet.save(sys.argv[4]); print('stills ok'); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, fr in enumerate(pool.imap(render, range(NF), chunksize=3)):
            ff.stdin.write(fr)
            if k % 150 == 0: print(k, flush=True)
    ff.stdin.close(); ff.wait(); print('done')
