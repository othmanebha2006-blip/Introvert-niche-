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
A.update(cal96=K.calendar('', '1996', 380), cal_jan=K.calendar('JAN', '1996', 700), qcard=qcard(), qcard_s=qcard(300),
         trophies=[obrien(300), obrien(300), obrien(300)])

def s_title(c, t, ts): c.alpha_composite(TITLE, (0, (H - TITLE.height) // 2))
def s_name(c, t, ts): c.alpha_composite(NAMEC, (0, (H - NAMEC.height) // 2))
def s_imagine(c, t, ts):
    c.alpha_composite(BG['white'] if 'white' in BG else Image.new('RGBA', (W, H), WHITE)); c.alpha_composite(BG['floor'])
    ch(c, 'kid', rig.pose('hips'), 540, GROUND, 1.1, t=t, t_in=4.44, face=dict(eyes='open', mouth='smile'), tagtxt='YOU', tag_t=4.92)
    if t >= 6.00: put(c, K.tag('1996', BLK, 50, angle=6), 820, 880, pop(t - 6.00))
def s_schedule(c, t, ts):
    if t >= 7.56: put(c, schedule(t, 8.56), 540, 1120, pop(t - 7.56, POP8) * (1.0 + (0.04 * math.sin((t - 8.56) * 14) if 8.56 <= t < 8.9 else 0)))
def s_losing(c, t, ts):
    c.alpha_composite(BG['bulls'])
    h = ch(c, 'kid', rig.pose('chest'), 540, 1700, 1.35, t=t, face=dict(eyes='squeeze', mouth='frown', brows='worried'))
    sweat(c, t, h, 1.35, 1); sweat(c, t + 0.5, h, 1.35, -1)
    if t >= 10.00: put(c, K.stamp('LOSING', 110), 540, 1020, stamp_pop(t - 10.00))
def s_howmuch(c, t, ts):
    sb = K.scoreboard('YOU', '?', 'CHI', '?', GREY, BULLS, 'FINAL'); put(c, sb, 540, 1000, pop(t - 10.32))
    if t >= 11.92: put(c, K.text_sprite('?', K.ANTON, 300, RED, stroke=8), 540, 1350, pop(t - 11.92, POP8) * (1 + 0.05 * math.sin(t * 8)))
def s_duo(c, t, ts):
    c.alpha_composite(BG['bulls'])
    h = ch(c, 'jordan', rig.pose('hips'), 330 if t >= 14.44 else 540, GROUND, 1.05, t=t, t_in=12.68, face=dict(eyes='half', mouth='smirk'), tagtxt='JORDAN', tag_t=12.68)
    if h and t >= 14.04: put(c, A['crown'], h[0], h[1] - 230, pop(t - 14.04, POP8))
    if t >= 14.88:
        h2 = ch(c, 'pippen', rig.pose('chest'), 760, GROUND, 1.0, t=t, t_in=14.88, face=dict(eyes='open', mouth='smile'), tagtxt='PIPPEN', tag_t=14.88)
        if h2 and t >= 15.68: put(c, A['badge'], h2[0] + 170, h2[1] + 40, pop(t - 15.68, POP8))
def s_contract(c, t, ts):
    sf = 0 if t < 19.16 else (t - 19.16) / 0.5
    if t >= 17.76: put(c, contract(sf, t >= 19.84), 540, 1120, pop(t - 17.76, POP8))
    if t >= 16.96 and t < 17.76: put(c, K.text_sprite('!!!', K.ANTON, 300, RED, stroke=8), 540, 1100, pop(t - 16.96, POP8))
def s_badboy(c, t, ts):
    c.alpha_composite(BG['pistons'])
    ch(c, 'rodman_det', rig.pose('chest'), 540, GROUND, 1.1, t=t, t_in=20.32, face=dict(brows='angry', mouth='frown'), tagtxt='RODMAN', tag_t=20.32)
    if t >= 20.84: put(c, K.stamp('BAD BOY', 110, angle=-8), 540, 1720, stamp_pop(t - 20.84))
def s_beating(c, t, ts):
    c.alpha_composite(BG['pistons'])
    hit = 22.40
    if t < hit:
        ch(c, 'jordan', rig.pose('stand'), 680, GROUND, 1.0, t=t, face=dict(eyes='open', mouth='line', gx=-1))
    else:
        sit = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=6, y=0, x=0, tilt=8)
        h = ch(c, 'jordan', sit, 740, GROUND - 40, 1.0, t=t, anchor='hip', shadow=False, idle=False, face=dict(eyes='squeeze', mouth='frown', brows='worried'))
        stars_orbit(c, t, h)
        if t < hit + 0.45: put(c, A['impact'], 610, 1150, pop(t - hit, POP8))
    ch(c, 'rodman_det', rig.pose('up') if t >= hit else rig.run_pose(t * 18, 0.6), 400 if t < hit else 470, GROUND, 1.05, t=t, idle=t >= hit + 0.3,
       face=dict(brows='angry', mouth='teeth', gx=1))
    if t >= 23.04: put(c, K.tag('BULLS', BULLS, 46), 740, 900, pop(t - 23.04))
def s_jersey(c, t, ts):
    c.alpha_composite(BG['bulls'])
    green = t >= 25.36
    h = ch(c, 'rodman' if green else 'rodman_black', rig.pose('hips'), 540, GROUND, 1.12, t=t, t_in=23.92,
           face=dict(mouth='laugh' if green else 'smirk', brows='angry', eyes='open'), tagtxt='RODMAN', tag_t=23.92)
    if h and green and t < 25.9:
        for k in range(5): a = k * 1.25 + t * 2; put(c, A['spark'], h[0] + 150 * math.cos(a), h[1] - 120 + 60 * math.sin(a), pop(t - 25.36 - 0.04 * k))
def s_explode(c, t, ts):
    c.alpha_composite(BG['bulls'])
    ch(c, 'jordan', rig.pose('hips'), 230, GROUND, 0.95, t=t, face=dict(eyes='wide', mouth='o', brows='worried', gx=1))
    ch(c, 'rodman', rig.pose('stand'), 850, GROUND, 0.95, t=t, face=dict(eyes='wide', mouth='o', brows='worried', gx=-1))
    lit = t < 27.64
    shake = 10 * math.sin(t * 50) if 26.96 <= t < 27.48 else 0
    if t >= 26.40: put(c, bomb(t, lit), 540 + shake, 1300, pop(t - 26.40, POP8))
    if not lit:
        g = ImageDraw.Draw(c); f = min(1, (t - 27.64) / 0.6)
        for k in range(3): r = 16 + 18 * f; g.ellipse((640 - r + k * 14, 1160 - 90 * f - r - k * 30, 640 + r + k * 14, 1160 - 90 * f + r - k * 30), fill=(205, 205, 210, int(255 * (1 - f))))
        put(c, K.stamp("IT DIDN'T", 100, angle=-8), 540, 960, stamp_pop(t - 27.64))
def s_rebound(c, t, ts):
    c.alpha_composite(BG['bulls'])
    put(c, A['hoop'], 540, 1000)
    dt = t - 28.40; jumping = 0 <= dt < 0.55
    jump = math.sin(min(1, dt / 0.55) * math.pi) * 260 if jumping else 0
    p = rig.pose('up', y=-jump, th=(-12, 18), kb=(30, 50)) if jumping else (rig.pose('up') if dt >= 0.55 else rig.pose('chest'))
    h = ch(c, 'rodman', p, 540, GROUND, 1.0, t=t, idle=not jumping, face=dict(mouth='teeth' if jumping else 'laugh', brows='angry', gy=-1 if dt < 0.55 else 0))
    if dt >= 0: ball_at(c, h[0], h[1] - 210, sc=0.9)
    else: ball_at(c, 470 + 60 * math.sin(t * 6), 1020 - 80 * (t - 28.0), sc=0.9)
    if t >= 30.64: put(c, K.tag('#1 REBOUNDER', RED, 50, angle=-5), h[0], h[1] - 330, pop(t - 30.64))
def s_scorer(c, t, ts):
    c.alpha_composite(BG['bulls'])
    put(c, A['hoop'], 780, 1000)
    dt = t - 31.32; jumping = 0 <= dt < 0.6
    jump = math.sin(min(1, dt / 0.6) * math.pi) * 220 if jumping else 0
    p = rig.pose('up', y=-jump, th=(-14, 14), kb=(30, 30)) if jumping else rig.pose('hips' if dt >= 0.6 else 'chest')
    h = ch(c, 'jordan', p, 400, GROUND, 1.05, t=t, idle=not jumping, face=dict(eyes='half', mouth='smirk', gx=1))
    if 0 <= dt < 0.45: ball_at(c, h[0] + 60, h[1] - 220, sc=0.9)
    elif dt >= 0.45:
        f = min(1, (dt - 0.45) / 0.4); ball_at(c, h[0] + 60 + (780 - h[0] - 60) * f, h[1] - 220 - 200 * math.sin(f * math.pi) + (1050 - h[1] + 220) * f, sc=0.85)
    else: ball_at(c, 400 + 110, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
    if t >= 32.08: put(c, K.tag('#1 SCORER', RED, 50, angle=-5), 400, 760, pop(t - 32.08))
def s_alldef(c, t, ts):
    c.alpha_composite(BG['bulls'])
    for k, (n, x, f) in enumerate((('jordan', 240, dict(eyes='half', mouth='smirk')), ('pippen', 540, dict(brows='angry')), ('rodman', 840, dict(mouth='laugh', brows='angry')))):
        h = ch(c, n, rig.pose('chest'), x, GROUND, 0.95, t=t, t_in=32.64 + 0.12 * k, face=f)
        if h and t >= 33.68 + 0.12 * k: put(c, A['badge'], x, h[1] - 250, pop(t - 33.68 - 0.12 * k, POP8))
def s_noscore(c, t, ts):
    c.alpha_composite(BG['bulls'])
    put(c, A['hoop'], 780, 1000)
    ch(c, 'pippen', rig.pose('up'), 700, GROUND, 1.0, t=t, face=dict(brows='angry', mouth='teeth', gx=-1))
    ch(c, 'kid', rig.pose('up' if t >= 35.12 else 'chest'), 300, GROUND, 1.0, t=t, face=dict(eyes='wide', mouth='o', brows='worried', gx=1))
    if t >= 35.12:
        f = min(1, (t - 35.12) / 0.28); ball_at(c, 330 + 330 * f, 1100 - 160 * math.sin(f * math.pi * 0.8), sc=0.85)
    if t >= 35.40:
        put(c, A['impact'], 650, 1000, pop(t - 35.40, POP8) * 0.7)
        g = ImageDraw.Draw(c); s_ = pop(t - 35.50)
        g.line((780 - 170 * s_, 870, 780 + 170 * s_, 1130), fill=RED, width=24); g.line((780 + 170 * s_, 870, 780 - 170 * s_, 1130), fill=RED, width=24)
def s_nostop(c, t, ts):
    c.alpha_composite(BG['bulls'])
    run = t < 36.64
    if run:
        x = 150 + 500 * ease_out((t - 36.00) / 0.64)
        h = ch(c, 'jordan', rig.run_pose(t * 22), x, GROUND, 1.0, t=t, idle=False, face=dict(eyes='half', mouth='smirk', gx=1))
        ball_at(c, x + 110, GROUND - 60 - 120 * abs(math.sin(t * 9)), sc=0.85)
        ch(c, 'kid', rig.pose('wide' if 'wide' in rig.POSES else 'up'), 700, GROUND, 0.95, t=t, face=dict(eyes='wide', mouth='o', brows='worried', gx=-1))
    else:
        sit = dict(ua=(-30, 30), fa=(20, -20), th=(88, 92), kb=(0, 0), lean=-6, y=0, x=0, tilt=-6)
        h = ch(c, 'kid', sit, 640, GROUND - 40, 0.95, t=t, anchor='hip', shadow=False, idle=False, face=dict(eyes='wide', mouth='o', brows='worried'))
        stars_orbit(c, t, h)
        ch(c, 'jordan', rig.pose('hips'), 920, GROUND, 1.0, t=t, face=dict(eyes='half', mouth='smirk', gx=-1))
def s_41(c, t, ts):
    w, l = tiles_grid(c, t, 37.72, 44, {12, 27, 43}, 0.75, 8, 100, 1000)
    if t >= 37.72: put(c, K.text_sprite(f'{w}-{l}', K.ANTON, 200, INK), 540, 1460)
def s_18(c, t, ts):
    n = 0
    for i in range(18):
        x = 540 + ((i % 9) - 4) * 108; y = 960 + (i // 9) * 130; tf = 39.12 + 0.48 * i / 18
        if t >= tf: put(c, A['ball'], x, y, pop(t - tf)); n += 1
        else: ImageDraw.Draw(c).ellipse((x - 40, y - 40, x + 40, y + 40), outline=(215, 215, 215), width=4)
    put(c, K.text_sprite(str(n), K.ANTON, 260, RED), 540, 1400)
def s_january(c, t, ts):
    put(c, A['cal_jan'], 540, 1100, pop(t - 40.08))
    x0, y0 = 540 - 3 * 86, 990
    for i in range(14):
        tf = 40.60 + 0.6 * i / 14; x = x0 + (i % 7) * 86; y = y0 + (i // 7) * 110
        if t >= tf: put(c, A['ball_s'], x, y, pop(t - tf))
    if t >= 41.40: put(c, K.stamp('0 LOSSES', 110), 540, 1300, stamp_pop(t - 41.40))
def s_home(c, t, ts):
    if t >= 41.92: put(c, K.tag('HOME GAMES', BLK, 48, angle=0), 540, 660, pop(t - 41.92))
    tiles_grid(c, t, 41.92, 41, {18, 35}, 0.55, 7, 104, 1080, loss_times={18: 42.24, 35: 42.56})
    if t >= 43.04: put(c, K.stamp('ALL SEASON', 110), 540, 1110, stamp_pop(t - 43.04))
CRAZY = K.text_sprite('CRAZY', K.ANTON, 150, RED, stroke=7)
def s_crazy(c, t, ts):
    put(c, A['mad_star'], 540, 1000, pop(t - ts, POP8) * 1.05); put(c, CRAZY, 540, 1000, pop(t - 44.56, POP8))
def s_7210(c, t, ts):
    count(c, t, 45.04, 0.6, 72, 960, GOLD, 400)
    if t >= 45.80: put(c, K.text_sprite('WINS', K.ANTON, 90, INK), 540, 1240, pop(t - 45.80))
    if t >= 46.20: put(c, K.text_sprite('10 LOSSES', K.ANTON, 110, RED), 540, 1420, pop(t - 46.20))
def s_bars(c, t, ts):
    g = ImageDraw.Draw(c); base = 1560; y70 = base - (70 - 40) * 22
    for k, (lab, val, col, t0) in enumerate((('LAKERS \'72', 69, (150, 150, 160), 46.92), ('BULLS \'96', 72, BULLS, 47.60))):
        x = 360 + k * 360; f = min(1, max(0, (t - t0) / 0.45)); hgt = (val - 40) * 22 * ease_out(f)
        if f > 0:
            g.rounded_rectangle((x - 100, base - hgt, x + 100, base), 14, fill=col, outline=INK, width=6)
            put(c, K.text_sprite(str(int(round(40 + (val - 40) * ease_out(f)))), K.ANTON, 110, INK), x, base - hgt - 80)
            put(c, K.text_sprite(lab, K.ANTON, 54, INK), x, base + 50)
    if t >= 48.12:
        for x in range(120, int(120 + 860 * min(1, (t - 48.12) / 0.2)), 40): g.line((x, y70, x + 22, y70), fill=RED, width=8)
        put(c, K.text_sprite('70', K.ANTON, 80, RED), 110, y70 - 55, pop(t - 48.12))
def s_20yrs(c, t, ts):
    if t >= 49.24:
        v = int(round(1996 + 20 * ease_out(min(1, (t - 49.24) / 0.9)))); put(c, K.text_sprite(str(v), K.ANTON, 300, INK), 540, 960, pop(t - 49.24))
    if t >= 49.68: put(c, K.tag('20 YEARS', RED, 56), 540, 1180, pop(t - 49.68))
    if t >= 50.76:
        put(c, CARDS['bulls'], 540, 1480, 0.7 * pop(t - 50.76, POP8)); put(c, A['crown'], 540, 1290, 0.8 * pop(t - 50.86, POP8))
def s_po(c, t, ts):
    losses = {5, 9, 14}; lt = {5: 52.20, 9: 52.30, 14: 52.44}
    tiles_grid(c, t, 51.24, 18, losses, 0.9, 6, 120, 980, 100, loss_times=lt)
    if t >= 52.88: put(c, K.text_sprite('3', K.ANTON, 340, RED, stroke=8), 540, 1430, pop(t - 52.88, POP8))
def s_finals(c, t, ts):
    c.alpha_composite(BG['sonics'])
    ch(c, 'jordan', rig.pose('hips'), 260, GROUND, 1.0, t=t, t_in=53.44, face=dict(eyes='half', mouth='smirk', gx=1))
    if t >= 55.28:
        put(c, A['vs'], 540, 1180, pop(t - 55.28))
        ch(c, 'payton', rig.pose('chest'), 800, GROUND, 1.0, t=t, t_in=55.28, face=dict(brows='angry', gx=-1), tagtxt='SEATTLE', tagcol=SONICS)
    for k, tf in enumerate((54.56, 54.68, 54.80)):
        if t >= tf: put(c, tile(f'G{k + 1}', GREEN, 120), 540 + (k - 1) * 140, 860, pop(t - tf, POP8))
def s_series(c, t, ts):
    res = [('G1', GREEN, 55.76), ('G2', GREEN, 55.76), ('G3', GREEN, 55.76), ('G4', RED, 55.92), ('G5', RED, 56.10), ('G6', GREEN, 56.64)]
    for k, (lab, col, tf) in enumerate(res):
        if t >= tf: put(c, tile(lab, col, 140), 540 + (k - 2.5) * 160, 980, pop(t - tf, POP8) if k >= 3 else 1.0)
    if t >= 56.64:
        put(c, K.tag('HOME', BLK, 50), 540 + 2.5 * 160, 840, pop(t - 56.64))
        ch(c, 'jordan', rig.pose('up'), 540, GROUND + 60, 0.6, t=t, t_in=56.64, face=dict(eyes='happy', mouth='laugh'))
def s_mvps(c, t, ts):
    c.alpha_composite(BG['bulls'])
    ch(c, 'jordan', rig.pose('up'), 540, GROUND, 1.0, t=t, face=dict(eyes='happy', mouth='laugh'), tagtxt='JORDAN', tag_t=56.92)
    for k, (tf, x, y) in enumerate(((57.64, 190, 960), (58.80, 540, 760), (59.88, 890, 960))):
        if t >= tf: put(c, A['mvp'][k], x, y, pop(t - tf, POP8))
LOSS_RS = {7, 16, 27, 33, 41, 50, 58, 64, 71, 79}; LOSS_PO = {87, 93, 98}
def s_100(c, t, ts):
    wins = 0
    for i in range(100):
        tf = 60.44 + 0.9 * i / 82 if i < 82 else 61.04 + 0.45 * (i - 82) / 18
        x = 540 + ((i % 10) - 4.5) * 76; y = 700 + (i // 10) * 76
        if t >= tf:
            lost = i in LOSS_RS or i in LOSS_PO
            put(c, small_tile(RED if lost else (GREEN if i < 82 else (255, 190, 40)), 62), x, y, pop(t - tf)); wins += 0 if lost else 1
        else: ImageDraw.Draw(c).rounded_rectangle((x - 31, y - 31, x + 31, y + 31), 10, outline=(215, 215, 215), width=3)
    if t >= 61.04: put(c, K.tag('PLAYOFFS', (200, 140, 20), 44, angle=0), 540, 1420, pop(t - 61.04))
    if t >= 61.52: put(c, K.text_sprite('87', K.ANTON, 200, GREEN, stroke=6, stroke_fill=INK), 400, 1610, pop(t - 61.52))
    if t >= 62.56: put(c, K.text_sprite('13', K.ANTON, 200, RED, stroke=6, stroke_fill=INK), 680, 1610, pop(t - 62.56))
    if t >= 62.56: put(c, K.text_sprite('-', K.ANTON, 200, INK), 540, 1600)
def s_titles(c, t, ts):
    for k, (yr, tf) in enumerate((('1996', 63.92), ('1997', 65.36), ('1998', 65.56))):
        if t >= tf:
            x = 540 + (k - 1) * 300; put(c, A['trophies'][k], x, 1150, pop(t - tf, POP8))
            put(c, K.tag(yr, BULLS if k == 0 else RED, 48), x, 1380, pop(t - tf - 0.05))
    if t >= 64.32 and t < 64.64: put(c, K.text_sprite('JUST THE START', K.ANTON, 90, RED), 540, 1560, pop(t - 64.32))
def s_honest(c, t, ts):
    c.alpha_composite(BG['floor'])
    h = ch(c, 'jordan', rig.pose('hips'), 540, GROUND, 1.1, t=t, face=dict(eyes='half', mouth='smirk', gx=0.5))
    if t >= 66.64: put(c, K.text_sprite('?', K.ANTON, 260, RED, stroke=8), h[0] + 230, h[1] - 180, pop(t - 66.64, POP8) * (1 + 0.05 * math.sin(t * 8)))
def s_cards(c, t, ts):
    if t >= 67.48: put(c, A['qcard'], 290, 1050, pop(t - 67.48, POP8))
    if t >= 67.92: put(c, K.text_sprite('TODAY', K.ANTON, 54, INK), 290, 1270, pop(t - 67.92))
    if t >= 68.12: put(c, A['vs'], 540, 1050, pop(t - 68.12))
    if t >= 68.40: put(c, CARDS['bulls'], 790, 1050, pop(t - 68.40, POP8))
    if t >= 68.76: put(c, K.text_sprite('BULLS 1996', K.ANTON, 54, BULLS), 790, 1270, pop(t - 68.76))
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

SHOTS = [(0.0, 'title', s_title), (2.92, 'name', s_name), (4.44, 'imagine', s_imagine), (7.04, 'sched', s_schedule), (8.96, 'losing', s_losing),
         (10.32, 'score', s_howmuch), (12.24, 'duo', s_duo), (16.48, 'contract', s_contract), (20.20, 'det', s_badboy), (21.28, 'det', s_beating),
         (23.44, 'arena', s_jersey), (25.96, 'arena', s_explode), (28.00, 'arena', s_rebound), (30.92, 'arena', s_scorer), (32.48, 'arena', s_alldef),
         (34.76, 'arena2', s_noscore), (36.00, 'arena2', s_nostop), (37.12, 'stats', s_41), (38.72, 'stats', s_18), (39.92, 'jan', s_january),
         (41.76, 'home', s_home), (43.68, 'crazy', s_crazy), (45.04, 'n72', s_7210), (46.92, 'bars', s_bars), (48.92, 'yrs', s_20yrs),
         (50.96, 'po', s_po), (53.16, 'sonics', s_finals), (55.76, 'series', s_series), (56.92, 'mvp', s_mvps), (60.44, 'grid', s_100),
         (63.44, 'titles', s_titles), (66.28, 'honest', s_honest), (67.08, 'cards', s_cards), (69.95, 'outro', s_outro)]
CAPS = [
    ("IMAGINE@4.44 YOU'RE@4.92 AN@5.08 NBA@5.20 TEAM@5.64", INK, 'IN@5.84 1996@6.00', RED),
    ('YOU@7.04 CHECK@7.20', INK, 'THE@7.44 SCHEDULE@7.56', INK),
    ('YOU@8.08 SEE@8.24', INK, 'THE@8.44 BULLS@8.56', BULLS),
    ('YOU@8.96 ALREADY@9.12 KNOW@9.56', INK, "YOU'RE@9.76 LOSING@10.00", RED),
    ('THE@10.32 ONLY@10.48 QUESTION@10.76', INK, 'BY@11.44 HOW@11.68 MUCH?@11.92', RED),
    ('MICHAEL@12.24 JORDAN@12.68', BULLS, 'THE@13.12 BEST@13.28 PLAYER@13.52 ON@13.84 THE@13.92 PLANET@14.04', INK),
    ('SCOTTIE@14.44 PIPPEN@14.88', BULLS, 'THE@15.24 BEST@15.40 SIDEKICK@15.68 EVER@16.16', INK),
    ('AND@16.48 THEN...@16.72', INK, 'THE@16.96 CRAZIEST@17.16 MOVE@17.76 IN@18.00 NBA@18.16 HISTORY@18.60', RED),
    ('THEY@19.00 SIGNED@19.16', INK, 'DENNIS@19.48 RODMAN@19.84', BULLS),
    ('A@20.20 DETROIT@20.32', PISTONS, 'BAD@20.84 BOY@21.08', RED),
    ('THE@21.28 GUY@21.44 WHO@21.68 SPENT@21.84 YEARS@22.16', INK, 'BEATING@22.40 UP@22.80 THE@22.92 BULLS@23.04', RED),
    ('NOW@23.44 HE@23.60 WAS@23.76 WEARING@23.92', INK, 'THEIR@24.24 JERSEY@24.40', BULLS),
    ('WITH@24.88 BRIGHT@25.04', INK, 'GREEN@25.36 HAIR@25.68', (40, 160, 70)),
    ('EVERYONE@25.96 SAID@26.40', INK, 'IT@26.64 WOULD@26.80 EXPLODE@26.96', RED),
    ("IT@27.48 DIDN'T.@27.64", RED, None, None),
    ('RODMAN@28.00 GRABBED@28.40', BULLS, 'EVERY@28.76 REBOUND@29.04 IN@29.48 SIGHT@29.64', INK),
    ('HE@29.88 LED@30.04', INK, 'THE@30.24 WHOLE@30.40 LEAGUE@30.64', RED),
    ('JORDAN@30.92 LED@31.32 THE@31.52 LEAGUE@31.60', BULLS, 'IN@31.92 SCORING@32.08', RED),
    ('AND@32.48 ALL@32.64 THREE@32.88 MADE@33.12', INK, 'THE@33.32 ALL-DEFENSIVE@33.48 FIRST@34.24 TEAM@34.52', INK),
    ("SO@34.76 YOU@34.96 COULDN'T@35.12", INK, 'SCORE@35.40 ON@35.72 THEM@35.84', RED),
    ("AND@36.00 YOU@36.20 COULDN'T@36.32", INK, 'STOP@36.64 THEM@36.92', RED),
    ('THEY@37.12 STARTED@37.32', INK, '41@37.72 AND@38.32 3@38.48', RED),
    ('THEY@38.72 WON@38.92', INK, '18@39.12 STRAIGHT@39.60', RED),
    ('IN@39.92 JANUARY@40.08', INK, "THEY@40.60 DIDN'T@40.76 LOSE@41.08 ONCE@41.40", RED),
    ('AT@41.76 HOME@41.92', INK, '2@42.24 LOSSES@42.56', RED),
    ('ALL@43.04 SEASON.@43.24', INK, None, None),
    ("HERE'S@43.68 WHERE@44.04 IT@44.20 GETS@44.32 CRAZY@44.56", INK, None, None),
    ('72@45.04 WINS@45.80', INK, '10@46.20 LOSSES@46.44', RED),
    ('NOBODY@46.92 HAD@47.44 EVER@47.60', INK, 'WON@47.84 70@48.12 GAMES@48.56', RED),
    ('AND@48.92 FOR@49.08 20@49.24 YEARS@49.68', INK, 'NOBODY@49.96 WON@50.48 MORE@50.76', RED),
    ('IN@50.96 THE@51.12 PLAYOFFS@51.24', INK, 'THEY@51.72 LOST@51.92 3@52.20 GAMES@52.44', RED),
    ('3.@52.88', RED, None, None),
    ('IN@53.16 THE@53.32 FINALS@53.44', INK, 'THEY@54.00 WENT@54.16 UP@54.36 3-0@54.56 ON@55.08 SEATTLE@55.28', SONICS),
    ('THEN@55.76 FINISHED@55.92 THEM@56.32', INK, 'AT@56.48 HOME@56.64', RED),
    ('JORDAN@56.92 TOOK@57.40 MVP.@57.64', BULLS, None, None),
    ('ALL-STAR@58.28 MVP.@58.80', BULLS, None, None),
    ('FINALS@59.32 MVP.@59.88', BULLS, None, None),
    ('COUNTING@60.44 THE@60.88 PLAYOFFS@61.04', INK, '87@61.52 WINS@62.16 13@62.56 LOSSES@63.00', RED),
    ('AND@63.44 THIS@63.60 WAS@63.76', INK, 'JUST@63.92 THE@64.16 START@64.32', RED),
    ('THEY@64.64 WON@64.80 THE@64.96 NEXT@65.12', INK, 'TWO@65.36 TITLES@65.56 TOO@66.04', RED),
    ('SO@66.28 BE@66.48 HONEST...@66.64', INK, None, None),
    ('COULD@67.08 ANY@67.24 TEAM@67.48 TODAY@67.76', INK, 'BEAT@68.12 BULLS@68.40 1996?@68.76', BULLS),
    ('@69.95', None, None, None),
]
