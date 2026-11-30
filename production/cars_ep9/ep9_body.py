from compose_audi import pump
from compose_amg import chassis, stairs
from parts import part
import compose2 as _V

# Sync rule (30 Nov 2026): every visual starts exactly when its word starts (word onsets are snapped to the
# real sound by refine_onsets.py), never before, never after. Scene switches happen at the first word of the
# sentence that introduces them.


def between(t, a, b):
    return a <= t < b


def W0(p, k=1):
    """Start of a phrase (alias of ph), used for scene boundaries."""
    return ph(p, k)


# ----------------------------------------------------------------- car feature positions (fractions of the car bbox)
FEAT = {
    ('TARGA', 'rollbar'): (0.325, 0.16, 0.05, 0.17),
    ('TARGA', 'roof'): (0.455, 0.035, 0.11, 0.045),
    ('CABRIOLET', 'top'): (0.36, 0.13, 0.27, 0.15),
    ('GT3', 'wing'): (0.085, 0.19, 0.09, 0.10),
    ('GT3RS', 'wing'): (0.095, 0.15, 0.10, 0.13),
    ('GT3TOURING', 'wing'): (0.09, 0.22, 0.09, 0.09),
}


def feat_xy(info, key, sc, fx, fy):
    """Fraction of the car bbox (0 = rear/top, 1 = front/bottom) -> screen px."""
    im = _V.car_base(key, sc)
    f = sc / C.PX_MM_RENDER
    pad = 80 * f
    return info['x0'] + pad + fx * (im.width - 2 * pad), info['y0'] + pad + fy * (im.height - 2 * pad), im.width - 2 * pad, im.height - 2 * pad


def feat_circle(L, t, t0, cars, key, name, col=YEL):
    c = car_of(cars, key)
    if not c or t < t0:
        return None
    _, st, info = c
    fx, fy, rx, ry = FEAT[(key, name)]
    x, y, w, h = feat_xy(info, key, st['sc'], fx, fy)
    ellipse_draw(L, x, y, rx * w + 30, ry * h + 26, t - t0, col=col)
    return x, y, w, h


def red_x(L, x, y, s, tr, width=14):
    if tr < 0:
        return
    d = ImageDraw.Draw(L)
    p = ease_out(clamp01(tr / 0.25))
    d.line([(x - s, y - s), (x - s + 2 * s * p, y - s + 2 * s * p)], fill=RED, width=width)
    if tr > 0.12:
        q = ease_out(clamp01((tr - 0.12) / 0.25))
        d.line([(x + s, y - s), (x + s - 2 * s * q, y - s + 2 * s * q)], fill=RED, width=width)


# ----------------------------------------------------------------- small drawings
@functools.lru_cache(None)
def flag(kind, w=190):
    h = int(w * 0.62)
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = {'mexico': [(0, 104, 71), (255, 255, 255), (206, 17, 38)], 'italy': [(0, 146, 70), (255, 255, 255), (206, 43, 55)],
            'germany': None}[kind]
    if kind == 'germany':
        for i, c in enumerate([(20, 20, 20), (221, 0, 0), (255, 206, 0)]):
            d.rectangle((5, 5 + i * h / 3, w + 5, 5 + (i + 1) * h / 3), fill=c)
    else:
        for i, c in enumerate(cols):
            d.rectangle((5 + i * w / 3, 5, 5 + (i + 1) * w / 3, h + 5), fill=c)
        if kind == 'mexico':
            cx, cy = 5 + w / 2, 5 + h / 2
            d.ellipse((cx - h * 0.16, cy - h * 0.16, cx + h * 0.16, cy + h * 0.16), fill=(140, 90, 40), outline=(90, 60, 20), width=3)
    d.rectangle((5, 5, w + 5, h + 5), outline=INK, width=6)
    return im


@functools.lru_cache(None)
def warning(size=170):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(s / 2, s * 0.06), (s * 0.95, s * 0.9), (s * 0.05, s * 0.9)]
    d.polygon(pts, fill=(255, 205, 30))
    d.line(pts + [pts[0]], fill=INK, width=24, joint='curve')
    d.rounded_rectangle((s * 0.46, s * 0.33, s * 0.54, s * 0.66), radius=12, fill=INK)
    d.ellipse((s * 0.455, s * 0.72, s * 0.545, s * 0.81), fill=INK)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def weight(size=170):
    S = 3
    s = size * S
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((s * 0.38, s * 0.04, s * 0.62, s * 0.26), outline=INK, width=26)
    d.polygon([(s * 0.22, s * 0.24), (s * 0.78, s * 0.24), (s * 0.95, s * 0.94), (s * 0.05, s * 0.94)], fill=(80, 84, 92), outline=INK)
    d.line([(s * 0.22, s * 0.24), (s * 0.78, s * 0.24), (s * 0.95, s * 0.94), (s * 0.05, s * 0.94), (s * 0.22, s * 0.24)], fill=INK, width=20)
    d.text((s / 2, s * 0.62), 'KG', font=font(FONT_BLACK, int(s * 0.26)), fill=WHITE, anchor='mm')
    return im.resize((size, size), Image.LANCZOS)


def dunes(L, t, gy):
    d = ImageDraw.Draw(L)
    for layer, (col, h_, sp, step) in enumerate([((236, 206, 150), 200, 30, 520), ((222, 184, 120), 130, 80, 380)]):
        off = (t * sp) % step
        pts = [(-step - off, gy + 20)]
        x = -step - off
        rng = random.Random(layer + 3)
        while x < W + step:
            pts.append((x + step / 2, gy - h_ * rng.uniform(0.6, 1.0)))
            x += step
            pts.append((x, gy - h_ * 0.15))
        pts.append((W + step, gy + 20))
        d.polygon(pts, fill=col)
    d.rectangle((0, gy - 4, W, gy + 40), fill=(214, 172, 110))
    sun = icon('sun', 170)
    paste_clip(L, sun, 840, int(gy - 470))


def mini_turbo(L, x, y, tr, h=90):
    if tr < 0:
        return
    pop(L, part('TURBO', h=h), x, y, tr)


# ======================================================================= timeline
def build():
    SEGS.clear()
    a = ph
    seg('CARRERA', a('Carrera', 1), a('Add a 4') )                       # base 911 -> Panamericana -> Add an S
    seg('CARRERA', a('So a Carrera'), a('T means'))
    seg('CARRERAT', a('T means'), a('GTS sits'))
    seg('GTS', a('GTS sits'), a('Cabriolet'))
    seg('CABRIOLET', a('Cabriolet'), a('Targa is'))
    seg('TARGA', a('Targa is'), a('Now the'))
    seg('TURBO911', a('Turbo', 1), a('Every new'))
    seg('TURBO911', a("It's just"), a("Then there's"))
    seg('GT3', a("Then there's"), a('GT3 RS'))
    seg('GT3RS', a('GT3 RS'), a('Want one'), burnout=True)
    seg('GT3', a('Want one'), a("That's the GT3"), cruise=False)
    seg('GT3TOURING', a("That's the GT3"), a('And the Dakar'))
    seg('DAKAR', a('And the Dakar'), a('So a 911'))
    seg('TARGA', a('So a 911'), END)


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('Carrera', 1) + 0.45:
        hook(L, t)
    # backdrops
    if between(t, a("It's named"), a('Add an S')) or between(t, a("It's named", 2), a('Now the')) or between(t, a('So a 911'), END):
        mountains_road(L, t, GY)
    if between(t, a("Then there's"), a('GT3 RS')) or between(t, a('GT3 RS'), a('Want one')):
        race_track(L, t, GY)
    if between(t, a('And the Dakar'), a('So a 911')):
        dunes(L, t, GY)
    hidden = between(t, a('Add a 4'), a('So a Carrera')) or between(t, a('Every new'), a("It's just")) or \
        between(t, a('No turbos'), a('GT3 RS'))
    still = between(t, a('Want one'), a("That's the GT3"))
    roads = between(t, a("It's named"), a('Add an S')) or between(t, a("It's named", 2), a('Now the')) or \
        between(t, a("Then there's"), a('Want one')) or between(t, a('And the Dakar'), END)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and not still and not hidden and t >= a('Carrera', 1):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not roads:
            ground_line(L, t, GY)
    cars = {} if hidden else draw_cars(L, t)
    beats(L, t, cars)
    return L


def name_key(L, t, label, t0, style='yellow', size=84, hi_t=None):
    boxes = bar(L, t, [(label, style, size)], y=BAR_Y, t0=t0)
    if hi_t is not None:
        bx = boxes[0]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 26, bx[3] / 2 + 22, t - hi_t)
    return boxes


def keys_row(L, t, items, t0, size=74, gap=16):
    """items: (label, style, t_on). A key shows ghost until its word, then lights up exactly on it."""
    keys = [(l, s if t >= ton else 'ghost', size) for l, s, ton in items]
    return bar(L, t, keys, y=BAR_Y, t0=t0, gap=gap)


def circle_key(L, t, boxes, i, t0):
    if t >= t0:
        bx = boxes[i]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 22, bx[3] / 2 + 18, t - t0)


def beats(L, t, cars):
    a = ph
    # ---- Carrera is the base 911
    if between(t, a('Carrera', 1), a("It's named")):
        name_key(L, t, 'CARRERA', a('Carrera', 1), 'yellow', 84, hi_t=a('Carrera', 1))
    # ---- named after the Carrera Panamericana, a deadly road race in Mexico
    if between(t, a("It's named"), a('Add an S')):
        boxes = name_key(L, t, 'CARRERA', a("It's named") - 5, 'yellow', 70)
        tp = a('Panamericana')
        if t >= tp:
            pop(L, keycap('PANAMERICANA', 'yellow', 52), W / 2, BAR_Y + 105, t - tp)
            ellipse_draw(L, W / 2, BAR_Y + 50, 330, 120, t - tp)
        if t >= a('deadly'):
            pop(L, warning(150), 160, 500, t - a('deadly'))
        if t >= a('road race'):
            pop(L, icon('flag', 150), 540, 500, t - a('road race'))
        if t >= a('Mexico'):
            pop(L, flag('mexico', 190), 900, 500, t - a('Mexico'))
    # ---- Add an S -> more power
    if between(t, a('Add an S'), a('Add a 4')):
        tS = a('S', 1)
        boxes = keys_row(L, t, [('CARRERA', 'yellow', a('Add an S') - 9), ('S', 'red', tS)], a('Add an S') - 9)
        circle_key(L, t, boxes, 1, tS)
        flash(L, CX, GY - 120, t - tS)
        v = 0.25 + 0.45 * ease_out(clamp01((t - a('more power')) / 0.5)) if t >= a('more power') else 0.25
        gauge(L, 900, 470, 92, v + 0.02 * math.sin(t * 40))
    # ---- Add a 4 -> four-wheel drive
    if between(t, a('Add a 4'), a('So a Carrera')):
        t4 = a('4', 1)
        boxes = keys_row(L, t, [('CARRERA', 'yellow', 0), ('4', 'green', t4)], a('Add a 4') - 9)
        circle_key(L, t, boxes, 1, t4)
        chassis(L, t, a('Add a 4'), a('four-wheel', 1), cy=640)
    # ---- So a Carrera 4S is both
    if between(t, a('So a Carrera'), a('T means')):
        t4s = a('4S')
        boxes = keys_row(L, t, [('CARRERA', 'yellow', 0), ('4', 'green', t4s), ('S', 'red', t4s)], a('So a Carrera') - 9)
        if t >= a('both'):
            circle_key(L, t, boxes, 1, a('both'))
            circle_key(L, t, boxes, 2, a('both'))
    # ---- T means Touring: less weight, less luxury, built for driving
    if between(t, a('T means'), a('GTS sits')):
        tT = a('T', 1)
        boxes = keys_row(L, t, [('T', 'blue', tT)], tT, size=96)
        circle_key(L, t, boxes, 0, a('Touring', 1))
        if t >= a('Touring', 1):
            pop(L, keycap('TOURING', 'blue', 46), W / 2, BAR_Y + 100, t - a('Touring', 1))
        if t >= a('less weight'):
            tr = t - a('less weight')
            pop(L, weight(150), 190, 520, tr)
            if tr > 0.25:
                arrow_draw(L, (300, 460), (300, 590), tr - 0.25, col=(60, 170, 90), width=10)
        if t >= a('less luxury'):
            tr = t - a('less luxury')
            pop(L, icon('crown', 150), 880, 520, tr)
            red_x(L, 880, 520, 70, tr - 0.15)
        if t >= a('built for'):
            speed_lines(L, t, 400, GY - 20, 1.6, seed=21)
            v = clamp01((t - a('built for')) / 0.5)
            gauge(L, W / 2, 520, 86, 0.25 + 0.55 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---- GTS sits above the S
    if between(t, a('GTS sits'), a('and since')):
        tg = a('GTS', 1)
        boxes = keys_row(L, t, [('GTS', 'orange', tg)], tg, size=90)
        if t >= a('above'):
            stairs(L, t, a('above'), 1, x0=380, y0=560, sw=150, labels=('S', 'GTS'))
    # ---- since 2024 the first ever hybrid 911
    if between(t, a('and since'), a('Cabriolet')):
        keys_row(L, t, [('GTS', 'orange', 0)], a('and since') - 9, size=90)
        if t >= a('2024'):
            pop(L, keycap('2024', 'dark', 56), 170, 470, t - a('2024'))
        if t >= a('hybrid', 1):
            engine_anim(L, 470, 480, 0.42, t)
            battery_anim(L, 880, 480, 0.55, 0.55 + 0.1 * math.sin(t * 3), col=(60, 160, 255))
            energy_flow(L, (560, 480), (790, 480), t)
    # ---- Cabriolet is the full soft top
    if between(t, a('Cabriolet'), a('Targa is')):
        name_key(L, t, 'CABRIOLET', a('Cabriolet'), 'blue', 80, hi_t=a('Cabriolet'))
        feat_circle(L, t, a('soft top'), cars, 'CABRIOLET', 'top')
    # ---- Targa: roll bar and open roof
    if between(t, a('Targa is'), a("It's named", 2)):
        name_key(L, t, 'TARGA', a('Targa is'), 'blue', 84, hi_t=a('Targa is'))
        feat_circle(L, t, a('roll bar'), cars, 'TARGA', 'rollbar')
        if t >= a('open roof'):
            open_roof(L, t, cars, a('open roof'))
    # ---- named after the Targa Florio, a race in Sicily
    if between(t, a("It's named", 2), a('Now the')):
        name_key(L, t, 'TARGA', a("It's named", 2) - 5, 'blue', 70)
        tf = a('Florio')
        if t >= tf:
            pop(L, keycap('FLORIO', 'blue', 52), W / 2, BAR_Y + 105, t - tf)
            ellipse_draw(L, W / 2, BAR_Y + 50, 230, 120, t - tf)
        if t >= a('a race'):
            pop(L, icon('flag', 150), 280, 500, t - a('a race'))
        if t >= a('Sicily'):
            pop(L, flag('italy', 190), 800, 500, t - a('Sicily'))
    # ---- Now the weird one. Turbo.
    if between(t, a('Now the'), a('Turbo', 1)):
        for i, (x, y) in enumerate([(300, 380), (540, 330), (780, 380)]):
            if t >= a('weird') + i * 0.08:
                wob = math.sin(t * 6 + i) * 8
                pop(L, icon('question', 120), x, y + wob, t - a('weird') - i * 0.08)
    if between(t, a('Turbo', 1), a('Every new')):
        name_key(L, t, 'TURBO', a('Turbo', 1), 'red', 100, hi_t=a('Turbo', 1))
    # ---- Every new 911 already has turbos
    if between(t, a('Every new'), a('so Turbo')):
        cs = [('CARRERA', 230), ('CARRERAT', 540), ('GTS', 850)]
        for i, (k, x) in enumerate(cs):
            ta = a('new 911') + i * 0.12
            if t >= ta:
                draw_car(L, k, x + (1 - ease_out(clamp01((t - ta) / 0.35))) * 900, 760, 0.062, travel=t * 500)
            if t >= a('turbos', 1):
                mini_turbo(L, x, 560, t - a('turbos', 1) - i * 0.1, h=110)
    # ---- so Turbo isn't an engine anymore
    if between(t, a('so Turbo'), a("It's just")):
        name_key(L, t, 'TURBO', a('so Turbo'), 'red', 90)
        if t >= a("isn't"):
            eng = part('ENGINE', w=420)
            pop(L, eng, 540, 600, t - a("isn't"))
            red_x(L, 540, 600, 170, t - a('engine', 1))
    # ---- the name of the fastest road 911
    if between(t, a("It's just"), a('and the Turbo')):
        name_key(L, t, 'TURBO', a("It's just") - 5, 'red', 90)
        if t >= a('fastest'):
            v = clamp01((t - a('fastest')) / 0.5)
            gauge(L, 900, 470, 92, 0.3 + 0.55 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---- and the Turbo S is even faster
    if between(t, a('and the Turbo'), a("Then there's")):
        tS = a('S', 3)
        boxes = keys_row(L, t, [('TURBO', 'red', 0), ('S', 'red', tS)], a('and the Turbo') - 9)
        circle_key(L, t, boxes, 1, tS)
        flash(L, CX, GY - 120, t - tS)
        v = 0.85 + 0.1 * ease_out(clamp01((t - a('even faster')) / 0.5)) if t >= a('even faster') else 0.85
        gauge(L, 900, 470, 92, v + 0.02 * math.sin(t * 50))
    # ---- GT3, the track car
    if between(t, a("Then there's"), a('No turbos')):
        name_key(L, t, 'GT3', a('GT3', 1), 'yellow', 90, hi_t=a('GT3', 1))
    # ---- No turbos at all
    if between(t, a('No turbos'), a('and it revs')):
        name_key(L, t, 'GT3', a('No turbos') - 5, 'yellow', 80)
        tb = part('TURBO', h=320)
        pop(L, tb, 540, 600, t - a('No turbos'))
        red_x(L, 540, 600, 190, t - a('turbos', 2))
    # ---- revs to nine thousand
    if between(t, a('and it revs'), a('GT3 RS')):
        name_key(L, t, 'GT3', a('and it revs') - 5, 'yellow', 80)
        tn = a('nine thousand')
        v = 0.15 + 0.35 * ease_out(clamp01((t - a('revs')) / 0.4)) if t >= a('revs') else 0.15
        if t >= tn:
            v = 0.5 + 0.5 * ease_out(clamp01((t - tn) / 0.4))
        gauge(L, W / 2, 760, 240, min(1.0, v) - (0.015 * math.sin(t * 60) if t >= tn else 0), red_from=0.88, label='x1000 rpm')
    # ---- GT3 RS = RennSport, German for racing sport, plus a giant wing
    if between(t, a('GT3 RS'), a('Want one')):
        tR = a('RS', 1)
        boxes = keys_row(L, t, [('GT3', 'yellow', 0), ('R', 'red', tR), ('S', 'red', tR)], a('GT3 RS') - 9, gap=14)
        if t >= a('RennSport'):
            pop(L, tag('RENN', bg=RED, size=30), boxes[1][0], BAR_Y + 100, t - a('RennSport'))
            pop(L, tag('SPORT', bg=RED, size=30), boxes[2][0] + 30, BAR_Y + 160, t - a('RennSport') - 0.2)
        if t >= a('German'):
            pop(L, flag('germany', 150), 150, 470, t - a('German'))
        feat_circle(L, t, a('giant wing'), cars, 'GT3RS', 'wing')
    # ---- Want one without the wing?
    if between(t, a('Want one'), a("That's the GT3")):
        name_key(L, t, 'GT3', a('Want one'), 'yellow', 80)
        c = car_of(cars, 'GT3')
        if c and t >= a('without'):
            _, st, info = c
            fx, fy, rx, ry = FEAT[('GT3', 'wing')]
            x, y, w, h = feat_xy(info, 'GT3', st['sc'], fx, fy)
            ellipse_draw(L, x, y, rx * w + 30, ry * h + 26, t - a('without'))
            red_x(L, x, y, 60, t - a('the wing', 1))
    # ---- That's the GT3 Touring
    if between(t, a("That's the GT3"), a('And the Dakar')):
        tt = a('Touring', 2)
        boxes = keys_row(L, t, [('GT3', 'yellow', 0), ('TOURING', 'blue', tt)], a("That's the GT3") - 9, gap=14)
        circle_key(L, t, boxes, 1, tt)
    # ---- Dakar: desert, raised suspension, off-road tyres
    if between(t, a('And the Dakar'), a('So a 911')):
        name_key(L, t, 'DAKAR', a('Dakar'), 'orange', 90, hi_t=a('Dakar'))
        c = car_of(cars, 'DAKAR')
        if c and t >= a('raised'):
            _, st, info = c
            draw_car(L, 'CARRERA', st['cx'], GY, st['sc'], ghost=True)     # same 911, normal height, for comparison
            arrow_draw(L, (info['x0'] + info['w'] * 0.5, GY + 8), (info['x0'] + info['w'] * 0.5, GY - 95), t - a('raised'), col=(60, 170, 90), width=10)
        if c and t >= a('off-road'):
            _, st, info = c
            fx_, fy_ = info['front']
            r = CAR_META['DAKAR']['wheel_r'] * st['sc'] / C.PX_MM_RENDER * 2
            ellipse_draw(L, fx_, fy_, r + 14, r + 14, t - a('off-road'))
    # ---- recap: 911 Targa 4 GTS
    if between(t, a('So a 911'), END):
        items = [('911', 'red', a('911', 7)), ('TARGA', 'blue', a('Targa', 3)), ('4', 'green', a('4', 2)), ('GTS', 'orange', a('GTS', 2))]
        boxes = keys_row(L, t, items, a('So a 911') - 0.4, size=62, gap=12)
        cues = [(a('hybrid', 2), 3), (a('open roof', 2), 1), (a('four-wheel', 2), 2), (a('more power', 2), 3)]
        cur = None
        for tt, i in cues:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if t >= a('hybrid', 2) and t < a('open roof', 2):
            battery_anim(L, 160, 470, 0.5, 0.6 + 0.1 * math.sin(t * 3), col=(60, 160, 255))
        if t >= a('open roof', 2):
            open_roof(L, t, cars, a('open roof', 2))
        if t >= a('more power', 2):
            v = clamp01((t - a('more power', 2)) / 0.5)
            gauge(L, 910, 470, 86, 0.3 + 0.6 * ease_out(v) + 0.02 * math.sin(t * 40))


def open_roof(L, t, cars, t0):
    """Targa roof panel lifts off the car (the roof area becomes open), with a circle on the opening."""
    c = car_of(cars, 'TARGA')
    if not c:
        return
    _, st, info = c
    fx, fy, rx, ry = FEAT[('TARGA', 'roof')]
    x, y, w, h = feat_xy(info, 'TARGA', st['sc'], fx, fy)
    bw, bh = rx * w * 2, max(ry * h * 2, 8)
    box = (int(x - bw / 2), int(y - bh / 2), int(x + bw / 2), int(y + bh / 2))
    panel = L.crop(box)
    a = np.asarray(L).copy()
    a[box[1]:box[3], box[0]:box[2], 3] = 0                   # roof panel removed -> open
    L.paste(Image.fromarray(a))
    p = ease_out(clamp01((t - t0) / 0.5))
    paste_clip(L, panel, box[0], int(box[1] - 70 * p))
    ellipse_draw(L, x, y, bw / 2 + 24, 40, t - t0 - 0.3)
