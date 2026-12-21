"""Cambodia 1975-79 kit (EP04 Pol Pot): people, props and sets in the look-v2 toon style.
Day exteriors: warm hazy sun + pale sky; the Khmer Rouge read as black silhouettes with the red-white
checked krama as the one targeted accent colour. Coordinates: Z up, metres; streets run along +Y."""
import math, random, os
import bpy
import numpy as np
from PIL import Image, ImageDraw
import toon as K
import textures as T

SKIN = '#bb9475'
SKIN2 = '#ab8466'
HAIR = '#141011'
BLACK = ('#1e1d21', None, '#2a292e')
GLASS_FRAME = '#20160f'


# ============================================================================ textures
def _tex(name, fn, size=512):
    im = Image.new('RGB', (size, size)); fn(im, ImageDraw.Draw(im), size)
    return T._save(im, name)


def krama_tex():
    def f(im, d, S):
        d.rectangle([0, 0, S, S], fill=(236, 230, 214))
        st = S // 8
        ov = Image.new('RGBA', (S, S), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for i in range(0, S, st):
            od.rectangle([i, 0, i + st // 2, S], fill=(176, 28, 30, 170)); od.rectangle([0, i, S, i + st // 2], fill=(176, 28, 30, 170))
        im.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'))
    return _tex('krama', f)


def thatch_tex():
    def f(im, d, S):
        rng = random.Random(3); d.rectangle([0, 0, S, S], fill=(120, 96, 58))
        for k in range(2600):
            x = rng.uniform(0, S); y = rng.uniform(0, S); l = rng.uniform(20, 60)
            c = rng.randint(70, 175); d.line([x, y, x + rng.uniform(-3, 3), y + l], fill=(c, int(c * 0.8), int(c * 0.48)), width=2)
        for y in range(0, S, S // 6): d.line([0, y, S, y], fill=(52, 38, 22), width=5)
    return _tex('thatch', f)


def riel_tex(seed=0):
    def f(im, d, S):
        rng = random.Random(seed); base = rng.choice([(120, 92, 150), (96, 132, 96), (170, 110, 80)])
        d.rectangle([0, 0, S, S // 2], fill=base)
        d.rectangle([8, 8, S - 8, S // 2 - 8], outline=tuple(int(v * 0.6) for v in base), width=6)
        d.ellipse([S * 0.6, S * 0.07, S * 0.9, S * 0.43], fill=tuple(int(v * 0.75) for v in base))
        d.text((S * 0.1, S * 0.15), '100', fill=(240, 235, 220))
        for k in range(40):
            y = rng.uniform(10, S / 2 - 10); d.line([S * 0.08, y, S * 0.55, y + rng.uniform(-4, 4)], fill=tuple(int(v * 0.85) for v in base), width=2)
    return _tex(f'riel{seed}', f)


# ============================================================================ world / light
def periodic_noise(S, scale, seed=0):
    """Seamless (tileable) noise via FFT-filtered white noise. 0..1."""
    r = np.random.default_rng(seed).standard_normal((S, S))
    fy = np.fft.fftfreq(S)[:, None]; fx = np.fft.fftfreq(S)[None, :]
    k = np.sqrt(fx * fx + fy * fy) * S / scale
    n = np.real(np.fft.ifft2(np.fft.fft2(r) / (1 + k ** 2.2)))
    return (n - n.min()) / (n.max() - n.min())


def earth_tex(name, color, seed=0, size=1024, cracks=True, stones=True):
    """Seamless dry earth / dust: two noise octaves, dark patches, pebbles and tyre/foot marks."""
    base = np.array(T._hex(color), np.float32)
    n1 = periodic_noise(size, 6, seed); n2 = periodic_noise(size, 40, seed + 1); n3 = periodic_noise(size, 160, seed + 2)
    v = 0.72 + 0.32 * n1 + 0.16 * n2 + 0.12 * n3 - 0.18 * (n1 < 0.35)
    im = Image.fromarray(np.clip(base[None, None] * v[..., None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    if stones:
        for k in range(900):
            x, y = rng.uniform(0, size), rng.uniform(0, size); r = rng.uniform(1.5, 5)
            kf = rng.uniform(0.45, 1.25); c = tuple(int(min(255, b * kf)) for b in base)
            for ox in (-size, 0, size):
                for oy in (-size, 0, size):
                    d.ellipse([x - r + ox, y - r * 0.8 + oy, x + r + ox, y + r * 0.8 + oy], fill=c)
    return T._save(im, name)


def day_world(sky='#8fb0c2', horizon='#e3d6b8', strength=1.0, sun_rot=(52, 0, 128), sun=3.2, sun_col='#ffd8a6', angle=2.5):
    """Hazy tropical day: gradient sky (warm dusty horizon -> pale blue zenith) + warm sun."""
    w = bpy.context.scene.world; nt = w.node_tree; N = nt.nodes; L = nt.links
    bg = N['Background']; bg.inputs[1].default_value = strength
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.55
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(mr.outputs['Result'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].color = (*K.srgb(horizon), 1); ramp.color_ramp.elements[1].color = (*K.srgb(sky), 1)
    L.new(ramp.outputs['Color'], bg.inputs[0])
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = sun; ld.color = K.srgb(sun_col); ld.angle = math.radians(angle)
    o = bpy.data.objects.new('sun', ld); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    return o


def night_world():
    K.COOL_K, K.COOL_MIX = 1.0, 0.0
    K.world_color((0.006, 0.009, 0.018), 1.0)


def haze(y0=18, n=4, color='#c9c6b6', alpha=0.10, width=80, z0=2.0, step=8):
    fog = K.mat(f'haze{color}', color, 1.0, alpha=alpha, bump=0, emission=color, estr=0.35)
    for i in range(n):
        K.no_ink(K.plane(f'haze{i}', (width, 30), (0, y0 + i * step, z0 + i * 0.5), (math.pi / 2, 0, 0), fog))


def billow(o, amount=0.35, size=0.45, seed=0):
    """Turn a sphere into a lumpy cloud (smoke / fireball): subdivide + cloud-noise displacement."""
    tx = bpy.data.textures.get(f'billow{seed}') or bpy.data.textures.new(f'billow{seed}', 'CLOUDS')
    tx.noise_scale = size; tx.noise_depth = 2
    K.subsurf(o, 2)
    d = o.modifiers.new('billow', 'DISPLACE'); d.texture = tx; d.strength = amount; d.mid_level = 0.5; d.texture_coords = 'OBJECT'
    return o


def torch(name, loc, parent=None, power=5.0, bounce=10.0, flicker=(1, 240)):
    """Hand-held flaming torch: a candle without wax, bigger flame."""
    r = K.empty(name, loc, parent)
    K.cyl(name + '_stick', 0.014, 0.45, (0, 0, -0.2), K.mat('torchwood', '#3a2616', 0.8), r, seg=10)
    c = K.candle(name + '_fl', (0, 0, -0.02), h=0.02, r=0.02, parent=r, power=power, holder=False, bounce=bounce, flicker=flicker)
    if 'flame' in c: c['flame'].scale = (0.025, 0.025, 0.06)
    return r


# ============================================================================ people
def glasses(rig, name=None, lens=True):
    """Round wire glasses fitted to a toon rig's eyes (parented to the head pivot)."""
    name = name or rig['root'].name + '_gl'; er = rig['er']; neck = rig['neck']
    fm = K.mat('glframe', GLASS_FRAME, 0.35, spec=0.6, metal=0.4, bump=0)
    lm = K.mat('gllens', '#dfe8ea', 0.03, spec=1.0, alpha=0.07, bump=0)
    R = er * 1.38
    xs = []
    for e in rig['eyes']:
        x, y, z = e.location; xs.append(x)
        K.torus(f'{name}_rim{len(xs)}', R, er * 0.1, (x * 1.03, y - er * 0.95, z - er * 0.1), fm, neck, rot=(math.pi / 2, 0, 0))
        if lens:
            K.cyl(f'{name}_lens{len(xs)}', R, 0.002, (x * 1.03, y - er * 0.95, z - er * 0.1), lm, neck, rot=(math.pi / 2, 0, 0), seg=32)
    x0, x1 = sorted(xs); y = rig['eyes'][0].location.y - er * 0.95; z = rig['eyes'][0].location.z
    K.cyl(f'{name}_bridge', er * 0.1, (x1 - x0) * 1.03 - 2 * R, (0, y, z + er * 0.25), fm, neck, rot=(0, math.pi / 2, 0), seg=8)
    for sx, x in ((-1, x0), (1, x1)):
        L = rig['hb'] * 1.0
        K.cyl(f'{name}_arm{sx}', er * 0.09, L, (sx * (abs(x) * 1.03 + R * 0.98), y + L / 2, z), fm, neck, rot=(math.pi / 2, 0, 0), seg=6)


def krama(rig, name=None, hang=True):
    name = name or rig['root'].name + '_krama'
    m = K.mat('krama', '#ffffff', 0.9, tex=krama_tex(), scale=9, bump=0.35, spec=0.1)
    s = rig['s']; th = rig['torso_h']
    t = K.torus(f'{name}_ring', 0.085 * s, 0.03 * s, (0, 0, th - 0.005 * s), m, rig['hip'])
    t.scale = (1.25, 1.0, 1.0)
    if hang:
        K.box(f'{name}_tail', (0.07 * s, 0.022 * s, 0.2 * s), (0.07 * s, -0.11 * s, th - 0.11 * s), m, rig['hip'], bevel=0.01, rot=(0.1, 0, 0.15))
    return t


def rifle(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """AK-style rifle (toon proportions), barrel along +Z of the root."""
    r = K.empty(name, loc, parent); r.rotation_euler = rot; r.scale = (s, s, s)
    metal = K.mat('gunmetal', '#1b1c1e', 0.35, metal=0.7, bump=0.05); wood = K.mat('gunwood', '#6a3a1e', 0.5, bump=0.2, spec=0.4)
    K.box(name + '_recv', (0.045, 0.06, 0.3), (0, 0, 0), metal, r, bevel=0.008)
    K.cyl(name + '_barrel', 0.011, 0.36, (0, 0.012, 0.32), metal, r, seg=12)
    K.box(name + '_hguard', (0.05, 0.06, 0.16), (0, 0.006, 0.22), wood, r, bevel=0.012)
    K.box(name + '_stock', (0.04, 0.09, 0.26), (0, -0.02, -0.26), wood, r, bevel=0.012, rot=(0.12, 0, 0))
    K.box(name + '_mag', (0.035, 0.1, 0.11), (0, -0.07, 0.07), metal, r, bevel=0.01, rot=(-0.35, 0, 0))
    K.box(name + '_grip', (0.035, 0.07, 0.04), (0, -0.05, -0.08), wood, r, bevel=0.008, rot=(0.6, 0, 0))
    return r


def person(name, kind='villager', loc=(0, 0, 0), rot=0.0, mouth='line', brows='calm', height=1.0, seed=0, lids='normal', **kw):
    """kind: you_student (white shirt + glasses), you_black (black + krama), soldier (black, krama, Mao cap, rifle),
    villager (black), cadre (black, older, pen + notebook), polpot (grey Mao suit, slick hair, smiling),
    doctor (white coat), teacher (white shirt, tie)."""
    rng = random.Random(seed)
    base = dict(skin=rng.choice([SKIN, SKIN2, '#c09c80']), hair=HAIR, hair_style='bowl', iris='#2a1a12', freckles=0.0,
                blush=False, trim='#2a292e', shirt=BLACK, pants=BLACK, shoes='#2a2420')
    extras = {}
    if kind == 'you_student':
        base.update(shirt=('#ecebe4', None, '#ffffff'), pants=('#2c2f3a', None, '#ffffff'), trim='#d8d6cc', hair_style='messy', skin=SKIN)
    elif kind == 'you_black':
        base.update(hair_style='messy', skin=SKIN)
        extras['krama'] = True
    elif kind == 'soldier':
        base.update(hair_style='short', hat='mao')
        extras.update(krama=True, rifle=True)
    elif kind == 'cadre':
        base.update(hair_style='short', shirt=('#1a1a1d', None, '#2a292e'))
        extras['krama'] = True
    elif kind == 'polpot':
        base.update(hair_style='slick', shirt=('#6c6e6a', None, '#7a7c78'), pants=('#5c5e5a', None, '#7a7c78'), trim='#5a5c58', skin='#c99c78')
    elif kind == 'doctor':
        base.update(shirt=('#f2f1ec', None, '#ffffff'), pants=('#3a3d46', None, '#ffffff'), trim='#e6e4dc', hair_style='slick', hair='#6a6560', height=1.08)
    elif kind == 'teacher':
        base.update(shirt=('#c9566a', 'dots', '#f3dfd6'), pants=('#2a2a34', None, '#ffffff'), trim='#f3e6d8', hair_style='long', skin=SKIN2)
    elif kind == 'student_b':
        base.update(shirt=('#dfe6ea', 'pinstripe', '#9ab0c0'), pants=('#2c2f3a', None, '#ffffff'), trim='#d8d6cc', hair_style='short', height=0.92)
    elif kind == 'villager':
        base.update(hair_style=rng.choice(['bowl', 'short', 'long', 'messy']))
        if rng.random() < 0.5: extras['krama'] = True
    base.update(kw)
    kh = base.pop('height', None)
    if kh is not None and height == 1.0: height = kh          # the kind's default height unless the caller set one
    rig = K.character(name, mouth=mouth, brows=brows, height=height, loc=loc, rot=rot, lids=lids, **base)
    if extras.get('krama'): krama(rig)
    if extras.get('rifle'):
        # slung: rifle diagonal across the back
        rifle(name + '_rifle', rig['hip'], (0.02, 0.13 * rig['s'], rig['torso_h'] * 0.5), (0.0, 0.0, 0.0), 1.0).rotation_euler = (0, math.radians(35), 0)
    if kind in ('you_student', 'doctor', 'teacher', 'student_b'):
        glasses(rig)
    if kind == 'doctor':
        hb, hc, hz = rig['hb'], rig['hc'], rig['hz']
        K.sphere(name + '_st', 1.0, (0, -hb * 0.87, hz - hc * 0.3), (rig['ha'] * 0.32, 0.012 * rig['hs'], hc * 0.05), K.mat('graystache', '#4a4540', 0.7, bump=0.6), rig['neck'], seg=20, rings=10)
    if kind == 'cadre':
        nb = K.box(name + '_notebook', (0.1, 0.015, 0.14), (0, -0.05, -0.02), K.mat('notebook', '#3a5a7a', 0.6), rig['handL'], bevel=0.004)
        nb.rotation_euler = (0.6, 0, 0)
    if kind == 'doctor':
        st = K.mat('stetho', '#1a1a1a', 0.4)
        K.torus(name + '_steth', 0.07 * rig['s'], 0.006, (0, -0.1 * rig['s'], rig['torso_h'] * 0.8), st, rig['hip'], rot=(1.2, 0, 0))
    if kind == 'teacher':
        pass
    return rig


def proxy_person(name, loc, rot=0.0, height=1.0, seed=0, cloth='#1e1d21', bundle=False, parent=None):
    """Cheap far-crowd figure (~8 objects) in the same toon shapes, for wide shots."""
    rng = random.Random(seed); s = height * rng.uniform(0.85, 1.08)
    r = K.empty(name, loc, parent); r.rotation_euler = (0, 0, rot)
    cm = K.mat(f'pc_{cloth}', cloth, 0.9, bump=0.3); sk = K.mat(f'ps_{seed % 3}', [SKIN, SKIN2, '#c09c80'][seed % 3], 0.75, bump=0.02)
    hm = K.mat('phair', HAIR, 0.5)
    for sx in (-1, 1):
        K.cyl(f'{name}_l{sx}', 0.055 * s, 0.56 * s, (sx * 0.06 * s, 0, 0.28 * s), cm, r, seg=10)
    K.box(f'{name}_t', (0.3 * s, 0.18 * s, 0.5 * s), (0, 0, 0.8 * s), cm, r, bevel=0.06 * s)
    for sx in (-1, 1):
        a = K.empty(f'{name}_a{sx}', (sx * 0.18 * s, 0, 0.98 * s), r); a.rotation_euler = (rng.uniform(-0.4, 0.4), sx * 0.08, 0)
        K.cyl(f'{name}_am{sx}', 0.045 * s, 0.44 * s, (0, 0, -0.22 * s), cm, a, seg=10)
    h = K.sphere(f'{name}_h', 1.0, (0, 0, 1.28 * s), (0.15 * s, 0.145 * s, 0.185 * s), sk, r, seg=20, rings=14)
    K.sphere(f'{name}_hr', 1.0, (0, 0.012 * s, 1.33 * s), (0.158 * s, 0.155 * s, 0.15 * s), hm, r, seg=20, rings=12)
    if bundle:
        bc = rng.choice(['#8a6a4a', '#6a7a8a', '#9a5a3a', '#c9b38a', '#7a4a5a'])
        if rng.random() < 0.5:
            K.sphere(f'{name}_b', 1.0, (0, 0, 1.52 * s), (0.2 * s, 0.17 * s, 0.11 * s), K.mat(f'bund{bc}', bc, 0.9, bump=0.5), r, seg=14, rings=10)
        else:
            K.box(f'{name}_b', (0.24 * s, 0.2 * s, 0.3 * s), (0, 0.16 * s, 0.9 * s), K.mat(f'bund{bc}', bc, 0.9, bump=0.5), r, bevel=0.05)
    return r


def crowd(n, area, seed=1, bundle=False, face=math.pi, mixed=True, height=1.0):
    """Scatter n proxy figures in area=(x0, x1, y0, y1)."""
    rng = random.Random(seed); out = []
    cols = ['#1e1d21', '#1e1d21', '#3a4a6a', '#e6e2d6', '#7a5a4a', '#5a6a5a', '#a8443a', '#2a3a4a'] if mixed else ['#1e1d21']
    for i in range(n):
        x = rng.uniform(area[0], area[1]); y = rng.uniform(area[2], area[3])
        out.append(proxy_person(f'cr{seed}_{i}', (x, y, 0), face + rng.uniform(-0.3, 0.3), height * rng.uniform(0.75, 1.1), seed * 100 + i,
                                rng.choice(cols), bundle and rng.random() < 0.75))
    return out


# ============================================================================ props
def glasses_prop(name, loc, rot=(0, 0, 0), s=1.0, parent=None, broken=False):
    """Stand-alone round glasses for inserts. Lenses face -Y at rot 0; folded arms."""
    r = K.empty(name, loc, parent); r.rotation_euler = rot; r.scale = (s, s, s)
    fm = K.mat('glframe', GLASS_FRAME, 0.35, spec=0.6, metal=0.4, bump=0)
    lm = K.mat('gllens', '#dfe8ea', 0.03, spec=1.0, alpha=0.07, bump=0)
    R = 0.024
    for sx in (-1, 1):
        K.torus(f'{name}_rim{sx}', R, 0.0022, (sx * 0.031, 0, 0), fm, r, rot=(math.pi / 2, 0, 0))
        K.cyl(f'{name}_lens{sx}', R, 0.0012, (sx * 0.031, 0, 0), lm, r, rot=(math.pi / 2, 0, 0), seg=32)
        K.cyl(f'{name}_arm{sx}', 0.0016, 0.11, (sx * 0.052, 0.055, 0.004), fm, r, rot=(math.pi / 2, 0, -sx * 0.08), seg=6)
    K.cyl(f'{name}_bridge', 0.0018, 0.016, (0, 0, 0.006), fm, r, rot=(0, math.pi / 2, 0), seg=6)
    return r


def bowl(name, loc, soup=True, parent=None, r=0.07):
    o = K.empty(name, loc, parent)
    m = K.mat('tinbowl', '#9a9a94', 0.35, metal=0.7, bump=0.1)
    K.cyl(name + '_b', r, r * 0.6, (0, 0, r * 0.3), m, o, seg=32, r2=r * 0.6)
    if soup:
        K.cyl(name + '_s', r * 0.93, 0.003, (0, 0, r * 0.45), K.mat('gruel', '#c9b88e', 0.15, alpha=0.85, spec=0.6, bump=0), o, seg=32)
    return o


def loudspeaker(name, loc, aim=(0, -1, -0.2), parent=None, s=1.0):
    r = K.empty(name, loc, parent); r.scale = (s, s, s)
    m = K.mat('hornmetal', '#8a8c84', 0.45, metal=0.6, bump=0.15)
    h = K.cyl(name + '_horn', 0.05, 0.38, (0, 0, 0), m, r, seg=32, r2=0.26)
    h.rotation_euler = (math.atan2(-aim[2], -aim[1]) + math.pi / 2, 0, 0)
    K.cyl(name + '_inner', 0.24, 0.01, (0, aim[1] * 0.19, aim[2] * 0.19 - 0.02), K.mat('hornin', '#1a1a1a', 0.6), r, rot=h.rotation_euler, seg=32)
    return r


def megaphone(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = K.empty(name, loc, parent); r.rotation_euler = rot
    K.cyl(name + '_c', 0.03, 0.28, (0, 0, 0.14), K.mat('mega', '#d8d4c8', 0.5, bump=0.1), r, seg=24, r2=0.11)
    K.cyl(name + '_h', 0.015, 0.08, (0, -0.03, 0.03), K.mat('gunmetal', '#1b1c1e', 0.35, metal=0.7), r, seg=8)
    return r


def palm(name, loc, h=7.0, seed=0, lean=0.05, coconut=True):
    """Sugar/coconut palm: slightly curved trunk + a crown of long arching fronds."""
    rng = random.Random(seed)
    r = K.empty(name, loc); r.rotation_euler = (rng.uniform(-lean, lean), rng.uniform(-lean, lean), rng.uniform(0, 6.28))
    bark = K.mat('palmbark', '#6a5a44', 0.9, bump=0.8); fr = K.mat('frond', '#3f5a24', 0.8, bump=0.4, spec=0.2)
    fr2 = K.mat('frond2', '#5a6a2a', 0.8, bump=0.4, spec=0.2)
    segs = 6
    for i in range(segs):
        K.cyl(f'{name}_tr{i}', 0.17 - i * 0.012, h / segs * 1.05, (i * 0.04, 0, h / segs * (i + 0.5)), bark, r, seg=12, r2=0.16 - i * 0.012)
    top = K.empty(f'{name}_top', (segs * 0.04, 0, h), r)
    for k in range(13):
        a = k / 13 * 2 * math.pi + rng.uniform(-0.2, 0.2); droop = rng.uniform(0.15, 0.75)
        f = K.empty(f'{name}_fp{k}', (0, 0, 0), top); f.rotation_euler = (0, 0, a)
        for j in range(4):   # arching frond out of 4 flattened leaves
            t = j / 3
            K.sphere(f'{name}_f{k}_{j}', 1.0, (0.45 + j * 0.7, 0, 0.25 - droop * (t * t) * 2.2), (0.5, 0.17 - j * 0.025, 0.02),
                     fr if (k + j) % 2 else fr2, f, seg=10, rings=6).rotation_euler = (rng.uniform(-0.3, 0.3), 0.35 * t + droop * t, 0)
    if coconut:
        for k in range(4):
            K.sphere(f'{name}_co{k}', 0.11, (math.cos(k * 1.6) * 0.18, math.sin(k * 1.6) * 0.18, -0.15), (1, 1, 1), K.mat('coco', '#4a5a22', 0.6), top, seg=12, rings=8)
    return r


def tree_round(name, loc, h=5.0, seed=0, col='#3d5426'):
    rng = random.Random(seed)
    r = K.empty(name, loc)
    K.cyl(name + '_tr', 0.2, h * 0.55, (0, 0, h * 0.27), K.mat('bark2', '#4a3a2a', 0.9, bump=0.7), r, seg=10)
    leaf = K.mat(f'leaf{col}', col, 0.85, bump=0.8)
    for k in range(5):
        K.sphere(f'{name}_c{k}', 1.0, (rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), h * 0.6 + rng.uniform(0, h * 0.3)),
                 (h * 0.24,) * 3, leaf, r, seg=14, rings=10)
    return r


# ============================================================================ city (Phnom Penh street)
FACADES = ['#c9a25a', '#d8c27a', '#7aa59a', '#c98a6a', '#d4cdb8', '#b9b36a', '#8fb0b8']


def shophouse(name, x, y, side, color, seed=0, flags=False, floors=3, shutter_open=True, dark=False):
    """A colonial shophouse facing the street (facade towards x=0). side=-1 left row, +1 right row."""
    rng = random.Random(seed)
    W, F = 4.0, 3.2
    r = K.empty(name, (x, y, 0)); r.rotation_euler = (0, 0, -side * math.pi / 2)    # local -Y faces the street
    wall = K.mat(f'fac{color}', '#ffffff', 0.85, tex=T.plaster(f'fac{color}', color, seed=seed % 5 + 30, grime_amt=1.6), scale=0.35, bump=0.35)
    trim = K.mat('factrim', '#e9e3d0', 0.7, bump=0.2)
    shut = K.mat(f'shut{seed % 3}', ['#3e6a5a', '#4a6a8a', '#6a4a3a'][seed % 3], 0.7, tex=T.wood_floor(f'shutt{seed % 3}', ['#3e6a5a', '#4a6a8a', '#6a4a3a'][seed % 3], plank=10, seed=seed), scale=1.2, bump=0.3)
    dk = K.mat('shopdark', '#141210', 0.9)
    H = F * floors + 0.8
    K.box(f'{name}_body', (W, 8, H), (0, 4, H / 2), wall, r)
    K.box(f'{name}_parapet', (W + 0.1, 0.3, 0.5), (0, -0.05, H + 0.2), trim, r)
    # ground floor: shop opening + roller shutter or dark interior
    K.box(f'{name}_shop', (W - 0.6, 0.1, 2.6), (0, -0.01, 1.3), dk if shutter_open else K.mat('roller', '#7a7c78', 0.5, metal=0.5, bump=0.6), r)
    aw = K.mat(f'awn{seed % 4}', ['#b8402a', '#2a6a5a', '#c9a23a', '#4a5a8a'][seed % 4], 0.8, bump=0.3)
    K.box(f'{name}_awn', (W - 0.3, 1.1, 0.06), (0, -0.55, 2.85), aw, r, rot=(-0.25, 0, 0))
    for fl in range(1, floors):
        z = fl * F + 0.4
        K.box(f'{name}_bal{fl}', (W - 0.2, 0.9, 0.14), (0, -0.45, z), trim, r)
        for k in range(9):
            K.cyl(f'{name}_rl{fl}_{k}', 0.025, 0.85, (-1.8 + k * 0.45, -0.85, z + 0.5), trim, r, seg=6)
        K.box(f'{name}_rail{fl}', (W - 0.2, 0.06, 0.06), (0, -0.85, z + 0.93), trim, r)
        for wx in (-0.9, 0.9):
            K.box(f'{name}_win{fl}{wx}', (1.0, 0.06, 1.9), (wx, -0.02, z + 1.15), dk, r)
            opn = rng.random() < 0.6
            for sx in (-1, 1):
                if opn:
                    K.box(f'{name}_sh{fl}{wx}{sx}', (0.5, 0.05, 1.9), (wx + sx * 0.78, -0.06, z + 1.15), shut, r)
                else:
                    K.box(f'{name}_sh{fl}{wx}{sx}', (0.5, 0.05, 1.9), (wx + sx * 0.26, -0.06, z + 1.15), shut, r)
            K.box(f'{name}_lin{fl}{wx}', (1.2, 0.12, 0.12), (wx, -0.06, z + 2.18), trim, r)
            if flags and rng.random() < 0.55:
                fl_m = K.mat('whiteflag', '#f1efe6', 0.9, bump=0.4)
                K.box(f'{name}_wf{fl}{wx}', (0.9, 0.02, 1.2), (wx, -0.95, z + 0.4), fl_m, r, rot=(0.05, 0, rng.uniform(-0.08, 0.08)))
        if rng.random() < 0.5:   # pot plants / laundry on the balcony
            K.sphere(f'{name}_pl{fl}', 1.0, (rng.uniform(-1.5, 1.5), -0.6, z + 0.3), (0.25, 0.25, 0.3), K.mat('leaf#4a6a2a', '#4a6a2a', 0.85, bump=0.8), r, seg=12, rings=8)
    # sign board
    sg = K.mat(f'sign{seed % 5}', ['#d8c8a0', '#a83a2a', '#2a4a6a', '#e6d26a', '#5a8a5a'][seed % 5], 0.6)
    K.box(f'{name}_sign', (W - 0.8, 0.08, 0.5), (0, -0.08, 3.25), sg, r)
    return r


def city_street(length=60, flags=False, people=False, empty=False, papers=False, seed=1, wat=True, cars=True):
    road = K.mat('asphalt', '#ffffff', 0.85, tex=T.plaster('asph', '#4a4844', seed=12, grime_amt=1.4), scale=0.25, bump=0.4)
    K.plane('road', (12, length + 40), (0, length / 2, 0), m=road)
    walk = K.mat('sidewalk', '#ffffff', 0.85, tex=T.tiles('swalk', '#a8a090', '#6a6258', n=6), scale=0.5, bump=0.3)
    for sx in (-1, 1):
        K.box(f'curb{sx}', (3.0, length + 40, 0.18), (sx * 6.0, length / 2, 0.09), walk)
    rng = random.Random(seed)
    for side in (-1, 1):
        for i in range(int(length / 4)):
            y = i * 4.05 + (0 if side < 0 else 1.3)
            shophouse(f'sh{side}_{i}', side * 9.5, y, side, rng.choice(FACADES), seed=seed * 31 + i * 7 + side, flags=flags,
                      floors=rng.choice([2, 3, 3, 4]))
    # power poles + sagging wires
    pole = K.mat('pole', '#5a5a56', 0.7, bump=0.3); wire = K.mat('wire', '#121212', 0.5, bump=0)
    for i in range(0, length, 12):
        K.cyl(f'pole{i}', 0.11, 8, (-6.9, i + 2, 4), pole, seg=10)
        K.box(f'pcross{i}', (1.4, 0.1, 0.1), (-6.9, i + 2, 7.6), pole)
        if i + 12 < length:
            for k, dx in enumerate((-0.55, 0.0, 0.55)):
                mid = K.cyl(f'w{i}{k}', 0.012, 12.05, (-6.9 + dx, i + 8, 7.45 - 0.1 * k), wire, rot=(math.pi / 2, 0, 0), seg=6)
    for i in range(6):
        palm(f'palm{i}', (rng.choice([-1, 1]) * 5.6, 6 + i * 9 + rng.uniform(-2, 2), 0.18), h=rng.uniform(6, 9), seed=i)
    if wat:   # wat spire at the end of the street, through the haze
        gold = K.mat('watgold', '#d4a83a', 0.35, metal=0.6, bump=0.1)
        K.box('wat_base', (10, 8, 6), (0, length + 22, 3), K.mat('watwall', '#e8dcc0', 0.8, bump=0.2))
        for k in range(4):
            K.cyl(f'wat_t{k}', 4.2 - k * 0.9, 2.4, (0, length + 22, 7 + k * 2.2), gold, seg=8, r2=3.6 - k * 0.9)
        K.cyl('wat_spire', 0.6, 6, (0, length + 22, 17.5), gold, seg=8, r2=0.02)
    if cars:
        for i in range(3 if not empty else 2):
            car(f'car{i}', (rng.choice([-3, 3]), 8 + i * 13, 0), rng.choice([0, math.pi]), seed=i, abandoned=empty)
        for i in range(5 if not empty else 3):
            cyclo(f'moto{i}', (rng.uniform(-4.5, 4.5), rng.uniform(4, 40), 0), rng.uniform(0, 6.28), seed=i)
    if papers or empty:
        pm = K.mat('paperlit', '#e8e4d6', 0.9, bump=0.1)
        for i in range(70):
            K.plane(f'pap{i}', (0.21, 0.29), (rng.uniform(-5.5, 5.5), rng.uniform(0, 30), 0.006), (0, 0, rng.uniform(0, 6.3)), pm)
    if flags:
        pass
    haze(y0=length * 0.55, n=4, step=10, z0=4)


def car(name, loc, rot=0.0, seed=0, abandoned=False):
    rng = random.Random(seed)
    r = K.empty(name, loc); r.rotation_euler = (0, 0, rot)
    col = rng.choice(['#e8e2cc', '#6a8aa0', '#a03a2a', '#d8b04a'])
    body = K.mat(f'car{col}', col, 0.35, spec=0.7, bump=0.05); dark = K.mat('cardark', '#151618', 0.2, spec=0.8)
    tyre = K.mat('tyre', '#121212', 0.8)
    K.box(name + '_low', (1.75, 4.2, 0.7), (0, 0, 0.6), body, r, bevel=0.15)
    K.box(name + '_cab', (1.55, 2.0, 0.65), (0, 0.2, 1.2), body, r, bevel=0.18)
    K.box(name + '_glass', (1.58, 1.8, 0.45), (0, 0.2, 1.22), dark, r, bevel=0.1)
    for sx in (-1, 1):
        for sy in (-1.35, 1.35):
            K.cyl(f'{name}_w{sx}{sy}', 0.34, 0.24, (sx * 0.8, sy, 0.34), tyre, r, rot=(0, math.pi / 2, 0), seg=20)
    if abandoned:
        r.rotation_euler = (0, rng.uniform(-0.05, 0.05), rot + rng.uniform(-0.4, 0.4))
    return r


def cyclo(name, loc, rot=0.0, seed=0):
    r = K.empty(name, loc); r.rotation_euler = (0, 0, rot)
    m = K.mat('motored', '#8a2a22', 0.4, spec=0.6); t = K.mat('tyre', '#121212', 0.8)
    for sy in (-0.6, 0.6): K.cyl(f'{name}_w{sy}', 0.3, 0.08, (0, sy, 0.3), t, r, rot=(0, math.pi / 2, 0), seg=18)
    K.box(name + '_b', (0.25, 1.1, 0.25), (0, 0, 0.55), m, r, bevel=0.06)
    K.box(name + '_s', (0.25, 0.5, 0.08), (0, -0.15, 0.75), K.mat('seat', '#1a1a1a', 0.6), r, bevel=0.03)
    K.cyl(name + '_h', 0.02, 0.6, (0, 0.55, 0.95), K.mat('gunmetal', '#1b1c1e', 0.35, metal=0.7), r, rot=(0, math.pi / 2, 0), seg=8)
    return r


# ============================================================================ countryside
def ground(name='earth', color='#8a6a44', size=200, y=50):
    m = K.mat(name, '#ffffff', 0.95, tex=earth_tex(name + 't', color, seed=21), scale=0.1, bump=0.5)
    return K.plane(name, (size, size), (0, y, 0), m=m)


def paddies(x0, x1, y0, y1, cell=6.0, seed=2, rice=0.7, workers=0, water='#6f7f66'):
    """Flooded rice paddies: glossy water cells with low earth dikes and rows of green rice tufts (one mesh)."""
    import bmesh
    rng = random.Random(seed)
    wm = K.mat('paddywater', water, 0.05, spec=0.9, bump=0.05)
    K.no_ink(K.plane('water', (x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2, 0.02), m=wm))
    dike = K.mat('dike', '#7a5c3a', 0.95, bump=0.8)
    x = x0
    while x <= x1:
        K.box(f'dkx{x:.0f}', (0.45, y1 - y0, 0.25), (x, (y0 + y1) / 2, 0.08), dike, bevel=0.12); x += cell * rng.uniform(0.8, 1.3)
    y = y0
    while y <= y1:
        K.box(f'dky{y:.0f}', (x1 - x0, 0.45, 0.25), ((x0 + x1) / 2, y, 0.08), dike, bevel=0.12); y += cell * rng.uniform(0.8, 1.3)
    if rice > 0:
        rice_field(x0, x1, y0, y1, density=rice, seed=seed)
    return wm


def rice_field(x0, x1, y0, y1, density=0.7, seed=2, step=0.45, name='rice'):
    """Rows of rice tufts as one triangle mesh built with numpy (fast: ~60k blades in < 1 s)."""
    rng = np.random.default_rng(seed)
    gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    keep = rng.random(gx.shape) < density
    cx = gx[keep] + rng.uniform(-0.05, 0.05, keep.sum()); cy = gy[keep] + rng.uniform(-0.05, 0.05, keep.sum())
    B = 4                                           # blades per tuft
    cx = np.repeat(cx, B); cy = np.repeat(cy, B); nb = len(cx)
    a = rng.uniform(0, 2 * np.pi, nb); h = rng.uniform(0.25, 0.48, nb); lean = rng.uniform(0.04, 0.2, nb); w = 0.018
    px, py = -np.sin(a), np.cos(a)
    v = np.zeros((nb, 3, 3), np.float32)
    v[:, 0] = np.stack([cx - px * w, cy - py * w, np.zeros(nb)], 1)
    v[:, 1] = np.stack([cx + px * w, cy + py * w, np.zeros(nb)], 1)
    v[:, 2] = np.stack([cx + np.cos(a) * lean * h * 2, cy + np.sin(a) * lean * h * 2, h], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(nb * 3); me.vertices.foreach_set('co', v.reshape(-1))
    me.loops.add(nb * 3); me.loops.foreach_set('vertex_index', np.arange(nb * 3, dtype=np.int32))
    me.polygons.add(nb); me.polygons.foreach_set('loop_start', np.arange(0, nb * 3, 3, dtype=np.int32))
    me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(K.mat('rice', '#6a9a34', 0.7, bump=0.2, spec=0.2))
    K.no_ink(o)
    return o


def stilt_house(name, loc, rot=0.0, seed=0, s=1.0, door_dark=True, ladder=True):
    rng = random.Random(seed)
    r = K.empty(name, loc); r.rotation_euler = (0, 0, rot); r.scale = (s, s, s)
    wood = K.mat('hutwood', '#ffffff', 0.85, tex=T.wood_floor('hutw', '#7a5a3a', plank=7, seed=seed % 3 + 5), scale=0.6, bump=0.4)
    post = K.mat('hutpost', '#4a3626', 0.9, bump=0.6)
    th = K.mat('thatch', '#ffffff', 0.95, tex=thatch_tex(), scale=0.5, bump=0.9)
    W, D, Hp = 5.0, 4.0, 1.9
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            K.cyl(f'{name}_p{sx}{sy}', 0.1, Hp + 2.4, (sx * W / 2 * 0.95, sy * D / 2 * 0.95, (Hp + 2.4) / 2), post, r, seg=8)
    K.box(f'{name}_floor', (W + 0.3, D + 0.3, 0.15), (0, 0, Hp), wood, r)
    K.box(f'{name}_walls', (W, D, 2.0), (0, 0, Hp + 1.05), wood, r)
    K.box(f'{name}_door', (0.9, 0.05, 1.6), (rng.uniform(-1, 1), -D / 2 - 0.01, Hp + 0.9), K.mat('shopdark', '#141210', 0.9), r)
    K.box(f'{name}_win', (0.8, 0.05, 0.6), (1.6 if rng.random() < 0.5 else -1.6, -D / 2 - 0.01, Hp + 1.3), K.mat('shopdark', '#141210', 0.9), r)
    import bmesh
    bm = bmesh.new(); ov = 0.8; rz = Hp + 2.05
    v = [bm.verts.new(p) for p in [(-W / 2 - ov, -D / 2 - ov, rz), (W / 2 + ov, -D / 2 - ov, rz), (W / 2 + ov, D / 2 + ov, rz),
                                  (-W / 2 - ov, D / 2 + ov, rz), (-W / 2 - ov * 0.5, 0, rz + 2.2), (W / 2 + ov * 0.5, 0, rz + 2.2)]]
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]:
        bm.faces.new([v[i] for i in f])
    roof = K._obj_from_bm(f'{name}_roof', bm, th, r, smooth=False)
    sol = roof.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.25
    if ladder:
        lad = K.empty(f'{name}_lad', (0.0, -D / 2 - 0.7, 0), r); lad.rotation_euler = (math.radians(-22), 0, 0)
        for sx in (-1, 1): K.cyl(f'{name}_ls{sx}', 0.04, 2.3, (sx * 0.3, 0, 1.1), post, lad, seg=6)
        for k in range(6): K.cyl(f'{name}_lr{k}', 0.03, 0.62, (0, 0, 0.25 + k * 0.33), post, lad, rot=(0, math.pi / 2, 0), seg=6)
    # jars under the house
    for k in range(rng.randint(1, 3)):
        K.sphere(f'{name}_jar{k}', 1.0, (rng.uniform(-2, 2), rng.uniform(-1.5, 1.5), 0.3), (0.3, 0.3, 0.35), K.mat('jar', '#5a3a26', 0.4, spec=0.5), r, seg=16, rings=10)
    return r


def village(seed=3, houses=6, palms=10, paddies_on=True, people=0, loud=True, y_far=40):
    ground('earth', '#8f6d45')
    rng = random.Random(seed)
    spots = [(-7, 10), (6, 13), (-12, 22), (11, 24), (-3, 30), (15, 9), (-18, 12), (4, 36)]
    for i in range(min(houses, len(spots))):
        x, y = spots[i]
        stilt_house(f'hut{i}', (x, y, 0), rng.uniform(-0.25, 0.25) + (0 if x < 0 else 0.1), seed=i)
    for i in range(palms):
        palm(f'vpalm{i}', (rng.choice([-1, 1]) * rng.uniform(4, 22), rng.uniform(6, 45), 0), h=rng.uniform(7, 12), seed=i + 10)
    for i in range(4):
        tree_round(f'vtree{i}', (rng.choice([-1, 1]) * rng.uniform(10, 25), rng.uniform(20, 50), 0), h=rng.uniform(5, 8), seed=i)
    if paddies_on:
        paddies(-30, 30, y_far, y_far + 40, rice=0.5)
    if loud:
        loudspeaker_pole('lpole', (2.5, 6, 0))
    haze(y0=30, n=4, step=10, z0=3, alpha=0.09)


def loudspeaker_pole(name, loc, h=6.0, s=1.0):
    r = K.empty(name, loc)
    K.cyl(name + '_p', 0.09, h, (0, 0, h / 2), K.mat('woodpole', '#4a3a2a', 0.9, bump=0.6), r, seg=10)
    loudspeaker(name + '_s1', (0, -0.15, h - 0.25), aim=(0, -1, -0.25), parent=r, s=s)
    loudspeaker(name + '_s2', (0.15, 0.1, h - 0.6 * s), aim=(1, 0, -0.25), parent=r, s=s).rotation_euler = (0, 0, math.pi / 2)
    w = K.mat('wire', '#121212', 0.5, bump=0)
    K.cyl(name + '_w', 0.01, 12, (-6, 0, h - 0.3), w, r, rot=(0, math.pi / 2 - 0.08, 0), seg=6)
    return r


def akr_flag(name, loc, rot=0.0, s=1.0):
    """Red flag with a yellow three-tower silhouette on a bamboo pole."""
    r = K.empty(name, loc); r.rotation_euler = (0, 0, rot)
    K.cyl(name + '_pole', 0.03 * s, 4 * s, (0, 0, 2 * s), K.mat('bamboo', '#b49a5a', 0.6, bump=0.3), r, seg=8)
    def f(im, d, S):
        d.rectangle([0, 0, S, S], fill=(178, 26, 24))
        for k, (cx, hh) in enumerate(((0.35, 0.22), (0.5, 0.3), (0.65, 0.22))):
            d.rectangle([S * (cx - 0.05), S * (0.72 - hh), S * (cx + 0.05), S * 0.72], fill=(226, 190, 48))
            d.polygon([(S * (cx - 0.05), S * (0.72 - hh)), (S * cx, S * (0.62 - hh)), (S * (cx + 0.05), S * (0.72 - hh))], fill=(226, 190, 48))
        d.rectangle([S * 0.25, S * 0.72, S * 0.75, S * 0.76], fill=(226, 190, 48))
    tex = _tex('krflag', f)
    fm = K.mat('krflag', '#ffffff', 0.85, tex=tex, scale=1.0, bump=0.2, proj='UV')
    o = K.plane(name + '_cloth', (1.5 * s, 1.0 * s), (0.78 * s, 0, 3.4 * s), (math.pi / 2, 0, 0), fm, r)
    me = o.data; me.uv_layers.new(); uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (v.x / (1.5 * s) + 0.5, v.y / (1.0 * s) + 0.5)
    return r


# ============================================================================ interiors
def hut_interior(night=True, mats=4, seed=1):
    """Inside a long communal hut on stilts: plank floor + walls, thatch above, sleeping mats in a row."""
    wood = K.mat('hutfloor', '#ffffff', 0.8, tex=T.wood_floor('hutfl', '#6a4a2e', plank=9, seed=8), scale=0.7, bump=0.3, spec=0.25)
    wall = K.mat('hutwall', '#ffffff', 0.9, tex=T.wood_floor('hutwl', '#5a4028', plank=7, seed=9), scale=0.5, bump=0.4)
    K.box('hfloor', (5, 12, 0.1), (0, 4, -0.05), wood)
    K.box('hwallL', (0.1, 12, 2.6), (-2.5, 4, 1.3), wall, rot=(0, 0, 0))
    K.box('hwallR', (0.1, 12, 2.6), (2.5, 4, 1.3), wall)
    K.box('hwallB', (5, 0.1, 2.6), (0, 9.5, 1.3), wall)
    th = K.mat('thatch', '#ffffff', 0.95, tex=thatch_tex(), scale=0.5, bump=0.9)
    for sx in (-1, 1):
        K.box(f'hroof{sx}', (3.2, 12, 0.15), (sx * 1.3, 4, 3.2), th, rot=(0, sx * 0.55, 0))
    K.box('hwin', (0.12, 1.0, 0.7), (2.5, 3, 1.4), K.emit('hwinsky', '#2a3a5a' if night else '#e8e0c8', 0.4 if night else 3.0))
    mm = K.mat('mat', '#ffffff', 0.9, tex=T.fabric('matweave', '#b8a070', 'plaid', '#8a6a3a', seed=4, seams=False), scale=2.5, bump=0.5)
    rng = random.Random(seed)
    for i in range(mats):
        K.box(f'smat{i}', (0.8, 1.9, 0.015), (-1.2 + (i % 3) * 1.2, 1.0 + (i // 3) * 2.4, 0.008), mm)
    return wall


def classroom(wrecked=True, seed=2):
    wall = K.mat('clwall', '#ffffff', 0.85, tex=T.plaster('clw', '#c9c09a', seed=14, grime_amt=1.8), scale=0.5, bump=0.3)
    K.box('clfloor', (10, 10, 0.1), (0, 3, -0.05), K.mat('clfloor', '#ffffff', 0.8, tex=T.tiles('clt', '#b8a888', '#6a6050', n=8), scale=0.6, bump=0.2))
    K.box('clback', (10, 0.2, 3.4), (0, 7, 1.7), wall)
    K.box('clleft', (0.2, 10, 3.4), (-4, 3, 1.7), wall)
    K.box('clright', (0.2, 10, 3.4), (4, 3, 1.7), wall)
    bb = K.mat('blackboard', '#1f2a24', 0.6, bump=0.3)
    K.box('board', (3.6, 0.06, 1.4), (0, 6.88, 1.7), bb)
    K.box('boardframe', (3.75, 0.05, 1.55), (0, 6.9, 1.7), K.mat('hutpost', '#4a3626', 0.9, bump=0.6))
    for wx in (-3.96, 3.96):
        for wy in (1, 4):
            K.box(f'clwin{wx}{wy}', (0.1, 1.3, 1.5), (wx, wy, 1.9), K.emit('clwinsky', '#f2ead2', 4.0))
    desk = K.mat('desk', '#ffffff', 0.7, tex=T.wood_floor('deskw', '#7a5634', plank=4, seed=3), scale=0.8, bump=0.2)
    rng = random.Random(seed)
    for i in range(8):
        x = -2.4 + (i % 4) * 1.6; y = 2 + (i // 4) * 1.6
        d = K.empty(f'desk{i}', (x, y, 0))
        if wrecked and rng.random() < 0.6:
            d.rotation_euler = (rng.choice([0, math.pi / 2, -math.pi / 2]), 0, rng.uniform(-0.6, 0.6)); d.location.z = 0.35 if d.rotation_euler.x else 0
        K.box(f'dtop{i}', (1.1, 0.55, 0.05), (0, 0, 0.72), desk, d)
        for sx in (-1, 1):
            for sy in (-1, 1): K.cyl(f'dleg{i}{sx}{sy}', 0.025, 0.72, (sx * 0.5, sy * 0.22, 0.36), desk, d, seg=6)
    if wrecked:
        pm = K.mat('paperlit', '#e8e4d6', 0.9, bump=0.1)
        for i in range(40):
            K.plane(f'clp{i}', (0.21, 0.29), (rng.uniform(-3.5, 3.5), rng.uniform(0, 6.5), 0.006), (0, 0, rng.uniform(0, 6.3)), pm)
        for i in range(6):
            K.box(f'book{i}', (0.18, 0.25, 0.03), (rng.uniform(-3, 3), rng.uniform(0.5, 6), 0.015), K.mat(f'book{i % 3}', ['#8a2a2a', '#2a4a7a', '#3a6a3a'][i % 3], 0.6), rot=(0, 0, rng.uniform(0, 6)))
