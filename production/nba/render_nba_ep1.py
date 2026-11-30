"""NBA "Every Scariest Team" episode 1 (20 s test): frame-by-frame renderer.

Follows STYLE_BIBLE_football_scariest_series.md:
  white bg, Anton headline + coloured pill, stick-figure players, hard cuts,
  back-out pop (5 frames, ~108% overshoot), constant ~5%/s push-in per beat.

usage: python3 render_nba_ep1.py <vo_times.json> <anton.ttf> <out_frames_pipe_cmd_ok> <out.mp4-video-only>
"""
import json, math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VO, ANTON, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
INTER = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
INTER_X = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
W, H, FPS = 1080, 1920, 30
SS = 2  # supersampling for hand-drawn sprites
INK = (18, 18, 18)
GOLD = (235, 195, 75)
RED = (225, 5, 25)
WHITE = (255, 255, 255)

TEAMS = {
    'bulls':    dict(kit=(206, 17, 65),  trim=WHITE,          num=WHITE,          tint=(255, 222, 228), name='BULLS',    label='Bulls 1996'),
    'lakers':   dict(kit=(253, 185, 39), trim=(85, 37, 131),  num=(85, 37, 131),  tint=(236, 226, 248), name='LAKERS',   label='Lakers 2001', card=(85, 37, 131)),
    'celtics':  dict(kit=(0, 122, 51),   trim=WHITE,          num=WHITE,          tint=(220, 242, 226), name='CELTICS',  label='Celtics 1986'),
    'warriors': dict(kit=(29, 66, 138),  trim=(255, 199, 44), num=(255, 199, 44), tint=(222, 232, 250), name='WARRIORS', label='Warriors 2017'),
}

T = {d['id']: d for d in json.load(open(VO))}
def ts(i): return T[i]['start']
END = T['follow']['end'] + 0.55
NF = int(math.ceil(END * FPS))

_fc = {}
def F(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

# ---------------------------------------------------------------- primitives
def text_sprite(txt, path, size, fill, stroke=0, stroke_fill=INK, track=0):
    f = F(path, size)
    if track:
        ws = [f.getbbox(c)[2] - f.getbbox(c)[0] for c in txt]
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    im = Image.new('RGBA', (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-l + 2, -t + 2), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def fit_text(txt, path, maxw, maxsize, minsize=40, **kw):
    s = maxsize
    while s > minsize:
        f = F(path, s); l, t, r, b = f.getbbox(txt)
        if r - l <= maxw: break
        s -= 4
    return text_sprite(txt, path, s, **kw)

def rrect(w, h, r, fill, outline=None, ow=0):
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((ow * SS // 2, ow * SS // 2, w * SS - 1 - ow * SS // 2, h * SS - 1 - ow * SS // 2), r * SS, fill=fill, outline=outline, width=ow * SS)
    return im.resize((w, h), Image.LANCZOS)

def pill(txt, bg, size=46, fg=WHITE):
    t = text_sprite(txt, ANTON, size, fg)
    w, h = t.width + 44, t.height + 26
    border = tuple(max(0, int(c * 0.7)) for c in bg[:3])
    p = rrect(w, h, 16, bg, border, 4)
    p.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return p

def stamp(txt, size=110, col=RED, angle=8):
    t = text_sprite(txt, ANTON, size, col)
    w, h = t.width + 60, t.height + 36
    im = rrect(w, h, 18, (255, 255, 255, 235), col, 10)
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)

def tag(txt, bg=INK, size=40, angle=-6):
    t = text_sprite('· ' + txt, ANTON, size, WHITE)
    w, h = t.width + 30, t.height + 18
    im = rrect(w, h, 10, bg, None, 0)
    im.alpha_composite(t, (15, (h - t.height) // 2))
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)

def basketball(d):
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); D = d * SS; lw = max(2, int(D * 0.045))
    g.ellipse((lw, lw, D - lw, D - lw), fill=(242, 133, 40), outline=INK, width=lw)
    g.line((D / 2, lw, D / 2, D - lw), fill=INK, width=lw)
    g.line((lw, D / 2, D - lw, D / 2), fill=INK, width=lw)
    g.arc((-D * 0.42, D * 0.12, D * 0.38, D * 0.88), -62, 62, fill=INK, width=lw)
    g.arc((D * 0.62, D * 0.12, D * 1.42, D * 0.88), 118, 242, fill=INK, width=lw)
    return im.resize((d, d), Image.LANCZOS)

# ---------------------------------------------------------------- characters
def player(team, number, hair='buzz', hair_col=INK, tall=1.0, wide=1.0, pose='hips', tache=False):
    tm = TEAMS[team]; kit, trim, numc = tm['kit'], tm['trim'], tm['num']
    w0, h0 = 420, 760
    im = Image.new('RGBA', (w0 * SS, h0 * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    s = SS
    def P(*xy): return [v * s for v in xy]
    lw = 8 * s
    cx = 210
    body_top, body_bot = 300, 300 + 190 * tall
    shorts_bot = body_bot + 95 * tall
    foot_y = shorts_bot + 150 * tall
    # shadow
    g.ellipse(P(cx - 120 * wide, foot_y + 10, cx + 120 * wide, foot_y + 40), fill=(225, 225, 225, 255))
    # legs
    for dx in (-38 * wide, 38 * wide):
        g.line(P(cx + dx, shorts_bot - 10, cx + dx, foot_y - 6), fill=INK, width=lw)
        g.rounded_rectangle(P(cx + dx - 16, foot_y - 70 * tall, cx + dx + 16, foot_y - 30 * tall), 6 * s, fill=WHITE, outline=INK, width=5 * s)
        sx = 1 if dx > 0 else -1
        g.rounded_rectangle(P(min(cx + dx - 22, cx + dx + 30 * sx), foot_y - 14, max(cx + dx + 22, cx + dx + 30 * sx), foot_y + 14), 12 * s, fill=INK)
    # arms
    sh_l, sh_r = (cx - 70 * wide, body_top + 30), (cx + 70 * wide, body_top + 30)
    if pose == 'up':
        hands = [(cx - 170 * wide, body_top - 150), (cx + 170 * wide, body_top - 150)]
        elbows = [(cx - 135 * wide, body_top - 50), (cx + 135 * wide, body_top - 50)]
    elif pose == 'down':
        hands = [(cx - 105 * wide, body_bot + 60), (cx + 105 * wide, body_bot + 60)]
        elbows = [(cx - 100 * wide, body_top + 110), (cx + 100 * wide, body_top + 110)]
    else:  # hands on hips
        hands = [(cx - 82 * wide, body_bot - 20), (cx + 82 * wide, body_bot - 20)]
        elbows = [(cx - 140 * wide, body_top + 105), (cx + 140 * wide, body_top + 105)]
    for sh, el, hd in zip((sh_l, sh_r), elbows, hands):
        g.line(P(*sh, *el), fill=INK, width=lw, joint='curve'); g.line(P(*el, *hd), fill=INK, width=lw)
        g.ellipse(P(hd[0] - 17, hd[1] - 17, hd[0] + 17, hd[1] + 17), fill=WHITE, outline=INK, width=5 * s)
    # shorts
    g.rounded_rectangle(P(cx - 92 * wide, body_bot - 20, cx + 92 * wide, shorts_bot), 14 * s, fill=kit, outline=INK, width=6 * s)
    g.line(P(cx, body_bot + 10, cx, shorts_bot), fill=INK, width=5 * s)
    for dx in (-80 * wide, 80 * wide):
        g.line(P(cx + dx, body_bot + 5, cx + dx, shorts_bot - 8), fill=trim, width=9 * s)
    # jersey (tank top)
    jw_t, jw_b = 78 * wide, 88 * wide
    poly = [(cx - jw_t, body_top), (cx - 38, body_top), (cx, body_top + 42), (cx + 38, body_top), (cx + jw_t, body_top),
            (cx + jw_b, body_bot), (cx - jw_b, body_bot)]
    g.polygon([(x * s, y * s) for x, y in poly], fill=kit, outline=INK, width=6 * s)
    g.line([(x * s, y * s) for x, y in [(cx - 38, body_top), (cx, body_top + 42), (cx + 38, body_top)]], fill=trim, width=9 * s)
    nf = F(ANTON, int(92 * s * min(1.0, wide)))
    g.text((cx * s, (body_top + (body_bot - body_top) * 0.56) * s), str(number), font=nf, fill=numc, anchor='mm', stroke_width=3 * s, stroke_fill=INK)
    # head
    hr = 118
    hx, hy = cx, 175
    if hair == 'mop':  # long blond mop behind head
        g.ellipse(P(hx - hr - 14, hy - hr - 10, hx + hr + 14, hy + 60), fill=hair_col, outline=INK, width=6 * s)
    g.ellipse(P(hx - hr, hy - hr, hx + hr, hy + hr), fill=WHITE, outline=INK, width=lw)
    # hair on top
    if hair in ('buzz', 'mop', 'fro', 'dyed'):
        top = [(hx - hr * 0.98, hy - 18)]
        n = 9 if hair != 'buzz' else 1
        for k in range(n + 1):
            a = math.pi + math.pi * k / n
            rr = hr + (26 if hair in ('fro', 'mop', 'dyed') and k % 2 else 10 if hair != 'buzz' else 6)
            top.append((hx + rr * math.cos(a), hy + rr * math.sin(a) * 0.98))
        top += [(hx + hr * 0.98, hy - 18)]
        if hair == 'buzz':
            g.chord(P(hx - hr - 4, hy - hr - 6, hx + hr + 4, hy + hr), 192, 348, fill=hair_col, outline=INK, width=5 * s)
        else:
            g.polygon([(x * s, y * s) for x, y in top], fill=hair_col, outline=INK, width=5 * s)
            g.chord(P(hx - hr + 2, hy - hr + 2, hx + hr - 2, hy + hr), 195, 345, fill=hair_col)
    elif hair == 'bald':
        g.arc(P(hx - 70, hy - 98, hx - 10, hy - 50), 200, 280, fill=(205, 205, 205), width=7 * s)
    # ears
    for sx in (-1, 1):
        ex = hx + sx * (hr + 2)
        g.ellipse(P(ex - 20, hy + 2, ex + 20, hy + 46), fill=WHITE, outline=INK, width=6 * s)
    g.ellipse(P(hx - hr + lw / s, hy - hr + 30, hx + hr - lw / s, hy + hr - lw / s), fill=None)
    # face
    for sx in (-1, 1):
        ex = hx + sx * 42
        g.ellipse(P(ex - 13, hy + 2, ex + 13, hy + 34), fill=INK)
        g.ellipse(P(ex - 6, hy + 6, ex + 2, hy + 14), fill=WHITE)
        g.line(P(ex - 22, hy - 22 - 3 * sx * 0, ex + 20, hy - 26), fill=INK, width=7 * s)
        g.ellipse(P(ex + sx * 26 - 22, hy + 46, ex + sx * 26 + 22, hy + 62), fill=(255, 190, 200))
    g.arc(P(hx - 10, hy + 38, hx + 6, hy + 54), 270, 90, fill=INK, width=5 * s)
    g.arc(P(hx - 34, hy + 50, hx + 34, hy + 92), 20, 160, fill=INK, width=7 * s)
    if tache:
        g.rounded_rectangle(P(hx - 40, hy + 58, hx + 40, hy + 72), 7 * s, fill=hair_col, outline=INK, width=3 * s)
    im = im.resize((w0, h0), Image.LANCZOS)
    if tall != 1.0 or wide != 1.0:
        pass
    return im.crop(im.getbbox())

# ---------------------------------------------------------------- stages
def sunburst(tint, cx=540, cy=1150, n=28):
    im = Image.new('RGB', (W, H), WHITE); g = ImageDraw.Draw(im)
    R = 2400
    for k in range(n):
        if k % 2: continue
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 0.55) / n
        g.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=tint)
    # fade out under headline zone
    mask = Image.new('L', (W, H), 0); gm = ImageDraw.Draw(mask)
    for y in range(H):
        a = 0 if y < 470 else min(255, int((y - 470) / 140 * 255))
        gm.line((0, y, W, y), fill=a)
    out = Image.new('RGB', (W, H), WHITE); out.paste(im, (0, 0), mask)
    return out.convert('RGBA')

def court(team_cols):
    rnd = random.Random(7)
    im = Image.new('RGB', (W, H), WHITE); g = ImageDraw.Draw(im)
    y0, y1 = 545, 760
    g.rectangle((0, y0, W, y1), fill=(240, 240, 240))
    pal = team_cols + [(250, 250, 250), (60, 60, 60), (230, 200, 160)]
    for row in range(7):
        for k in range(30):
            x = k * 38 + (19 if row % 2 else 0) + rnd.randint(-3, 3); y = y0 + 16 + row * 30 + rnd.randint(-2, 2)
            c = rnd.choice(pal)
            g.ellipse((x - 14, y - 14, x + 14, y + 14), fill=c, outline=(40, 40, 40), width=2)
    g.line((0, y1, W, y1), fill=INK, width=6)
    fy = 1250
    g.rectangle((0, fy, W, 1700), fill=(228, 176, 116))
    for k in range(0, W, 60):
        g.line((k, fy, k + (k % 120) - 40, 1700), fill=(214, 160, 100), width=3)
    g.line((0, fy, W, fy), fill=INK, width=6)
    g.arc((140, 1180, 940, 1830), 0, 180, fill=WHITE, width=8)
    g.rectangle((380, fy, 700, 1520), outline=WHITE, width=8)
    g.ellipse((420, 1440, 660, 1600), outline=WHITE, width=8)
    return im.convert('RGBA')

def team_card(team, size=330):
    tm = TEAMS[team]; bg = tm.get('card', tm['kit'])
    c = rrect(size, size, 26, bg, INK, 9)
    b = basketball(int(size * 0.55)); c.alpha_composite(b, ((size - b.width) // 2, int(size * 0.12)))
    t = fit_text(tm['name'], ANTON, size - 50, 74, fill=WHITE, stroke=5, stroke_fill=INK)
    c.alpha_composite(t, ((size - t.width) // 2, int(size * 0.70)))
    return c

def starburst(d, col=(255, 210, 60), pts=16):
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); R = d * SS / 2
    poly = []
    for k in range(pts * 2):
        a = math.pi * k / pts - math.pi / 2; r = R * (0.96 if k % 2 == 0 else 0.62)
        poly.append((R + r * math.cos(a), R + r * math.sin(a)))
    g.polygon(poly, fill=col, outline=INK, width=8 * SS)
    return im.resize((d, d), Image.LANCZOS)

def game_slot(state, d=92):
    if state == 'win': return basketball(d)
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); D = d * SS; lw = 5 * SS
    if state == 'empty':
        g.ellipse((lw, lw, D - lw, D - lw), outline=(190, 190, 190), width=lw)
    else:
        g.ellipse((lw, lw, D - lw, D - lw), fill=RED, outline=INK, width=lw)
        m = D * 0.3; g.line((m, m, D - m, D - m), fill=WHITE, width=lw * 2); g.line((D - m, m, m, D - m), fill=WHITE, width=lw * 2)
    return im.resize((d, d), Image.LANCZOS)

def tile(state, w=104):
    col = {'empty': (235, 235, 235), 'win': (76, 175, 80), 'loss': RED}[state]
    return rrect(w, w, 14, col, INK if state != 'empty' else (200, 200, 200), 4)

def record_bar(num, word, bg, w=560, h=120):
    b = rrect(w, h, 18, bg, INK, 6)
    n = text_sprite(num, ANTON, 92, WHITE); t = text_sprite(word, ANTON, 64, WHITE)
    b.alpha_composite(n, (40, (h - n.height) // 2)); b.alpha_composite(t, (w - t.width - 40, (h - t.height) // 2))
    return b

# ---------------------------------------------------------------- motion
POP5 = [0.35, 0.95, 1.08, 1.03, 1.0]
POP8 = [0.2, 0.62, 0.98, 1.10, 1.08, 1.02, 0.99, 1.0]
def pop(dt, keys=POP5):
    f = dt * FPS
    if f < 0: return 0
    if f >= len(keys) - 1: return 1.0
    i = int(f); return keys[i] + (keys[i + 1] - keys[i]) * (f - i)

def stamp_pop(dt):
    f = dt * FPS
    if f < 0: return 0
    return 1.0 + max(0.0, 0.35 * (1 - f / 4))

def put(canvas, spr, cx, cy, s=1.0, anchor='c', alpha=1.0):
    if s <= 0.01 or alpha <= 0: return
    if abs(s - 1) > 0.003:
        spr = spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.BICUBIC)
    if alpha < 1:
        spr = spr.copy(); a = spr.getchannel('A').point(lambda v: int(v * alpha)); spr.putalpha(a)
    x = int(cx - spr.width / 2)
    y = int(cy - spr.height / 2) if anchor == 'c' else int(cy - spr.height)
    canvas.alpha_composite(spr, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))

HEAD_Y, PILL_Y = 290, 452
def headline(txt, col=INK):
    return fit_text(txt, ANTON, 960, 176, fill=col)

# ---------------------------------------------------------------- assets
print('building assets...', flush=True)
A = {}
A['bulls'] = [player('bulls', 33, 'buzz'), player('bulls', 23, 'bald', tall=1.05), player('bulls', 91, 'dyed', hair_col=(124, 194, 66))]
A['shaq'] = player('lakers', 34, 'bald', tall=1.18, wide=1.25)
A['kobe'] = player('lakers', 8, 'fro')
A['celtics'] = [player('celtics', 32, 'buzz'), player('celtics', 33, 'mop', hair_col=(236, 200, 110), tache=True), player('celtics', '00', 'buzz', tall=1.1)]
A['dubs'] = [player('warriors', 11, 'buzz'), player('warriors', 30, 'fro', hair_col=(40, 30, 25)), player('warriors', 23, 'buzz')]
A['kd'] = player('warriors', 35, 'buzz', tall=1.2, wide=0.9, pose='up')
A['cards'] = {k: team_card(k) for k in TEAMS}
A['cards_big'] = {k: team_card(k, 400) for k in TEAMS}
A['burst'] = {k: sunburst(TEAMS[k]['tint']) for k in TEAMS}
A['burst']['gold'] = sunburst((255, 243, 200))
A['court_lakers'] = court([(253, 185, 39), (85, 37, 131)])
A['court_dubs'] = court([(29, 66, 138), (255, 199, 44)])
A['white'] = Image.new('RGBA', (W, H), WHITE)
A['mad_star'] = starburst(560)
A['mad_txt'] = text_sprite('MAD', ANTON, 200, RED, stroke=8)
A['slot'] = {k: game_slot(k) for k in ('empty', 'win', 'loss')}
A['tile'] = {k: tile(k) for k in ('empty', 'win', 'loss')}

def label(txt, size=40):
    return text_sprite(txt, INTER, size, INK)

# ---------------------------------------------------------------- beats
def draw_title(c, t, t_beat):
    hd = text_sprite('Every Scariest Team', INTER_X, 66, INK); hd2 = text_sprite('In NBA Explained', INTER_X, 66, INK)
    put(c, hd, W / 2, 330); put(c, hd2, W / 2, 410)
    order = ['bulls', 'lakers', 'celtics', 'warriors']
    for k, tm in enumerate(order):
        cx = 540 + (-190 if k % 2 == 0 else 190); cy = 690 + (k // 2) * 470
        put(c, A['cards'][tm], cx, cy)
        put(c, label(TEAMS[tm]['label']), cx, cy + 205)

def beat_team_intro(team, players, burst_key=None, stagger=(0.0, 0.17, 0.32)):
    def d(c, t, tb):
        c.alpha_composite(A['burst'][burst_key or team])
        xs = [300, 540, 780] if len(players) == 3 else [400, 680]
        for k, (p, x) in enumerate(zip(players, xs)):
            dt = t - tb - stagger[k]
            if dt < 0: continue
            s = 0.92 if (len(players) == 3 and k != 1) else 1.0
            put(c, p, x, 1600, s * pop(dt, POP8), 'b')
    return d

def beat_bulls_record(c, t, tb):
    t_and = tb + 0.62
    v = int(round(72 * min(1, max(0, (t - tb - 0.05) / 0.7))))
    put(c, text_sprite(str(v), ANTON, 330, GOLD), W / 2, 800, pop(t - tb))
    put(c, record_bar('72', 'WINS', (46, 125, 50)), W / 2, 1150, pop(t - tb - 0.25))
    put(c, record_bar('10', 'LOSSES', RED), W / 2, 1310, pop(t - t_and))

def beat_shaq_kobe(c, t, tb):
    c.alpha_composite(A['court_lakers'])
    put(c, A['shaq'], 390, 1620, pop(t - tb, POP8), 'b')
    put(c, A['kobe'], 720, 1620, pop(t - tb - 0.12, POP8), 'b')
    put(c, tag('SHAQ', (85, 37, 131), size=48), 390, 1620 - A['shaq'].height - 45, pop(t - tb - 0.05))
    put(c, tag('KOBE', (85, 37, 131), size=48, angle=5), 720, 1620 - A['kobe'].height - 45, pop(t - tb - 0.40))

def games_grid(c, t, t0, n, losses_at, fill_dur, cols, ycen, label_txt=None):
    rows = math.ceil(n / cols); gap = 112
    x0 = W / 2 - (cols - 1) * gap / 2; y0 = ycen - (rows - 1) * gap / 2
    for i in range(n):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap
        tf = t0 + fill_dur * i / n
        if i in losses_at:
            st = 'loss' if t >= tf else 'empty'
        else:
            st = 'win' if t >= tf else 'empty'
        s = pop(t - tf) if st != 'empty' else 1.0
        put(c, A['slot'][st], x, y, max(s, 0.01))

def beat_15_1(c, t, tb):
    games_grid(c, t, tb + 0.1, 16, {15}, 0.85, 4, 960)

def beat_home(c, t, tb):
    n, cols, gap = 41, 7, 118
    rows = math.ceil(n / cols); x0 = W / 2 - (cols - 1) * gap / 2; y0 = 1010 - (rows - 1) * gap / 2
    for i in range(n):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap
        tf = tb + 0.05 + 0.6 * i / n
        st = 'empty' if t < tf else ('loss' if i == 23 and t >= tb + 0.55 else 'win')
        put(c, A['tile'][st], x, y, pop(t - tf) if st != 'empty' else 1.0)
    ts_ = ts('allseason') + 0.25
    if t >= ts_:
        put(c, stamp('40-1', 130), W / 2, 1450, stamp_pop(t - ts_))

def beat_mad(c, t, tb):
    put(c, A['mad_star'], W / 2, 1000, pop(t - tb, POP8))
    put(c, A['mad_txt'], W / 2, 1000, pop(t - tb - 0.05, POP8))

def beat_73(c, t, tb):
    c.alpha_composite(A['burst']['gold'])
    v = int(round(73 * min(1, max(0, (t - tb - 0.35) / 0.9))))
    put(c, text_sprite(str(v), ANTON, 380, GOLD, stroke=0), W / 2, 960, pop(t - tb - 0.3))
    put(c, pill('WINS', INK, 52), W / 2, 1240, pop(t - tb - 1.2))

def beat_signed(c, t, tb):
    c.alpha_composite(A['court_dubs'])
    xs = [170, 420, 670]
    for k, (p, x) in enumerate(zip(A['dubs'], xs)):
        put(c, p, x, 1620, 0.86 * pop(t - tb - 0.06 * k, POP8), 'b')
    tk = ts('kd')
    if t >= tk:
        f = (t - tk) * FPS
        # drop in from above with a bounce
        y = 1620 if f >= 7 else 1620 - (1 - f / 7) ** 2 * 900
        sq = 1.0 if f < 7 else (1.06 if f < 9 else 1.0)
        put(c, A['kd'], 900, y, sq, 'b')
        put(c, tag('KD', (29, 66, 138), size=50), 860, 1620 - A['kd'].height - 40, pop(t - tk - 0.25))

def beat_16_1(c, t, tb):
    games_grid(c, t, tb + 0.08, 17, {16}, 0.75, 5, 960)
    t2 = tb + 0.88
    if t >= t2:
        put(c, stamp('16-1', 130, angle=-7), W / 2, 1290, stamp_pop(t - t2))

def beat_honest(c, t, tb):
    order = ['bulls', 'lakers', 'celtics', 'warriors']
    for k, tm in enumerate(order):
        cx = 540 + (-200 if k % 2 == 0 else 200); cy = 770 + (k // 2) * 470
        put(c, A['cards'][tm], cx, cy, pop(t - tb - 0.09 * k))
        put(c, label(TEAMS[tm]['label']), cx, cy + 205, pop(t - tb - 0.09 * k))
    tq = ts('who')
    if t >= tq:
        put(c, text_sprite('?', ANTON, 300, RED, stroke=10), W / 2, 1000, pop(t - tq, POP8))

def avatar(d=300):
    im = Image.new('RGBA', (d * SS, d * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); D = d * SS
    g.ellipse((0, 0, D - 1, D - 1), fill=(46, 111, 216)); g.ellipse((D * 0.06, D * 0.06, D * 0.94, D * 0.94), fill=(190, 232, 250))
    im = im.resize((d, d), Image.LANCZOS)
    p = player('warriors', 1, 'fro', hair_col=(70, 45, 30)).crop((0, 0, 420, 330))
    p = p.resize((int(p.width * 0.62), int(p.height * 0.62)), Image.LANCZOS)
    mask = Image.new('L', (d, d), 0); ImageDraw.Draw(mask).ellipse((d * 0.06, d * 0.06, d * 0.94, d * 0.94), fill=255)
    lay = Image.new('RGBA', (d, d), (0, 0, 0, 0)); lay.alpha_composite(p, ((d - p.width) // 2, int(d * 0.2)))
    im.paste(lay, (0, 0), Image.composite(lay.getchannel('A'), Image.new('L', (d, d), 0), mask))
    return im

def hand(w=150):
    im = Image.new('RGBA', (w * SS, int(w * 1.4) * SS), (0, 0, 0, 0)); g = ImageDraw.Draw(im); s = SS * w / 150
    skin = (247, 200, 160)
    g.rounded_rectangle((40 * s, 0, 72 * s, 110 * s), 16 * s, fill=skin, outline=INK, width=int(5 * s))
    g.rounded_rectangle((20 * s, 70 * s, 130 * s, 170 * s), 30 * s, fill=skin, outline=INK, width=int(5 * s))
    for k in range(3):
        g.arc(((72 + k * 18) * s, 70 * s, (98 + k * 18) * s, 105 * s), 180, 360, fill=INK, width=int(4 * s))
    g.rounded_rectangle((30 * s, 165 * s, 120 * s, 205 * s), 8 * s, fill=(46, 111, 216), outline=INK, width=int(5 * s))
    return im.resize((w, int(w * 1.4)), Image.LANCZOS)

A['avatar'] = avatar(400); A['hand'] = hand(190)
def follow_btn(on):
    if not on: return pill('FOLLOW', RED, 60)
    return pill('FOLLOWING  ✓', (255, 122, 47), 60)
def btn(on):
    bg = (255, 122, 47) if on else RED
    t = text_sprite('FOLLOWING' if on else 'FOLLOW', ANTON, 76, WHITE)
    w = t.width + (150 if on else 90); h = t.height + 44
    b = rrect(w, h, 22, bg, tuple(int(v * 0.7) for v in bg), 5)
    b.alpha_composite(t, (45, (h - t.height) // 2))
    if on:
        ck = Image.new('RGBA', (60 * SS, 60 * SS), (0, 0, 0, 0)); ImageDraw.Draw(ck).line([(8 * SS, 32 * SS), (24 * SS, 48 * SS), (52 * SS, 12 * SS)], fill=WHITE, width=10 * SS, joint='curve')
        ck = ck.resize((60, 60), Image.LANCZOS); b.alpha_composite(ck, (w - 95, (h - 60) // 2))
    return b
A['btn_on'] = btn(True); A['btn_off'] = btn(False)
CONF = [(random.Random(i).uniform(-330, 330), random.Random(i + 99).uniform(-300, 120), random.Random(i + 7).choice([RED, GOLD, (46, 111, 216), (76, 175, 80), (255, 122, 47)]), random.Random(i + 3).uniform(0, 360)) for i in range(60)]

def beat_outro(c, t, tb):
    put(c, A['avatar'], W / 2, 820, pop(t - tb, POP8))
    t_tap = tb + 0.48
    on = t >= t_tap
    b = A['btn_on'] if on else A['btn_off']
    put(c, b, W / 2, 1120, pop(t - tb - 0.05) * (0.93 if t_tap <= t < t_tap + 0.07 else 1.0))
    # hand slides in from the right, taps, slides a touch back
    th = tb + 0.18
    if t >= th:
        f = min(1, (t - th) * FPS / 5)
        x = 1250 - (1250 - 680) * (1 - (1 - f) ** 3)
        y = 1290 + (18 if t_tap - 0.05 <= t < t_tap + 0.08 else 0)
        put(c, A['hand'], x, y)
    if on:
        dt = t - t_tap
        g = ImageDraw.Draw(c)
        for (dx, dy, col, a) in CONF:
            k = min(1, dt * 3)
            x = W / 2 + dx * k; y = 1120 + dy * k + 260 * dt * dt
            g.rectangle((x - 7, y - 4, x + 7, y + 4), fill=col)
        if dt < 0.35:
            r = 140 + dt * 700
            g.ellipse((W / 2 - r, 1120 - r * 0.45, W / 2 + r, 1120 + r * 0.45), outline=(255, 122, 47), width=6)

# (start, headline, colour, [(pill text, colour, time)], drawer)
P = TEAMS
BEATS = [
    (0.0,                'TITLE', None, [], draw_title),
    (ts('bulls'),        "THE '96 BULLS", P['bulls']['kit'], [], beat_team_intro('bulls', A['bulls'])),
    (ts('won72'),        '72 AND 10', INK, [('REGULAR SEASON', INK, ts('won72') + 0.3)], beat_bulls_record),
    (ts('lakers'),       'THE 2001 LAKERS', (85, 37, 131), [], beat_team_intro('lakers', [A['shaq'], A['kobe']])),
    (ts('shaqkobe'),     'SHAQ AND KOBE', INK, [], beat_shaq_kobe),
    (ts('fifteen'),      '15 AND 1', INK, [('IN THE PLAYOFFS', RED, ts('playoffs'))], beat_15_1),
    (ts('celtics'),      "THE '86 CELTICS", P['celtics']['kit'], [], beat_team_intro('celtics', A['celtics'])),
    (ts('onehome'),      'LOST ONE HOME GAME', INK, [('ALL SEASON', RED, ts('allseason'))], beat_home),
    (ts('mad'),          "HERE'S WHERE IT GETS MAD", INK, [], beat_mad),
    (ts('warriors'),     'THE WARRIORS WON 73', P['warriors']['kit'], [], beat_73),
    (ts('signed'),       'THEN SIGNED', INK, [('KEVIN DURANT', (29, 66, 138), ts('kd'))], beat_signed),
    (ts('sixteen'),      '16 AND 1', INK, [('2017 PLAYOFFS', (190, 150, 30), ts('sixteen') + 0.25)], beat_16_1),
    (ts('honest'),       'SO BE HONEST', INK, [('WHO WAS THE SCARIEST?', RED, ts('who'))], beat_honest),
    (ts('follow'),       None, None, [], beat_outro),
]
HL = {i: (headline(b[1], b[2]) if b[1] and b[1] != 'TITLE' else None) for i, b in enumerate(BEATS)}
PL = {i: [(pill(txt, col), tp) for txt, col, tp in b[3]] for i, b in enumerate(BEATS)}

def render(n):
    t = n / FPS
    bi = max(i for i, b in enumerate(BEATS) if b[0] <= t + 1e-6)
    tb = BEATS[bi][0]
    c = Image.new('RGBA', (W, H), WHITE)
    # intro -> first beat crossfade (title card fades over 7 frames under the new beat)
    BEATS[bi][4](c, t, tb)
    if bi == 1 and (t - tb) * FPS < 5:
        ghost = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw_title(ghost, t, 0)
        a = ghost.getchannel('A').point(lambda v: int(v * (1 - (t - tb) * FPS / 5))); ghost.putalpha(a)
        c.alpha_composite(ghost)
    if HL[bi] is not None:
        put(c, HL[bi], W / 2, HEAD_Y, pop(t - tb))
    for spr, tp in PL[bi]:
        if t >= tp: put(c, spr, W / 2, PILL_Y, pop(t - tp))
    # constant slow push-in (~5%/s, easing slightly), reset each beat
    dt = t - tb
    z = 1 + 0.055 * dt - 0.006 * dt * dt
    if bi == 0: z = 1 + 0.033 * dt
    c = c.convert('RGB')
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        c = c.resize((zw, zh), Image.BICUBIC)
        ox, oy = (zw - W) // 2, int((zh - H) * 0.47)
        c = c.crop((ox, oy, ox + W, oy + H))
    return c

if __name__ == '__main__':
    print(f'rendering {NF} frames ({END:.2f}s)', flush=True)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    for n in range(NF):
        ff.stdin.write(render(n).tobytes())
        if n % 60 == 0: print(n, flush=True)
    ff.stdin.close(); ff.wait()
    print('done', OUT)
