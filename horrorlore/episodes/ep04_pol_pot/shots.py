"""EP04 shot builders (Pol Pot, Cambodia 1975-79). Same contract as ep01: each function builds one shot and
returns render options (mode still|anim, push, blink, flicker, focus). n = shot length in frames at 30 fps."""
import math, random
import bpy
import toon as K, textures as T, khmer as X

R = math.radians


# ------------------------------------------------------------------------------- helpers
def _head(rig):
    o = rig['root'].location
    return (o.x, o.y, o.z + rig['head_z'])


def _face_cam(rig, d=0.85, lens=50, dx=0.0, dz=0.02, tx=0.0, tz=0.0, fstop=2.2):
    hx, hy, hz = _head(rig)
    return K.camera((hx + dx, hy - d, hz + dz), (hx + tx, hy, hz + tz), lens=lens, dof=math.sqrt(d * d + dx * dx), fstop=fstop)


def _fill(loc=(0, -2, 1.2), target=(0, 0, 1.2), power=40, color='#ffd2a8', size=2.0, name='fill'):
    return K.area(name, loc, target, power=power, color=color, size=size)


def _you(kind='you_student', loc=(0, 0, 0), rot=0.0, mouth='line', brows='worried', glasses=True, **kw):
    rig = X.person('you', kind, loc, rot, mouth=mouth, brows=brows, **kw)
    if glasses and kind == 'you_black': X.glasses(rig)
    return rig


def _city(**kw):
    X.day_world(); X.city_street(**kw)


def _village(**kw):
    X.day_world(); X.village(**kw)


def _soldier(name, loc, rot=0.0, seed=0, arms='hang', brows='angry', mouth='line', **kw):
    r = X.person(name, 'soldier', loc, rot, brows=brows, mouth=mouth, seed=seed, height=kw.pop('height', 0.93), **kw)
    if arms == 'carry':        # rifle held across the chest
        K.pose_arm(r, 'L', x=-55, y=-35); K.pose_arm(r, 'R', x=-35, y=25)
        X.rifle(name + '_hr', r['hip'], (0.0, -0.17 * r['s'], r['torso_h'] * 0.45), (0, R(-50), 0))
    return r


# =============================================================================== story
def glasses_on(n):
    """POV: you lift your round glasses to your eyes; a sunny Phnom Penh room behind."""
    X.day_world(strength=0.6)
    wall = K.mat('roomwall', '#ffffff', 0.85, tex=T.plaster('roomw', '#d9cfae', seed=4, grime_amt=1.0), scale=0.6, bump=0.25)
    K.box('rwall', (6, 0.2, 3.2), (0, 2.6, 1.5), wall)
    K.box('rwin', (1.2, 0.25, 1.5), (0.6, 2.55, 1.6), K.emit('winday', '#f7ecd0', 2.2))
    for sx in (-1, 1):
        K.box(f'rsh{sx}', (0.55, 0.06, 1.5), (0.6 + sx * 0.92, 2.45, 1.6), K.mat('shut0', '#3e6a5a', 0.7), rot=(0, 0, sx * 0.35))
    K.box('rdesk', (1.6, 0.7, 0.05), (-0.3, 1.5, 0.85), K.mat('desk', '#7a5634', 0.6))
    for i in range(4):
        K.box(f'rbook{i}', (0.25, 0.18, 0.04), (-0.6 + i * 0.05, 1.45, 0.9 + i * 0.04), K.mat(f'book{i % 3}', ['#8a2a2a', '#2a4a7a', '#3a6a3a'][i % 3], 0.6), rot=(0, 0, i * 0.2))
    K.area('winlight', (0.6, 2.2, 1.6), (0, 0, 1.0), power=45, color='#ffe2b8', size=1.2)
    g = X.glasses_prop('gl', (0, 0.62, 1.22), (R(4), 0, 0), s=1.6)
    hands = []
    for sx in (-1, 1):
        h = K.hand_model(f'hand{sx}', X.SKIN, (sx * 0.135, 0.08, -0.06), (R(-20), R(sx * 70), 0), 0.9, g, sleeve=('#ecebe4', None, '#ffffff'))
        hands.append(h)
    K.strip_keys(g)
    for f, y, z in ((1, 0.62, 1.12), (int(n * 0.55), 0.3, 1.21), (n, 0.075, 1.235)):
        g.location = (0, y, z); g.keyframe_insert('location', frame=f)
    cam = K.camera((0, 0, 1.24), (0, 2, 1.2), lens=30, dof=0.45, fstop=2.0)
    return dict(mode='anim', focus=(0.5, 0.45))


def city(n):
    _city(seed=1)
    X.crowd(18, (-5.5, -4.2, 4, 30), seed=2, face=math.pi / 2)
    X.crowd(18, (4.2, 5.5, 4, 30), seed=3, face=-math.pi / 2)
    K.camera((1.8, -6, 4.2), (-0.5, 22, 3.4), lens=26, dof=14, fstop=5.6)
    return dict(mode='still', push=(1.0, 1.06))


def student(n):
    _city(seed=1)
    X.crowd(10, (-5.5, -4.2, 4, 24), seed=2, face=math.pi / 2)
    y = _you('you_student', (0, 2, 0), R(8), mouth='smile', brows='calm')
    K.pose_arm(y, 'L', x=-40, y=-12)
    for i in range(3):
        K.box(f'sbook{i}', (0.2, 0.06, 0.27), (0.02, -0.06, 0.02 + i * 0.0), K.mat(f'book{i % 3}', ['#8a2a2a', '#2a4a7a', '#3a6a3a'][i % 3], 0.6), y['handL'], rot=(0, R(10 * i), 0))
    _fill((1.2, 0.6, 1.5), _head(y), 35, '#ffe0b8', 1.5)
    _face_cam(y, d=1.35, lens=38, dx=-0.25, dz=-0.15, tz=-0.15)
    return dict(mode='still', push=(1.0, 1.07), blink=[18])


def flags(n):
    _city(seed=4, flags=True, cars=False)
    X.crowd(12, (-5.5, -4.3, 4, 20), seed=5, face=math.pi / 2)
    K.camera((3.2, 0, 1.7), (-9, 12, 7.5), lens=24, dof=13, fstop=5.6)
    return dict(mode='still', push=(1.0, 1.06), focus=(0.45, 0.4))


def fighters(n):
    _city(seed=6, cars=False, flags=True)
    rng = random.Random(3)
    for i in range(7):
        x = (i % 3 - 1) * 1.1 + rng.uniform(-0.2, 0.2); y = 3.2 + (i // 3) * 2.0 + rng.uniform(-0.3, 0.3)
        s = _soldier(f'sol{i}', (x, y, 0), rng.uniform(-0.15, 0.15), seed=i, arms='carry' if i % 2 else 'hang')
        K.pose_arm(s, 'L' if i % 2 == 0 else 'R', x=rng.uniform(-20, 20))
    X.akr_flag('flag', (1.6, 7.5, 0), 0.2, 1.0)
    K.camera((0.3, -0.6, 0.55), (0, 6, 1.6), lens=28, dof=3.8, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.08))


def cheer(n):
    _city(seed=4, flags=True, cars=False)
    rng = random.Random(7)
    for i in range(26):
        p = X.proxy_person(f'ch{i}', (rng.uniform(-5.5, 5.5), rng.uniform(2.5, 14), 0), rng.uniform(2.6, 3.6), seed=i)
        for sx in (-1, 1):
            a = bpy.data.objects.get(f'ch{i}_a{sx}')
            if a and rng.random() < 0.7: a.rotation_euler = (rng.uniform(-0.3, 0.3), sx * R(rng.uniform(140, 170)), 0)
    fl = K.mat('whiteflag', '#f1efe6', 0.9, bump=0.4)
    for i in range(5):
        K.box(f'hflag{i}', (0.5, 0.01, 0.35), (rng.uniform(-4, 4), rng.uniform(4, 10), 2.0), fl, rot=(0, 0, rng.uniform(-0.3, 0.3)))
    K.camera((0.2, -1.2, 1.5), (0, 8, 2.0), lens=28, dof=5, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.07))


def megaphone(n):
    _city(seed=6, cars=False, flags=True)
    s = _soldier('sol', (0, 2.5, 0), R(-15), seed=2)
    K.pose_arm(s, 'R', x=-105, y=-5); K.pose_arm(s, 'L', x=-20)
    X.megaphone('mega', s['handR'], (0, -0.04, 0.02), (R(-90), 0, 0))
    K.head_turn(s, yaw=-10, pitch=8)
    for i in range(3): _soldier(f'bg{i}', (-2 + i * 1.6, 7 + i, 0), R(10), seed=i + 5)
    hx, hy, hz = _head(s)
    K.camera((hx + 0.9, hy - 2.2, hz - 0.6), (hx - 0.1, hy, hz - 0.05), lens=40, dof=2.4, fstop=2.4)
    return dict(mode='still', push=(1.0, 1.07))


def order_face(n):
    _city(seed=6, cars=False)
    s = _soldier('sol', (0, 2.5, 0), 0, seed=2, mouth='o', brows='angry')
    K.pose_arm(s, 'R', x=-80, y=-25)
    _fill((0.9, 1.4, 1.6), _head(s), 30, '#ffd8b0', 1.0)
    _face_cam(s, d=0.62, lens=50, dx=0.1, dz=-0.04, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.09), focus=(0.5, 0.4))


def sky_lie(n):
    _city(seed=8, cars=False)
    y = _you('you_student', (0, 2, 0), R(-10), mouth='o', brows='worried')
    K.head_turn(y, yaw=8, pitch=-12); K.look(y, 0.0, 0.35)
    X.crowd(10, (-4, 4, 4, 12), seed=9)
    hx, hy, hz = _head(y)
    _fill((0.8, 0.8, 1.4), (hx, hy, hz), 30, '#ffd8b0', 1.2)
    K.camera((hx + 0.25, hy - 0.95, hz - 0.45), (hx - 0.05, hy, hz + 0.15), lens=35, dof=1.05, fstop=2.2)
    return dict(mode='still', push=(1.0, 1.06))


def _road(width=6, length=200, color='#8a6a48'):
    m = K.mat('dirtroad', '#ffffff', 0.95, tex=X.earth_tex('roadt', color, seed=33), scale=0.15, bump=0.6)
    return K.plane('dirt', (width, length), (0, length / 2 - 10, 0.01), m=m)


def exodus(n):
    X.day_world(); X.ground('earth', '#8f6d45'); _road(10)
    X.crowd(70, (-4.5, 4.5, 1.5, 40), seed=11, bundle=True, face=0.0)
    for i in range(6): X.palm(f'xp{i}', ((-1) ** i * random.Random(i).uniform(7, 14), 6 + i * 8, 0), h=8, seed=i)
    X.cyclo('cyc', (1.5, 5, 0), 0.1)
    X.haze(y0=25, n=4, step=8, z0=2)
    K.camera((0.6, -1.2, 1.7), (0, 15, 1.4), lens=32, dof=6, fstop=3.5)
    return dict(mode='still', push=(1.0, 1.06))


def exodus_wide(n):
    X.day_world(); X.ground('earth', '#8f6d45'); _road(10, 400)
    X.crowd(260, (-4.8, 4.8, 0, 160), seed=12, bundle=True, face=0.0, height=1.0)
    X.paddies(-80, -6, 0, 160, cell=10, rice=0.0); X.paddies(6, 80, 0, 160, cell=10, rice=0.0)
    for i in range(16): X.palm(f'wp{i}', ((-1) ** i * random.Random(i).uniform(7, 30), i * 11, 0), h=9, seed=i)
    X.haze(y0=70, n=5, step=25, z0=5, alpha=0.12)
    K.camera((6, -14, 16), (0, 45, 0), lens=30, dof=40, fstop=8)
    return dict(mode='still', push=(1.0, 1.05))


def hospital(n):
    X.day_world(); X.ground('earth', '#8f6d45'); _road(10)
    bed = K.empty('bed', (0, 4, 0)); bed.rotation_euler = (0, 0, R(8))
    metal = K.mat('bedmetal', '#c8ccc8', 0.35, metal=0.6)
    K.box('bmat', (0.95, 2.0, 0.16), (0, 0, 0.62), K.mat('sheet', '#eef0ea', 0.9, bump=0.3), bed, bevel=0.04)
    K.box('bframe', (1.0, 2.05, 0.05), (0, 0, 0.52), metal, bed)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.cyl(f'bleg{sx}{sy}', 0.02, 0.5, (sx * 0.45, sy * 0.95, 0.27), metal, bed, seg=8)
            K.cyl(f'bwh{sx}{sy}', 0.05, 0.04, (sx * 0.45, sy * 0.95, 0.05), K.mat('tyre', '#121212', 0.8), bed, rot=(0, R(90), 0), seg=12)
        K.box(f'bhead{sx}', (1.0, 0.04, 0.5), (0, sx * 1.02, 0.85), metal, bed)
    pm = K.mat('pskin', X.SKIN, 0.75, bump=0.02)
    K.sphere('phead', 1.0, (0, -0.65, 0.86), (0.15, 0.15, 0.17), pm, bed)
    K.sphere('phair', 1.0, (0, -0.68, 0.9), (0.155, 0.14, 0.15), K.mat('phair', X.HAIR, 0.5), bed)
    K.box('ppillow', (0.6, 0.35, 0.1), (0, -0.8, 0.74), K.mat('sheet', '#eef0ea', 0.9, bump=0.3), bed, bevel=0.04)
    K.box('pbandage', (0.32, 0.05, 0.06), (0, -0.52, 0.97), K.mat('bandage', '#f4f2ea', 0.9, bump=0.4), bed, bevel=0.02)
    K.box('blanket', (0.9, 1.3, 0.1), (0, 0.25, 0.78), K.mat('blanketh', '#b9c4c8', 0.9, bump=0.4), bed, bevel=0.04)
    K.cyl('ivpole', 0.012, 1.9, (0.55, -0.9, 0.95), metal, bed, seg=8)
    K.sphere('ivbag', 1.0, (0.55, -0.9, 1.85), (0.07, 0.03, 0.11), K.mat('ivbag', '#dfe8e6', 0.1, alpha=0.6), bed)
    for i, (x, y) in enumerate(((-0.35, 1.5), (0.4, 1.55))):
        X.proxy_person(f'push{i}', (x, 4 + y, 0), R(180), seed=i + 20, cloth='#e6e2d6').rotation_euler = (R(-12), 0, R(180))
    X.crowd(40, (-4.5, 4.5, 6, 30), seed=13, bundle=True, face=0.0)
    X.haze(y0=20, n=3, step=8)
    K.camera((-1.2, 1.4, 1.75), (0.0, 3.6, 0.8), lens=32, dof=2.6, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.07))


def city_empty(n):
    _city(seed=1, empty=True, papers=True)
    _soldier('far', (1.5, 26, 0), R(180), seed=4)
    K.camera((0.0, -3, 1.6), (0, 25, 2.2), lens=30, dof=10, fstop=5.6)
    return dict(mode='still', push=(1.0, 1.06))


def bank(n):
    _city(seed=2, empty=True, papers=True, wat=False)
    b = K.empty('bank', (0, 30, 0))
    st = K.mat('bankstone', '#ffffff', 0.85, tex=T.plaster('bankst', '#d8ccb0', seed=17, grime_amt=1.6), scale=0.3, bump=0.3)
    K.box('bbody', (16, 6, 9), (0, 3, 4.5), st, b)
    K.box('bstep', (17, 2, 0.6), (0, -0.8, 0.3), st, b)
    for i in range(6): K.cyl(f'bcol{i}', 0.45, 7, (-6.25 + i * 2.5, -0.3, 4.1), st, b, seg=20)
    K.box('bpedi', (16.5, 1.2, 1.2), (0, -0.3, 8.3), st, b)
    fire = K.emit('fireball', '#ff8a2a', 14); fire2 = K.emit('fireball2', '#ffd27a', 30)
    smoke = K.mat('smoke', '#1c1a19', 0.95, bump=1.0)
    rng = random.Random(5)
    for i in range(14):
        X.billow(K.sphere(f'fb{i}', 1.0, (rng.uniform(-5, 5), 29 + rng.uniform(-1, 2), rng.uniform(2, 9)), (rng.uniform(1.5, 3.2),) * 3, fire if i % 3 else fire2, seg=20, rings=14), 0.5, 0.5, i % 4)
    for i in range(18):
        X.billow(K.sphere(f'sm{i}', 1.0, (rng.uniform(-7, 7), 31 + rng.uniform(-2, 3), rng.uniform(8, 18)), (rng.uniform(2.5, 4.5),) * 3, smoke, seg=16, rings=10), 0.6, 0.45, i % 4)
    deb = K.mat('debris', '#4a4440', 0.9)
    for i in range(30):
        K.box(f'deb{i}', (rng.uniform(0.2, 0.7),) * 3, (rng.uniform(-8, 8), rng.uniform(18, 28), rng.uniform(0.2, 10)), deb, rot=(rng.uniform(0, 3), rng.uniform(0, 3), 0))
    K.point_light('blast', (0, 26, 5), 90000, '#ff9a4a', 4.0)
    K.camera((-1.5, 6, 1.4), (0, 30, 5.5), lens=28, dof=22, fstop=5.6)
    return dict(mode='still', push=(1.0, 1.07), flicker=True)


def money(n):
    """Riel notes tumble through the empty street (anim)."""
    _city(seed=2, empty=True, papers=False, wat=True, cars=False)
    rng = random.Random(9)
    notes = []
    for i in range(36):
        m = K.mat(f'riel{i % 3}', '#ffffff', 0.8, tex=X.riel_tex(i % 3), scale=1.0, bump=0.05, proj='UV')
        o = K.plane(f'note{i}', (0.16, 0.075), (0, 0, 0), m=m)
        me = o.data; me.uv_layers.new(); uv = me.uv_layers.active.data
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (v.x / 0.16 + 0.5, (v.y / 0.075 + 0.5) * 0.5 + 0.5)
        sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.001
        x0, y0, z0 = rng.uniform(-1.6, 1.6), rng.uniform(1.0, 7), rng.uniform(0.6, 3.2)
        vx, vz = rng.uniform(0.3, 0.9), -rng.uniform(0.15, 0.5)
        for f in (1, n):
            t = (f - 1) / 30
            o.location = (x0 + vx * t, y0 + 0.2 * math.sin(t * 3 + i), max(0.01, z0 + vz * t))
            o.rotation_euler = (rng.uniform(0, 6) + t * 4, rng.uniform(0, 6) + t * 3, rng.uniform(0, 6))
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        rng.random()
    pm = K.mat('riel0', '#ffffff', 0.8)
    for i in range(30):
        K.plane(f'gnote{i}', (0.16, 0.075), (rng.uniform(-3, 3), rng.uniform(0.5, 12), 0.008), (0, 0, rng.uniform(0, 6)), K._MAT[f'riel{i % 3}'])
    K.camera((0.2, -1.4, 1.1), (0, 4, 1.4), lens=35, dof=2.6, fstop=2.2)
    return dict(mode='anim')


def year_zero(n):
    """A wall calendar: 1975 slashed out, a red 0 daubed over it."""
    X.day_world(strength=0.5)
    wall = K.mat('roomwall', '#ffffff', 0.85, tex=T.plaster('roomw', '#d9cfae', seed=4, grime_amt=1.4), scale=0.6, bump=0.25)
    K.box('wall', (4, 0.2, 3), (0, 1.0, 1.5), wall)
    from PIL import Image, ImageDraw, ImageFont
    import os
    S = 768; im = Image.new('RGB', (S, int(S * 1.35)), (238, 232, 214)); d = ImageDraw.Draw(im)
    try:
        from sets import K_FONT_SERIF
        f_big = ImageFont.truetype(K_FONT_SERIF(), 170); f_sm = ImageFont.truetype(K_FONT_SERIF(), 60)
    except Exception:
        f_big = f_sm = None
    d.rectangle([0, 0, S, 170], fill=(150, 40, 36))
    d.text((S / 2, 85), 'APRIL', fill=(245, 235, 220), anchor='mm', font=f_sm)
    d.text((S / 2, 330), '1975', fill=(30, 26, 24), anchor='mm', font=f_big)
    for r_ in range(5):
        for c in range(7):
            if r_ * 7 + c + 1 > 30: continue
            d.text((70 + c * 105, 520 + r_ * 90), str(r_ * 7 + c + 1), fill=(60, 54, 50), anchor='mm', font=f_sm)
    red = (170, 14, 16)
    d.line([120, 260, 650, 410], fill=red, width=26); d.line([120, 410, 650, 260], fill=red, width=26)
    d.ellipse([230, 470, 540, 1000], outline=red, width=48)
    for k in range(9):
        x = 250 + k * 35; d.line([x, 990, x + random.Random(k).randint(-6, 6), 990 + random.Random(k + 9).randint(20, 90)], fill=red, width=10)
    p = T._save(im, 'calendar')
    cm = K.mat('calendar', '#ffffff', 0.85, tex=p, scale=1.0, bump=0.1, proj='UV')
    o = K.plane('cal', (0.6, 0.81), (0, 0.89, 1.5), (R(90), 0, 0), cm)
    me = o.data; me.uv_layers.new(); uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (v.x / 0.6 + 0.5, v.y / 0.81 + 0.5)
    K.cyl('nail', 0.006, 0.03, (0, 0.88, 1.92), K.mat('gunmetal', '#1b1c1e', 0.35, metal=0.7), rot=(R(90), 0, 0), seg=8)
    K.area('calkey', (-0.9, -0.2, 2.2), (0, 0.9, 1.4), 60, '#ffd8aa', 0.8)
    K.camera((0.15, -0.55, 1.42), (0, 0.9, 1.5), lens=45, dof=1.45, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.08))


def school(n):
    X.day_world(strength=0.4); X.classroom()
    K.area('clsun', (3.6, 2, 2.4), (-1, 3, 0), 260, '#ffe2b8', 1.5)
    K.camera((1.2, -1.6, 1.5), (-0.3, 5, 0.9), lens=26, dof=4, fstop=3.5)
    return dict(mode='still', push=(1.0, 1.06))


def temple(n):
    X.day_world(); X.ground('earth', '#8f6d45')
    gold = K.mat('watgold', '#d4a83a', 0.35, metal=0.6, bump=0.1)
    wallm = K.mat('watwall', '#e8dcc0', 0.8, bump=0.2)
    K.box('tbase', (12, 9, 1.0), (0, 12, 0.5), wallm)
    for i in range(6): K.cyl(f'tcol{i}', 0.35, 5, (-5 + i * 2, 8, 3.5), wallm, seg=16)
    rm = K.mat('watroof', '#a8341e', 0.6, bump=0.3)
    K.box('troof', (13, 10, 0.4), (0, 12, 6.2), rm, rot=(R(-8), 0, 0))
    K.box('troof2', (9, 7, 0.4), (0, 12.5, 7.6), rm, rot=(R(-12), 0, 0))
    # toppled buddha in the foreground
    bu = K.empty('buddha', (0.6, 3.5, 0.45)); bu.rotation_euler = (R(-80), R(15), R(25))
    K.box('bbody', (0.9, 0.6, 1.1), (0, 0, 0.55), gold, bu, bevel=0.25)
    K.sphere('bhead', 1.0, (0, 0, 1.35), (0.33, 0.3, 0.38), gold, bu)
    K.cyl('bush', 0.12, 0.3, (0, 0, 1.75), gold, bu, seg=12, r2=0.01)
    K.sphere('bhead_off', 1.0, (-1.0, 2.6, 0.3), (0.33, 0.3, 0.38), gold).rotation_euler = (R(30), R(60), 0)
    rng = random.Random(4)
    for i in range(20):
        K.box(f'rub{i}', (rng.uniform(0.1, 0.4),) * 3, (rng.uniform(-2, 3), rng.uniform(2, 6), 0.1), wallm, rot=(rng.uniform(0, 3), rng.uniform(0, 3), 0))
    for i in range(5): X.palm(f'tp{i}', ((-1) ** i * (8 + i * 2), 12 + i * 4, 0), h=10, seed=i + 3)
    K.camera((1.8, -1.2, 0.9), (0.2, 6, 1.6), lens=28, dof=4.0, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.07))


def truck(n):
    """You are marched out to the countryside: a column in black on a dirt road, a soldier behind."""
    X.day_world(); X.ground('earth', '#8f6d45'); _road(5)
    rng = random.Random(2)
    for i in range(12):
        X.proxy_person(f'col{i}', (rng.uniform(-1, 1), 3 + i * 1.3, 0), rng.uniform(-0.2, 0.2), seed=i + 40, cloth='#1e1d21', bundle=rng.random() < 0.6)
    y = _you('you_black', (0.5, 1.6, 0), R(2))
    _soldier('guard', (-1.6, 0.6, 0), R(-15), seed=7, arms='carry')
    for i in range(8): X.palm(f'rp{i}', ((-1) ** i * rng.uniform(4, 10), 2 + i * 6, 0), h=rng.uniform(7, 10), seed=i)
    X.paddies(-60, -3.5, 0, 80, rice=0.0); X.paddies(3.5, 60, 0, 80, rice=0.0)
    X.haze(y0=25, n=3, step=10)
    K.camera((1.6, -2.6, 1.55), (0, 6, 1.2), lens=30, dof=3.6, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.06))


def village(n):
    _village()
    X.crowd(6, (-6, 6, 8, 20), seed=21, mixed=False)
    K.camera((1.0, -3.5, 2.0), (0, 18, 2.4), lens=26, dof=12, fstop=5.6)
    return dict(mode='still', push=(1.0, 1.06))


def rice_fields(n):
    X.day_world(sun=3.8); X.ground('earth', '#8f6d45')
    X.paddies(-40, 40, -5, 60, cell=7, rice=0.75)
    rng = random.Random(3)
    for i in range(24):
        p = X.proxy_person(f'wk{i}', (rng.uniform(-14, 14), rng.uniform(2, 30), -0.25), rng.uniform(0, 6.28), seed=i + 60, cloth='#1e1d21')
        p.rotation_euler = (R(rng.uniform(45, 65)), 0, rng.uniform(0, 6.28))
    _soldier('ricesol', (4.2, 6, 0.15), R(200), seed=3, arms='carry')
    for i in range(8): X.palm(f'fp{i}', ((-1) ** i * rng.uniform(6, 30), 35 + rng.uniform(0, 20), 0), h=rng.uniform(8, 13), seed=i)
    X.haze(y0=30, n=4, step=10, z0=2, alpha=0.12)
    K.camera((0, -4, 3.0), (0, 18, 0.6), lens=28, dof=10, fstop=5.6)
    return dict(mode='still', push=(1.0, 1.06))


def you_paddy(n):
    X.day_world(sun=4.2); X.ground('earth', '#8f6d45')
    X.paddies(-20, 20, -5, 40, cell=7, rice=0.75)
    y = _you('you_black', (0, 1.5, -0.22), R(5), mouth='wavy', brows='worried', lids='heavy')
    K.pose_arm(y, 'L', x=-30, y=-10); K.pose_arm(y, 'R', x=-35, y=10)
    for i in range(6):
        K.cyl(f'seed{i}', 0.008, 0.28, (0.01 * i, -0.03, -0.05), K.mat('rice', '#6a9a34', 0.7), y['handR'], rot=(R(20 + i * 5), 0, 0), seg=4)
    sweat = K.mat('sweat', '#ffffff', 0.02, spec=1.0, alpha=0.5, bump=0)
    hx, hy, hz = _head(y)
    for k, (dx, dz) in enumerate(((-0.12, -0.02), (0.125, -0.05))):
        K.sphere(f'sw{k}', 1.0, (hx + dx, hy - 0.14, hz + dz), (0.008, 0.006, 0.012), sweat)
    rng = random.Random(4)
    for i in range(8):
        p = X.proxy_person(f'bw{i}', (rng.uniform(-8, 8), rng.uniform(5, 18), -0.25), 0, seed=i + 80)
        p.rotation_euler = (R(55), 0, rng.uniform(0, 6))
    K.area('ground_bounce', (0, 0.3, 0.3), (0, 1.5, 1.3), 60, '#ffd9a8', 2.0)
    _face_cam(y, d=1.1, lens=40, dx=0.2, dz=0.15, tz=-0.08)
    return dict(mode='still', push=(1.0, 1.07), blink=[16])


def _shelter(loc=(0, 6, 0), L=12):
    r = K.empty('shelter', loc)
    post = K.mat('hutpost', '#4a3626', 0.9, bump=0.6); th = K.mat('thatch', '#ffffff', 0.95, tex=X.thatch_tex(), scale=0.5, bump=0.9)
    for i in range(int(L / 3) + 1):
        for sx in (-1, 1): K.cyl(f'shp{i}{sx}', 0.09, 3.2, (sx * 2.6, i * 3 - L / 2, 1.6), post, r, seg=8)
    for sx in (-1, 1): K.box(f'shr{sx}', (3.2, L + 1, 0.2), (sx * 1.4, 0, 3.6), th, r, rot=(0, sx * 0.45, 0))
    return r


def commune(n):
    _village(houses=4, palms=8, loud=False)
    _shelter((0, 6, 0))
    wood = K.mat('tablewood', '#ffffff', 0.8, tex=T.wood_floor('tblw', '#6a4a2e', plank=4, seed=2), scale=0.8, bump=0.2)
    rng = random.Random(6)
    for t, tx in enumerate((-1.1, 1.1)):
        K.box(f'tab{t}', (0.9, 10, 0.06), (tx, 6, 0.72), wood)
        for sx in (-1, 1):
            K.box(f'ben{t}{sx}', (0.3, 10, 0.05), (tx + sx * 0.75, 6, 0.42), wood)
        for k in range(14):
            y = 1.6 + k * 0.65
            X.bowl(f'bw{t}{k}', (tx + 0.22 * ((-1) ** k), y, 0.75), r=0.06)
            if k % 1 == 0 and y > 2.2:
                for sx in (-1, 1):
                    p = X.proxy_person(f'eat{t}{k}{sx}', (tx + sx * 0.75, y, 0.0), (math.pi / 2) * sx * -1 + R(rng.uniform(-15, 15)), seed=t * 50 + k * 2 + (sx > 0), cloth='#1e1d21', height=0.92)
                    p.location.z = -0.18
    _soldier('csol', (2.6, 3.0, 0), R(-30), seed=3, arms='carry')
    K.area('shelterfill', (0, 4, 3.1), (0, 6, 0.5), 600, '#ffd2a0', 6.0)
    K.area('shelterfront', (0, -2, 1.6), (0, 6, 0.8), 150, '#ffe0b8', 3.0)
    K.camera((0.0, -0.4, 1.35), (0, 8, 0.8), lens=28, dof=4, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.06))


def soup(n):
    X.day_world(strength=0.6)
    wood = K.mat('tablewood', '#ffffff', 0.8, tex=T.wood_floor('tblw', '#6a4a2e', plank=4, seed=2), scale=0.8, bump=0.2)
    K.box('tab', (1.4, 1.2, 0.06), (0, 0.3, 0.72), wood)
    b = X.bowl('bowl', (0, 0.25, 0.75), r=0.085, soup=False)
    K.cyl('gruel2', 0.085 * 0.93, 0.003, (0, 0.25, 0.75 + 0.085 * 0.45), K.mat('gruel2', '#cdb88c', 0.12, spec=0.7, bump=0.05), seg=32)
    rice = K.mat('ricegrain', '#f2eee2', 0.4, spec=0.4)
    rng = random.Random(3)
    for i in range(11):
        K.sphere(f'gr{i}', 1.0, (rng.uniform(-0.05, 0.05), 0.25 + rng.uniform(-0.05, 0.05), 0.75 + 0.085 * 0.45 + 0.002), (0.006, 0.0028, 0.0024), rice).rotation_euler = (0, 0, rng.uniform(0, 3))
    sp = K.empty('spoon', (0.11, 0.2, 0.8)); sp.rotation_euler = (R(-10), R(-15), R(30))
    K.sphere('spb', 1.0, (0, 0, 0), (0.022, 0.032, 0.006), K.mat('tinbowl', '#9a9a94', 0.35, metal=0.7), sp)
    K.cyl('sph', 0.004, 0.14, (0, 0.09, 0.01), K.mat('tinbowl', '#9a9a94', 0.35, metal=0.7), sp, rot=(R(90), 0, 0), seg=8)
    for sx in (-1, 1):
        K.hand_model(f'sh{sx}', X.SKIN, (sx * 0.15, 0.2, 0.76), (R(-80), 0, R(sx * 60)), 0.85, sleeve=X.BLACK)
    K.area('soupkey', (-0.5, -0.2, 1.4), (0, 0.25, 0.75), 50, '#ffd8aa', 0.8)
    K.camera((0.02, -0.12, 1.0), (0, 0.25, 0.78), lens=45, dof=0.43, fstop=2.2)
    return dict(mode='still', push=(1.0, 1.08))


def _mango_tree(loc=(0, 1.5, 0)):
    leaf = K.mat('mangoleaf', '#3a5a22', 0.7, bump=0.4, spec=0.3)
    bark = K.mat('bark2', '#4a3a2a', 0.9, bump=0.7)
    r = K.empty('mtree', loc)
    K.cyl('mbranch', 0.04, 2.0, (0, 0, 1.9), bark, r, rot=(0, R(90), 0), seg=10)
    rng = random.Random(2)
    for i in range(60):
        K.sphere(f'ml{i}', 1.0, (rng.uniform(-1, 1), rng.uniform(-0.3, 0.3), 1.9 + rng.uniform(-0.1, 0.5)), (0.09, 0.03, 0.025), leaf, r, seg=8, rings=6).rotation_euler = (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 3))
    fr = K.mat('mango', '#d8a632', 0.4, spec=0.5, bump=0.05)
    for i, x in enumerate((0.05, 0.2, -0.25)):
        K.cyl(f'mstem{i}', 0.004, 0.08, (x, -0.05, 1.82), bark, r, seg=6)
        K.sphere(f'mango{i}', 1.0, (x, -0.05, 1.72), (0.045, 0.04, 0.06), fr, r)
    return r


def fruit(n):
    _village(houses=3, palms=8, loud=False)
    _mango_tree((0, 1.5, 0))
    h = K.hand_model('reach', X.SKIN, (0.08, 1.3, 1.62), (R(-30), 0, R(10)), 1.0, sleeve=X.BLACK)
    K.camera((0.25, 0.75, 1.55), (0.06, 1.45, 1.7), lens=45, dof=0.72, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.08))


def fruit_caught(n):
    _village(houses=3, palms=8, loud=False)
    _mango_tree((0, 3.5, 0))
    s = _soldier('sol', (0.3, 2.6, 0), R(-10), seed=6, arms='carry', mouth='line', brows='angry')
    K.head_turn(s, yaw=0, pitch=12)
    hx, hy, hz = _head(s)
    K.camera((hx - 0.3, hy - 1.6, hz - 0.85), (hx, hy, hz - 0.2), lens=32, dof=1.85, fstop=2.4)
    return dict(mode='still', push=(1.0, 1.09))


def face_who(n):
    _village(houses=4, palms=8)
    y = _you('you_black', (0, 1.5, 0), R(-8), mouth='o', brows='worried')
    K.head_turn(y, yaw=10, pitch=-12); K.look(y, 0.1, 0.25)
    _fill((1.0, 0.6, 1.4), _head(y), 30, '#ffd8b0', 1.2)
    _face_cam(y, d=0.88, lens=45, dx=-0.18, dz=-0.1, tz=-0.04)
    return dict(mode='still', push=(1.0, 1.08), blink=[12])


def loudspeaker(n):
    X.day_world(sky='#a9b8bc', horizon='#d8cdb4', sun=2.0)
    X.ground('earth', '#8f6d45')
    X.loudspeaker_pole('lp', (0, 5, 0), h=7, s=1.6)
    X.akr_flag('flag', (1.2, 6, 0), 0.4, 1.6)
    for i in range(6): X.palm(f'lpp{i}', ((-1) ** i * (4 + i * 2), 14 + i * 3, 0), h=10, seed=i)
    K.camera((1.2, 2.6, 2.2), (0, 5, 6.5), lens=40, dof=4.8, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.07))


def no_face(n):
    """Angkar: in the meeting hut, the place of honour holds a blank frame — no face, no name."""
    X.day_world(strength=0.25)
    X.hut_interior(night=False, mats=0)
    fr = K.mat('framewood', '#3a2416', 0.6, bump=0.2)
    K.box('pframe', (0.7, 0.06, 0.9), (0, 9.4, 1.6), fr, bevel=0.02)
    K.box('pblank', (0.58, 0.07, 0.78), (0, 9.39, 1.6), K.mat('blankcanvas', '#141210', 0.8, bump=0.3))
    K.box('pname', (0.55, 0.07, 0.12), (0, 9.38, 1.08), K.mat('brassplate', '#8a6a3a', 0.35, metal=0.8))
    X.akr_flag('hflag', (-0.9, 9.3, 0), 0.0, 0.62)
    K.box('altar', (1.4, 0.5, 0.8), (0, 9.15, 0.4), K.mat('altar', '#5a1a14', 0.7, bump=0.2))
    K.spot('framekey', (0, 7.4, 2.8), (0, 9.4, 1.5), 500, '#ffd2a0', 35, 0.6, 0.1)
    K.area('hutfill', (0, 5, 2.4), (0, 8, 0.5), 120, '#ffcf9a', 3.0)
    for i in range(5):
        p = X.proxy_person(f'sit{i}', (-1.4 + i * 0.7, 6.5, -0.45), R(0), seed=i + 90, cloth='#1e1d21', height=0.9)
    K.camera((0.3, 6.9, 1.35), (0, 9.4, 1.45), lens=38, dof=2.52, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.09))


def radio(n):
    X.day_world(strength=0.3)
    X.hut_interior(night=False, mats=2)
    tb = K.box('rtable', (0.9, 0.6, 0.05), (0, 2.0, 0.7), K.mat('tablewood', '#6a4a2e', 0.8))
    for sx in (-1, 1):
        for sy in (-1, 1): K.cyl(f'rtl{sx}{sy}', 0.025, 0.7, (sx * 0.4, 2 + sy * 0.25, 0.35), K.mat('hutpost', '#4a3626', 0.9), seg=6)
    rd = K.empty('radio', (0, 2.0, 0.725)); rd.rotation_euler = (0, 0, R(-15))
    K.box('rbody', (0.42, 0.16, 0.26), (0, 0, 0.13), K.mat('radiowood', '#7a4a24', 0.45, spec=0.5), rd, bevel=0.02)
    K.box('rgrill', (0.2, 0.01, 0.16), (-0.08, -0.081, 0.14), K.mat('grill', '#c9b48a', 0.8, bump=0.6), rd)
    K.cyl('rdial', 0.04, 0.02, (0.12, -0.085, 0.14), K.emit('dial', '#ffcf7a', 2.0), rd, rot=(R(90), 0, 0))
    K.cyl('rant', 0.004, 0.5, (0.17, 0, 0.5), K.mat('gunmetal', '#1b1c1e', 0.35, metal=0.7), rd, rot=(0, R(25), 0), seg=6)
    for i in range(4):
        p = X.person(f'lis{i}', 'villager', (-1.0 + i * 0.7, 3.2 + (i % 2) * 0.4, 0), R(180 + (i - 1.5) * 12), seed=i + 3, brows='worried')
    K.area('winlightr', (2.3, 3, 1.4), (0, 2, 0.8), 260, '#ffe2b8', 1.2)
    K.area('radfill', (-1.2, 1.0, 1.6), (0, 2.5, 0.9), 90, '#ffd2a0', 1.5)
    K.camera((0.25, 0.7, 1.15), (0, 2.3, 0.95), lens=32, dof=1.35, fstop=2.2)
    return dict(mode='still', push=(1.0, 1.08))


def polpot(n):
    X.day_world(strength=0.3)
    wall = K.mat('ppwall', '#ffffff', 0.85, tex=T.plaster('ppw', '#5a1a16', seed=6, grime_amt=0.8), scale=0.5, bump=0.25)
    K.box('ppback', (6, 0.2, 4), (0, 3.2, 2), wall)
    X.akr_flag('ppf1', (-1.3, 3.0, 0), 0, 0.9); X.akr_flag('ppf2', (1.3, 3.0, 0), math.pi, 0.9)
    p = X.person('pp', 'polpot', (0, 1.6, 0), 0, mouth='smile', brows='calm', height=1.08, lids='heavy')
    K.pose_arm(p, 'R', x=-25, y=8)
    K.area('ppkey', (-1.2, 0.4, 2.3), _head(p), 80, '#ffe2c0', 1.2)
    K.area('pprim', (1.4, 2.6, 2.0), _head(p), 50, '#ffb48a', 0.8)
    _face_cam(p, d=1.25, lens=42, dx=0.08, dz=-0.1, tz=-0.18)
    return dict(mode='still', push=(1.0, 1.08), focus=(0.5, 0.4))


def cadre_list(n):
    _village(houses=4, palms=8)
    c = X.person('cadre', 'cadre', (0, 1.6, 0), R(10), mouth='line', brows='angry', seed=4, height=1.05)
    K.pose_arm(c, 'L', x=-70, y=-10); K.pose_arm(c, 'R', x=-62, y=25)
    K.cyl('pen', 0.005, 0.12, (0, -0.03, 0.03), K.mat('pen', '#1a2a4a', 0.4), c['handR'], rot=(R(40), 0, 0), seg=8)
    K.look(c, 0.0, -0.2)
    _fill((1.0, 0.6, 1.4), _head(c), 30, '#ffd8b0', 1.2)
    _face_cam(c, d=1.1, lens=40, dx=0.25, dz=-0.2, tz=-0.2)
    return dict(mode='still', push=(1.0, 1.08))


def _portrait(kind, seed, prop=None, d=0.95):
    _village(houses=3, palms=6, loud=False)
    p = X.person('who', kind, (0, 1.6, 0), R(5), mouth='line', brows='worried', seed=seed)
    if prop: prop(p)
    _fill((1.0, 0.6, 1.4), _head(p), 30, '#ffd8b0', 1.2)
    _face_cam(p, d=d, lens=42, dx=0.1, dz=-0.12, tz=-0.14)
    return dict(mode='still', push=(1.0, 1.1))


def doctor(n): return _portrait('doctor', 11, d=1.15)


def teacher(n):
    def chalk(p):
        K.pose_arm(p, 'R', x=-55, y=15); K.box('chalk', (0.012, 0.012, 0.06), (0, -0.03, 0), K.mat('chalk', '#f2f0ea', 0.9), p['handR'])
    return _portrait('teacher', 12, chalk, d=1.05)


def student2(n):
    def books(p):
        K.pose_arm(p, 'L', x=-40, y=-12)
        for i in range(2): K.box(f'b2{i}', (0.2, 0.06, 0.27), (0.02, -0.06, 0.02), K.mat(f'book{i % 3}', ['#8a2a2a', '#2a4a7a', '#3a6a3a'][i % 3], 0.6), p['handL'])
    return _portrait('student_b', 13, books)


def glasses_close(n):
    _village(houses=4, palms=8)
    y = _you('you_black', (0, 1.5, 0), 0, mouth='line', brows='worried')
    K.look(y, -0.25, 0.0)
    _fill((0.8, 0.8, 1.5), _head(y), 25, '#ffd8b0', 1.0)
    _face_cam(y, d=0.6, lens=50, dx=0.03, dz=0.03, tz=0.02, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.1), blink=[14])


def hide_glasses(n):
    X.day_world(strength=0.5, sun=2.0); X.ground('earth', '#7a5c3a', size=20, y=0)
    hole = K.cyl('hole', 0.13, 0.02, (0, 0.3, 0.003), K.mat('holedark', '#2a1c12', 0.95, bump=0.8), seg=24)
    rng = random.Random(4)
    dirt = K.mat('dirtclump', '#6a4c30', 0.95, bump=0.8)
    for i in range(30):
        a = rng.uniform(0, 6.28); r_ = rng.uniform(0.15, 0.3)
        K.sphere(f'dc{i}', 1.0, (math.cos(a) * r_, 0.3 + math.sin(a) * r_, 0.01), (rng.uniform(0.02, 0.05),) * 2 + (0.02,), dirt, seg=8, rings=6)
    X.glasses_prop('hgl', (0, 0.3, 0.025), (R(-90), 0, R(20)), s=1.3)
    for sx in (-1, 1):
        K.hand_model(f'hh{sx}', X.SKIN, (sx * 0.16, 0.25, 0.08), (R(-75), R(sx * 20), R(sx * 50)), 1.0, sleeve=X.BLACK)
    K.area('hkey', (-0.6, -0.4, 1.2), (0, 0.3, 0), 40, '#ffd8aa', 1.0)
    K.camera((0.05, -0.12, 0.55), (0, 0.3, 0.02), lens=40, dof=0.6, fstop=2.2)
    return dict(mode='still', push=(1.0, 1.08))


def farmer(n):
    _village(houses=4, palms=8)
    y = _you('you_black', (0, 1.5, 0), R(-8), mouth='o', brows='worried', glasses=False)
    K.look(y, 0.15, 0.05)
    c = X.person('cadre', 'cadre', (0.85, 0.5, 0), R(150), seed=4, height=1.05)
    _fill((1.0, 0.6, 1.4), _head(y), 30, '#ffd8b0', 1.2)
    hx, hy, hz = _head(y)
    K.camera((hx + 0.42, hy - 1.4, hz + 0.02), (hx - 0.05, hy, hz - 0.05), lens=45, dof=1.46, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.08), blink=[10])


def blurry(n):
    """The world without your glasses: same village, focus collapses (POV)."""
    _village(houses=6, palms=10)
    X.crowd(10, (-5, 5, 5, 16), seed=31, mixed=False)
    _soldier('bsol', (1.2, 6, 0), R(200), seed=3, arms='carry')
    K.camera((0, -1, 1.55), (0, 10, 1.3), lens=30, dof=0.25, fstop=0.9)
    return dict(mode='still', push=(1.0, 1.05))


def _meeting(cam_close=False):
    _village(houses=5, palms=9)
    X.akr_flag('mflag', (-1.2, 6.6, 0), 0.2, 1.1)
    c = X.person('cadre', 'cadre', (0, 6.0, 0), R(0), mouth='o', brows='angry', seed=4, height=1.05)
    K.pose_arm(c, 'R', x=-80, y=-30)
    rng = random.Random(5)
    for i in range(22):
        p = X.proxy_person(f'mt{i}', ((i % 6 - 2.5) * 0.85 + rng.uniform(-0.15, 0.15), 1.5 + (i // 6) * 1.0, -0.45), R(180) + rng.uniform(-0.2, 0.2), seed=i + 120, cloth='#1e1d21', height=0.92)
    return c


def slogan(n):
    c = _meeting()
    K.camera((0.8, -1.6, 1.5), (0, 6, 1.5), lens=32, dof=7.7, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.07))


def slogan_close(n):
    c = _meeting()
    K.head_turn(c, yaw=0, pitch=-6)
    _fill((-1.0, 5.2, 1.4), _head(c), 25, '#ffd8b0', 1.2)
    _face_cam(c, d=0.75, lens=45, dx=-0.1, dz=-0.12, tz=0.0)
    return dict(mode='still', push=(1.0, 1.1), focus=(0.5, 0.4))


def night_hut(n):
    X.night_world()
    X.hut_interior(night=True, mats=6)
    rng = random.Random(3)
    for i in range(5):
        p = X.person(f'sl{i}', 'villager', (-1.2 + (i % 3) * 1.2, 0.2 + (i // 3) * 2.4, 0.1), 0, seed=i + 30)
        p['root'].rotation_euler = (R(-88), 0, R(rng.uniform(-10, 10))); p['root'].location.z = 0.12
        K.eyes_closed(p)
    lamp = K.candle('oil', (1.6, 1.6, 0.0), h=0.05, r=0.04, power=3.0, bounce=14)
    K.area('moonwin', (2.4, 3, 1.4), (0, 2, 0), 40, '#6f86c4', 1.0)
    K.camera((0.4, -1.4, 1.7), (-0.3, 2.5, 0.0), lens=28, dof=3.3, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.06), flicker=True)


def _night_village():
    X.night_world()
    X.ground('earth', '#5a4630')
    for i, (x, y) in enumerate(((-6, 8), (5, 10), (-10, 16), (9, 18))):
        X.stilt_house(f'nh{i}', (x, y, 0), 0.1 * i, seed=i)
    for i in range(6): X.palm(f'np{i}', ((-1) ** i * (3 + i * 2.5), 12 + i * 3, 0), h=9, seed=i)
    K.sphere('moon', 1.0, (-14, 60, 24), (2.2,) * 3, K.emit('moon', '#e8ecf5', 6))
    K.area('moonlight', (-12, 30, 25), (0, 0, 0), power=4000, color='#6f86c4', size=8)
    K.world_color((0.01, 0.014, 0.03), 1.0)


def led_away(n):
    _night_village()
    _soldier('ls1', (-0.5, 6.0, 0), R(170), seed=1, arms='carry')
    s2 = _soldier('ls2', (0.9, 6.3, 0), R(185), seed=2)
    K.pose_arm(s2, 'L', x=-60, y=-10)
    X.torch('tch', (0, -0.05, -0.05), s2['handL'], power=8, bounce=14)
    nb = X.person('neigh', 'villager', (0.2, 6.6, 0), R(175), seed=8, brows='worried')
    K.head_turn(nb, yaw=0, pitch=-15)
    K.camera((0.7, 3.4, 1.25), (0.2, 6.5, 1.2), lens=35, dof=3.2, fstop=2.4)
    return dict(mode='still', push=(1.0, 1.07), flicker=True)


def reeducation(n):
    _night_village()
    s = _soldier('rs', (0, 2.0, 0), R(-5), seed=2, mouth='smile', brows='calm')
    K.pose_arm(s, 'R', x=-55, y=15)
    X.torch('tch', (0, -0.05, 0.0), s['handR'], power=6, bounce=10)
    _face_cam(s, d=0.7, lens=45, dx=-0.15, dz=-0.15, tz=0.0)
    return dict(mode='still', push=(1.0, 1.1), flicker=True)


def empty_mat(n):
    X.day_world(strength=0.35)
    X.hut_interior(night=False, mats=6)
    for i in (0, 2, 3, 4):
        p = X.person(f'em{i}', 'villager', (-1.2 + (i % 3) * 1.2, 0.2 + (i // 3) * 2.4, 0.1), 0, seed=i + 30)
        p['root'].rotation_euler = (R(-88), 0, 0); p['root'].location.z = 0.12
        K.eyes_closed(p)
    sm = K.mat('sandal', '#2a2622', 0.7, bump=0.3)
    for sx in (-1, 1): K.box(f'sand{sx}', (0.09, 0.24, 0.02), (0.0 + sx * 0.07, -0.95, 0.012), sm, bevel=0.01, rot=(0, 0, sx * 0.1))
    K.area('dawnwin', (2.4, 3, 1.4), (0, 1, 0), 400, '#ffd6a8', 1.0)
    K.area('dawnfill', (-1.5, -1, 2.2), (0, 0, 0), 120, '#ffcf9a', 2.0)
    K.camera((0.15, -1.9, 1.15), (0.0, 1.0, 0.0), lens=32, dof=2.2, fstop=2.4)
    return dict(mode='still', push=(1.0, 1.08))


def road_empty(n):
    X.day_world(sky='#9aa8ae', horizon='#cfc6b0', sun=1.6, sun_col='#ffe4c4')
    X.ground('earth', '#7f6040'); _road(4)
    rng = random.Random(8)
    for i in range(30):
        X.tree_round(f'jt{i}', (rng.choice([-1, 1]) * rng.uniform(3.5, 14), 14 + rng.uniform(0, 30), 0), h=rng.uniform(6, 10), seed=i, col='#2f4a22')
    for i in range(6): X.palm(f'rpp{i}', ((-1) ** i * rng.uniform(4, 9), rng.uniform(2, 12), 0), h=rng.uniform(7, 10), seed=i)
    X.haze(y0=16, n=3, step=6, alpha=0.14)
    K.camera((0.3, -2, 1.5), (0, 20, 1.3), lens=30, dof=8, fstop=4)
    return dict(mode='still', push=(1.0, 1.07))


def tally(n):
    X.day_world(strength=0.4, sun=2.4)
    wood = K.mat('postwood', '#ffffff', 0.85, tex=T.wood_floor('postw', '#6a4a2e', plank=2, seed=4), scale=0.8, bump=0.5)
    K.box('post', (0.22, 0.22, 2.4), (0, 1.0, 1.0), wood)
    cut = K.mat('notch', '#c9a878', 0.9, bump=0.3)
    rng = random.Random(2)
    k = 0
    for row in range(14):
        for grp in range(3):
            for i in range(5):
                z = 0.55 + row * 0.07; x = -0.085 + grp * 0.06 + i * 0.01
                if i < 4: K.box(f'tm{k}', (0.004, 0.004, 0.05), (x, 0.885, z), cut, rot=(0, rng.uniform(-0.08, 0.08), 0))
                else: K.box(f'tm{k}', (0.004, 0.004, 0.062), (x - 0.02, 0.885, z), cut, rot=(0, R(60), 0))
                k += 1
    X.ground('earth', '#7f6040')
    _village_bg = [X.palm(f'tp{i}', ((-1) ** i * (3 + i), 6 + i * 3, 0), h=9, seed=i) for i in range(5)]
    K.area('tkey', (-0.7, 0.2, 1.8), (0, 1, 1.0), 40, '#ffd8aa', 0.8)
    K.camera((0.18, 0.35, 1.18), (0, 0.9, 1.0), lens=45, dof=0.6, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.12), focus=(0.5, 0.5))


def _tank(name, loc, rot=0.0):
    r = K.empty(name, loc); r.rotation_euler = (0, 0, rot)
    m = K.mat('tankgreen', '#3f4a33', 0.75, bump=0.4); t = K.mat('tracks', '#1a1a1a', 0.8, bump=0.6)
    K.box(name + '_hull', (3.2, 6.0, 1.1), (0, 0, 1.0), m, r, bevel=0.15)
    for sx in (-1, 1): K.box(f'{name}_tr{sx}', (0.6, 6.3, 0.9), (sx * 1.65, 0, 0.5), t, r, bevel=0.3)
    K.sphere(name + '_tur', 1.0, (0, 0.4, 1.75), (1.3, 1.5, 0.55), m, r)
    K.cyl(name + '_gun', 0.1, 4.5, (0, -2.6, 1.85), m, r, rot=(R(88), 0, 0), seg=12)
    return r


def tanks(n):
    X.day_world(sky='#c99a74', horizon='#e8b884', sun=2.4, sun_rot=(80, 0, 160), sun_col='#ffb47a', strength=0.8)
    X.ground('earth', '#7f6040'); _road(8)
    _tank('tk1', (0.5, 14, 0), 0.05); _tank('tk2', (-1.5, 26, 0), -0.04); _tank('tk3', (1.2, 40, 0), 0.03)
    smoke = K.mat('smoke', '#1c1a19', 0.95, bump=1.0)
    rng = random.Random(3)
    for i in range(12):
        X.billow(K.sphere(f'tsm{i}', 1.0, (rng.uniform(-20, 20), rng.uniform(40, 70), rng.uniform(4, 16)), (rng.uniform(3, 6),) * 3, smoke, seg=14, rings=10), 0.6, 0.45, i % 4)
    for i in range(8): X.palm(f'tkp{i}', ((-1) ** i * rng.uniform(6, 18), rng.uniform(8, 50), 0), h=rng.uniform(8, 12), seed=i)
    X.haze(y0=30, n=4, step=10, color='#d9a878', alpha=0.13)
    K.camera((3.0, 5.5, 0.9), (0.3, 14, 1.8), lens=32, dof=9, fstop=3.5)
    return dict(mode='still', push=(1.0, 1.07))


def speaker_falls(n):
    X.day_world(sky='#a9b8bc', horizon='#d8cdb4', sun=2.0)
    X.ground('earth', '#7a5c3a')
    pole = X.loudspeaker_pole('lp', (0, 3, 0.15), h=6)
    pole.rotation_euler = (R(84), 0, R(70))
    f = X.akr_flag('flag', (1.0, 1.5, 0.05), 0.2, 0.8); f.rotation_euler = (R(85), R(10), R(40))
    mud = K.mat('mud', '#4a3a26', 0.25, spec=0.7, bump=0.4)
    K.cyl('puddle', 1.1, 0.02, (-1.5, 4.5, 0.01), mud, seg=32)
    bpy.context.view_layer.update()
    sp = bpy.data.objects['lp_s1'].matrix_world.translation
    K.camera((sp.x - 1.4, sp.y - 1.6, 0.9), (sp.x, sp.y, 0.3), lens=35, dof=2.2, fstop=2.4)
    return dict(mode='still', push=(1.0, 1.07))


def sandals(n):
    """One in four: rows of empty tyre sandals in the dust."""
    X.day_world(sky='#9aa8ae', horizon='#cfc6b0', sun=1.8, sun_col='#ffe4c4')
    X.ground('earth', '#7f6040')
    sm = K.mat('sandal', '#2a2622', 0.7, bump=0.3); strap = K.mat('strap', '#3a3430', 0.6)
    rng = random.Random(6)
    k = 0
    for row in range(24):
        for col in range(-10, 11):
            if rng.random() < 0.25: continue
            x = col * 0.42 + rng.uniform(-0.06, 0.06); y = 0.8 + row * 0.5 + rng.uniform(-0.05, 0.05)
            for sx in (-1, 1):
                K.box(f'sd{k}', (0.085, 0.24, 0.018), (x + sx * 0.06, y, 0.01), sm, bevel=0.008, rot=(0, 0, rng.uniform(-0.25, 0.25)))
                k += 1
    X.haze(y0=8, n=3, step=6, alpha=0.12)
    K.camera((0.2, -0.9, 0.6), (0, 6, 0.0), lens=32, dof=2.0, fstop=2.2)
    return dict(mode='still', push=(1.0, 1.06))


def jungle(n):
    X.day_world(sky='#8a9a90', horizon='#c0bca0', strength=1.3, sun=3.4, sun_col='#ffd0a0', sun_rot=(55, 0, 150))
    X.ground('earth', '#4a3a26')
    rng = random.Random(10)
    for i in range(40):
        X.tree_round(f'jg{i}', (rng.uniform(-14, 14), rng.uniform(3, 30), 0), h=rng.uniform(5, 11), seed=i, col=rng.choice(['#2a4a1e', '#334f22', '#24401a']))
    for i in range(10): X.palm(f'jp{i}', (rng.uniform(-10, 10), rng.uniform(4, 25), 0), h=rng.uniform(6, 10), seed=i)
    X.stilt_house('jh', (0.5, 7, 0), -0.15, seed=4, s=0.8)
    K.point_light('jlamp', (0.5, 5.7, 2.6), 40, '#ffb066', 0.1)
    X.haze(y0=10, n=4, step=4, color='#8a9a84', alpha=0.13, z0=1.5)
    K.camera((1.0, -2, 1.6), (0.4, 7, 2.2), lens=30, dof=9, fstop=3.5)
    return dict(mode='still', push=(1.0, 1.07))


def trial_chair(n):
    X.night_world()
    K.world_color((0.01, 0.01, 0.012), 1.0)
    fl = K.mat('ctfloor', '#ffffff', 0.7, tex=T.wood_floor('ctf', '#4a3020', plank=8, seed=6), scale=0.6, bump=0.2, spec=0.4)
    K.box('cfloor', (10, 10, 0.1), (0, 3, -0.05), fl)
    wood = K.mat('chairwood', '#5a3a22', 0.6, bump=0.2)
    c = K.empty('chair', (0, 2.5, 0)); c.rotation_euler = (0, 0, R(-12))
    K.box('cseat', (0.48, 0.45, 0.05), (0, 0, 0.47), wood, c)
    K.box('cback', (0.48, 0.05, 0.55), (0, 0.21, 0.78), wood, c)
    for sx in (-1, 1):
        for sy in (-1, 1): K.box(f'cl{sx}{sy}', (0.04, 0.04, 0.47), (sx * 0.21, sy * 0.19, 0.235), wood, c)
    K.box('bench', (3, 0.5, 0.9), (0, 4.4, 0.45), K.mat('benchw', '#3a2416', 0.6))
    K.spot('chairspot', (0, 2.3, 4.0), (0, 2.5, 0.3), 900, '#fff0d8', 24, 0.35, 0.05)
    K.camera((0.6, -0.4, 1.3), (0, 2.5, 0.55), lens=38, dof=3.0, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.08))


def glasses_back(n):
    _village(houses=4, palms=8, loud=False)
    y = _you('you_black', (0, 1.5, 0), R(-5), mouth='line', brows='worried', lids='heavy')
    for sx, side in ((-1, 'L'), (1, 'R')):
        K.pose_arm(y, side, x=-150, y=sx * 28)
    _fill((1.0, 0.6, 1.4), _head(y), 30, '#ffd8b0', 1.2)
    _face_cam(y, d=0.8, lens=45, dx=-0.1, dz=-0.06, tz=-0.04)
    return dict(mode='still', push=(1.0, 1.08), blink=[20])


def sharp(n):
    _village(houses=6, palms=10, loud=False)
    K.camera((0, -1, 1.55), (0, 10, 1.3), lens=30, dof=12, fstop=8)
    return dict(mode='still', push=(1.0, 1.05))


def empty_end(n):
    _village(houses=8, palms=12, loud=False)
    K.camera((3, -6, 5.5), (0, 20, 0.8), lens=26, dof=20, fstop=8)
    return dict(mode='still', push=(1.0, 1.04))


def ending(n):
    """Your glasses in your open palm, towards the viewer (graded red in compose)."""
    _village(houses=4, palms=8, loud=False)
    y = _you('you_black', (0, 1.5, 0), 0, mouth='line', brows='worried', glasses=False)
    K.pose_arm(y, 'R', x=-70, y=8)
    h = K.hand_model('palm', X.SKIN, (0.05, 0.95, 1.1), (R(-90), 0, 0), 1.1, sleeve=X.BLACK)
    X.glasses_prop('egl', (0.05, 0.95, 1.13), (R(-10), 0, R(15)), s=1.1)
    _fill((0.8, 0.4, 1.4), (0, 1.2, 1.2), 30, '#ffd8b0', 1.2)
    K.camera((0.12, 0.45, 1.32), (0.03, 1.2, 1.2), lens=40, dof=0.55, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.08))
