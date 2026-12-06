# ======================================================================= timeline
def build():
    SEGS.clear()
    SHAKES.clear()
    a = ph
    seg('LT', a('The number'), a('The 2500'))
    seg('HD2500', a('The 2500'), a('Then the trims'))
    seg('WT', a('W T means'), a('Custom', 1))
    seg('CUSTOM', a('Custom', 1), a('L T is'))
    seg('LT', a('L T is'), a('R S T'))
    seg('RST', a('R S T'), a('L T Z'))
    seg('LTZ', a('L T Z'), a('High Country'))
    seg('HIGHCOUNTRY', a('High Country'), a('Then the off'))
    seg('TRAILBOSS', a('Trail Boss', 1), a('Z R 2'))
    seg('ZR2', a('Z R 2'), a('Z71'))
    seg('TRAILBOSS', a('Z71'), a('Under the hood'))
    seg('LT', a('Under the hood'), a("Here's"))
    seg('C10', a('Silverado started'), a('And in Mexico'), swaps=[(a('1999'), 'LTZ'), (a('Sierra'), 'SIERRA')])
    seg('HIGHCOUNTRY', a('And in Mexico'), a('So a'))
    seg('TRAILBOSS', a('So a'), a('And if you'))


# ======================================================================= scenes
def scene_layer(t):
    L = Image.new('RGBA', (W, 1000), (0, 0, 0, 0))
    a = ph
    if t < a('The number') + 0.45:
        hook(L, t)
    road = between(t, a('So a'), a('And if you'))
    if road:
        mountains_road(L, t, GY)
    active = [s for s in SEGS if seg_state(s, t)]
    if active and t >= a('The number'):
        k = max(seg_state(s, t)['lines'] for s in active)
        speed_lines(L, t, 400, GY - 20, k)
        if not road:
            ground_line(L, t, GY)
    cars = draw_cars(L, t)
    beats(L, t, cars)
    return L


def word_under(L, t, boxes, i, text, t0, col=INK, size=40):
    if t >= t0:
        bx = boxes[i]
        pop(L, word_lbl(text, size, col), bx[0], bx[1] + bx[3] / 2 + 40, t - t0)


def beats(L, t, cars):
    a = ph
    LX, RX, IY = 190, 890, 470
    # ---- the number = how heavy duty: 1500 everyday half ton; 2500 HD / 3500 HD heavy duty, towing and hauling
    if between(t, a('The number'), a('Then the trims')):
        items = [('1500', 'dark', a('1500', 1)), ('2500 HD', 'red', a('2500')), ('3500 HD', 'red', a('3500'))]
        boxes = keys_row(L, t, items, a('The number'), size=62, gap=24)
        cur = None
        for tt, i in [(a('1500', 1), 0), (a('2500'), 1), (a('3500'), 2)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('half ton'), a('The 2500')):
            pop(L, keycap('HALF TON', 'dark', 46, pad=14), RX - 30, IY, t - a('half ton'))
        if t >= a('towing'):
            pop(L, trailer(190), LX, IY, t - a('towing'))
        if t >= a('hauling'):
            pop(L, crate(130), RX, IY, t - a('hauling'))
    # ---- trims
    if between(t, a('Then the trims'), a('W T means')):
        boxes = keys_row(L, t, [(k, 'ghost', a('trims')) for k in ['WT', 'CUSTOM', 'LT', 'RST', 'LTZ', 'HIGH COUNTRY']], a('trims'),
                         size=40, gap=10)
    # ---- WT = Work Truck, the basic one
    if between(t, a('W T means'), a('Custom', 1)):
        boxes = keys_row(L, t, [('W', 'dark', a('W T means')), ('T', 'dark', a('W T means') + 0.38)], a('W T means'),
                         size=96, gap=110)
        word_under(L, t, boxes, 0, 'WORK', a('Work'))
        word_under(L, t, boxes, 1, 'TRUCK', a('Truck', 1))
        if t >= a('basic'):
            pop(L, stairs(0), RX, IY, t - a('basic'))
    # ---- Custom: body colour styling
    if between(t, a('Custom', 1), a('L T is')):
        name_key(L, t, 'CUSTOM', a('Custom', 1), 'blue', 90, hi_t=a('Custom', 1))
        circle_on(L, t, a('body color'), cars, 'CUSTOM', 0.955, 0.8, 0.06, 0.13)
        circle_on(L, t, a('body color') + 0.12, cars, 'CUSTOM', 0.04, 0.78, 0.05, 0.12)
    # ---- LT: mid level, most people buy it
    if between(t, a('L T is'), a('R S T')):
        name_key(L, t, 'LT', a('L T is'), 'dark', 96, hi_t=a('L T is'))
        if t >= a('mid level', 1):
            pop(L, stairs(1), LX, IY, t - a('mid level', 1))
        if t >= a('most people'):
            people(L, t, a('most people'), RX, IY)
    # ---- RST: an LT with a sportier street look
    if between(t, a('R S T'), a('L T Z')):
        name_key(L, t, 'RST', a('R S T'), 'red', 96, hi_t=a('R S T'))
        if t >= a('an L T'):
            pop(L, keycap('LT', 'dark', 60, pad=14), LX, IY, t - a('an L T') - 0.08)
        if t >= a('street look'):
            pop(L, icon('city', 140), RX, IY, t - a('street look'))
    # ---- LTZ: leather and more luxury
    if between(t, a('L T Z'), a('High Country')):
        name_key(L, t, 'LTZ', a('L T Z'), 'blue', 96, hi_t=a('L T Z'))
        if t >= a('leather'):
            pop(L, leather((95, 58, 32)), LX, IY, t - a('leather'))
        if t >= a('luxury', 1):
            for i, (x, y) in enumerate([(900, 450), (790, 500), (980, 520)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - a('luxury', 1) - i * 0.06)
    # ---- High Country: top luxury trim
    if between(t, a('High Country'), a('Then the off')):
        name_key(L, t, 'HIGH COUNTRY', a('High Country'), 'gold', 80, hi_t=a('High Country'))
        c = car_of(cars, 'HIGHCOUNTRY')
        if c and t >= a('top luxury'):
            _, st, info = c
            drop(L, icon('crown', 130), st['cx'] - 40, info['top'] - 50, t - a('top luxury'), from_y=-150)
    # ---- off road ones
    if between(t, a('Then the off'), a('Trail Boss', 1)):
        keys_row(L, t, [(k, 'ghost', a('ones')) for k in ['TRAIL BOSS', 'ZR2', 'Z71']], a('ones'), size=52, gap=16)
        if t >= a('off road', 1):
            pop(L, icon('rocks', 170), 540, IY + 60, t - a('off road', 1))
    # ---- Trail Boss: 2 inch lift, off road tyres; Custom or LT Trail Boss
    if between(t, a('Trail Boss', 1), a('Z R 2')):
        name_key(L, t, 'TRAIL BOSS', a('Trail Boss', 1), 'green', 86, hi_t=a('Trail Boss', 1))
        if between(t, a('two inch'), a('Custom', 2)):
            pop(L, keycap('+2 IN', 'gold', 60, pad=14), LX, IY, t - a('two inch'))
        if between(t, a('off road', 2), a('Custom', 2)):
            pop(L, icon('rocks', 130), RX, IY, t - a('off road', 2))
        circle_on(L, t, a('tires'), cars, 'TRAILBOSS', 0.822, 0.79, 0.078, 0.23)
        if t >= a('Custom', 2):
            pop(L, keycap('CUSTOM', 'blue', 50, pad=14), LX, IY, t - a('Custom', 2))
        if t >= a('L T Trail', 1):
            pop(L, keycap('LT', 'dark', 50, pad=14), RX, IY, t - a('L T Trail', 1))
    # ---- ZR2: the serious factory off roader
    if between(t, a('Z R 2'), a('Z71')):
        name_key(L, t, 'ZR2', a('Z R 2'), 'orange', 96, hi_t=a('Z R 2'))
        if t >= a('factory'):
            pop(L, factory(150), LX, IY, t - a('factory'))
        if t >= a('roader'):
            pop(L, icon('rocks', 140), RX, IY, t - a('roader'))
    # ---- Z71: an off road package, the name is an internal option code
    if between(t, a('Z71'), a('Under the hood')):
        name_key(L, t, 'Z71', a('Z71'), 'dark', 96, hi_t=a('Z71'))
        if t >= a('package'):
            pop(L, icon('rocks', 130), LX, IY, t - a('package'))
        if t >= a('option code'):
            pop(L, checklist(140), RX, IY - 10, t - a('option code'))
    # ---- engines: Turbo Max four cylinder, Duramax diesel
    if between(t, a('Under the hood'), a("Here's")):
        boxes = keys_row(L, t, [('TURBOMAX', 'blue', a('Turbo Max')), ('DURAMAX', 'red', a('Duramax', 1))], a('Under the hood'), size=66, gap=24)
        if t >= a('Turbo Max'):
            circle_key(L, t, boxes, 1 if t >= a('Duramax', 1) else 0, a('Duramax', 1) if t >= a('Duramax', 1) else a('Turbo Max'))
        if between(t, a('Turbo Max'), a('Duramax', 1)):
            pop(L, turbo_icon(130), RX, IY, t - a('Turbo Max'))
        if t >= a('four cylinder'):
            pop(L, cylinders(4, 40), LX + 20, IY, t - a('four cylinder'))
        if t >= a('diesel', 1):
            pop(L, pump((40, 42, 46), 'D', 150), RX, IY + 10, t - a('diesel', 1))
    if between(t, a("Here's"), a('Silverado started')):
        pop(L, icon('question', 150), 540, 560, t - a("Here's"))
    # ---- Silverado started in 1975 as a trim level; became the name in 1999
    if between(t, a('Silverado started'), a('And the GMC')):
        name_key(L, t, 'SILVERADO', a('Silverado started'), 'gold', 84, hi_t=a('Silverado started'))
        if between(t, a('1975'), a('1999')):
            pop(L, keycap('1975', 'dark', 60, pad=14), RX, IY, t - a('1975'))
        if between(t, a('trim level'), a('1999')):
            pop(L, keycap('TRIM', 'ghost', 50, pad=14), LX, IY, t - a('trim level'))
        c = car_of(cars, 'C10')
        if c and between(t, a('fanciest'), a('1999')):
            _, st, info = c
            drop(L, icon('crown', 120), st['cx'] - 30, info['top'] - 50, t - a('fanciest'), from_y=-150)
        if t >= a('1999'):
            pop(L, keycap('1999', 'gold', 60, pad=14), RX, IY, t - a('1999'))
    # ---- GMC Sierra: the same truck, different badge
    if between(t, a('And the GMC'), a('And in Mexico')):
        boxes = keys_row(L, t, [('SILVERADO', 'dark', a('And the GMC')), ('SIERRA', 'red', a('GMC'))], a('And the GMC'), size=70, gap=90)
        if t >= a('same truck'):
            pop(L, word_lbl('=', 80), 540, BAR_Y, t - a('same truck'))
        circle_on(L, t, a('different badge'), cars, 'SIERRA', 0.975, 0.42, 0.04, 0.16)
    # ---- Mexico: the fancier Silverados are called Cheyenne
    if between(t, a('And in Mexico'), a('So a')):
        if t >= a('Mexico'):
            pop(L, mexico_flag(150), LX, IY, t - a('Mexico'))
        if t >= a('fancier'):
            for i, (x, y) in enumerate([(900, 450), (790, 500), (980, 520)]):
                tw = 0.6 + 0.4 * math.sin(t * 7 + i * 2)
                pop(L, icon('sparkle', int(56 * tw) + 10), x, y, t - a('fancier') - i * 0.06)
        if t >= a('Cheyenne'):
            name_key(L, t, 'CHEYENNE', a('Cheyenne'), 'orange', 90, hi_t=a('Cheyenne'))
    # ---- recap: Silverado 1500 LT Trail Boss Duramax
    if between(t, a('So a'), a('And if you')):
        items = [('1500', 'dark', a('1500', 2)), ('LT TRAIL BOSS', 'green', a('L T Trail', 2)), ('DURAMAX', 'red', a('Duramax', 2))]
        boxes = keys_row(L, t, items, a('So a'), size=50, gap=12)
        cur = None
        for tt, i in [(a('everyday', 2), 0), (a('mid level', 2), 1), (a('diesel engine'), 2)]:
            if t >= tt:
                cur = (tt, i)
        if cur:
            circle_key(L, t, boxes, cur[1], cur[0])
        if between(t, a('lifted'), a('diesel engine')):
            pop(L, keycap('+2 IN', 'gold', 56, pad=14), LX, IY, t - a('lifted'))
        if t >= a('diesel engine'):
            pop(L, pump((40, 42, 46), 'D', 140), RX, IY + 10, t - a('diesel engine'))
    if a('And if you') <= t < END - 0.25:
        C.cheat_sheet(L, t - a('And if you'))


