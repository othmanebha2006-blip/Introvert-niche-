"""Every Scariest Team In Football Explained, Part 3: Man United 2008.
Timed to the user's voiceover (word timings from zipformer alignment).
usage: render_mu2008.py <anton.ttf> <out_video.mp4> [still times comma-separated] [still_out.jpg]"""
import sys, math, random, subprocess, os
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vidkit as K
from vidkit import W, H, FPS, INK, GOLD, RED, WHITE, put, pop, POP5, POP8, stamp_pop, ease_out

K.set_font(sys.argv[1]); OUT = sys.argv[2]
END = 64.62
NF = int(END * FPS)

UTD = (218, 41, 28); UTD_D = (150, 20, 15)
BARCA = (165, 5, 75); BARCA_N = (0, 40, 110)
CHE = (3, 70, 148); CITY = (108, 171, 221); MADRID = (5, 75, 155)
YOU = (70, 120, 200)

# ------------------------------------------------------------------ cast
def utd(num, hair='buzz', hair_col=INK, **kw): return K.figure(UTD, WHITE, num, WHITE, hair, hair_col, shorts=WHITE, socks=INK, **kw)
C = {}
C['ronaldo'] = utd(7, 'quiff')
C['ronaldo_kick'] = utd(7, 'quiff', pose='kick')
C['ronaldo_up'] = utd(7, 'quiff', pose='up')
C['rooney'] = utd(10, 'buzz', (90, 60, 40), wide=1.12, mood='angry')
C['rooney_run'] = utd(10, 'buzz', (90, 60, 40), wide=1.12, mood='angry', pose='run')
C['tevez'] = utd(32, 'messy', INK, mood='angry')
C['tevez_run'] = utd(32, 'messy', INK, mood='angry', pose='run')
C['rio'] = utd(5, 'bald', tall=1.08)
C['vidic'] = utd(15, 'buzz', (60, 50, 45), mood='angry', tall=1.06)
C['vds'] = K.figure((40, 40, 40), (255, 210, 60), 1, (255, 210, 60), 'bald', shorts=INK, socks=INK, kind='keeper', tall=1.12, gloves=(255, 210, 60))
C['vds_dive'] = K.figure((40, 40, 40), (255, 210, 60), 1, (255, 210, 60), 'bald', shorts=INK, socks=INK, kind='keeper', tall=1.12, gloves=(255, 210, 60), pose='up')
C['scholes'] = utd(18, 'buzz', (225, 120, 50))
C['scholes_kick'] = utd(18, 'buzz', (225, 120, 50), pose='kick')
C['utd_up'] = [utd(10, 'buzz', (90, 60, 40), pose='up', wide=1.12), utd(7, 'quiff', pose='up'), utd(5, 'bald', pose='up', tall=1.08)]
C['fergie'] = K.figure((30, 30, 35), WHITE, '', WHITE, 'side', (225, 225, 225), kind='coat', tall=1.05, face_col=(255, 238, 235))
C['fergie_angry'] = K.figure((30, 30, 35), WHITE, '', WHITE, 'side', (225, 225, 225), kind='coat', tall=1.05, mood='angry', face_col=(255, 205, 200), pose='wide')
C['you'] = K.figure(YOU, WHITE, '', WHITE, 'buzz', (120, 80, 50), shorts=INK, socks=YOU)
C['you_sad'] = K.figure(YOU, WHITE, '', WHITE, 'buzz', (120, 80, 50), shorts=INK, socks=YOU, mood='sad', pose='down')
C['you_run'] = K.figure(YOU, WHITE, '', WHITE, 'buzz', (120, 80, 50), shorts=INK, socks=YOU, pose='run', mood='shock')
C['james'] = K.figure((60, 150, 70), WHITE, 1, WHITE, 'buzz', INK, shorts=INK, socks=(60, 150, 70), kind='keeper', mood='shock', gloves=WHITE, tall=1.1)
def barca(num, hair='messy', hair_col=(70, 45, 30), **kw):
    return K.figure(BARCA, (255, 210, 60), num, (255, 210, 60), hair, hair_col, shorts=BARCA_N, socks=BARCA_N, **kw)
C['messi'] = barca(19, 'messy'); C['xavi'] = barca(6, 'buzz', INK); C['iniesta'] = barca(8, 'bald')
C['barca_sad'] = [barca(19, mood='sad'), barca(6, 'buzz', INK, mood='sad'), barca(8, 'bald', mood='sad')]
def che(num, hair='buzz', hair_col=INK, **kw): return K.figure(CHE, WHITE, num, WHITE, hair, hair_col, shorts=CHE, socks=WHITE, **kw)
C['chelsea'] = [che(8, 'buzz', (120, 80, 50)), che(26, 'buzz', (90, 60, 40), tall=1.05), che(11, 'fro', INK)]
C['terry'] = che(26, 'buzz', (90, 60, 40), tall=1.05, mood='angry')
C['terry_slip'] = che(26, 'buzz', (90, 60, 40), tall=1.05, mood='shock', pose='kick')
C['anelka'] = che(39, 'bald', mood='sad')
C['city'] = K.figure(CITY, WHITE, 9, WHITE, 'mop', (240, 215, 150), shorts=WHITE, socks=CITY, tall=1.12)

A = {}
A['ball'] = K.football(90); A['ball_s'] = K.football(64)
A['goal'] = K.goal()
A['goal_big'] = K.goal(560, 300)
A['mad_star'] = K.starburst(560); A['mad_txt'] = K.text_sprite('MAD', K.ANTON, 200, RED, stroke=8)
A['impact'] = K.impact(240); A['sparkle'] = K.sparkle(56)
A['trophy'] = K.cl_trophy(380); A['trophy_s'] = K.cl_trophy(250)
A['teacup'] = K.teacup(150)
A['ghost'] = K.ghost(200)
A['lockers'] = K.lockers()
A['ru_flag'] = K.flag([WHITE, (0, 57, 166), (213, 43, 30)])
A['cal_may'] = K.calendar('MAY', '2008', 330)
A['vs'] = K.text_sprite('VS', K.ANTON, 150, RED, stroke=6)
A['qmark'] = K.text_sprite('?', K.ANTON, 300, RED, stroke=10)
A['clock'] = None
TINT = {'utd': (255, 222, 218), 'barca': (255, 222, 236), 'xavi': (222, 230, 250), 'gold': (255, 243, 200), 'grey': (236, 236, 236), 'che': (222, 232, 250)}
A['burst'] = {k: K.sunburst(v) for k, v in TINT.items()}
A['st_utd'] = K.stadium([UTD, WHITE, INK])
A['st_ports'] = K.stadium([(30, 60, 160), WHITE], seed=11)
A['st_barca'] = K.stadium([BARCA, BARCA_N], seed=3)
A['st_moscow'] = K.stadium([UTD, CHE, WHITE], seed=9)
A['white'] = Image.new('RGBA', (W, H), WHITE)
CARDS = {
    'barca': K.club_card(BARCA, 'FCB', stripes=BARCA_N), 'madrid': K.club_card(MADRID, 'RMA', ring=WHITE),
    'utd': K.club_card(UTD, 'MUFC'), 'city': K.club_card(CITY, 'MCFC', ring=(255, 255, 255)),
}
CARDS_BIG = {k: K.club_card(*v) for k, v in {'utd': (UTD, 'MUFC'), 'city': (CITY, 'MCFC', WHITE, 330, None, WHITE)}.items()}
CARDS_BIG['utd'] = K.club_card(UTD, 'MUFC', size=520)
LABELS = {'barca': 'Barcelona 2011', 'madrid': 'Real Madrid 2017', 'utd': 'Man United 2008', 'city': 'Man City 2023'}
def label(txt, size=40): return K.text_sprite(txt, K.INTER, size, INK)
SB = {
    'semi0': K.scoreboard('UTD', 0, 'BARCA', 0, UTD, BARCA, 'SEMI'),
    'leg1': K.scoreboard('BARCA', 0, 'UTD', 0, BARCA, UTD, 'LEG 1'),
    'leg2a': K.scoreboard('UTD', 0, 'BARCA', 0, UTD, BARCA, 'LEG 2'),
    'leg2b': K.scoreboard('UTD', 1, 'BARCA', 0, UTD, BARCA, 'LEG 2'),
    'ht': K.scoreboard('UTD', 0, 'OPP', 1, UTD, (90, 90, 90), 'HALF TIME'),
    'pens': K.scoreboard('UTD', 1, 'CHE', 1, UTD, CHE, 'PENS'),
    'final': K.scoreboard('UTD', 6, 'CHE', 5, UTD, CHE, 'PENS · FT'),
}
RAIN = [(random.Random(i).uniform(0, W), random.Random(i + 50).uniform(0, H), random.Random(i + 9).uniform(0.8, 1.4)) for i in range(140)]
CONF = [(random.Random(i).uniform(-480, 480), random.Random(i + 99).uniform(-520, 60), random.Random(i + 7).choice([RED, GOLD, (46, 111, 216), (76, 175, 80), WHITE]), random.Random(i + 3).uniform(0, 360)) for i in range(90)]

# ------------------------------------------------------------------ helpers
def bg(c, key): c.alpha_composite(A[key] if key in A else A['burst'][key])
def burst(c, key): c.alpha_composite(A['burst'][key])
def hero(c, spr, t, t0, x=540, y=1620, s=1.0): put(c, spr, x, y, s * pop(t - t0, POP8), 'b')
def sparkles(c, t, pts):
    for k, (x, y) in enumerate(pts):
        put(c, A['sparkle'], x, y, (0.7 + 0.3 * math.sin(t * 9 + k * 1.7)) * pop(t - 0.0, POP5))
def rain(c, t, alpha=255):
    g = ImageDraw.Draw(c)
    for x, y, sp in RAIN:
        yy = (y + t * 1500 * sp) % H; xx = (x - t * 250 * sp) % W
        g.line((xx, yy, xx - 14, yy + 46), fill=(120, 160, 230, alpha), width=4)
def confetti(c, t, t0, cy=900):
    dt = t - t0
    if dt < 0: return
    g = ImageDraw.Draw(c)
    for dx, dy, col, a in CONF:
        k = min(1, dt * 3)
        x = W / 2 + dx * k; y = cy + dy * k + 300 * dt * dt
        g.rectangle((x - 9, y - 5, x + 9, y + 5), fill=col, outline=INK if col == WHITE else None)
def ball_path(c, t, t0, dur, p0, p1, arc=0, wobble=0, spr=None, rot=True):
    dt = t - t0
    if dt < 0: return None
    f = min(1, dt / dur); x = p0[0] + (p1[0] - p0[0]) * f; y = p0[1] + (p1[1] - p0[1]) * f - arc * math.sin(math.pi * f)
    x += wobble * math.sin(f * 30) * (1 - f * 0.3)
    put(c, spr or A['ball'], x, y, 1.0, rot=(-f * 720 if rot else 0))
    return f

# ------------------------------------------------------------------ beat drawers  (c, t, tb)
def d_title(c, t, tb):
    put(c, K.text_sprite('Every Scariest Team', K.INTER_X, 66, INK), W / 2, 330)
    put(c, K.text_sprite('In Football Explained', K.INTER_X, 66, INK), W / 2, 410)
    for k, tm in enumerate(['barca', 'madrid', 'utd', 'city']):
        cx = 540 + (-190 if k % 2 == 0 else 190); cy = 690 + (k // 2) * 470
        put(c, CARDS[tm], cx, cy); put(c, label(LABELS[tm]), cx, cy + 205)
    if t >= 2.40: put(c, K.pill('PART 3', RED, 44), 540, 478, pop(t - 2.40))

def d_namecard(c, t, tb): put(c, CARDS_BIG['utd'], 540, 900, pop(t - tb, POP8))
def d_trio(c, t, tb):
    burst(c, 'utd')
    for k, (sp, x) in enumerate(zip([C['rooney'], C['ronaldo'], C['rio']], [290, 540, 790])):
        put(c, sp, x, 1620, (0.9 if k != 1 else 1.0) * pop(t - tb - 0.15 * k, POP8), 'b')
def d_beat_you(c, t, tb):
    bg(c, 'st_utd'); hero(c, C['ronaldo'], t, tb, 380, 1560, 0.9); hero(c, C['you'], t, tb + 0.1, 720, 1560, 0.9)
    put(c, K.strike(K.tag('BEAT YOU', INK, 46)), 720, 830, pop(t - tb - 0.3))
def d_soul(c, t, tb):
    bg(c, 'st_utd'); hero(c, C['ronaldo'], t, tb - 1, 330, 1560, 0.9); put(c, C['you_sad'], 740, 1560, 0.9, 'b')
    f = ease_out((t - tb - 0.3) / 0.8)
    if t > tb + 0.3: put(c, A['ghost'], 740 - 260 * f, 1050 - 180 * f, 0.6 + 0.4 * f, alpha=0.95)
def d_upfront(c, t, tb):
    burst(c, 'utd'); hero(c, C['ronaldo'], t, tb)
    if t >= 9.20: put(c, K.tag('AGE 23', RED, 50), 760, 1000, pop(t - 9.20))
def d_42(c, t, tb):
    v = int(round(42 * min(1, max(0, (t - tb - 0.05) / 0.75))))
    put(c, K.text_sprite(str(v), K.ANTON, 360, GOLD), W / 2, 880, pop(t - tb))
    for k in range(6):
        if t >= tb + 0.12 * k: put(c, A['ball_s'], 290 + k * 100, 1200, pop(t - tb - 0.12 * k))
def d_wing(c, t, tb):
    bg(c, 'st_ports'); put(c, A['goal'], 830, 1420, 0.85); put(c, C['james'], 830, 1440, 0.62, 'b')
    hero(c, C['ronaldo'], t, tb, 250, 1620, 0.85); put(c, A['ball_s'], 400, 1600)
def d_freekick(c, t, tb):
    bg(c, 'st_ports'); put(c, A['goal'], 830, 1420, 0.85); put(c, C['james'], 830, 1440, 0.62, 'b')
    put(c, C['ronaldo_kick'], 250, 1620, 0.85, 'b')
    f = ball_path(c, t, tb + 0.25, 1.0, (400, 1600), (900, 1290), arc=300, wobble=55)
def d_james(c, t, tb):
    bg(c, 'st_ports'); put(c, A['goal_big'], 540, 1520); hero(c, C['james'], t, tb, 540, 1540, 0.8)
    put(c, K.tag('DAVID JAMES', (30, 60, 160), 46), 540, 1540 - C['james'].height * 0.8 - 60, pop(t - 15.12))
    if t >= 16.12: put(c, K.stamp('NO DIVE', 100), 540, 1080, stamp_pop(t - 16.40))
def d_stood(c, t, tb):
    bg(c, 'st_ports'); put(c, A['goal_big'], 540, 1520); put(c, C['james'], 540, 1540, 0.8, 'b')
    f = ball_path(c, t, 18.0, 0.45, (980, 900), (700, 1420), arc=60, wobble=40)
def d_nextto(c, t, tb):
    burst(c, 'utd'); put(c, C['ronaldo'], 540, 1620, 1.0, 'b')
def d_rooneytevez(c, t, tb):
    burst(c, 'utd'); hero(c, C['rooney'], t, tb, 300, 1620, 0.95); hero(c, C['ronaldo'], t, tb - 1, 540, 1620, 0.9)
    if t >= 20.0: hero(c, C['tevez'], t, 20.0, 790, 1620, 0.95)
def d_lunatics(c, t, tb):
    bg(c, 'st_utd')
    br = 0 if t < 22.04 else min(1, (t - 22.04) / 0.35)
    put(c, K.brick_wall(760, 500, br), 540, 1180)
    run = ease_out((t - 22.0) / 0.5) if t > 22.0 else 0
    put(c, C['rooney_run'], 230 + 160 * run, 1640, 0.82 * pop(t - tb, POP8), 'b'); put(c, C['tevez_run'], 520 + 160 * run, 1660, 0.82 * pop(t - tb - 0.1, POP8), 'b')
def d_looseball(c, t, tb):
    bg(c, 'st_utd'); f = (t - tb) / 0.8
    put(c, A['ball'], 870, 1560); put(c, C['rooney_run'], 230 + 150 * ease_out(f), 1660, 0.82, 'b'); put(c, C['tevez_run'], 470 + 150 * ease_out(f), 1680, 0.82, 'b')
def d_gotpast(c, t, tb):
    bg(c, 'st_utd'); f = ease_out((t - tb) / 1.4)
    put(c, C['rooney'], 300, 1600, 0.8, 'b'); put(c, C['tevez'], 540, 1600, 0.8, 'b')
    put(c, C['you_run'], 120 + 820 * f, 1660, 0.75 * pop(t - tb, POP8), 'b'); put(c, A['ball_s'], 200 + 820 * f, 1650)
def d_name(sprite, tint):
    def d(c, t, tb): burst(c, tint); hero(c, sprite, t, tb)
    return d
def d_vidic_head(c, t, tb):
    bg(c, 'st_utd'); hero(c, C['vidic'], t, tb, 540, 1640, 0.95)
    f = ball_path(c, t, tb, 0.35, (1050, 700), (560, 870), arc=0)
    if t >= tb + 0.35:
        put(c, A['impact'], 560, 880, pop(t - tb - 0.35)); ball_path(c, t, tb + 0.35, 0.4, (560, 870), (40, 640), arc=40)
    if t >= 28.20: put(c, K.tag("HIS MUM", RED, 50), 830, 1000, pop(t - 28.6))
def d_touchline(c, t, tb):
    bg(c, 'st_utd'); hero(c, C['fergie'], t, tb, 300, 1560, 0.95)
    if t >= 30.48: sparkles(c, t, [(170, 900), (460, 860), (520, 1150), (130, 1250)])
def d_halftime(c, t, tb):
    put(c, SB['ht'], 540, 920, pop(t - tb)); hero(c, C['fergie_angry'], t, tb + 0.15, 540, 1640, 0.8)
def d_teacups(c, t, tb):
    c.alpha_composite(A['lockers']); put(c, C['fergie_angry'], 300, 1560, 0.95, 'b')
    for k in range(4):
        t0 = 33.32 + 0.28 * k
        if t >= t0:
            f = (t - t0) / 0.9
            if f < 1.2: put(c, A['teacup'], 380 + 800 * f, 1050 - 300 * math.sin(math.pi * min(1, f)) + k * 70, 1.0, rot=-f * 500)
            else: put(c, A['impact'], 1000, 980 + k * 70, 0.5)
def d_semi(c, t, tb):
    put(c, SB['semi0'], 540, 900, pop(t - tb)); put(c, A['ball'], 540, 1150, pop(t - tb - 0.1))
    if t >= 35.92:
        put(c, CARDS['utd'], 300, 1420, pop(t - 35.92)); put(c, A['vs'], 540, 1420, pop(t - 36.0)); put(c, CARDS['barca'], 780, 1420, pop(t - 36.32))
def d_twogames(c, t, tb):
    put(c, SB['leg1'], 540, 820, pop(t - tb)); put(c, SB['leg2a'], 540, 1040, pop(t - tb - 0.24))
    put(c, C['barca_sad'][0], 330, 1660, 0.72 * pop(t - 39.6, POP8), 'b'); put(c, C['barca_sad'][1], 540, 1660, 0.72 * pop(t - 39.7, POP8), 'b'); put(c, C['barca_sad'][2], 750, 1660, 0.72 * pop(t - 39.8, POP8), 'b')
    if t >= 41.0: put(c, K.stamp('0 GOALS', 110), 540, 1200, stamp_pop(t - 41.0))
def d_scholes(c, t, tb):
    bg(c, 'st_barca'); put(c, A['goal_big'], 800, 1480, 0.8); put(c, K.figure(BARCA, (255, 210, 60), 1, (255, 210, 60), 'buzz', kind='keeper', mood='shock', gloves=WHITE, shorts=BARCA_N), 800, 1500, 0.6, 'b')
    put(c, C['scholes_kick'] if t > tb + 0.25 else C['scholes'], 230, 1640, 0.85 * pop(t - tb, POP8), 'b')
    if t >= tb + 0.3:
        f = ball_path(c, t, tb + 0.3, 0.55, (380, 1620), (960, 1290), arc=240)
        if f is not None and f >= 1: put(c, A['impact'], 960, 1290, 0.5 * pop(t - tb - 0.85))
    if t >= 42.56: put(c, K.tag('OUTSIDE THE BOX', RED, 44), 330, 1050, pop(t - 42.72))
    if t >= tb + 0.85: put(c, SB['leg2b'], 540, 900, pop(t - tb - 0.85))
def d_done(c, t, tb):
    burst(c, 'utd')
    for k, (sp, x) in enumerate(zip(C['utd_up'], [290, 540, 790])): put(c, sp, x, 1620, 0.9 * pop(t - tb - 0.05 * k, POP8), 'b')
def d_mad(c, t, tb):
    put(c, A['mad_star'], W / 2, 1000, pop(t - tb, POP8)); put(c, A['mad_txt'], W / 2, 1000, pop(t - tb - 0.05, POP8))
def d_moscow(c, t, tb):
    put(c, A['ru_flag'], 540, 830, pop(t - tb)); put(c, A['cal_may'], 540, 1260, pop(t - tb - 0.2))
    put(c, K.tag('MOSCOW', RED, 50), 700, 640, pop(t - 46.08))
def d_chelsea(c, t, tb):
    burst(c, 'che')
    for k, (sp, x) in enumerate(zip(C['chelsea'], [290, 540, 790])): put(c, sp, x, 1620, (0.9 if k != 1 else 1.0) * pop(t - tb - 0.1 * k, POP8), 'b')
def d_rain(c, t, tb):
    bg(c, 'st_moscow'); put(c, A['goal_big'], 540, 1470, 0.9)
    put(c, C['vds'], 540, 1500, 0.7, 'b'); rain(c, t)
def d_pens(c, t, tb):
    bg(c, 'st_moscow'); put(c, A['goal_big'], 540, 1470, 0.9); put(c, C['vds'], 540, 1500, 0.7, 'b'); put(c, A['ball'], 540, 1640)
    put(c, SB['pens'], 540, 880, pop(t - tb)); rain(c, t)
def d_terry(c, t, tb):
    bg(c, 'st_moscow'); put(c, A['goal_big'], 540, 1470, 0.9); put(c, C['vds'], 540, 1500, 0.7, 'b')
    hero(c, C['terry'], t, tb, 260, 1680, 0.85); put(c, A['ball'], 470, 1660); rain(c, t)
    if t >= 50.72: put(c, A['trophy_s'], 840, 960, pop(t - 50.72, POP8))
def d_slip(c, t, tb):
    bg(c, 'st_moscow'); put(c, A['goal_big'], 540, 1470, 0.9); put(c, C['vds'], 540, 1500, 0.7, 'b')
    f = ease_out((t - tb) / 0.35)
    put(c, C['terry_slip'], 300 + 40 * f, 1690 - 90 * f, 0.85, 'b', rot=-70 * f)
    if t >= 52.0:
        fb = ball_path(c, t, 52.0, 0.3, (470, 1660), (790, 1260), arc=80)
        if fb is not None and fb >= 1: put(c, A['impact'], 800, 1260, 0.7 * pop(t - 52.3)); put(c, K.tag('POST', RED, 50), 880, 1120, pop(t - 52.48))
    rain(c, t)
def d_save(c, t, tb):
    bg(c, 'st_moscow'); put(c, A['goal_big'], 540, 1470, 0.9)
    f = ease_out((t - 53.76) / 0.3) if t > 53.76 else 0
    put(c, C['vds_dive'], 540 - 230 * f, 1500 - 120 * f, 0.7, 'b', rot=70 * f)
    put(c, C['anelka'], 860, 1700, 0.8 * pop(t - 54.12, POP8), 'b')
    if t >= 54.28: put(c, K.tag('ANELKA', CHE, 46), 860, 1700 - C['anelka'].height * 0.8 - 50, pop(t - 54.28))
    if t >= 53.76:
        fb = ball_path(c, t, 53.76, 0.3, (720, 1640), (330, 1300), arc=40)
        if fb is not None and fb >= 1: put(c, A['impact'], 330, 1300, 0.6 * pop(t - 54.06)); put(c, K.stamp('SAVED', 90), 540, 1060, stamp_pop(t - 54.2))
    rain(c, t, 200)
def d_champions(c, t, tb):
    burst(c, 'gold'); put(c, A['trophy'], 540, 860, pop(t - tb, POP8))
    for k, (sp, x) in enumerate(zip(C['utd_up'], [270, 540, 810])): put(c, sp, x, 1680, 0.78 * pop(t - tb - 0.1 - 0.08 * k, POP8), 'b')
    confetti(c, t, tb + 0.2, 700)
def d_lasttime(c, t, tb):
    put(c, CARDS_BIG['utd'], 540, 980, pop(t - tb))
    if t >= 57.76: put(c, K.stamp('LAST TIME', 100, angle=-8), 540, 1300, stamp_pop(t - 58.32))
def d_honest(c, t, tb):
    hero(c, C['ronaldo'], t, tb, 300, 1560, 0.9); put(c, A['vs'], 540, 1180, pop(t - tb - 0.1)); hero(c, C['city'], t, tb + 0.15, 780, 1560, 0.9)
def d_scarier(c, t, tb):
    put(c, CARDS['utd'], 290, 1000, pop(t - tb)); put(c, label('United 2008'), 290, 1205, pop(t - tb))
    if t >= 61.92:
        put(c, A['vs'], 540, 1000, pop(t - 61.92)); put(c, CARDS['city'], 790, 1000, pop(t - 62.6)); put(c, label('City 2023'), 790, 1205, pop(t - 62.6))
    sparkles(c, t, [(120, 760), (960, 760), (120, 1260), (960, 1260)])
AV = None
def d_outro(c, t, tb):
    global AV
    if AV is None:
        av = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); g = ImageDraw.Draw(av); g.ellipse((0, 0, 399, 399), fill=(46, 111, 216)); g.ellipse((24, 24, 376, 376), fill=(190, 232, 250))
        hd = utd(7, 'quiff').crop((0, 0, 440, 330)); hd = hd.resize((int(hd.width * 0.66), int(hd.height * 0.66)), Image.LANCZOS)
        lay = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); lay.alpha_composite(hd, ((400 - hd.width) // 2, 80))
        m = Image.new('L', (400, 400), 0); ImageDraw.Draw(m).ellipse((24, 24, 376, 376), fill=255)
        av.paste(lay, (0, 0), Image.composite(lay.getchannel('A'), Image.new('L', (400, 400), 0), m)); AV = av
    put(c, AV, W / 2, 760, pop(t - tb, POP8))
    t_tap = tb + 0.45; on = t >= t_tap
    b = K.pill('FOLLOWING  ', (255, 122, 47), 70) if on else K.pill('FOLLOW', RED, 70)
    if on:
        g = ImageDraw.Draw(b); w_, h_ = b.size; g.line([(w_ - 62, h_ * 0.52), (w_ - 48, h_ * 0.68), (w_ - 22, h_ * 0.32)], fill=WHITE, width=9)
    put(c, b, W / 2, 1050, pop(t - tb - 0.05) * (0.93 if t_tap <= t < t_tap + 0.07 else 1.0))
    th = tb + 0.15
    if t >= th:
        f = min(1, (t - th) * FPS / 5); x = 1250 - (1250 - 700) * (1 - (1 - f) ** 3)
        put(c, HAND, x, 1230 + (18 if t_tap - 0.05 <= t < t_tap + 0.08 else 0))
    if on:
        confetti(c, t, t_tap, 1050)
        put(c, CARDS['city'], W / 2 - 60, 1540, 0.75 * pop(t - t_tap - 0.15, POP8))
        put(c, K.pill('PART 4', RED, 40), W / 2 + 50, 1425, pop(t - t_tap - 0.25))
        put(c, label('Man City 2023'), W / 2 - 60, 1700, pop(t - t_tap - 0.15))
def make_hand(w=190):
    SS = 2; im = Image.new('RGBA', (w * SS, int(w * 1.4) * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = SS * w / 150; skin = (247, 200, 160)
    g.rounded_rectangle((40 * s, 0, 72 * s, 110 * s), int(16 * s), fill=skin, outline=INK, width=int(5 * s))
    g.rounded_rectangle((20 * s, 70 * s, 130 * s, 170 * s), int(30 * s), fill=skin, outline=INK, width=int(5 * s))
    for k in range(3): g.arc(((72 + k * 18) * s, 70 * s, (98 + k * 18) * s, 105 * s), 180, 360, fill=INK, width=int(4 * s))
    g.rounded_rectangle((30 * s, 165 * s, 120 * s, 205 * s), int(8 * s), fill=(46, 111, 216), outline=INK, width=int(5 * s))
    return im.resize((w, int(w * 1.4)), Image.LANCZOS)
HAND = make_hand()

# ------------------------------------------------------------------ timeline
# (start, headline, colour, [(pill, colour, time)], drawer)
BEATS = [
    (0.00, None, None, [], d_title),
    (3.10, 'MAN UNITED 2008', UTD, [], d_namecard),
    (5.18, 'MAN UNITED 2008', UTD, [], d_trio),
    (6.82, "THEY DIDN'T BEAT YOU", INK, [], d_beat_you),
    (7.54, 'THEY TOOK YOUR SOUL', INK, [], d_soul),
    (8.46, 'UP FRONT', INK, [('A 23-YEAR-OLD RONALDO', RED, 9.02)], d_upfront),
    (10.74, '42 GOALS', INK, [('IN ONE SEASON', INK, 11.70)], d_42),
    (12.58, 'FROM THE WING', INK, [], d_wing),
    (13.46, 'HIS FREE KICKS WOBBLED', INK, [], d_freekick),
    (14.54, 'SO MUCH', INK, [("DAVID JAMES DIDN'T EVEN DIVE", (30, 60, 160), 15.10)], d_james),
    (16.70, 'HE JUST STOOD THERE', INK, [('AND WATCHED IT GO IN', INK, 17.54)], d_stood),
    (18.62, 'NEXT TO HIM', INK, [], d_nextto),
    (19.34, 'ROONEY AND TEVEZ', UTD, [], d_rooneytevez),
    (20.46, 'TWO LUNATICS', INK, [("WHO'D RUN THROUGH A BRICK WALL", RED, 21.34)], d_lunatics),
    (22.58, 'FOR A LOOSE BALL', INK, [], d_looseball),
    (23.34, 'AND IF YOU SOMEHOW', INK, [('GOT PAST THEM', INK, 24.14)], d_gotpast),
    (24.94, 'RIO FERDINAND', UTD, [], d_name(C['rio'], 'utd')),
    (25.94, 'VIDIC', UTD, [], d_name(C['vidic'], 'utd')),
    (26.46, 'VAN DER SAR', UTD, [], d_name(C['vds'], 'utd')),
    (27.22, 'VIDIC HEADED BALLS', INK, [("LIKE THEY'D INSULTED HIS MUM", RED, 28.18)], d_vidic_head),
    (29.46, 'AND ON THE TOUCHLINE', INK, [], d_touchline),
    (30.46, 'SIR ALEX FERGUSON', UTD, [], d_touchline),
    (31.70, 'LOSE AT HALF TIME', INK, [], d_halftime),
    (32.62, 'AND TEACUPS', INK, [('WOULD BE FLYING ACROSS THE DRESSING ROOM', RED, 33.30)], d_teacups),
    (34.94, 'IN THE SEMI-FINAL', INK, [('THEY MET BARCELONA', BARCA, 35.90)], d_semi),
    (37.10, 'MESSI', BARCA, [], d_name(C['messi'], 'barca')),
    (37.66, 'XAVI', BARCA_N, [], d_name(C['xavi'], 'xavi')),
    (38.22, 'INIESTA', BARCA, [], d_name(C['iniesta'], 'barca')),
    (38.94, 'TWO GAMES', INK, [("BARCELONA DIDN'T SCORE ONCE", BARCA, 39.58)], d_twogames),
    (41.40, 'SCHOLES SMASHED ONE IN', INK, [('FROM OUTSIDE THE BOX', RED, 42.54)], d_scholes),
    (43.66, 'DONE.', RED, [], d_done),
    (43.98, "HERE'S WHERE IT GETS MAD", INK, [], d_mad),
    (45.30, 'THE FINAL IN MOSCOW', INK, [], d_moscow),
    (46.54, 'CHELSEA', CHE, [], d_chelsea),
    (47.14, 'POURING RAIN', INK, [], d_rain),
    (47.90, 'PENALTIES', INK, [], d_pens),
    (48.58, 'JOHN TERRY STEPS UP', CHE, [('ONE KICK TO WIN THE CHAMPIONS LEAGUE', CHE, 49.78)], d_terry),
    (51.42, 'HE SLIPS', INK, [('HITS THE POST', RED, 51.98)], d_slip),
    (52.82, 'THEN VAN DER SAR', UTD, [('SAVES FROM ANELKA', INK, 53.74)], d_save),
    (54.82, 'UNITED ARE', UTD, [('CHAMPIONS OF EUROPE', (190, 150, 30), 55.38)], d_champions),
    (56.54, 'AND THAT WAS THE LAST TIME', INK, [('ANYONE WAS SCARED OF MAN UNITED', RED, 57.74)], d_lasttime),
    (59.42, 'SO BE HONEST', INK, [], d_honest),
    (60.22, 'WAS UNITED 2008', UTD, [], d_scarier),
    (61.90, 'SCARIER THAN', INK, [("CITY'S TREBLE TEAM?", RED, 62.58)], d_scarier),
    (63.50, None, None, [], d_outro),
]
HL = {i: (K.headline(b[1], b[2]) if b[1] else None) for i, b in enumerate(BEATS)}
PL = {i: [(K.pill(txt, col, 46), tp) for txt, col, tp in b[3]] for i, b in enumerate(BEATS)}
STARTS = [b[0] for b in BEATS]

def render(n):
    t = n / FPS
    bi = max(i for i, s in enumerate(STARTS) if s <= t + 1e-6); tb = BEATS[bi][0]
    c = Image.new('RGBA', (W, H), WHITE)
    BEATS[bi][4](c, t, tb)
    if bi == 1 and (t - tb) * FPS < 7:  # title grid fades out under the name card
        gh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d_title(gh, t, 0)
        gh.putalpha(gh.getchannel('A').point(lambda v: int(v * (1 - (t - tb) * FPS / 7))))
        base = Image.new('RGBA', (W, H), WHITE); base.alpha_composite(gh); base.alpha_composite(c); c = base
    if HL[bi] is not None:
        hl = HL[bi]; put(c, hl, W / 2, 290, pop(t - tb))
    for spr, tp in PL[bi]:
        if t >= tp: put(c, spr, W / 2, 452, pop(t - tp))
    return K.push_in(c, t - tb, 0.033 if bi == 0 else 0.055).tobytes()

if __name__ == '__main__':
    if len(sys.argv) > 3:  # stills mode
        times = [float(x) for x in sys.argv[3].split(',')]; w, h, cols = 216, 384, 8
        sheet = Image.new('RGB', (cols * w, ((len(times) + cols - 1) // cols) * (h + 16)), '#777'); d = ImageDraw.Draw(sheet)
        for k, tt in enumerate(times):
            im = Image.frombytes('RGB', (W, H), render(int(round(tt * FPS)))).resize((w, h), Image.LANCZOS)
            x, y = (k % cols) * w, (k // cols) * (h + 16); sheet.paste(im, (x, y + 16)); d.text((x + 3, y + 2), f'{tt:.2f}s', fill='white')
        sheet.save(sys.argv[4]); print('stills ok'); sys.exit()
    print(f'rendering {NF} frames', flush=True)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, fr in enumerate(pool.imap(render, range(NF), chunksize=4)):
            ff.stdin.write(fr)
            if k % 150 == 0: print(k, flush=True)
    ff.stdin.close(); ff.wait(); print('done')
