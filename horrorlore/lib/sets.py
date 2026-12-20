"""Reusable sets for house-horror episodes. Coordinates: Z up, metres.
HALLWAY: runs along +Y. Front door in the wall at y=0 (outside is y<0). Far end window at y=HALL_LEN.
Characters face -Y by default (towards the front door)."""
import math, random
import bpy
import toon as K
import textures as T

HALL_LEN = 8.0
HALL_W = 2.3
HALL_H = 2.6

YOU = dict(skin='#e7b48e', hair='#6b4025', hair_style='messy', iris='#3f6f8f',
           shirt=('#3a7c9c', 'pinstripe', '#6fa6bb'), pants=('#3a7c9c', 'pinstripe', '#6fa6bb'), freckles=0.6,
           trim='#efe4c8')
SISTER = dict(skin='#efc3a0', hair='#3a2418', hair_style='pigtails', iris='#5a7a3a',
              shirt=('#b4505c', 'dots', '#f3dfd6'), pants=('#b4505c', 'dots', '#f3dfd6'), freckles=0.25, height=0.82,
              trim='#f3e6d8')


def you(expr='line', brows='worried', **kw):
    d = dict(YOU); d.update(kw)
    return K.character('you', mouth=expr, brows=brows, **d)


# --------------------------------------------------------------------------- night grade helpers
def night_world():
    K.world_color((0.006, 0.006, 0.007), 1.0)


def moon_fill(power=6, loc=(1.2, HALL_LEN - 0.5, 2.0), target=(0, 2, 0.8)):
    return K.area('moonfill', loc, target, power=power, color='#6f86c4', size=1.2)


# --------------------------------------------------------------------------- hallway
def hallway(door_open=0.0, outside='night', lamps_on=False, morning=False, clock_time=(11, 58), seed=1):
    w, L, H = HALL_W, HALL_LEN, HALL_H
    wp = T.wallpaper('wp_hall', '#6f5a36', '#82693f', kind='damask')
    m_wall = K.mat('hall_wall', '#ffffff', 0.92, tex=wp, scale=0.55, bump=0.15, spec=0.1)
    m_wain = K.mat('hall_wain', '#ffffff', 0.55, tex=T.plaster('wain_hall', '#1f3a2f', seed=13), scale=0.6, bump=0.1, spec=0.3)
    m_trim = K.mat('hall_trim', '#2a1d14', 0.5, spec=0.3)
    fl = T.wood_floor('floor_hall', '#5c3f2a')
    m_floor = K.mat('hall_floor', '#ffffff', 0.45, tex=fl, scale=0.35, bump=0.12, spec=0.4)
    m_ceil = K.mat('hall_ceil', '#6e6a62', 0.95, bump=0.05)
    m_rug = K.mat('hall_rug', '#ffffff', 0.95, tex=T.fabric('rug_hall', '#5a1e1e', 'plaid', '#a0743a', seed=4, seams=False), scale=1.2, bump=0.4)
    K.box('floor', (w + 0.4, L + 2, 0.1), (0, L / 2, -0.05), m_floor)
    K.box('ceil', (w + 0.4, L + 2, 0.1), (0, L / 2, H + 0.05), m_ceil)
    for sx in (-1, 1):
        K.box(f'wall{sx}', (0.1, L + 2, H), (sx * (w / 2 + 0.05), L / 2, H / 2), m_wall)
        K.box(f'wain{sx}', (0.03, L + 2, 0.95), (sx * (w / 2 - 0.012), L / 2, 0.475), m_wain)
        K.box(f'rail{sx}', (0.05, L + 2, 0.05), (sx * (w / 2 - 0.02), L / 2, 0.97), m_trim, bevel=0.01)
        K.box(f'base{sx}', (0.04, L + 2, 0.12), (sx * (w / 2 - 0.02), L / 2, 0.06), m_trim)
        K.box(f'crown{sx}', (0.07, L + 2, 0.07), (sx * (w / 2 - 0.03), L / 2, H - 0.035), m_trim, bevel=0.01)
    K.box('rug', (0.8, L - 1.6, 0.012), (0, L / 2 + 0.4, 0.006), m_rug, bevel=0.004)
    # far wall with window (moonlight)
    K.box('farwall_l', (w / 2 - 0.35, 0.1, H), (-(w / 4 + 0.175), L + 0.05, H / 2), m_wall)
    K.box('farwall_r', (w / 2 - 0.35, 0.1, H), ((w / 4 + 0.175), L + 0.05, H / 2), m_wall)
    K.box('farwall_b', (0.7, 0.1, 0.9), (0, L + 0.05, 0.45), m_wall)
    K.box('farwall_t', (0.7, 0.1, 0.55), (0, L + 0.05, H - 0.275), m_wall)
    sky = K.emit('win_sky', '#26324f' if not morning else '#ffe2b0', 1.2 if not morning else 8.0)
    K.plane('farsky', (2, 2), (0, L + 0.6, 1.5), (math.pi / 2, 0, 0), sky)
    K.box('win_mull', (0.04, 0.05, 1.15), (0, L + 0.02, 1.47), m_trim)
    K.box('win_mullh', (0.7, 0.05, 0.04), (0, L + 0.02, 1.47), m_trim)
    # front wall with door opening
    K.box('frontwall_l', (w / 2 - 0.45, 0.12, H), (-(w / 4 + 0.225), -0.06, H / 2), m_wall)
    K.box('frontwall_r', (w / 2 - 0.45, 0.12, H), ((w / 4 + 0.225), -0.06, H / 2), m_wall)
    K.box('frontwall_t', (0.9, 0.12, H - 2.1), (0, -0.06, 2.1 + (H - 2.1) / 2), m_wall)
    for x in (-0.48, 0.48):
        K.box(f'dframe{x}', (0.06, 0.16, 2.14), (x, -0.06, 1.07), m_trim, bevel=0.008)
    K.box('dframe_t', (1.02, 0.16, 0.06), (0, -0.06, 2.13), m_trim, bevel=0.008)
    door = front_door(door_open)
    # outside
    if outside == 'night':
        K.plane('outside', (8, 6), (0, -4.5, 2), (math.pi / 2, 0, 0), K.emit('out_night', '#18223e', 1.6))
        K.box('porch', (3, 3, 0.1), (0, -1.6, -0.08), K.mat('porch', '#2a2a2e', 0.9))
        K.area('moon_out', (0.6, -2.5, 2.2), (0, 1.0, 0.6), power=160 if door_open > 0.05 else 0, color='#6c85c9', size=1.5)
    elif outside == 'day':
        K.plane('outside', (8, 6), (0, -4.5, 2), (math.pi / 2, 0, 0), K.emit('out_day', '#f3e2c4', 6.0))
    # side doors
    for i, (sx, y) in enumerate(((-1, 3.0), (1, 4.6), (-1, 6.3))):
        side_door(f'sd{i}', sx, y)
    # pictures
    rng = random.Random(seed)
    for i, (sx, y, z) in enumerate(((1, 2.6, 1.55), (-1, 4.7, 1.6), (1, 6.4, 1.5), (-1, 1.6, 1.55))):
        picture(f'pic{i}', sx, y, z, rng)
    # lamps
    for i, y in enumerate((1.6, 4.0, 6.5)):
        K.sphere(f'lamp{i}', 1.0, (0, y, H - 0.04), (0.18, 0.18, 0.07), K.emit('lampglass_on' if lamps_on else 'lampglass', '#ffe0b0' if lamps_on else '#4a463f', 12 if lamps_on else 0.6))
        if lamps_on: K.point_light(f'lampL{i}', (0, y, H - 0.2), 80, '#ffd29a', 0.15)
    clock = grandfather_clock(clock_time)
    if not morning:
        # night base light: moonlight through the far window + dim blue skylight along the ceiling
        K.area('moonwin', (0, L - 0.2, 1.6), (0, L - 4, 0.3), power=55, color='#6f88cc', size=0.8)
        a = K.area('skyamb', (0, L / 2, H - 0.1), (0, L / 2, 0), power=5, color='#9a6a3c', size=1.0)
        a.data.shape = 'RECTANGLE'; a.data.size = 1.2; a.data.size_y = L
    table = K.box('sidetable', (0.4, 0.3, 0.75), (-w / 2 + 0.22, 1.2, 0.375), m_wain, bevel=0.015)
    return dict(door=door, clock=clock)


def front_door(open_amt=0.0):
    piv = K.empty('fdoor', (-0.44, -0.05, 0))
    piv.rotation_euler = (0, 0, math.radians(-100 * open_amt))
    m = K.mat('door_wood', '#4a2e1c', 0.5, tex=T.wood_floor('door_wood_t', '#4a2e1c', plank=3, seed=12), scale=0.8, bump=0.12, spec=0.35)
    md = K.mat('door_panel', '#3d2516', 0.55, spec=0.3)
    K.box('fdoor_slab', (0.86, 0.05, 2.06), (0.44, 0, 1.03), m, piv, bevel=0.006)
    for k, z in enumerate((0.5, 1.25)):
        K.box(f'fdoor_pan{k}', (0.6, 0.012, 0.55), (0.44, 0.03, z), md, piv, bevel=0.01)
    K.box('fdoor_win', (0.5, 0.01, 0.22), (0.44, 0.03, 1.8), K.emit('door_win', '#1c2640', 0.8), piv)
    brass = K.mat('brass', '#8a6a3a', 0.35, metal=0.8, bump=0.05)
    K.sphere('fdoor_knob', 0.032, (0.78, 0.06, 1.0), (1, 1, 1), brass, piv)
    K.cyl('fdoor_rose', 0.03, 0.01, (0.78, 0.035, 1.0), brass, piv, rot=(math.pi / 2, 0, 0))
    return piv


def side_door(name, sx, y):
    x = sx * (HALL_W / 2 - 0.005)
    m = K.mat('sdoor', '#5a3a24', 0.55, spec=0.3); mt = K.mat('hall_trim', '#2a1d14', 0.5)
    K.box(name, (0.03, 0.85, 2.05), (x, y, 1.025), m, bevel=0.005)
    K.box(name + 'fr', (0.04, 0.97, 2.12), (x + sx * 0.01, y, 1.06), mt)
    for z in (0.55, 1.35):
        K.box(name + f'p{z}', (0.012, 0.6, 0.6), (x - sx * 0.018, y, z), K.mat('door_panel', '#3d2516', 0.55), bevel=0.008)
    K.sphere(name + 'k', 0.03, (x - sx * 0.04, y - 0.33, 1.0), (1, 1, 1), K.mat('brass', '#8a6a3a', 0.35, metal=0.8))


def picture(name, sx, y, z, rng):
    x = sx * (HALL_W / 2 - 0.01)
    w, h = rng.uniform(0.35, 0.5), rng.uniform(0.4, 0.55)
    frame = K.mat('frame_gold', '#6a5530', 0.4, metal=0.6)
    K.box(name, (0.03, w, h), (x, y, z), frame, bevel=0.01)
    art = T.noise(256, 256, 3, rng.randint(0, 99), 4)
    import numpy as np
    from PIL import Image
    a = (np.stack([art * 90 + 30, art * 70 + 25, art * 55 + 20], -1)).astype('uint8')
    p = T._save(Image.fromarray(a), f'art_{name}')
    K.box(name + 'art', (0.012, w * 0.8, h * 0.8), (x - sx * 0.02, y, z), K.mat(f'art_{name}', '#ffffff', 0.7, tex=p, scale=2.0, bump=0))


def clock_face(name, hh, mm, size=512):
    from PIL import Image, ImageDraw, ImageFont
    S = size; im = Image.new('RGB', (S, S), (214, 200, 168)); d = ImageDraw.Draw(im); c = S / 2
    d.ellipse([8, 8, S - 8, S - 8], outline=(60, 45, 30), width=10)
    f = ImageFont.truetype(K_FONT_SERIF(), int(S * 0.085))
    for i in range(1, 13):
        a = math.radians(i * 30 - 90); r = S * 0.38
        t = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'][i - 1]
        d.text((c + math.cos(a) * r, c + math.sin(a) * r), t, font=f, fill=(40, 30, 22), anchor='mm')
    for i in range(60):
        a = math.radians(i * 6 - 90); r0 = S * 0.45; r1 = S * (0.43 if i % 5 else 0.41)
        d.line([c + math.cos(a) * r0, c + math.sin(a) * r0, c + math.cos(a) * r1, c + math.sin(a) * r1], fill=(40, 30, 22), width=3 if i % 5 else 6)
    am = math.radians((hh % 12 + mm / 60) * 30 - 90); amn = math.radians(mm * 6 - 90)
    d.line([c, c, c + math.cos(am) * S * 0.22, c + math.sin(am) * S * 0.22], fill=(15, 10, 8), width=14)
    d.line([c, c, c + math.cos(amn) * S * 0.34, c + math.sin(amn) * S * 0.34], fill=(15, 10, 8), width=8)
    d.ellipse([c - 14, c - 14, c + 14, c + 14], fill=(15, 10, 8))
    return T._save(im, name)


def K_FONT_SERIF():
    import glob
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'] + glob.glob('/usr/share/fonts/**/*Serif*Bold*.ttf', recursive=True) + glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) + glob.glob('/usr/share/fonts/**/*.otf', recursive=True):
        try:
            import os
            if os.path.exists(p): return p
        except Exception:
            pass


def grandfather_clock(t=(11, 58), loc=(HALL_W / 2 - 0.2, 1.5, 0)):
    root = K.empty('gclock', loc); root.rotation_euler = (0, 0, math.radians(-90))  # faces -X (into the hall)
    m = K.mat('clock_wood', '#3b2416', 0.42, tex=T.wood_floor('clockwood', '#3b2416', plank=2, seed=31), scale=1.5, bump=0.1, spec=0.4)
    K.box('gc_base', (0.5, 0.32, 0.5), (0, 0, 0.25), m, root, bevel=0.015)
    K.box('gc_trunk', (0.4, 0.28, 1.0), (0, 0, 1.0), m, root, bevel=0.012)
    K.box('gc_head', (0.52, 0.34, 0.55), (0, 0, 1.78), m, root, bevel=0.02)
    K.box('gc_crown', (0.56, 0.36, 0.08), (0, 0, 2.09), m, root, bevel=0.02)
    face = clock_face(f'clock_{t[0]}_{t[1]}', *t)
    fm = K.mat(f'clockface_{t[0]}_{t[1]}', '#ffffff', 0.5, tex=face, scale=1.0, bump=0, proj='UV')
    fo = K.cyl('gc_face', 0.2, 0.01, (0, -0.172, 1.78), fm, root, rot=(math.pi / 2, 0, 0), seg=48)
    _uv_disc(fo)
    brass = K.mat('brass', '#8a6a3a', 0.35, metal=0.8)
    K.torus('gc_bezel', 0.205, 0.012, (0, -0.176, 1.78), brass, root, rot=(math.pi / 2, 0, 0))
    glass = K.mat('clock_glass', '#20232a', 0.05, spec=0.6, alpha=1)
    K.box('gc_window', (0.26, 0.01, 0.7), (0, -0.142, 1.0), glass, root)
    pend = K.empty('gc_pend', (0, -0.12, 1.32), root)
    K.cyl('gc_rod', 0.006, 0.5, (0, 0, -0.25), brass, pend)
    K.cyl('gc_bob', 0.07, 0.015, (0, 0, -0.52), brass, pend, rot=(math.pi / 2, 0, 0))
    return dict(root=root, pend=pend, face_obj=fo)


def _uv_disc(o):
    """Planar UV for a cylinder's cap faces (front projection in local XY)."""
    me = o.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data
    xs = [v.co.x for v in me.vertices]; r = max(xs)
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (v.x / (2 * r) + 0.5, 0.5 + v.y / (2 * r))


def swing_pendulum(pend, f0, f1, amp=10):
    for f in range(f0, f1 + 1, 2):
        pend.rotation_euler = (0, math.radians(amp * math.sin((f - f0) / 30 * math.pi)), 0); pend.keyframe_insert('rotation_euler', frame=f)


# --------------------------------------------------------------------------- bedroom
def bedroom(with_sister=True, mm=False):
    m_wall = K.mat('bed_wall', '#ffffff', 0.92, tex=T.wallpaper('wp_bed', '#4b5a43', '#56664c', kind='stripes'), scale=0.6, bump=0.1, spec=0.1)
    fl = T.wood_floor('floor_bed', '#4e3624', seed=8)
    m_floor = K.mat('bed_floor', '#ffffff', 0.5, tex=fl, scale=0.35, bump=0.1)
    K.box('bfloor', (5, 5, 0.1), (0, 1.5, -0.05), m_floor)
    K.box('bwall_back', (5, 0.1, 2.6), (0, 3.2, 1.3), m_wall)
    K.box('bwall_l', (0.1, 5, 2.6), (-1.9, 1.5, 1.3), m_wall)
    K.box('bwall_r', (0.1, 5, 2.6), (1.9, 1.5, 1.3), m_wall)
    K.box('bceil', (5, 5, 0.1), (0, 1.5, 2.65), K.mat('hall_ceil', '#6e6a62', 0.95))
    # window w/ moonlight
    K.box('bwin_frame', (0.9, 0.06, 1.1), (1.0, 3.14, 1.5), K.mat('win_frame', '#d8d4c8', 0.6), bevel=0.01)
    K.box('bwin_glass', (0.78, 0.02, 0.98), (1.0, 3.11, 1.5), K.emit('bwin_sky', '#2a3a62', 1.6))
    K.box('bwin_curt_l', (0.3, 0.05, 1.5), (0.45, 3.08, 1.45), K.mat('curt', '#ffffff', 0.95, tex=T.fabric('curt', '#7a3446', None, seams=False), scale=2), bevel=0.03)
    K.box('bwin_curt_r', (0.3, 0.05, 1.5), (1.55, 3.08, 1.45), K.mat('curt', '#ffffff', 0.95), bevel=0.03)
    K.spot('moonbeam', (1.0, 3.0, 2.0), (-0.4, 1.6, 0.4), power=260, color='#6c86d0', angle=60, blend=0.7, size=0.4)
    K.area('bedamb', (0, 1.0, 2.5), (0, 1.5, 0), power=14, color='#8a5a34', size=3)
    # bed
    mw = K.mat('bed_wood', '#6a4a30', 0.5, spec=0.3)
    K.box('bed_frame', (1.0, 2.0, 0.35), (-0.4, 2.1, 0.175), mw, bevel=0.03)
    K.box('bed_head', (1.06, 0.08, 0.9), (-0.4, 3.1, 0.45), mw, bevel=0.03)
    K.box('mattress', (0.95, 1.95, 0.18), (-0.4, 2.1, 0.44), K.mat('sheet', '#d9d6cc', 0.9), bevel=0.05)
    K.box('pillow', (0.6, 0.3, 0.14), (-0.4, 2.85, 0.6), K.mat('sheet', '#d9d6cc', 0.9), bevel=0.06)
    blanket = K.mat('blanket', '#ffffff', 0.95, tex=T.fabric('blanket', '#a8843a', 'stars', '#f1e2bf', seed=13), scale=1.3, bump=0.4)
    K.box('blanket', (1.02, 1.45, 0.16), (-0.4, 1.75, 0.55), blanket, bevel=0.07)
    # nightlight + toys
    K.sphere('nightlight', 0.05, (0.7, 3.12, 0.35), (1, 0.5, 1), K.emit('nl', '#ffb36b', 25))
    linear_nl = K.point_light('nlL', (0.7, 3.0, 0.35), 60, '#ffad5f', 0.05); K.linear_falloff(linear_nl.data)
    K.box('dresser', (0.7, 0.4, 0.8), (1.3, 2.7, 0.4), mw, bevel=0.02)
    K.sphere('teddy', 0.12, (1.2, 2.65, 0.92), (1, 0.9, 1.1), K.mat('teddy', '#8a5a36', 0.95, bump=0.8))
    rig = None
    if with_sister:
        rig = K.character('sister', mouth='line', brows='calm', **SISTER)
        rig['root'].location = (-0.4, 1.78, 0.53); rig['root'].rotation_euler = (math.radians(-90), 0, 0)
        rig['root'].location.z = 0.68
        K.eyes_closed(rig, True)
    return dict(sister=rig)


# --------------------------------------------------------------------------- exterior
def exterior():
    K.COOL_K, K.COOL_MIX = 1.0, 0.0      # outdoors stays moonlight-blue (refs: blue night exterior, amber interiors)
    K.world_color((0.008, 0.012, 0.03), 1.0)
    grass = K.mat('grass', '#1f2a1c', 0.95, bump=0.6)
    K.plane('ground', (60, 60), (0, 10, 0), m=grass)
    K.plane('road', (60, 5), (0, -6, 0.005), m=K.mat('road', '#1a1a1d', 0.9, bump=0.3))
    side = K.mat('siding', '#ffffff', 0.85, tex=T.wallpaper('siding', '#5f6f7c', '#4e5c68', kind='stripes'), scale=0.8, bump=0.3)
    roof = K.mat('roof', '#2a2524', 0.8, bump=0.5)
    trim = K.mat('trim_w', '#c9c6bc', 0.6)
    warm = K.emit('win_warm', '#ffb769', 6.0); dark = K.emit('win_dark', '#141a28', 0.6)
    def house(x, y, rot, lit, s=1.0, color=None):
        r = K.empty(f'house{x}', (x, y, 0)); r.rotation_euler = (0, 0, rot); r.scale = (s, s, s)
        K.box(f'h{x}_body', (6, 5, 4.2), (0, 0, 2.1), side, r)
        # gable roof (prism)
        import bmesh
        bm = bmesh.new()
        v = [bm.verts.new(p) for p in [(-3.3, -2.8, 4.2), (3.3, -2.8, 4.2), (3.3, 2.8, 4.2), (-3.3, 2.8, 4.2), (-3.3, 0, 6.3), (3.3, 0, 6.3)]]
        for f in [(0, 1, 5, 4), (3, 2, 5, 4)[::-1], (0, 4, 3), (1, 2, 5)]:
            bm.faces.new([v[i] for i in f])
        K._obj_from_bm(f'h{x}_roof', bm, roof, r, smooth=False)
        for i, (wx, wz) in enumerate(((-1.6, 1.4), (1.6, 1.4), (-1.6, 3.2), (1.6, 3.2))):
            on = lit[i]
            K.box(f'h{x}_w{i}', (1.0, 0.05, 1.1), (wx, -2.52, wz), warm if on else dark, r)
            K.box(f'h{x}_wf{i}', (1.15, 0.06, 1.25), (wx, -2.5, wz), trim, r)
            if on: K.point_light(f'h{x}_wl{i}', (wx, -3.2, wz), 40, '#ffb36b', 0.5, parent=r)
        K.box(f'h{x}_door', (1.0, 0.06, 2.1), (0, -2.52, 1.05), K.mat('door_ext', '#3a2416', 0.6), r)
        K.box(f'h{x}_porch', (2.6, 1.6, 0.25), (0, -3.3, 0.12), trim, r)
        K.sphere(f'h{x}_plamp', 0.08, (0.75, -2.62, 2.3), (1, 1, 1), K.emit('plamp', '#ffcf8a', 30), r)
        K.point_light(f'h{x}_plampL', (0.75, -2.9, 2.2), 25, '#ffc27a', 0.1, parent=r)
        return r
    house(0, 3, 0, (False, False, False, True))  # your house: one upstairs window lit
    house(-11, 5, 0.15, (True, False, False, False), 0.95)
    house(11, 6, -0.12, (False, False, True, False), 1.0)
    tree = K.mat('tree', '#0e1410', 0.95, bump=0.5); bark = K.mat('bark', '#1a1410', 0.95)
    rng = random.Random(4)
    for i in range(14):
        x = rng.choice([-1, 1]) * rng.uniform(4.5, 20); y = rng.uniform(-1, 18)
        if abs(x) < 4.5: continue
        h = rng.uniform(4, 8)
        K.cyl(f'trunk{i}', 0.15, h * 0.4, (x, y, h * 0.2), bark)
        K.sphere(f'crown{i}', 1.0, (x, y, h * 0.6), (h * 0.28, h * 0.28, h * 0.4), tree, seg=12, rings=8)
    for i, x in enumerate(range(-24, 25, 8)):
        K.cyl(f'pole{i}', 0.07, 5, (x, -3.6, 2.5), bark)
    K.sphere('moon', 1.0, (-9, 60, 26), (2.4, 2.4, 2.4), K.emit('moon', '#e8ecf5', 8))
    K.area('moonlight', (-12, 30, 25), (0, 0, 0), power=9000, color='#7088c8', size=8)
    K.world_color((0.02, 0.03, 0.06), 1.0)
    K.spot('streetlamp', (-6, -4, 6), (-5, -2, 0), power=1500, color='#ffb066', angle=60, blend=0.7, size=0.2)
    # fog cards
    fog = K.mat('fog', '#8a98b8', 1.0, alpha=0.08, bump=0)
    for i in range(4):
        K.plane(f'fog{i}', (60, 3), (0, 4 + i * 4, 1.0 + i * 0.3), (math.pi / 2, 0, 0), fog)


# --------------------------------------------------------------------------- desk insert set
def desk_insert(candle=True, lamp=False):
    wood = K.mat('desk_wood', '#ffffff', 0.45, tex=T.wood_floor('desk_t', '#4a3020', plank=5, seed=41), scale=0.9, bump=0.12, spec=0.4)
    K.box('desk', (2.0, 1.4, 0.06), (0, 0, 0.72), wood, bevel=0.01)
    K.box('desk_wall', (3, 0.1, 2), (0, 0.8, 1.4), K.mat('hall_wall', '#ffffff', 0.92))
    if candle:
        K.candle('dcandle', (0.32, 0.25, 0.75), power=3.0, h=0.14)
    return dict(top=0.75)


# --------------------------------------------------------------------------- salt circle
def salt_circle(center=(0, 1.2), r=0.75, complete=1.0, seed=3):
    salt = K.mat('salt', '#efeee8', 0.75, bump=0.8, spec=0.3)
    import bmesh
    rng = random.Random(seed)
    bm = bmesh.new()
    n = int(900 * complete)
    for i in range(n):
        a = i / 900 * 2 * math.pi + rng.uniform(-0.004, 0.004)
        rr = r + rng.gauss(0, 0.018)
        x, y = center[0] + math.cos(a) * rr, center[1] + math.sin(a) * rr
        s = rng.uniform(0.006, 0.014)
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)
        for v in res['verts']: v.co.x += x; v.co.y += y; v.co.z += s * 0.5 + rng.uniform(0, 0.01)
    # ridge
    o = K._obj_from_bm('salt_grains', bm, salt, smooth=False)
    if complete >= 1.0:
        t = K.torus('salt_ridge', r, 0.03, (center[0], center[1], 0.0), salt)
        t.scale = (1, 1, 0.45)
    return o
