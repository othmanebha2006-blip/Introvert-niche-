import bpy
"""EP01 shot builders. Each function builds the full scene for one shot id and returns render options:
  mode  : 'still' (1 frame, 2D push in post) or 'anim' (frames 1..n rendered at 15 fps, step 2)
  blink : frame list for an eyes-closed insert (stills) / blink keys (anim)
  push  : (start_scale, end_scale) 2D push-in for stills
  flicker: candle-light luminance flicker in post
n = shot length in frames at 30 fps."""
import math, random
import toon as K, sets as S, textures as T

NAME_YOU = 'SAM'
NAME_SIS = 'LILY'


def _hold_candle(rig, power=2.5, lit=True, f1=400, bounce=6.0):
    c = K.candle('hc', (0, -0.36, 0.72), parent=rig['root'], power=power, lit=lit, flicker=(1, f1), bounce=bounce)
    K.pose_arm(rig, 'L', x=-62, y=-18); K.pose_arm(rig, 'R', x=-62, y=18)
    return c


def _night_hall(**kw):
    moon = kw.pop('moon', 10)
    S.night_world(); h = S.hallway(**kw)
    S.moon_fill(power=moon)
    K.area('amb', (0, 4, 2.5), (0, 4, 0), power=2.5, color='#5d6f9e', size=4)
    return h


# =============================================================================== story shots
def ext_house(n):
    S.exterior()
    K.camera((2.8, -9.5, 1.7), (0, 3, 3.3), lens=24)
    return dict(mode='still', push=(1.0, 1.07))


def _clock(n, t, dark=False):
    S.night_world(); h = S.hallway(clock_time=t)
    K.area('amb', (0, 4, 2.5), (0, 4, 0), power=4, color='#5d6f9e', size=4)
    K.point_light('clockkey', (0.35, 1.2, 1.6), 1.2 if dark else 3.0, '#ffb066', 0.08)
    K.point_light('clockrim', (0.2, 2.2, 2.3), 2 if dark else 4, '#7d93c9', 0.2)
    K.camera((0.08, 1.2, 1.64), (0.8, 1.5, 1.74), lens=40, dof=0.85, fstop=2.4)
    return dict(mode='still', push=(1.0, 1.08), flicker=True)


def clock_1158(n): return _clock(n, (11, 58))
def clock_1200(n): return _clock(n, (12, 0))
def clock_114(n): return _clock(n, (1, 14), dark=True)
def clock_333(n): return _clock(n, (3, 33), dark=True)


def sister_sleep(n):
    S.night_world(); S.bedroom(with_sister=True)
    K.area('bamb', (0, 0, 2.4), (0, 2, 0), power=5, color='#5d6f9e', size=3)
    K.camera((0.25, 2.1, 1.55), (-0.4, 2.6, 0.62), lens=30, dof=1.15, fstop=3.2)
    return dict(mode='still', push=(1.0, 1.06))


def _paper(name, lines, strike=None):
    p = T.paper_note(name, lines, strike=strike)
    return K.mat(name, '#ffffff', 0.85, tex=p, scale=1.0, bump=0.05, proj='UV')


def _paper_obj(name, loc, rot, lines, strike=None, size=(0.16, 0.12)):
    o = K.plane(name, size, loc, rot, _paper(name, lines, strike))
    me = o.data; me.uv_layers.new(); uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (v.x / size[0] + 0.5, v.y / size[1] + 0.5)
    return o


def _pencil(tip, top):
    import mathutils
    pen = K.empty('pencil', tip)
    d = mathutils.Vector(top) - mathutils.Vector(tip)
    K.aim(pen, tuple(mathutils.Vector(tip) - d))
    K.cyl('pencil_body', 0.0055, d.length, (0, 0, d.length / 2 + 0.012), K.mat('pencil', '#d9a521', 0.5), pen, seg=6)
    K.cyl('pencil_tip', 0.0055, 0.024, (0, 0, 0.0), K.mat('pencilwood', '#d8b48a', 0.7), pen, seg=12, r2=0.0008)
    return pen


def write_name(n):
    S.night_world(); S.desk_insert(candle=True)
    _paper_obj('note', (0, 0, 0.752), (0, 0, 0.05), [NAME_YOU])
    _pencil((0.07, -0.06, 0.758), (0.16, 0.06, 0.758))
    K.area('amb', (0, -1, 2), (0, 0, 0.7), power=2, color='#5d6f9e', size=2)
    K.camera((-0.06, -0.3, 1.02), (-0.005, 0.0, 0.76), lens=40, dof=0.4, fstop=2.4)
    K.point_light('wkey', (0.22, 0.12, 0.95), 2.5, '#ffb066', 0.1)
    return dict(mode='still', push=(1.0, 1.08), flicker=True)


def blood_drop(n):
    S.night_world(); S.desk_insert(candle=True)
    _paper_obj('note', (0, 0, 0.752), (0, 0, 0.05), [NAME_YOU])
    blood = K.mat('blood', '#5a0306', 0.08, spec=0.8, bump=0)
    skin = K.mat('fskin', S.YOU['skin'], 0.8, bump=0.04, spec=0.15)
    f = K.empty('finger', (0.05, 0.02, 0.80)); f.rotation_euler = (math.radians(-25), math.radians(-35), 0)
    K.cyl('fing', 0.0095, 0.14, (0, 0, 0.07), skin, f, seg=24)
    K.sphere('ftip', 0.0095, (0, 0, 0.0), (1, 1, 1.05), skin, f, seg=24, rings=16)
    K.sphere('fnail', 1.0, (0, -0.006, 0.012), (0.008, 0.004, 0.01), K.mat('nail', '#f0c8b0', 0.3), f, seg=16, rings=10)
    K.sphere('drop2', 1.0, (0.05, 0.02, 0.784), (0.0048, 0.0048, 0.0065), blood)
    K.sphere('drop', 1.0, (0.048, 0.016, 0.7525), (0.007, 0.007, 0.0022), blood)
    K.area('amb', (0, -1, 2), (0, 0, 0.7), power=2, color='#5d6f9e', size=2)
    K.point_light('dkey', (0.2, -0.08, 0.95), 2.2, '#ffb066', 0.1)
    K.camera((0.11, -0.16, 0.84), (0.048, 0.016, 0.775), lens=55, dof=0.19, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.07), flicker=True)


def _floor_paper(y=0.18):
    return _paper_obj('fnote', (0.12, y, 0.003), (0, 0, 0.3), [NAME_YOU])


def paper_door(n):
    _night_hall(); _floor_paper()
    K.candle('fc', (-0.18, 0.32, 0.0), power=2.2, h=0.13, bounce=8)
    K.camera((0.32, 1.05, 0.22), (0.0, 0.0, 0.25), lens=28, dof=0.95, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.06), flicker=True)


def candle_floor(n):
    _night_hall(); _floor_paper()
    K.candle('fc', (-0.18, 0.32, 0.0), power=2.2, h=0.13, bounce=8)
    K.camera((-0.02, 0.72, 0.16), (-0.18, 0.32, 0.12), lens=45, dof=0.43, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.08), flicker=True)


def knock(n):
    _night_hall(); _floor_paper()
    K.candle('fc', (-0.18, 0.32, 0.0), power=2.2, h=0.13, flicker=(1, n + 4), bounce=8)
    y = S.you(); y['root'].location = (0.05, 0.62, 0)
    K.pose_arm(y, 'L', x=0, y=-6)
    for f in range(1, n + 4):
        ph = (f * 0.55) % 1.0
        ang = -118 + 14 * (1 - abs(math.sin(ph * math.pi)))
        K.pose_arm(y, 'R', x=ang, y=8, frame=f)
    K.head_turn(y, pitch=8)
    K.camera((0.5, 2.25, 1.42), (0.0, 0.0, 1.15), lens=30, dof=1.75, fstop=3.2)
    K.area('backfill', (0.3, 2.6, 1.8), (0, 0.6, 1.0), power=10, color='#ffb47a', size=1.0)
    return dict(mode='anim')


def door_open(n):
    h = _night_hall(door_open=0.0)
    door = h['door']
    for f, a in ((1, 0.0), (n, 0.55)):
        door.rotation_euler = (0, 0, math.radians(-100 * a)); door.keyframe_insert('rotation_euler', frame=f)
    # fog spill outside
    fog = K.mat('fogout', '#9aa8c8', 1.0, alpha=0.12, bump=0)
    for i in range(3): K.plane(f'fogo{i}', (3, 1.2), (0, -0.6 - i * 0.7, 0.4 + i * 0.1), (math.pi / 2, 0, 0), fog)
    y = S.you(); y['root'].location = (0.15, 0.85, 0); _hold_candle(y, f1=n + 4)
    K.camera((0.6, 2.4, 1.4), (0.0, 0.0, 1.05), lens=28, dof=1.8, fstop=3.5)
    K.area('backfill', (0.3, 2.7, 1.8), (0, 0.8, 1.0), power=8, color='#ffb47a', size=1.0)
    return dict(mode='anim')


FY = 3.2  # where the kid stands for face shots (well inside the hall)


def _face_cam(lens=48, dist=1.25, z=1.28, x=0.12, dof=True, fstop=2.0):
    return K.camera((x, FY - dist, z), (0, FY, z - 0.05), lens=lens, dof=dist if dof else None, fstop=fstop)


def _kid_at(y):
    y['root'].location.y = FY
    return y


def blow_out(n):
    S.night_world(); S.hallway()
    S.moon_fill(power=8)
    y = S.you('o', 'worried'); _kid_at(y)
    c = _hold_candle(y, f1=n + 4)
    cut = int(n * 0.55)
    ld = c['light'].data; fl = c['flame']
    ld.keyframe_insert('energy', frame=cut - 1); ld.energy = 0.0; ld.keyframe_insert('energy', frame=cut)
    fl.keyframe_insert('scale', frame=cut - 1); fl.scale = (0, 0, 0); fl.keyframe_insert('scale', frame=cut)
    core = [o for o in fl.parent.children if o.name.endswith('_core')][0]
    core.scale = (0.004, 0.004, 0.009); core.keyframe_insert('scale', frame=cut - 1); core.scale = (0, 0, 0); core.keyframe_insert('scale', frame=cut)
    # strip all later flicker keys
    K.strip_keys(ld, cut)
    K.strip_keys(fl, cut)
    if 'bounce' in c:
        bd = c['bounce'].data; bd.keyframe_insert('energy', frame=cut - 1); bd.energy = 0.0; bd.keyframe_insert('energy', frame=cut)
    sm = K.mat('smoke', '#c9ccd6', 1.0, alpha=0.18, bump=0)
    for i in range(4):
        w = K.sphere(f'smoke{i}', 1.0, (0, -0.36, 0.86), (0.001, 0.001, 0.001), sm, y['root'], seg=12, rings=8)
        w.visible_shadow = False
        w.keyframe_insert('scale', frame=cut + i * 2); w.keyframe_insert('location', frame=cut + i * 2)
        w.scale = (0.012 + 0.006 * i, 0.012 + 0.006 * i, 0.03); w.location = (0.01 * (i % 2), -0.36, 0.9 + 0.05 * i + 0.04)
        w.keyframe_insert('scale', frame=n + 2); w.keyframe_insert('location', frame=n + 2)
    K.point_light('kick', (-0.6, FY + 0.6, 1.8), 4, '#6f86c4', 0.3)
    _face_cam(lens=40, dist=1.5, z=1.15)
    return dict(mode='anim')


def relight(n):
    S.night_world(); S.desk_insert(candle=False)
    c = K.candle('rc', (0, 0, 0.75), power=0.01, h=0.16, flicker=(1, n + 4))
    on = int(n * 0.45)
    ld = c['light'].data
    K.strip_keys(ld)
    fl = c['flame']
    K.strip_keys(fl)
    ld.energy = 0.0; ld.keyframe_insert('energy', frame=on - 1); ld.energy = 3.0; ld.keyframe_insert('energy', frame=on + 2)
    for f in range(on + 3, n + 3, 2):
        ld.energy = 3.0 * random.uniform(0.85, 1.1); ld.keyframe_insert('energy', frame=f)
    fl.scale = (0, 0, 0); fl.keyframe_insert('scale', frame=on - 1); fl.scale = (0.008, 0.008, 0.022); fl.keyframe_insert('scale', frame=on + 2)
    core = [o for o in fl.parent.children if o.name.endswith('_core')][0]
    core.scale = (0, 0, 0); core.keyframe_insert('scale', frame=on - 1); core.scale = (0.004, 0.004, 0.009); core.keyframe_insert('scale', frame=on + 2)
    # match with its own flame
    m = K.empty('match', (0.05, -0.02, 0.93)); m.rotation_euler = (0, math.radians(-50), 0)
    K.cyl('mstick', 0.003, 0.09, (0, 0, -0.045), K.mat('mwood', '#d6b07a', 0.7), m, seg=8)
    K.sphere('mhead', 0.0055, (0, 0, 0.002), (1, 1, 1.3), K.mat('mhead', '#7a1a12', 0.6), m)
    K.sphere('mflame', 0.012, (0, 0, 0.018), (0.7, 0.7, 1.4), K.emit('flame', '#ffc46b', 35), m)
    K.point_light('mL', (0.05, -0.02, 0.96), 2.2, '#ffb35a', 0.02)
    K.hand_model('hand', S.YOU['skin'], (0.12, -0.04, 0.88), (math.radians(-20), math.radians(-60), math.radians(10)), 0.9, sleeve=S.YOU['shirt'])
    K.camera((-0.12, -0.42, 0.98), (0.02, 0, 0.88), lens=55, dof=0.46, fstop=2.0)
    return dict(mode='anim')


def doorway_dark(n):
    h = _night_hall(door_open=0.55)
    door = h['door']
    door.keyframe_insert('rotation_euler', frame=1)
    door.rotation_euler = (0, 0, math.radians(-100 * 0.42)); door.keyframe_insert('rotation_euler', frame=n)
    fog = K.mat('fogout', '#9aa8c8', 1.0, alpha=0.12, bump=0)
    for i in range(3): K.plane(f'fogo{i}', (3, 1.2), (0, -0.6 - i * 0.7, 0.4 + i * 0.1), (math.pi / 2, 0, 0), fog)
    K.candle('fc', (-0.18, 0.32, 0.0), power=0.0, h=0.13, lit=False)
    cam = K.camera((0.1, 2.6, 1.3), (0, 0, 1.0), lens=30)
    K.cam_move(cam, 1, n, (0.1, 2.6, 1.3), (0.08, 2.2, 1.28), (0, 0, 1.0))
    return dict(mode='anim')


def face_rules(n):
    S.night_world(); S.hallway(); S.moon_fill(power=6)
    y = S.you('line', 'worried'); _kid_at(y); _hold_candle(y)
    K.look(y, 0, 0.03)
    K.point_light('kick', (-0.7, FY + 0.8, 1.9), 3, '#6f86c4', 0.3)
    _face_cam(lens=34, dist=1.9, z=1.1)
    return dict(mode='still', push=(1.0, 1.07), blink=[int(n * 0.6)], flicker=True)


def candle_close(n):
    S.night_world(); S.hallway()
    y = S.you('line', 'worried'); _kid_at(y); _hold_candle(y)
    K.camera((0.05, FY + -0.75, 0.95), (0, FY + -0.36, 0.84), lens=60, dof=0.4, fstop=1.6)
    return dict(mode='still', push=(1.0, 1.12), flicker=True)


def hall_walk(n):
    _night_hall()
    y = S.you(); y['root'].rotation_euler = (0, 0, math.pi)
    _hold_candle(y, power=3.5, f1=n + 4)
    for f, yy in ((1, 1.6), (n + 2, 2.3)):
        y['root'].location = (0, yy, 0); y['root'].keyframe_insert('location', frame=f)
    for f in range(1, n + 3):
        ph = f / 30 * 2 * math.pi * 0.9
        y['hip'].location.z = y['leg_h'] + 0.012 * abs(math.sin(ph)); y['hip'].keyframe_insert('location', index=2, frame=f)
        y['legL'].rotation_euler = (math.radians(14 * math.sin(ph)), 0, 0); y['legL'].keyframe_insert('rotation_euler', frame=f)
        y['legR'].rotation_euler = (math.radians(-14 * math.sin(ph)), 0, 0); y['legR'].keyframe_insert('rotation_euler', frame=f)
    cam = K.camera((0.3, 0.2, 1.45), (0, 6, 1.0), lens=26)
    K.area('backfill', (0.0, 0.3, 1.9), (0, 2.0, 1.0), power=8, color='#ffb47a', size=1.0)
    K.cam_move(cam, 1, n, (0.3, 0.2, 1.45), (0.3, 0.9, 1.45), (0, 6, 1.0))
    return dict(mode='anim')


def breath(n):
    S.night_world(); S.hallway(); S.moon_fill(power=10)
    y = S.you('o', 'worried'); _kid_at(y); _hold_candle(y, power=2.0, f1=n + 4)
    vap = K.mat('vapor', '#e8eeff', 1.0, alpha=0.09, bump=0, emission='#e8eeff', estr=0.25)
    for i in range(6):
        p = K.sphere(f'vap{i}', 1.0, (0.0, FY - 0.31, 1.19), (0.006, 0.006, 0.006), vap, seg=16, rings=10)
        p.visible_shadow = False
        f0 = 1 + i * max(1, n // 8)
        p.keyframe_insert('scale', frame=f0); p.keyframe_insert('location', frame=f0)
        p.scale = (0.05 + i * 0.008, 0.04, 0.03); p.location = (0.04 * (i % 2 - 0.5), FY - 0.5 - i * 0.025, 1.13 - 0.01 * i)
        p.keyframe_insert('scale', frame=f0 + 14); p.keyframe_insert('location', frame=f0 + 14)
    K.point_light('kick', (-0.7, FY + 0.8, 1.9), 3, '#6f86c4', 0.3)
    _face_cam(lens=55, dist=1.25, z=1.27)
    return dict(mode='anim', blink=[max(3, n - 10)])


def whisper(n):
    _night_hall()
    y = S.you('line', 'worried'); y['root'].location = (0, 2.0, 0); _hold_candle(y, power=2.2)
    K.look(y, 0.28, 0.0)
    mm = K.midnight_man(loc=(-0.25, 2.55, 0), rot=math.radians(10))
    K.camera((0.25, 0.75, 1.32), (0.0, 2.1, 1.3), lens=60, dof=1.26, fstop=1.6)
    return dict(mode='still', push=(1.0, 1.06), flicker=True)


def dont_turn(n):
    S.night_world(); S.hallway()
    y = S.you('wavy', 'worried'); _kid_at(y); _hold_candle(y, power=2.2)
    K.look(y, 0.36, 0.02)
    K.point_light('kick', (-0.7, FY + 0.8, 1.9), 3, '#6f86c4', 0.3)
    K.camera((0.06, FY + -0.95, 1.3), (0, FY + 0, 1.27), lens=45, dof=0.95, fstop=1.8)
    return dict(mode='still', push=(1.0, 1.1), flicker=True)


def flicker(n):
    S.night_world(); S.hallway(); S.moon_fill(power=6)
    y = S.you('line', 'worried'); _kid_at(y); c = _hold_candle(y, power=2.5, f1=n + 4)
    ld = c['light'].data
    rng = random.Random(5)
    for f in range(1, n + 3):
        ld.energy = 2.5 * (0.15 + 1.1 * rng.random() ** 0.5); ld.keyframe_insert('energy', frame=f)
        c['flame'].scale = (0.008, 0.008, 0.022 * (0.3 + rng.random())); c['flame'].keyframe_insert('scale', frame=f)
    K.camera((0.05, FY + -1.05, 1.02), (0, FY + -0.3, 1.0), lens=32, dof=0.75, fstop=2.0)
    return dict(mode='anim')


def dies(n):
    S.night_world(); S.hallway(); S.moon_fill(power=5)
    y = S.you('o', 'worried'); _kid_at(y); c = _hold_candle(y, power=2.5, f1=n + 4)
    ld = c['light'].data; fl = c['flame']
    K.strip_keys(ld)
    K.strip_keys(fl)
    out = max(3, n // 3)
    ld.energy = 2.0; ld.keyframe_insert('energy', frame=1); ld.energy = 0.6; ld.keyframe_insert('energy', frame=out - 1)
    ld.energy = 0; ld.keyframe_insert('energy', frame=out)
    fl.scale = (0.008, 0.008, 0.016); fl.keyframe_insert('scale', frame=1); fl.scale = (0.004, 0.004, 0.006); fl.keyframe_insert('scale', frame=out - 1)
    fl.scale = (0, 0, 0); fl.keyframe_insert('scale', frame=out)
    core = [o for o in fl.parent.children if o.name.endswith('_core')][0]
    core.keyframe_insert('scale', frame=out - 2); core.scale = (0, 0, 0); core.keyframe_insert('scale', frame=out - 1)
    if 'bounce' in c:
        bd = c['bounce'].data; bd.keyframe_insert('energy', frame=1); bd.energy = 2.0; bd.keyframe_insert('energy', frame=out - 1)
        bd.energy = 0.0; bd.keyframe_insert('energy', frame=out)
    smoke = K.mat('smoke', '#b8bcc6', 1.0, alpha=0.15, bump=0)
    for i in range(4):
        s = K.sphere(f'smk{i}', 1.0, (0, FY - 0.36, 0.86 + i * 0.05), (0.004, 0.004, 0.02), smoke, seg=12, rings=8)
        s.keyframe_insert('scale', frame=out); s.scale = (0.012, 0.012, 0.05); s.location.z += 0.08; s.keyframe_insert('scale', frame=n); s.keyframe_insert('location', frame=n)
    K.camera((0.05, FY + -1.05, 1.02), (0, FY + -0.3, 1.0), lens=32, dof=0.75, fstop=2.0)
    return dict(mode='anim')


def dark_face(n):
    S.night_world(); S.hallway(); S.moon_fill(power=14)
    y = S.you('wavy', 'worried'); _kid_at(y); _hold_candle(y, lit=False)
    K.look(y, -0.05, 0.05)
    K.point_light('kick', (-0.6, FY - 0.4, 1.9), 3.5, '#6f86c4', 0.4)
    _face_cam(lens=50, dist=1.3, z=1.27)
    return dict(mode='still', push=(1.0, 1.06), blink=[n // 2])


def _matchbox_hands(shake=False, n=30, flame=False, sparks=False):
    S.night_world(); S.desk_insert(candle=False)
    root = K.empty('mh', (0, 0, 0.95))
    box_m = K.mat('mbox', '#b83a24', 0.7)
    K.box('mbox', (0.11, 0.06, 0.02), (-0.06, 0, 0), box_m, root, bevel=0.002)
    K.box('mbox_strip', (0.11, 0.004, 0.012), (-0.06, -0.031, 0), K.mat('mstrip', '#3a2a22', 0.9, bump=0.6), root)
    K.hand_model('handL', S.YOU['skin'], (-0.1, 0.02, -0.02), (math.radians(-80), 0, math.radians(-80)), 1.0, root, sleeve=S.YOU['shirt'])
    K.hand_model('handR', S.YOU['skin'], (0.09, 0.01, 0.0), (math.radians(-80), 0, math.radians(70)), 1.0, root, sleeve=S.YOU['shirt'])
    m = K.empty('match', (0.04, -0.035, 0.01), root); m.rotation_euler = (0, math.radians(-75), 0)
    K.cyl('mstick', 0.003, 0.09, (0, 0, -0.045), K.mat('mwood', '#d6b07a', 0.7), m, seg=8)
    K.sphere('mhead', 0.0055, (0, 0, 0.002), (1, 1, 1.3), K.mat('mhead', '#7a1a12', 0.6), m)
    if shake:
        rng = random.Random(2)
        for f in range(1, n + 3):
            root.location = (rng.uniform(-0.004, 0.004), rng.uniform(-0.003, 0.003), 0.95 + rng.uniform(-0.004, 0.004)); root.keyframe_insert('location', frame=f)
    if sparks:
        sp = K.emit('spark', '#ffb050', 80)
        rng = random.Random(9)
        for i in range(14):
            s = K.sphere(f'spk{i}', 0.0016, (0.0, -0.04, 0.0), (1, 1, 1), sp, root, seg=8, rings=6)
            f0 = rng.randint(3, max(4, n - 8)); s.scale = (0, 0, 0); s.keyframe_insert('scale', frame=f0 - 1)
            s.scale = (1, 1, 1); s.keyframe_insert('scale', frame=f0); s.keyframe_insert('location', frame=f0)
            s.location = (rng.uniform(-0.05, 0.05), -0.04 - rng.uniform(0, 0.04), rng.uniform(-0.03, 0.05)); s.scale = (0, 0, 0)
            s.keyframe_insert('location', frame=f0 + 4); s.keyframe_insert('scale', frame=f0 + 4)
        K.point_light('sparkL', (0.0, -0.08, 0.96), 0.3, '#ffb050', 0.02)
    if flame:
        K.sphere('mflame', 0.013, (0, 0, 0.02), (0.75, 0.75, 1.5), K.emit('flame', '#ffc46b', 35), m)
        K.point_light('mL', (0.02, -0.06, 0.99), 3.0, '#ffb35a', 0.02)
    K.point_light('moonk', (-0.3, -0.25, 1.25), 22.0, '#7d93c9', 0.3)
    K.camera((0.0, -0.42, 1.05), (-0.01, 0, 0.95), lens=55, dof=0.43, fstop=2.0)
    return root


def hands_match(n):
    _matchbox_hands(shake=True, n=n); return dict(mode='anim')


def match_fail(n):
    _matchbox_hands(shake=True, n=n, sparks=True); return dict(mode='anim')


def match_lit(n):
    _night_hall(moon=6)
    K.hand_model('hand', S.YOU['skin'], (0.0, 2.0, 1.0), (0, 0, math.radians(8)), 0.9, sleeve=S.YOU['shirt'])
    m = K.empty('match', (0.004, 1.968, 1.035)); m.rotation_euler = (math.radians(-4), math.radians(6), 0)
    K.cyl('mstick', 0.0032, 0.1, (0, 0, 0.05), K.mat('mwood', '#d6b07a', 0.7), m, seg=8)
    K.sphere('mhead', 0.0058, (0, 0, 0.1), (1, 1, 1.3), K.mat('mburnt', '#1b0d08', 0.8), m)
    K.sphere('mflame', 1.0, (0, 0, 0.118), (0.0075, 0.0075, 0.021), K.emit('flame', '#ff9a3a', 9.0), m, seg=16, rings=12)
    K.sphere('mcore', 1.0, (0, 0, 0.111), (0.0035, 0.0035, 0.008), K.emit('flamecore', '#ffe7b8', 22.0), m, seg=12, rings=8)
    K.point_light('mL', (0.004, 1.955, 1.16), 3.5, '#ffb35a', 0.02)
    K.point_light('mB', (0.0, 1.85, 1.2), 2.0, '#ff9f55', 0.2)
    K.camera((0.1, 1.48, 1.2), (0.0, 1.98, 1.09), lens=50, dof=0.52, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.1), flicker=True)


def hall_mm(n):
    _night_hall()
    y = S.you(); y['root'].location = (-0.42, 1.3, 0); y['root'].rotation_euler = (0, 0, math.pi); _hold_candle(y, power=3.5)
    K.midnight_man(loc=(0, 7.1, 0))
    K.point_light('mmrim', (0.5, 7.8, 2.2), 30, '#6f86c4', 0.3)
    K.point_light('mmkey2', (0, 5.5, 1.2), 4, '#ffb066', 0.3)
    K.camera((0.38, 0.05, 1.45), (0, 7.0, 1.2), lens=30, dof=6.9, fstop=5.6)
    return dict(mode='still', push=(1.0, 1.06), flicker=True)


def mm_full(n):
    _night_hall()
    K.midnight_man(loc=(0, 6.0, 0))
    K.linear_falloff(K.point_light('mmkey', (0.2, 4.2, 0.5), 16, '#ffb066', 0.3).data)   # your candle, off screen: amber throw
    K.point_light('mmrim', (0.5, 6.8, 2.2), 30, '#6f86c4', 0.3)
    K.spot('mmtop', (-0.6, 6.7, 2.7), (0, 6.0, 1.9), power=110, color='#9fb0e6', angle=35, blend=0.8)
    K.area('mmside', (-0.9, 5.3, 1.9), (0, 6.0, 1.95), power=14, color='#a8b8e6', size=0.4)   # cold half-face
    K.camera((0.2, 3.4, 0.7), (0, 6.0, 1.45), lens=32, dof=2.7, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.06), flicker=True)


def mm_face(n):
    _night_hall()
    mm = K.midnight_man(loc=(0, 6.0, 0))
    head = bpy.data.objects['MM_head']
    bpy.data.objects['MM_neck'].rotation_euler.y = math.radians(-11)       # head tilt
    K.spot('mmtop', (-0.5, 6.6, 2.6), (0, 6.0, 1.95), power=45, color='#9fb0e6', angle=30, blend=0.8)   # cold edge
    K.point_light('mmkey', (0.05, 5.45, 1.3), 2.0, '#ffb066', 0.1)       # candle from below: horror under-light
    K.area('mmside', (-0.8, 5.5, 2.0), (0, 6.0, 1.97), power=7, color='#a8b8e6', size=0.4)   # cold half-face
    K.point_light('mmrim', (0.5, 6.8, 2.4), 8, '#6f86c4', 0.3)
    K.camera((0.06, 4.9, 1.88), (0, 6.0, 1.97), lens=50, dof=1.1, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.1))


def face_scared(n):
    S.night_world(); S.hallway(); S.moon_fill(power=6)
    y = S.you('wavy', 'worried'); _kid_at(y); _hold_candle(y, power=2.6)
    K.point_light('kick', (-0.7, FY + 0.8, 1.9), 3, '#6f86c4', 0.3)
    _face_cam(lens=55, dist=1.25, z=1.28)
    return dict(mode='still', push=(1.0, 1.08), flicker=True)


def salt_pour(n):
    _night_hall()
    S.salt_circle((0, 1.6), 0.55, complete=0.55)
    K.candle('fc', (0.0, 1.6, 0.0), power=2.5, h=0.13, bounce=10)
    root = K.empty('saltbox', (0.62, 1.15, 0.32)); root.rotation_euler = (0, math.radians(-115), math.radians(-30))
    K.cyl('sb', 0.05, 0.16, (0, 0, 0), K.mat('saltbox', '#2c4a8a', 0.6), root, seg=32)
    K.cyl('sbcap', 0.051, 0.02, (0, 0, 0.085), K.mat('saltcap', '#c9c6bc', 0.5), root, seg=32)
    salt = K.mat('salt', '#efeee8', 0.75)
    rng = random.Random(2)
    for i in range(40):
        K.sphere(f'st{i}', 0.0035, (0.67 + rng.gauss(0, 0.006), 1.12 + rng.gauss(0, 0.006), 0.28 - i * 0.007), (1, 1, 1), salt, seg=8, rings=6)
    K.camera((0.55, 0.45, 0.62), (0.4, 1.3, 0.08), lens=26, dof=0.95, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.07), flicker=True)


def salt_top(n):
    _night_hall()
    S.salt_circle((0, 1.6), 0.55)
    K.candle('fc', (0.0, 1.6, 0.0), power=3.0, h=0.13, bounce=10)
    K.camera((0.0, 1.62, 2.42), (0, 1.6, 0), lens=17)
    return dict(mode='still', push=(1.0, 1.06), flicker=True)


def _sitting_you(expr='line', brows='worried'):
    y = S.you(expr, brows); y['root'].location = (0, 1.6, 0); K.sit_crossed(y)
    c = K.candle('hc', (0, -0.3, 0.3), parent=y['root'], power=2.8, bounce=8)
    K.pose_arm(y, 'L', x=-50, y=-22); K.pose_arm(y, 'R', x=-50, y=22)
    return y


def salt_sit(n):
    _night_hall(); S.salt_circle((0, 1.6), 0.55)
    _sitting_you()
    K.camera((0.5, 0.35, 2.3), (0, 1.6, 0.35), lens=24)
    return dict(mode='still', push=(1.0, 1.07), flicker=True)


def _mm_walk(mm, n, c=(0, 1.6), r=1.05, a0=0.0, a1=1.6):
    for f in range(1, n + 3, 1):
        t = (f - 1) / max(1, n); a = a0 + (a1 - a0) * t
        mm['root'].location = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, 0.02 * abs(math.sin(f / 30 * 2 * math.pi)))
        mm['root'].rotation_euler = (0, 0, a + math.pi)  # tangent-ish: faces direction of travel
        mm['root'].keyframe_insert('location', frame=f); mm['root'].keyframe_insert('rotation_euler', frame=f)


def mm_circle_low(n):
    _night_hall(); S.salt_circle((0, 1.6), 0.55)
    _sitting_you()
    mm = K.midnight_man(); _mm_walk(mm, n, r=0.86, a0=math.radians(165), a1=math.radians(45))
    K.spot('mmkey', (0.9, 0.6, 2.4), (-0.2, 2.2, 1.4), power=140, color='#8ea0dc', angle=60, blend=0.7)
    K.spot('mmrim', (0.0, 3.9, 2.3), (0.0, 2.2, 1.2), power=220, color='#7f95d8', angle=60, blend=0.6)
    K.camera((0.55, 0.12, 0.22), (-0.05, 1.9, 1.3), lens=20, dof=1.6, fstop=4)
    return dict(mode='anim')


def mm_circle_top(n):
    _night_hall(); S.salt_circle((0, 1.6), 0.55)
    _sitting_you()
    mm = K.midnight_man(); _mm_walk(mm, n, r=0.86, a0=math.radians(90), a1=math.radians(170))
    K.area('topfill', (0.3, 1.0, 2.3), (0, 1.6, 0), power=45, color='#7385bf', size=1.2)
    K.spot('toprim', (-1.0, 3.2, 2.4), (0, 1.6, 0.4), power=160, color='#8fa2e0', angle=55, blend=0.6)
    K.camera((0.75, 0.35, 2.4), (0, 1.65, 0.25), lens=16)
    return dict(mode='anim')


def face_tired(n):
    _night_hall(); S.salt_circle((0, 1.6), 0.55)
    y = _sitting_you('line', 'worried')
    for e in y['eyes']: e.scale = (1, 1, 0.62)
    K.camera((0.1, 0.3, 0.8), (0, 1.6, 0.7), lens=42, dof=1.3, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.07), flicker=True)


def hall_empty(n):
    S.night_world(); S.hallway(); S.salt_circle((0, 1.6), 0.55)
    K.area('dawn', (0, 8.6, 1.6), (0, 2, 0.5), power=40, color='#7f97d6', size=1.0)
    K.candle('fc', (0.0, 1.6, 0.0), power=0.0, lit=False, h=0.06)
    K.camera((0.35, 0.1, 1.4), (0, 6, 1.0), lens=26)
    return dict(mode='still', push=(1.0, 1.05))


def morning(n):
    K.world_color((0.05, 0.045, 0.04), 1.0); S.hallway(morning=True)
    K.area('sun', (0, 9.5, 2.4), (0, 3, 0), power=500, color='#ffd9a0', size=0.7)
    K.area('bounce', (0, 3, 2.4), (0, 3, 0), power=160, color='#ffe8c8', size=3)
    dust = K.emit('dust', '#fff0d0', 4)
    rng = random.Random(1)
    for i in range(60):
        K.sphere(f'dust{i}', 0.003, (rng.uniform(-0.6, 0.6), rng.uniform(5, 7.8), rng.uniform(0.5, 2.2)), (1, 1, 1), dust, seg=6, rings=4)
    K.camera((0.3, 2.0, 1.3), (0, 7.5, 1.4), lens=30)
    return dict(mode='still', push=(1.0, 1.05))


def face_relief(n):
    K.world_color((0.05, 0.045, 0.04), 1.0); S.hallway(morning=True)
    y = S.you('smile', 'calm'); y['root'].location = (0, 2.0, 0)
    K.look(y, 0, 0.04)
    K.area('sun', (0.4, 0.4, 2.0), (0, 2, 1.2), power=60, color='#ffd9a0', size=1.0)
    K.area('fill', (-1, 1, 1.4), (0, 2, 1.2), power=12, color='#ffe8c8', size=2)
    K.camera((0.12, 0.55, 1.25), (0, 2.0, 1.15), lens=40, dof=1.45, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.06), blink=[n // 2])


def door_morning(n):
    K.world_color((0.05, 0.045, 0.04), 1.0); S.hallway(outside='day', morning=True)
    _floor_paper(0.25)
    K.area('sun', (0, 3, 2.4), (0, 0, 0), power=220, color='#ffd9a0', size=2)
    K.camera((0.3, 1.6, 0.9), (0.05, 0.1, 0.35), lens=32, dof=1.6, fstop=4)
    return dict(mode='still', push=(1.0, 1.07))


def _paper_macro(strike, new):
    K.world_color((0.05, 0.045, 0.04), 1.0); S.hallway(outside='day', morning=True)
    lines = [NAME_YOU] + ([(NAME_SIS, '#6a0a0c')] if new else [])
    _paper_obj('fnote', (0.0, 0.25, 0.003), (0, 0, 0.0), lines, strike=0 if strike else None, size=(0.2, 0.15))
    K.area('sun', (0.3, 1.2, 1.2), (0, 0.25, 0), power=25, color='#ffd9a0', size=1)


def paper_cross(n):
    _paper_macro(True, False)
    K.camera((0.0, 0.02, 0.42), (0, 0.25, 0.0), lens=40, dof=0.47, fstop=2.8)
    return dict(mode='still', push=(1.0, 1.1))


def paper_new(n):
    _paper_macro(True, True)
    K.camera((0.0, 0.03, 0.4), (0, 0.24, 0.0), lens=42, dof=0.44, fstop=2.0)
    return dict(mode='still', push=(1.0, 1.1))


def ending(n):
    S.night_world(); S.bedroom(with_sister=True)
    mm = K.midnight_man(loc=(0.35, 2.0, 0), rot=math.radians(-70))
    mm['neck'].rotation_euler = (math.radians(22), math.radians(-12), 0)
    K.area('bamb', (0, 0, 2.4), (0, 2, 0), power=3, color='#5d6f9e', size=3)
    K.point_light('redrim', (1.2, 2.8, 2.0), 40, '#ff2a2a', 0.4)
    K.point_light('mmfront', (-0.6, 1.0, 1.6), 6, '#7d93c9', 0.4)
    K.camera((-1.3, -0.3, 1.25), (-0.1, 2.2, 1.0), lens=28, dof=2.6, fstop=4)
    return dict(mode='still', push=(1.0, 1.1))
