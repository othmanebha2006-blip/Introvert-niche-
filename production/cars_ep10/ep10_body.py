from compose_audi import pump
from compose_amg import person
from parts import part
import compose2 as _V

# Sync rule: every visual starts exactly when its word starts (onsets snapped by refine_onsets.py).


def between(t, a, b):
    return a <= t < b


# ======================================================================= hook (two-row badge layout)
def hook(L, t):
    t_brand = ph('Land', 1)
    t_out = ph('Land Rover', 2)
    im, bb, k = hook_car()
    z = hook_zoom(min(t, t_out))
    ax, ay = HOOK_ZOOM_ANCHOR
    zim = im.resize((int(im.width * z), int(im.height * z)), Image.BICUBIC) if z > 1.001 else im
    slide = ease_in(clamp01((t - t_out) / 0.4))
    bx0 = W / 2 - im.width / 2
    X = lambda x: ax + (x - ax) * z - slide * (W + 400)
    Y = lambda y: ay + (y - ay) * z
    paste_clip(L, zim, int(X(bx0)), int(Y(HOOK_TOP)))

    def scr(p):
        x, y = src_to_screen(p, bx0)
        return X(x), Y(y)
    for p in TAIL_LIGHTS:
        x, y = scr(p)
        glow(L, x, y, 30 * z, 0.75 + 0.25 * math.sin(t * 5))
    keys = [hook_key(lbl, tp, bt, size=58) for lbl, (tp, bt), _, _ in HOOK_BADGES]
    rows = {}
    for i, (_, _, _, r) in enumerate(HOOK_BADGES):
        rows.setdefault(r, []).append(i)
    target = {}
    for r, idx in rows.items():
        total = sum(keys[i].width for i in idx) + 14 * (len(idx) - 1)
        x = W / 2 - total / 2
        for i in idx:
            target[i] = (x + keys[i].width / 2, BAR_Y - 100 + r * 95)
            x += keys[i].width + 14
    fade = 1 - clamp01((t - t_out) / 0.35)
    for i, ((lbl, (tp, bt), org, r), kk) in enumerate(zip(HOOK_BADGES, keys)):
        ta = t_brand + i * 0.26                       # first badge exactly on 'Land'
        if t < ta:
            continue
        ox, oy = scr(org)
        burst(L, ox, oy, t - ta, tp)
        p = ease_back(clamp01((t - ta) / 0.45))
        sc = lerp(0.25, 1.0, p)
        cx, cy = lerp(ox, target[i][0], ease_out(clamp01((t - ta) / 0.45))), lerp(oy, target[i][1], p)
        kim = kk if abs(sc - 1) < 0.01 else kk.resize((max(1, int(kk.width * sc)), max(1, int(kk.height * sc))), Image.BILINEAR)
        if fade < 1:
            a = np.asarray(kim).copy(); a[..., 3] = (a[..., 3] * fade).astype(np.uint8); kim = Image.fromarray(a)
        if fade > 0:
            paste_clip(L, kim, int(cx - kim.width / 2), int(cy - kim.height / 2))


# ======================================================================= helpers
def feat_xy(info, key, sc, fx, fy):
    im = _V.car_base(key, sc)
    f = sc / C.PX_MM_RENDER
    pad = 80 * f
    return info['x0'] + pad + fx * (im.width - 2 * pad), info['y0'] + pad + fy * (im.height - 2 * pad), im.width - 2 * pad, im.height - 2 * pad


def circle_on(L, t, t0, cars, key, fx, fy, rx, ry, col=YEL):
    c = car_of(cars, key)
    if not c or t < t0:
        return
    _, st, info = c
    x, y, w, h = feat_xy(info, key, st['sc'], fx, fy)
    ellipse_draw(L, x, y, rx * w, ry * h, t - t0, col=col)


def red_x(L, x, y, s, tr, width=14):
    if tr < 0:
        return
    d = ImageDraw.Draw(L)
    p = ease_out(clamp01(tr / 0.25))
    d.line([(x - s, y - s), (x - s + 2 * s * p, y - s + 2 * s * p)], fill=RED, width=width)
    if tr > 0.12:
        q = ease_out(clamp01((tr - 0.12) / 0.25))
        d.line([(x + s, y - s), (x + s - 2 * s * q, y - s + 2 * s * q)], fill=RED, width=width)


def name_key(L, t, label, t0, style='yellow', size=84, hi_t=None):
    boxes = bar(L, t, [(label, style, size)], y=BAR_Y, t0=t0)
    if hi_t is not None:
        bx = boxes[0]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 26, bx[3] / 2 + 22, t - hi_t)
    return boxes


def keys_row(L, t, items, t0, size=74, gap=16, y=None):
    keys = [(l, s if t >= ton else 'ghost', size) for l, s, ton in items]
    return bar(L, t, keys, y=BAR_Y if y is None else y, t0=t0, gap=gap)


def circle_key(L, t, boxes, i, t0):
    if t >= t0:
        bx = boxes[i]
        ellipse_draw(L, bx[0], bx[1], bx[2] / 2 + 22, bx[3] / 2 + 18, t - t0)


def ghost_behind(L, key, front_key, align='rear'):
    Lf = CAR_META[front_key]['L'] * SC
    Lg = CAR_META[key]['L'] * SC
    cx = CX - Lf / 2 + Lg / 2 if align == 'rear' else CX + Lf / 2 - Lg / 2
    draw_car(L, key, cx, GY, SC, ghost=True)


@functools.lru_cache(None)
def flag_china(w=190):
    h = int(w * 0.66)
    im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, w + 5, h + 5), fill=(222, 41, 16))
    cx, cy, r = 5 + w * 0.17, 5 + h * 0.27, h * 0.15
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.4
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 222, 0))
    d.rectangle((5, 5, w + 5, h + 5), outline=INK, width=6)
    return im


def veil(L, t, t0, cars, key, full_t=None):
    """A grey cloth drops over the car (the prototypes were hidden)."""
    c = car_of(cars, key)
    if not c or t < t0:
        return
    _, st, info = c
    x0, y0, w, h = feat_xy(info, key, st['sc'], 0, 0)
    p = ease_out(clamp01((t - t0) / 0.6))
    cover = 0.55 if full_t is None or t < full_t else 0.55 + 0.45 * ease_out(clamp01((t - full_t) / 0.4))
    over = Image.new('RGBA', L.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    top = y0 - 30 - (1 - p) * 400
    bottom = top + 30 + h * cover + 30
    pts = [(x0 - 20, bottom)]
    for k in range(13):
        xx = x0 - 20 + (w + 40) * k / 12
        pts.append((xx, top + 20 + 12 * math.sin(k * 1.3 + t * 2)))
    pts.append((x0 + w + 20, bottom))
    for k in range(13):
        xx = x0 + w + 20 - (w + 40) * k / 12
        pts.append((xx, bottom + 10 * math.sin(k * 1.7 + t * 1.5)))
    d.polygon(pts, fill=(150, 152, 158, 235))
    for k in range(1, 6):
        xx = x0 + w * k / 6
        d.line([(xx, top + 30), (xx + 10, bottom - 5)], fill=(120, 122, 128, 235), width=4)
    d.line(pts + [pts[0]], fill=INK + (255,), width=5)
    L.alpha_composite(over)


def trims(L, t, items):
    """Three steps going up (SE, HSE, AUTOBIOGRAPHY); each step lights on its word."""
    d = ImageDraw.Draw(L)
    base_y, x0, sw = 820, 150, 250
    for i, (lab, ton) in enumerate(items):
        if t < ton:
            continue
        p = ease_back(clamp01((t - ton) / 0.35))
        hgt = (110 + i * 120) * p
        x = x0 + i * (sw + 30)
        d.rounded_rectangle((x, base_y - hgt, x + sw, base_y), radius=12, fill=(255, 210, 31) if i == len([1 for _, tt in items if t >= tt]) - 1 else (240, 240, 240),
                            outline=INK, width=6)
        if p > 0.6:
            k = keycap(lab, 'gold' if i == 2 else 'dark', 40 if len(lab) > 4 else 50, pad=14)
            paste_clip(L, k, int(x + sw / 2 - k.width / 2), int(base_y - hgt - k.height - 8))
    return x0 + 2 * (sw + 30) + sw / 2, base_y - 350


# ======================================================================= timeline
def build():
    SEGS.clear()
    a = ph
    seg('RANGEROVER', a('The Range Rover'), a('The Range Rover Sport'))
    SEGS[-1]['shine_at'] = a('flagship')
    seg('RRSPORT', a('The Range Rover Sport'), a('The Velar'))
    seg('VELAR', a('The Velar'), a('The Evoque'))
    seg('EVOQUE', a('The Evoque'), a('Velar was'))
    seg('PROTOTYPE1969', a('Velar was'), a('Defender comes'), cruise=False)
    seg('DEFENDER110', a('Those numbers'), a('The 90'))
    seg('DEFENDER90', a('The 90'), a('the 110 is'))
    seg('DEFENDER110', a('the 110 is'), a('and the 130'))
    seg('DEFENDER130', a('and the 130'), a('The Discovery is'))
    seg('DISCOVERY', a('The Discovery is'), a('The Discovery Sport'))
    seg('DISCOVERYSPORT', a('The Discovery Sport'), a('Then the badge'))
    seg('RANGEROVER', a('S V'), a('And the Freelander'))
    SEGS[-1]['shine_at'] = a('top')
    seg('FREELANDER', a('And the Freelander'), a('So a Range'))
    seg('RRSPORT', a('So a Range'), a('And if you'))


# ======================================================================= scenes
DEF3 = [('DEFENDER90', '90', 1), ('DEFENDER110', '110', 1), ('DEFENDER130', '130', 1)]


def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('Land Rover', 2) + 0.45:
        hook(L, t)
    if between(t, a('The Evoque'), a('Velar was')):
        city(L, t, GY + 4)
    if between(t, a('So a Range'), a('And if you')):
        mountains_road(L, t, GY)
    hidden = between(t, a('Land Rover', 2), a('The Range Rover')) or between(t, a('Defender comes'), a('Those numbers')) or \
        between(t, a('Then the badge'), a('S V'))
    still = between(t, a('Velar was'), a('Defender comes'))
    roads = between(t, a('So a Range'), a('And if you'))
    quiet = between(t, a('The Evoque'), a('Velar was'))
    active = [s for s in SEGS if seg_state(s, t)]
    if active and not still and not hidden and not quiet and t >= a('The Range Rover'):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not roads:
            ground_line(L, t, GY)
    # ghosts behind (true scale comparisons)
    if between(t, a('shorter'), a('The Velar')):
        ghost_behind(L, 'RANGEROVER', 'RRSPORT')
    if between(t, a('longer back'), a('The Discovery is')):
        ghost_behind(L, 'DEFENDER110', 'DEFENDER130', align='front')
    if between(t, a('smaller'), a('Then the badge')):
        ghost_behind(L, 'DISCOVERY', 'DISCOVERYSPORT')
    cars = {} if hidden else draw_cars(L, t)
    beats(L, t, cars)
    return L


def beats(L, t, cars):
    a = ph
    # ---- Land Rover isn't really one brand anymore. It's three.
    if between(t, a('Land Rover', 2), a('The Range Rover')):
        t_one = a('one brand')
        lr = keycap('LAND ROVER', 'green', 84)
        pop(L, lr, W / 2, BAR_Y, t - a('Land Rover', 2))
        if t >= a("isn't"):
            red_x(L, W / 2, BAR_Y, 70, t - a("isn't"))
        three = [('RANGE ROVER', 'blue', a('Range Rover', 3), 'RANGEROVER', icon('crown', 110), a('luxury', 1)),
                 ('DEFENDER', 'green', a('Defender', 1), 'DEFENDER110', icon('rocks', 120), a('off road')),
                 ('DISCOVERY', 'orange', a('Discovery', 1), 'DISCOVERY', None, a('families'))]
        if t >= a('three'):
            for i, (lab, st, ton, key, ic, tic) in enumerate(three):
                x = 190 + i * 350
                pop(L, keycap(lab, st if t >= ton else 'ghost', 40, pad=14), x, 470, t - a('three') - i * 0.08)
                if t >= ton:
                    draw_car(L, key, x + (1 - ease_out(clamp01((t - ton) / 0.35))) * 700, 800, 0.058, travel=t * 500)
                if t >= tic:
                    if ic is not None:
                        pop(L, ic, x, 610, t - tic)
                    else:
                        for j in range(3):
                            pp = person('fam%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110)][j]).resize((70, 80))
                            pop(L, pp, x - 70 + j * 70, 610, t - tic - j * 0.08)
    # ---- Range Rover flagship
    if between(t, a('The Range Rover'), a('The Range Rover Sport')):
        name_key(L, t, 'RANGE ROVER', a('Range Rover', 4), 'blue', 80, hi_t=a('Range Rover', 4))
        c = car_of(cars, 'RANGEROVER')
        if c and t >= a('flagship'):
            _, st, info = c
            drop(L, icon('crown', 140), st['cx'] - 40, info['top'] - 50, t - a('flagship'), from_y=-150)
    # ---- Range Rover Sport shorter and sportier
    if between(t, a('The Range Rover Sport'), a('The Velar')):
        tS = a('Sport', 1)
        boxes = keys_row(L, t, [('RANGE ROVER', 'blue', 0), ('SPORT', 'red', tS)], a('The Range Rover Sport') - 9, size=70)
        circle_key(L, t, boxes, 1, tS)
        if t >= a('sportier'):
            v = clamp01((t - a('sportier')) / 0.5)
            gauge(L, 900, 470, 86, 0.25 + 0.55 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---- Velar sleek middle one
    if between(t, a('The Velar'), a('The Evoque')):
        name_key(L, t, 'VELAR', a('Velar', 1), 'blue', 84, hi_t=a('Velar', 1))
        if t >= a('middle'):
            labs = [('EVOQUE', 0), ('VELAR', 1), ('RR SPORT', 2), ('RANGE ROVER', 3)]
            for lab, i in labs:
                x = 150 + i * 260
                pop(L, keycap(lab, 'yellow' if lab == 'VELAR' else 'ghost', 34, pad=12), x, 450, t - a('middle') - i * 0.06)
            ellipse_draw(L, 410, 450, 110, 50, t - a('middle') - 0.3)
    # ---- Evoque small city one
    if between(t, a('The Evoque'), a('Velar was')):
        name_key(L, t, 'EVOQUE', a('Evoque'), 'blue', 84, hi_t=a('Evoque'))
    # ---- Velar: secret name to hide the first prototypes in 1969
    if between(t, a('Velar was'), a('Defender comes')):
        name_key(L, t, 'VELAR', a('Velar was'), 'blue', 84, hi_t=a('secret'))
        if t >= a('1969'):
            pop(L, keycap('1969', 'dark', 56), 880, 470, t - a('1969'))
        veil(L, t, a('hide'), cars, 'PROTOTYPE1969', full_t=a('to veil'))
        if t >= a('velare'):
            pop(L, keycap('VELARE', 'gold', 52), W / 2, BAR_Y + 110, t - a('velare'))
    # ---- Defender 90 / 110 / 130
    if between(t, a('Defender comes'), a('Those numbers')):
        items = [(lab, 'green', a(lab, k)) for _, lab, k in DEF3]
        boxes = keys_row(L, t, items, a('Defender comes') - 0.05, size=84, gap=26)
        for i, (key, lab, k) in enumerate(DEF3):
            ton = a(lab, k)
            if t >= ton:
                Lpx = CAR_META[key]['L'] * 0.1
                off = (1 - ease_out(clamp01((t - ton) / 0.35))) * 900
                draw_car(L, key, 140 + Lpx / 2 + off, 560 + i * 185, 0.1, travel=t * 600)
                circle_key(L, t, boxes, i, ton)
    # ---- numbers used to be the wheelbase in inches. Now they mean nothing.
    if between(t, a('Those numbers'), a('The 90')):
        boxes = name_key(L, t, '110', a('Those numbers'), 'green', 90)
        c = car_of(cars, 'DEFENDER110')
        if c and t >= a('wheelbase'):
            _, st, info = c
            (rx, ry), (fx, fy) = info['rear'], info['front']
            arrow_draw(L, ((rx + fx) / 2, fy + 60), (fx, fy + 60), t - a('wheelbase'), col=RED, width=8)
            arrow_draw(L, ((rx + fx) / 2, fy + 60), (rx, fy + 60), t - a('wheelbase'), col=RED, width=8)
            d = ImageDraw.Draw(L)
            for x in (rx, fx):
                d.line([(x, fy), (x, fy + 80)], fill=RED, width=5)
        if t >= a('nothing'):
            red_x(L, boxes[0][0], boxes[0][1], 60, t - a('nothing'))
    # ---- 90 three doors, 110 five doors, 130 longer back, eight seats
    if between(t, a('The 90'), a('the 110 is')):
        name_key(L, t, '90', a('The 90'), 'green', 90)
        if t >= a('three doors'):
            pop(L, keycap('3', 'dark', 60), 880, 470, t - a('three doors'))
        circle_on(L, t, a('three doors'), cars, 'DEFENDER90', 0.54, 0.55, 0.16, 0.3)
    if between(t, a('the 110 is'), a('and the 130')):
        name_key(L, t, '110', a('the 110 is'), 'green', 90)
        if t >= a('five doors'):
            pop(L, keycap('5', 'dark', 60), 880, 470, t - a('five doors'))
        circle_on(L, t, a('five doors'), cars, 'DEFENDER110', 0.40, 0.56, 0.11, 0.28)
        circle_on(L, t, a('five doors') + 0.15, cars, 'DEFENDER110', 0.61, 0.56, 0.11, 0.28)
    if between(t, a('and the 130'), a('The Discovery is')):
        tk = a('110', 4)
        boxes = keys_row(L, t, [('130', 'green', a('130', 2)), ('=', 'ghost', tk), ('110', 'green', tk)], a('and the 130') - 9, size=80, gap=18)
        circle_on(L, t, a('longer back'), cars, 'DEFENDER130', 0.15, 0.5, 0.14, 0.45, col=RED)
        if t >= a('eight seats'):
            pop(L, keycap('8', 'dark', 60), 880, 470, t - a('eight seats'))
    # ---- Discovery seven seat family car / Discovery Sport smaller
    if between(t, a('The Discovery is'), a('The Discovery Sport')):
        name_key(L, t, 'DISCOVERY', a('Discovery', 2), 'orange', 80, hi_t=a('Discovery', 2))
        if t >= a('seven seat'):
            pop(L, keycap('7', 'dark', 60), 880, 470, t - a('seven seat'))
        if t >= a('family car'):
            for j in range(3):
                pp = person('f%d' % j, [(90, 120, 170), (200, 90, 90), (90, 170, 110)][j]).resize((80, 92))
                pop(L, pp, 140 + j * 80, 470, t - a('family car') - j * 0.08)
    if between(t, a('The Discovery Sport'), a('Then the badge')):
        tS = a('Sport', 3)
        boxes = keys_row(L, t, [('DISCOVERY', 'orange', 0), ('SPORT', 'orange', tS)], a('The Discovery Sport') - 9, size=72)
        circle_key(L, t, boxes, 1, tS)
    # ---- the badge on the back
    if between(t, a('Then the badge'), a('P is')):
        im, bb, k = hook_car()
        pop(L, im, W / 2, 600, t - a('Then the badge'), dur=0.35, scale_from=0.6)
        if t >= a('back', 3):
            ellipse_draw(L, W / 2, 600 - im.height / 2 + (343 - bb[1]) * k, 200, 50, t - a('back', 3))
    # ---- P / D / E / number
    if between(t, a('P is'), a('S E')):
        items = [('P', 'green', a('P', 1)), ('D', 'dark', a('D', 1)), ('E', 'teal', a('E', 1)), ('###', 'yellow', a('the number'))]
        boxes = keys_row(L, t, items, a('P is') - 0.05, size=84, gap=24)
        cues = [(a('P', 1), 0), (a('D', 1), 1), (a('E', 1), 2), (a('the number'), 3)]
        cur = None
        for tt, i in cues:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if t >= a('petrol'):
            pop(L, pump((30, 170, 100), 'P', 170), 170, 600, t - a('petrol'))
        if t >= a('diesel'):
            pop(L, pump((40, 40, 40), 'D', 170), 400, 600, t - a('diesel'))
        if t >= a('plug in', 1):
            pop(L, icon('plug', 140), 640, 600, t - a('plug in', 1))
            battery_anim(L, 640, 760, 0.55, (t - a('plug in', 1)) / 1.0, col=(40, 200, 120))
        if t >= a('the power'):
            v = clamp01((t - a('the power')) / 0.5)
            gauge(L, 900, 640, 100, 0.2 + 0.7 * ease_out(v) + 0.02 * math.sin(t * 40))
    # ---- trims SE / HSE / Autobiography going up in luxury
    if between(t, a('S E'), a('S V')):
        cx, cy = trims(L, t, [('SE', a('S E')), ('HSE', a('H S E')), ('AUTOBIOGRAPHY', a('Autobiography', 1))])
        if t >= a('luxury', 2):
            drop(L, icon('crown', 120), cx, cy - 30, t - a('luxury', 2), from_y=-150)
    # ---- SV the top, special vehicles division
    if between(t, a('S V'), a('And the Freelander')):
        name_key(L, t, 'SV', a('S V'), 'gold', 96, hi_t=a('S V'))
        if t >= a('special'):
            for i, (x, y) in enumerate([(200, 470), (880, 450), (540, 420)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - a('special') - i * 0.06)
    # ---- Freelander: back, separate electric brand with Chery
    if between(t, a('And the Freelander'), a('So a Range')):
        name_key(L, t, 'FREELANDER', a('Freelander'), 'teal', 80, hi_t=a('Freelander'))
        if t >= a('separate'):
            lr = keycap('LAND ROVER', 'ghost', 40, pad=12)
            p = ease_out(clamp01((t - a('separate')) / 0.4))
            paste_clip(L, lr, int(200 - lr.width / 2 - 60 * p), int(BAR_Y + 120))
            d = ImageDraw.Draw(L)
            d.line([(330, BAR_Y + 150), (330 + 40 * p, BAR_Y + 150)], fill=INK, width=6)
        if t >= a('electric'):
            pop(L, icon('bolt', 110), 900, 470, t - a('electric'))
        if t >= a('Chinese'):
            pop(L, flag_china(150), 200, 470, t - a('Chinese'))
        if t >= a('Chery'):
            pop(L, keycap('CHERY', 'red', 52), W / 2, BAR_Y + 110, t - a('Chery'))
    # ---- recap
    if between(t, a('So a Range'), a('And if you')):
        items = [('RANGE ROVER SPORT', 'blue', a('Range Rover Sport', 2)), ('P550e', 'green', a('P', 2)),
                 ('AUTOBIOGRAPHY', 'gold', a('Autobiography', 2))]
        boxes = keys_row(L, t, items, a('So a Range') - 0.05, size=40, gap=12)
        cues = [(a('sporty Range'), 0), (a('plug in', 2), 1), (a('power level'), 1), (a('fully loaded'), 2)]
        cur = None
        for tt, i in cues:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('plug in', 2), a('power level')):
            battery_anim(L, 170, 470, 0.5, 0.6 + 0.1 * math.sin(t * 3), col=(40, 200, 120))
        if between(t, a('power level'), a('fully loaded')):
            v = clamp01((t - a('power level')) / 0.5)
            gauge(L, 900, 470, 86, 0.3 + 0.6 * ease_out(v) + 0.02 * math.sin(t * 40))
        c = car_of(cars, 'RRSPORT')
        if c and t >= a('fully loaded'):
            _, st, info = c
            drop(L, icon('crown', 130), st['cx'] - 40, info['top'] - 50, t - a('fully loaded'), from_y=-150)
    if a('And if you') <= t < END - 0.25:
        C.cheat_sheet(L, t - a('And if you'))
