"""The containment-lab roulette hook (shared by every episode) + monster roster builders.
Row of glass tubes along +X, spacing SP. Row empty 'row' slides -X so the chosen tube lands at x=0."""
import math, random, os
import bpy
import toon as K
import textures as T

SP = 1.12          # tube spacing (m)
TUBE_R = 0.43
TUBE_H = 1.72
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, 'assets/fonts/Montserrat-ExtraBold.ttf')


def lab_room():
    K.world_color((0.035, 0.002, 0.003), 1.0)
    metal = K.mat('labwall', '#ffffff', 0.45, tex=T.plaster('labmetal', '#3a0e10', seed=5), scale=0.7, bump=0.4, metal=0.3)
    K.box('labback', (40, 0.2, 6), (0, 1.6, 2.5), metal)
    # vertical wall ribs
    rib = K.mat('rib', '#1c0708', 0.5, metal=0.5)
    for i in range(-18, 19):
        K.box(f'rib{i}', (0.08, 0.12, 6), (i * SP / 2, 1.48, 2.5), rib)
    floor = K.mat('labfloor', '#0c0b0c', 0.35, spec=0.6, bump=0.2)
    K.box('labfloor', (40, 6, 0.1), (0, 0, -0.05), floor)
    # hazard stripes band in front
    from PIL import Image, ImageDraw
    S = 512; im = Image.new('RGB', (S, 64), (20, 18, 14)); d = ImageDraw.Draw(im)
    for x in range(-64, S + 64, 48): d.polygon([(x, 64), (x + 24, 64), (x + 48, 0), (x + 24, 0)], fill=(190, 150, 30))
    p = T._save(im, 'hazard')
    hz = K.mat('hazard', '#ffffff', 0.6, tex=p, scale=1.0, bump=0.1, proj='UV')
    o = K.plane('hazard', (40, 0.22), (0, -0.85, 0.004), m=hz)
    me = o.data; me.uv_layers.new(); uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (v.x / 40 * 40 * 0.25, v.y / 0.22 + 0.5)
    # ceiling beam with the nameplate rail
    K.box('rail', (40, 0.3, 0.42), (0, 0.15, TUBE_H + 0.62), K.mat('railm', '#120405', 0.5, metal=0.4))
    # red alarm beacon (rotating spot) + red ambient wash
    K.area('redwash', (0, -1.5, 3.2), (0, 1.5, 0.5), power=160, color='#ff1a12', size=6)
    b = K.spot('beacon', (0, -0.6, 3.3), (2, 1.4, 0.8), power=2600, color='#ff1408', angle=55, blend=0.8, size=0.1)
    return b


def spin_beacon(b, f0, f1, period=24):
    for f in range(f0, f1 + 1, 2):
        a = (f - f0) / period * 2 * math.pi
        K.aim(b, (math.sin(a) * 3.0, 1.4, 0.6 + 0.6 * math.cos(a)))
        b.keyframe_insert('rotation_euler', frame=f)


def glass_mat():
    if 'tubeglass' in K._MAT: return K._MAT['tubeglass']
    m = bpy.data.materials.new('tubeglass'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    N.remove(N['Principled BSDF']); out = N['Material Output']
    tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.08
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.75, 0.82, 1.0, 1)
    # vertical streaks (object Z-independent) -> frosted bands
    tc = N.new('ShaderNodeTexCoord'); wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
    wave.inputs['Scale'].default_value = 3.0; wave.inputs['Distortion'].default_value = 2.0; wave.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], wave.inputs['Vector'])
    ramp = N.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = 0.8; ramp.inputs['From Max'].default_value = 1.0
    ramp.inputs['To Min'].default_value = 0.0; ramp.inputs['To Max'].default_value = 0.07
    L.new(wave.outputs['Fac'], ramp.inputs['Value'])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.2
    fres = N.new('ShaderNodeMath'); fres.operation = 'ADD'; L.new(lw.outputs['Facing'], fres.inputs[0]); L.new(ramp.outputs['Result'], fres.inputs[1])
    clampn = N.new('ShaderNodeMath'); clampn.operation = 'MULTIPLY'; clampn.inputs[1].default_value = 0.5; clampn.use_clamp = True
    L.new(fres.outputs[0], clampn.inputs[0])
    emstr = N.new('ShaderNodeMath'); emstr.operation = 'MULTIPLY'; emstr.inputs[1].default_value = 0.9
    L.new(ramp.outputs['Result'], emstr.inputs[0]); L.new(emstr.outputs[0], em.inputs[1])
    mix1 = N.new('ShaderNodeMixShader'); L.new(clampn.outputs[0], mix1.inputs[0]); L.new(tr.outputs[0], mix1.inputs[1]); L.new(gl.outputs[0], mix1.inputs[2])
    add = N.new('ShaderNodeAddShader'); L.new(mix1.outputs[0], add.inputs[0]); L.new(em.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out.inputs[0])
    K._MAT['tubeglass'] = m; return m


def text3d(name, txt, loc, size=0.11, parent=None, color='#ffffff', estr=3.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = size
    cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.extrude = 0.002
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0)
    o.data.materials.append(K.emit(f'txt_{color}', color, estr))
    if parent: o.parent = parent
    return o


def tube(i, name, parent, kind, escaped=False):
    x = i * SP
    r = K.empty(f'tube{i}', (x, 0, 0), parent)
    metal = K.mat('tubemetal', '#2a2a2e', 0.3, metal=0.9, bump=0.05)
    K.cyl(f't{i}_base', TUBE_R + 0.06, 0.16, (0, 0, 0.08), metal, r, seg=48)
    K.cyl(f't{i}_cap', TUBE_R + 0.06, 0.14, (0, 0, TUBE_H + 0.23), metal, r, seg=48)
    K.torus(f't{i}_ring', TUBE_R + 0.01, 0.012, (0, 0, 0.165), K.emit('ringglow', '#dfe8ff', 18), r)
    K.cyl(f't{i}_lamp', 0.14, 0.012, (0, 0, TUBE_H + 0.158), K.emit('lamp', '#f2f5ff', 25), r, seg=32)
    # nameplate
    K.box(f't{i}_plate', (0.92, 0.03, 0.2), (0, -0.02, TUBE_H + 0.62), K.mat('plate', '#0a0405', 0.4), r, bevel=0.01)
    for sx in (-1, 1):
        K.box(f't{i}_pf{sx}', (0.012, 0.035, 0.2), (sx * 0.46, -0.025, TUBE_H + 0.62), K.emit('platered', '#ff2020', 6), r)
    for sz in (-1, 1):
        K.box(f't{i}_pfh{sz}', (0.93, 0.035, 0.012), (0, -0.025, TUBE_H + 0.62 + sz * 0.1), K.emit('platered', '#ff2020', 6), r)
    text3d(f't{i}_name', name, (0, -0.045, TUBE_H + 0.615), 0.105 if len(name) < 11 else 0.082, r, '#f4f4f4', 4.0)
    if not escaped:
        K.cyl(f't{i}_glass', TUBE_R, TUBE_H, (0, 0, 0.16 + TUBE_H / 2), glass_mat(), r, seg=64, cap=False)
        sp = K.spot(f't{i}_spot', (x, 0, TUBE_H + 0.12), (x, 0, 0), power=90, color='#e8eeff', angle=60, blend=0.5, size=0.05)
        sp.parent = r; sp.location = (0, 0, TUBE_H + 0.12)
        fog = K.mat('tubefog', '#c8d4ff', 1.0, alpha=0.07, bump=0, emission='#c8d4ff', estr=0.25)
        K.cyl(f't{i}_fog', TUBE_R - 0.02, 0.28, (0, 0, 0.3), fog, r, seg=32)
        if kind in DICTATOR_LOOKS: m_dictator(f'm{i}', r, kind)
        else: MONSTERS.get(kind, lambda *a: None)(f'm{i}', r)
    else:
        # broken tube: jagged shards top & bottom, red backlit shadow monster with glowing eyes
        shard = glass_mat()
        rng = random.Random(i)
        for k in range(10):
            a = k / 10 * 2 * math.pi
            h = rng.uniform(0.08, 0.3)
            o = K.box(f't{i}_sh{k}', (0.18, 0.01, h), (math.cos(a) * TUBE_R, math.sin(a) * TUBE_R, 0.16 + h / 2), shard, r, rot=(0, rng.uniform(-0.3, 0.3), a + math.pi / 2))
        K.point_light(f't{i}_red', (0, 0.6, 1.3), 60, '#ff2010', 0.5, parent=r)
        if kind in DICTATOR_LOOKS: shadow_human(f'm{i}', r)
        else: shadow_monster(f'm{i}', r, kind)
    return r


# ------------------------------------------------------------------------------- monsters (toon style)
def _human(n, parent, skin, hair, style, iris, shirt, mouth='line', brows='calm', height=1.05, hat=None, extra=None):
    rig = K.character(n, skin=skin, hair=hair, hair_style=style, iris=iris, shirt=shirt, pants=shirt, mouth=mouth, brows=brows,
                      freckles=0.0, blush=False, height=height, hat=hat)
    rig['root'].parent = parent; rig['root'].location = (0, 0, 0.17)
    return rig


def m_banshee(n, p):
    r = _human(n, p, '#d9d6d0', '#e8e8ea', 'long', '#111111', ('#cfcfd4', None, '#ffffff'), 'gasp', 'worried')
    K.cyl(n + '_gown', 0.3, 0.75, (0, 0, 0.55), K.mat('gown', '#d8d8dc', 0.9, bump=0.3), p, seg=32, r2=0.17)
    K.pose_arm(r, 'L', x=-20, y=-60); K.pose_arm(r, 'R', x=-20, y=60)


def m_llorona(n, p):
    r = _human(n, p, '#cfc7bf', '#0c0a0a', 'long', '#000000', ('#efece4', None, '#ffffff'), 'o', 'worried')
    K.cyl(n + '_gown', 0.32, 0.8, (0, 0, 0.55), K.mat('wedding', '#efece4', 0.9, bump=0.3), p, seg=32, r2=0.16)
    K.sphere(n + '_veil', 1.0, (0, 0.02, r['head_z'] + 0.19), (0.185, 0.175, 0.225), K.mat('veil', '#ffffff', 0.8, alpha=0.35, bump=0), p)


def m_kuchisake(n, p):
    r = _human(n, p, '#e6c7aa', '#0b0909', 'long', '#2a1010', ('#a58a6a', None, '#ffffff'), 'line', 'angry')
    K.box(n + '_mask', (0.2, 0.04, 0.1), (0, -0.135, r['head_z'] + 0.17 - 0.09), K.mat('mask', '#f0f0ee', 0.8), p, bevel=0.03)


def m_babayaga(n, p):
    r = _human(n, p, '#c9a98a', '#8a8a8a', 'messy', '#2c3a10', ('#5a3a24', 'plaid', '#2a1a10'), 'grin', 'angry', height=0.95)
    K.sphere(n + '_scarf', 1.0, (0, 0.02, r['head_z'] + 0.17 + 0.01), (0.185, 0.17, 0.2), K.mat('scarf', '#6a1a1a', 0.95, bump=0.5), p)
    K.sphere(n + '_nose', 1.0, (0, -0.14, r['head_z'] + 0.17 - 0.05), (0.03, 0.05, 0.035), K.mat(n + '_skinb', '#c9a98a', 0.8), p)
    r['neck'].rotation_euler = (math.radians(15), 0, 0)


def m_wendigo(n, p):
    bone = K.mat('bone', '#d8d0bc', 0.6, bump=0.3); fur = K.mat('wfur', '#3a342e', 0.95, bump=0.9)
    K.box(n + '_body', (0.34, 0.2, 0.62), (0, 0, 0.95), fur, p, bevel=0.06)
    for sx in (-1, 1):
        K.box(n + f'_leg{sx}', (0.09, 0.09, 0.7), (sx * 0.1, 0, 0.5), fur, p, bevel=0.03)
        a = K.empty(n + f'_arm{sx}', (sx * 0.2, 0, 1.2), p); a.rotation_euler = (0, sx * 0.15, 0)
        K.box(n + f'_armm{sx}', (0.07, 0.07, 0.75), (0, 0, -0.37), fur, a, bevel=0.025)
        for k in range(3): K.cyl(n + f'_cl{sx}{k}', 0.008, 0.14, ((k - 1) * 0.022, 0, -0.8), bone, a, seg=6, r2=0.001)
    K.sphere(n + '_skull', 1.0, (0, -0.02, 1.43), (0.12, 0.17, 0.15), bone, p)
    K.sphere(n + '_snout', 1.0, (0, -0.16, 1.38), (0.07, 0.1, 0.06), bone, p)
    eye = K.emit('wglow', '#ffeecc', 15)
    for sx in (-1, 1):
        K.sphere(n + f'_eye{sx}', 0.016, (sx * 0.06, -0.14, 1.46), (1, 1, 1), eye, p)
        for k in range(3):
            K.cyl(n + f'_ant{sx}{k}', 0.012, 0.28 - k * 0.05, (sx * (0.1 + k * 0.06), 0, 1.6 + k * 0.08), bone, p, rot=(0, sx * (0.5 + k * 0.35), 0), seg=8, r2=0.004)


def m_krampus(n, p):
    fur = K.mat('kfur', '#2b1d16', 0.95, bump=1.0); horn = K.mat('horn', '#1a1410', 0.5, bump=0.3)
    K.box(n + '_body', (0.42, 0.28, 0.7), (0, 0, 0.75), fur, p, bevel=0.1)
    K.sphere(n + '_head', 1.0, (0, -0.03, 1.28), (0.17, 0.16, 0.2), fur, p)
    K.sphere(n + '_face', 1.0, (0, -0.12, 1.24), (0.11, 0.08, 0.13), K.mat('kface', '#5a2a22', 0.8), p)
    eye = K.emit('kglow', '#ffcc22', 25)
    for sx in (-1, 1):
        K.sphere(n + f'_e{sx}', 0.02, (sx * 0.055, -0.19, 1.3), (1, 1, 1), eye, p)
        K.cyl(n + f'_horn{sx}', 0.035, 0.35, (sx * 0.15, 0, 1.52), horn, p, rot=(0.3, sx * 0.6, 0), seg=10, r2=0.003)
        a = K.empty(n + f'_arm{sx}', (sx * 0.25, 0, 1.0), p); a.rotation_euler = (0, sx * 0.2, 0)
        K.box(n + f'_am{sx}', (0.1, 0.1, 0.55), (0, 0, -0.27), fur, a, bevel=0.04)
    K.box(n + '_tongue', (0.035, 0.012, 0.22), (0, -0.2, 1.08), K.mat('tongue', '#a01a2a', 0.3), p, bevel=0.012)
    chain = K.mat('chain', '#6a6a6a', 0.3, metal=1)
    for k in range(8): K.torus(n + f'_ch{k}', 0.025, 0.007, (0.2 - k * 0.05, -0.15, 0.7 + (k % 2) * 0.02), chain, p, rot=(0, (k % 2) * 1.57, 0))


def m_mothman(n, p):
    dark = K.mat('moth', '#151518', 0.8, bump=0.6); wing = K.mat('mwing', '#24222a', 0.9, bump=0.8)
    K.box(n + '_body', (0.3, 0.2, 0.8), (0, 0, 0.85), dark, p, bevel=0.1)
    K.sphere(n + '_head', 1.0, (0, 0, 1.38), (0.15, 0.13, 0.17), dark, p)
    eye = K.emit('mglow', '#ff1a10', 50)
    for sx in (-1, 1):
        K.sphere(n + f'_e{sx}', 1.0, (sx * 0.07, -0.12, 1.4), (0.045, 0.02, 0.035), eye, p)
        w = K.sphere(n + f'_w{sx}', 1.0, (sx * 0.27, 0.1, 1.05), (0.17, 0.03, 0.6), wing, p); w.rotation_euler = (0, sx * 0.3, 0)


def m_shuck(n, p):
    fur = K.mat('dogfur', '#0e0d0e', 0.9, bump=1.0)
    K.sphere(n + '_body', 1.0, (0, 0, 0.55), (0.2, 0.36, 0.2), fur, p)
    K.sphere(n + '_head', 1.0, (0, -0.4, 0.78), (0.12, 0.15, 0.12), fur, p)
    K.sphere(n + '_snout', 1.0, (0, -0.54, 0.74), (0.06, 0.08, 0.05), fur, p)
    eye = K.emit('dglow', '#ff2a10', 60)
    for sx in (-1, 1):
        K.sphere(n + f'_e{sx}', 0.02, (sx * 0.06, -0.52, 0.82), (1, 1, 1), eye, p)
        K.cyl(n + f'_ear{sx}', 0.04, 0.1, (sx * 0.08, -0.36, 0.92), fur, p, seg=6, r2=0.005)
        for fy in (-0.22, 0.22):
            K.cyl(n + f'_leg{sx}{fy}', 0.04, 0.42, (sx * 0.12, fy, 0.24), fur, p, seg=12)


def m_midnight(n, p, pose='stand'):
    mm = K.midnight_man(n, (0, 0, 0.17), height=2.25)
    mm['root'].scale = (0.6, 0.6, 0.6)
    mm['root'].parent = p
    return mm


# ------------------------------------------------------------------------------- dictators (toon caricatures)
# kind -> look: skin, hair colour, hair style, outfit colours, hat, moustache, extras
DICTATOR_LOOKS = {
    'mussolini': dict(skin='#e2b48e', hair='#2a2420', style='bald', shirt='#1d1c1f', pants='#3a3a3e', hat=None, stache=None, belt=True, jaw=True),
    'amin': dict(skin='#6a4630', hair='#141010', style='short', shirt='#4a5236', pants='#4a5236', hat='army', stache=None, medals=True, build=1.25),
    'stalin': dict(skin='#e0b08a', hair='#4a4440', style='slick', shirt='#b9a77a', pants='#3a3a3e', hat=None, stache='walrus'),
    'franco': dict(skin='#dcae88', hair='#2a2420', style='slick', shirt='#8a7a52', pants='#8a7a52', hat=None, stache='thin', medals=True),
    'ceausescu': dict(skin='#e2b48e', hair='#8a8580', style='messy', shirt='#4a4d54', pants='#4a4d54', hat=None, stache=None, tie=True),
    'kim': dict(skin='#e0b490', hair='#1a1616', style='messy', shirt='#8a8466', pants='#8a8466', hat=None, stache=None, shades=True, big_hair=True),
    'pinochet': dict(skin='#e2b48e', hair='#d8d4cc', style='short', shirt='#6a6c66', pants='#6a6c66', hat='peaked', stache='thin', shades=True, medals=True),
    'mao': dict(skin='#e6bc94', hair='#1a1616', style='slick', shirt='#6c6e6a', pants='#6c6e6a', hat=None, stache=None),
    'polpot': dict(skin='#c99c78', hair='#141011', style='slick', shirt='#6c6e6a', pants='#5c5e5a', hat=None, stache=None, smile=True),
    'gaddafi': dict(skin='#b88a66', hair='#141010', style='messy', shirt='#3a4a2a', pants='#3a4a2a', hat=None, stache=None, shades=True, medals=True, big_hair=True),
    'hoxha': dict(skin='#e2b48e', hair='#9a958e', style='slick', shirt='#3a3d44', pants='#3a3d44', hat=None, stache=None, tie=True),
    'mobutu': dict(skin='#5a3a28', hair='#141010', style='short', shirt='#5a5a52', pants='#5a5a52', hat=None, stache=None, glasses=True, leopard=True),
    'batista': dict(skin='#d8a882', hair='#1a1616', style='slick', shirt='#b8a878', pants='#b8a878', hat=None, stache='thin', medals=True),
    'duvalier': dict(skin='#5a3a28', hair='#141010', style='short', shirt='#1d1c22', pants='#1d1c22', hat=None, stache='thin', glasses=True, tie=True),
}


def m_dictator(n, p, kind):
    L = DICTATOR_LOOKS[kind]
    rig = K.character(n, skin=L['skin'], hair=L['hair'], hair_style=L['style'], iris='#1a1210',
                      shirt=(L['shirt'], None, '#ffffff'), pants=(L['pants'], None, '#ffffff'), trim=L['shirt'],
                      mouth='smile' if L.get('smile') else 'line', brows='calm' if L.get('smile') else 'angry',
                      freckles=0.0, blush=False, height=1.05, build=L.get('build', 1.0), hat=L.get('hat'), lids='heavy')
    rig['root'].parent = p; rig['root'].location = (0, 0, 0.17)
    neck, ha, hb, hc, hz, hs = rig['neck'], rig['ha'], rig['hb'], rig['hc'], rig['hz'], rig['hs']
    dark = K.mat(n + '_stache', L['hair'] if L['hair'] not in ('#d8d4cc', '#8a8580') else '#6a6460', 0.7, bump=0.6)
    if L.get('stache') == 'walrus':
        K.sphere(n + '_st', 1.0, (0, -hb * 0.86, hz - hc * 0.3), (ha * 0.5, 0.02 * hs, hc * 0.12), dark, neck, seg=24, rings=12)
    elif L.get('stache') == 'thin':
        K.sphere(n + '_st', 1.0, (0, -hb * 0.87, hz - hc * 0.3), (ha * 0.32, 0.012 * hs, hc * 0.05), dark, neck, seg=20, rings=10)
    if L.get('jaw'):
        K.sphere(n + '_jaw', 1.0, (0, -0.01 * hs, hz - hc * 0.45), (ha * 0.95, hb * 0.9, hc * 0.5), rig['head'].data.materials[0], neck, seg=32, rings=16)
    if L.get('big_hair'):
        K.sphere(n + '_bh', 1.0, (0, 0.02 * hs, hz + hc * 0.45), (ha * 1.2, hb * 1.18, hc * 0.7), K.mat(n + '_hair', L['hair'], 0.5), neck, seg=32, rings=16)
    if L.get('shades'):
        sh = K.mat('shades', '#0a0a0c', 0.1, spec=1.0)
        for e in rig['eyes']:
            x, y, z = e.location
            K.sphere(n + f'_sh{x:.2f}', 1.0, (x * 1.02, y - rig['er'] * 0.6, z), (rig['er'] * 1.7, rig['er'] * 0.4, rig['er'] * 1.3), sh, neck, seg=20, rings=10)
    if L.get('glasses'):
        import khmer
        khmer.glasses(rig)
    hip, s, th = rig['hip'], rig['s'], rig['torso_h']
    if L.get('medals'):
        cols = ['#c9a23a', '#a82a2a', '#2a5a9a', '#3a8a3a']
        for k in range(6):
            K.box(n + f'_md{k}', (0.022 * s, 0.01, 0.014 * s), (-0.1 * s + (k % 3) * 0.026 * s, -0.1 * s * L.get('build', 1.0), th * 0.74 - (k // 3) * 0.02 * s),
                  K.mat(f'medal{k % 4}', cols[k % 4], 0.4, metal=0.5), hip)
    if L.get('leopard'):
        lm = K.mat('leopard', '#ffffff', 0.9, tex=T.fabric('leop', '#c89a4a', 'dots', '#2a1a10', seed=8, seams=False), scale=6, bump=0.6)
        K.cyl(n + '_lh', ha * 1.05, hc * 0.7, (0, 0, hz + hc * 0.8), lm, neck, seg=32)
    if L.get('belt'):
        K.box(n + '_belt', (0.33 * s, 0.2 * s, 0.035 * s), (0, 0, th * 0.12), K.mat('belt', '#141210', 0.4), hip, bevel=0.01)
    if L.get('tie'):
        K.box(n + '_tie', (0.03 * s, 0.01, 0.2 * s), (0, -0.1 * s, th * 0.7), K.mat('tie', '#5a1a1a', 0.5), hip, bevel=0.005)
    K.pose_arm(rig, 'L', x=-8, y=-6); K.pose_arm(rig, 'R', x=-8, y=6)
    return rig


def shadow_human(n, p):
    blk = K.mat('shadowblk', '#020202', 0.9, bump=0.2)
    eye = K.emit('redeye', '#ff2a14', 80)
    K.box(n + '_sbody', (0.36, 0.2, 0.72), (0, 0.45, 0.62 + 0.36), blk, p, bevel=0.1)
    for sx in (-1, 1):
        K.cyl(n + f'_sleg{sx}', 0.06, 0.62, (sx * 0.09, 0.45, 0.17 + 0.31), blk, p, seg=12)
        a = K.empty(n + f'_sarm{sx}', (sx * 0.21, 0.45, 1.28), p); a.rotation_euler = (0, sx * 0.12, 0)
        K.cyl(n + f'_sam{sx}', 0.05, 0.55, (0, 0, -0.27), blk, a, seg=12)
        K.sphere(n + f'_seye{sx}', 0.016, (sx * 0.05, 0.31, 1.53), (1, 0.6, 0.8), eye, p)
    K.sphere(n + '_shead', 1.0, (0, 0.45, 1.52), (0.15, 0.14, 0.18), blk, p)
    K.cyl(n + '_scap', 0.17, 0.08, (0, 0.45, 1.69), blk, p, seg=24, r2=0.2)


MONSTERS = dict(wendigo=m_wendigo, banshee=m_banshee, krampus=m_krampus, llorona=m_llorona, babayaga=m_babayaga,
                mothman=m_mothman, shuck=m_shuck, midnight=m_midnight, kuchisake=m_kuchisake)


def shadow_monster(n, p, kind):
    blk = K.mat('shadowblk', '#020202', 0.9, bump=0.2)
    eye = K.emit('redeye', '#ff2a14', 80)
    tall = 1.25 if kind != 'dog' else 0.7
    K.box(n + '_sbody', (0.4, 0.2, tall * 0.7), (0, 0.45, 0.17 + tall * 0.42), blk, p, bevel=0.1)
    K.sphere(n + '_shead', 1.0, (0, 0.45, 0.17 + tall * 0.85), (0.15, 0.13, 0.17), blk, p)
    for sx in (-1, 1):
        K.cyl(n + f'_shorn{sx}', 0.03, 0.22, (sx * 0.1, 0.45, 0.17 + tall * 0.98), blk, p, rot=(0, sx * 0.5, 0), seg=8, r2=0.002)
        K.sphere(n + f'_seye{sx}', 0.018, (sx * 0.055, 0.31, 0.17 + tall * 0.86), (1, 0.6, 0.8), eye, p)
        a = K.empty(n + f'_sarm{sx}', (sx * 0.24, 0.45, 0.17 + tall * 0.7), p); a.rotation_euler = (0, sx * 0.35, 0)
        K.box(n + f'_sam{sx}', (0.07, 0.07, 0.6), (0, 0, -0.3), blk, a, bevel=0.02)
        for k in range(4): K.cyl(n + f'_scl{sx}{k}', 0.006, 0.18, ((k - 1.5) * 0.02, 0, -0.66), blk, a, seg=6, r2=0.001)


def build_row(roster, chosen):
    """roster: list of (NAME, kind, escaped). Returns row empty and index of chosen."""
    row = K.empty('row', (0, 0, 0))
    ci = None
    for i, (nm, kind, esc) in enumerate(roster):
        tube(i, nm, row, kind, esc)
        if nm == chosen: ci = i
    return row, ci


def animate_row(row, ci, f_land, n_travel=10.5, f_end=None):
    """Ease-out slide: at frame 1 the row is offset by n_travel tubes; lands with chosen at x=0 at f_land.
    Slight overshoot settle for a mechanical feel."""
    f_end = f_end or f_land + 20
    for f in range(1, f_end + 1):
        if f <= f_land:
            t = (f - 1) / (f_land - 1)
            e = 1 - (1 - t) ** 3.2
            off = n_travel * (1 - e)
        else:
            k = (f - f_land) / 6.0
            off = -0.025 * math.exp(-k) * math.sin(k * 3)
        row.location.x = -(ci * SP) + off * SP
        row.keyframe_insert('location', index=0, frame=f)
