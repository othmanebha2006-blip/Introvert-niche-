"""Blender (bpy) toolkit for the horror-lore POV style: puppet-like 3D characters with
2D-style faces, practical-lit dollhouse sets, camera moves. Cycles CPU.

Everything is built from code so any episode can be re-made from a shot list."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Euler
import textures as T

FPS = 30


# ============================================================================ scene
SSS_ON = False


def reset(res=(720, 1280), samples=48, fps=FPS):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.render.threads_mode = 'AUTO'
    w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.004, 0.005, 0.008, 1); bg.inputs[1].default_value = 1
    return sc


def world_color(rgb, strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*rgb, 1); bg.inputs[1].default_value = strength


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


# ============================================================================ materials
_MAT = {}


def mat(name, color='#808080', rough=0.75, tex=None, scale=1.0, metal=0.0, bump=0.15, spec=0.3,
        emission=None, estr=0.0, alpha=1.0, transmission=0.0, proj='BOX', sss=0.0):
    key = name
    if key in _MAT: return _MAT[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
        b.inputs['IOR'].default_value = 1.45
    if sss and SSS_ON:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.3, 0.12, 0.08)
        b.inputs['Subsurface Scale'].default_value = 0.02
    if tex:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale)
        L.new(tc.outputs['Object' if proj == 'BOX' else 'UV'], mp.inputs['Vector'])
        it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(tex, check_existing=True)
        if proj == 'BOX':
            it.projection = 'BOX'; it.projection_blend = 0.25
        L.new(mp.outputs['Vector'], it.inputs['Vector'])
        if color and color != '#ffffff':
            mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1.0
            L.new(it.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*srgb(color), 1)
            L.new(mix.outputs[2], b.inputs['Base Color'])
        else:
            L.new(it.outputs['Color'], b.inputs['Base Color'])
        if bump:
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.01
            L.new(it.outputs['Color'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    else:
        b.inputs['Base Color'].default_value = (*srgb(color), 1)
        if bump:
            nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 6
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump * 0.5; bp.inputs['Distance'].default_value = 0.004
            L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    if emission:
        b.inputs['Emission Color'].default_value = (*srgb(emission), 1); b.inputs['Emission Strength'].default_value = estr
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    _MAT[key] = m
    return m


def emit(name, color, strength):
    if name in _MAT: return _MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*srgb(color), 1); e.inputs[1].default_value = strength
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs[0]); _MAT[name] = m; return m


def decal_mat(name, skin, decal_path, rough=0.6, sss=0.0):
    """Skin material with a planar front-projected decal (object space X/Z, front = -Y)."""
    if name in _MAT: return _MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.12
    if sss and SSS_ON:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = 0.01
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    # uv = (x*0.5+0.5, z*0.5+0.5)
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.5; mx.inputs[2].default_value = 0.5
    mz = N.new('ShaderNodeMath'); mz.operation = 'MULTIPLY_ADD'; mz.inputs[1].default_value = 0.5; mz.inputs[2].default_value = 0.5
    L.new(sep.outputs[0], mx.inputs[0]); L.new(sep.outputs[2], mz.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(mx.outputs[0], cmb.inputs[0]); L.new(mz.outputs[0], cmb.inputs[1])
    it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(decal_path, check_existing=True); it.extension = 'CLIP'
    L.new(cmb.outputs[0], it.inputs['Vector'])
    front = N.new('ShaderNodeMath'); front.operation = 'LESS_THAN'; front.inputs[1].default_value = -0.05
    L.new(sep.outputs[1], front.inputs[0])
    fa = N.new('ShaderNodeMath'); fa.operation = 'MULTIPLY'; L.new(it.outputs['Alpha'], fa.inputs[0]); L.new(front.outputs[0], fa.inputs[1])
    # subtle skin variation
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9
    ramp = N.new('ShaderNodeMix'); ramp.data_type = 'RGBA'; ramp.blend_type = 'MIX'
    c = srgb(skin); ramp.inputs[6].default_value = (*[v * 0.92 for v in c], 1); ramp.inputs[7].default_value = (*[min(1, v * 1.05) for v in c], 1)
    L.new(nz.outputs['Fac'], ramp.inputs['Factor'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    L.new(fa.outputs[0], mix.inputs['Factor']); L.new(ramp.outputs[2], mix.inputs[6]); L.new(it.outputs['Color'], mix.inputs[7])
    L.new(mix.outputs[2], b.inputs['Base Color'])
    _MAT[name] = m
    return m


def eye_mat(name, iris):
    if name in _MAT: return _MAT[name]
    p = T.eye_tex(name, iris)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = 0.18; b.inputs['Specular IOR Level'].default_value = 0.6
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.name = 'GAZE'
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(mp.outputs[0], sep.inputs[0])
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.5; mx.inputs[2].default_value = 0.5
    mz = N.new('ShaderNodeMath'); mz.operation = 'MULTIPLY_ADD'; mz.inputs[1].default_value = 0.5; mz.inputs[2].default_value = 0.5
    L.new(sep.outputs[0], mx.inputs[0]); L.new(sep.outputs[2], mz.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(mx.outputs[0], cmb.inputs[0]); L.new(mz.outputs[0], cmb.inputs[1])
    it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(p, check_existing=True); it.extension = 'EXTEND'
    L.new(cmb.outputs[0], it.inputs['Vector']); L.new(it.outputs['Color'], b.inputs['Base Color'])
    _MAT[name] = m
    return m


# ============================================================================ mesh helpers
def _link(o, parent=None):
    bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.collection.objects else None
    if parent: o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc; bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def _obj_from_bm(name, bm, m=None, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o


def sphere(name, r=1.0, loc=(0, 0, 0), scale=(1, 1, 1), m=None, parent=None, seg=48, rings=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    o = _obj_from_bm(name, bm, m, parent); o.location = loc; o.scale = scale; return o


def box(name, size=(1, 1, 1), loc=(0, 0, 0), m=None, parent=None, bevel=0.0, rot=(0, 0, 0), smooth=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, segments=3, affect='EDGES', profile=0.5)
    o = _obj_from_bm(name, bm, m, parent, smooth=smooth or bevel > 0); o.location = loc; o.rotation_euler = rot
    if bevel > 0:
        o.data.shade_smooth()  # keep flat faces crisp via auto-smooth substitute
        try:
            mod = o.modifiers.new('ws', 'WEIGHTED_NORMAL'); mod.keep_sharp = True
        except Exception:
            pass
    return o


def cyl(name, r=0.1, depth=1.0, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), seg=32, r2=None, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    o = _obj_from_bm(name, bm, m, parent); o.location = loc; o.rotation_euler = rot
    return o


def plane(name, size=(1, 1), loc=(0, 0, 0), rot=(0, 0, 0), m=None, parent=None):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]
    o = _obj_from_bm(name, bm, m, parent, smooth=False); o.location = loc; o.rotation_euler = rot
    return o


def torus(name, R=1, r=0.05, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=12)
    o = bpy.context.active_object; o.name = name
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    bpy.ops.object.shade_smooth()
    return o


def subsurf(o, lv=2):
    mod = o.modifiers.new('ss', 'SUBSURF'); mod.levels = lv; mod.render_levels = lv; return o


# ============================================================================ characters
HAIR = {}


def character(name, skin='#e9b893', hair='#5b3a24', hair_style='messy', iris='#3d6a8c',
              shirt=('#4b5d7a', 'stripes', '#cfd3db'), pants=('#3a3f4c', None, '#ffffff'), shoes='#2a2622',
              height=1.0, mouth='line', brows='calm', freckles=0.5, stubble=False, blush=True,
              head_scale=1.0, build=1.0, loc=(0, 0, 0), rot=0.0, hat=None):
    """Puppet-style character. Returns rig dict: root, head, neck(head pivot), eyes[], lids, armL/armR pivots,
    handL/handR empties. Units ~1 m tall kid at height=1 (head 0.6 high)."""
    s = height
    root = empty(name, loc); root.rotation_euler = (0, 0, rot)
    f = T.fabric(f'{name}_shirt', shirt[0], shirt[1], shirt[2], seed=hash(name) % 97)
    fp = T.fabric(f'{name}_pants', pants[0], pants[1], pants[2], seed=hash(name) % 89 + 1)
    m_sh = mat(f'{name}_shirt', '#ffffff', 0.92, tex=f, scale=3.2, bump=0.25, spec=0.15)
    m_pa = mat(f'{name}_pants', '#ffffff', 0.92, tex=fp, scale=3.2, bump=0.25, spec=0.15)
    m_shoe = mat(f'{name}_shoe', shoes, 0.55, spec=0.4)
    m_skin = mat(f'{name}_skinb', skin, 0.8, bump=0.03, sss=0.05, spec=0.15)
    m_hair = mat(f'{name}_hair', hair, 0.55, bump=0.6, spec=0.45)
    leg_h = 0.5 * s; torso_h = 0.44 * s; tw = 0.36 * s * build; td = 0.22 * s * build
    hip = empty(f'{name}_hip', (0, 0, leg_h), root)
    # legs
    legs = {}
    for sx, nm in ((-1, 'L'), (1, 'R')):
        lp = empty(f'{name}_legp{nm}', (sx * tw * 0.24, 0, 0.02), hip)
        box(f'{name}_leg{nm}', (0.13 * s * build, 0.14 * s * build, leg_h), (0, 0, -leg_h / 2), m_pa, lp, bevel=0.035 * s)
        box(f'{name}_shoe{nm}', (0.15 * s * build, 0.22 * s, 0.07 * s), (0, -0.03 * s, -leg_h + 0.015 * s), m_shoe, lp, bevel=0.03 * s)
        legs[nm] = lp
    torso = box(f'{name}_torso', (tw, td, torso_h), (0, 0, torso_h / 2), m_sh, hip, bevel=0.06 * s)
    # collar
    box(f'{name}_collar', (tw * 0.42, td * 0.7, 0.035 * s), (0, 0, torso_h + 0.005), m_sh, hip, bevel=0.015 * s)
    # buttons
    m_btn = mat(f'{name}_btn', '#e8e2d0', 0.4)
    for i in range(3):
        cyl(f'{name}_btn{i}', 0.016 * s, 0.01, (0, -td / 2 - 0.004, torso_h * (0.78 - i * 0.25)), m_btn, hip, rot=(math.pi / 2, 0, 0), seg=16)
    # arms (pivot at shoulder)
    arms = {}
    for sx, nm in ((-1, 'L'), (1, 'R')):
        piv = empty(f'{name}_arm{nm}', (sx * (tw / 2 + 0.05 * s), 0, torso_h - 0.06 * s), hip)
        al = 0.42 * s
        box(f'{name}_upper{nm}', (0.1 * s * build, 0.11 * s * build, al), (0, 0, -al / 2 + 0.03 * s), m_sh, piv, bevel=0.04 * s)
        hand_e = empty(f'{name}_hand{nm}', (0, 0, -al), piv)
        h = sphere(f'{name}_handm{nm}', 0.062 * s, (0, 0, 0), (0.85, 0.7, 1.05), m_skin, hand_e, seg=24, rings=16)
        # thumb
        sphere(f'{name}_thumb{nm}', 0.025 * s, (-sx * 0.045 * s, -0.025 * s, 0.01 * s), (1, 1, 1.4), m_skin, hand_e, seg=12, rings=8)
        arms[nm] = piv; arms['hand' + nm] = hand_e
        piv.rotation_euler = (0, sx * math.radians(6), 0)
    # neck + head
    neck = empty(f'{name}_neck', (0, 0, torso_h), hip)
    cyl(f'{name}_neckm', 0.07 * s, 0.08 * s, (0, 0, 0.02 * s), m_skin, neck, seg=20)
    hs = head_scale * s
    ha, hb, hc = 0.27 * hs, 0.24 * hs, 0.31 * hs
    hz = hc + 0.02 * s
    decal = T.face_decal(f'{name}_face_{mouth}_{brows}', skin, mouth, brows, freckles, blush, stubble, seed=hash(name) % 50)
    m_face = decal_mat(f'{name}_face_{mouth}_{brows}', skin, decal, rough=0.85)
    head = sphere(f'{name}_head', 1.0, (0, 0, hz), (ha, hb, hc), m_face, neck, seg=64, rings=48)
    # ears
    for sx in (-1, 1):
        sphere(f'{name}_ear{sx}', 1.0, (sx * ha * 0.97, 0.01, hz - 0.01 * s), (0.035 * hs, 0.05 * hs, 0.07 * hs), m_skin, neck, seg=20, rings=12)
    # eyes: dark rim disc + white disc with iris texture
    m_eye = eye_mat(f'{name}_eye', iris); m_rim = mat(f'{name}_rim', '#2b1d18', 0.5, bump=0)
    er = 0.092 * hs; ez = hz + 0.055 * hs; eyes = []
    for sx in (-1, 1):
        ex = sx * er * 0.98
        # point on ellipsoid surface
        t = 1 - (ex / ha) ** 2 - ((ez - hz) / hc) ** 2; ey = -hb * math.sqrt(max(t, 0.05)) + 0.012 * hs
        piv = empty(f'{name}_eyepiv{sx}', (ex, ey, ez), neck)
        # face normal orientation (approx): yaw towards outside
        piv.rotation_euler = (math.radians(-6), 0, sx * math.atan2(ex / ha ** 2, hb / hb ** 2) * 0.55)
        sphere(f'{name}_rimd{sx}', 1.0, (0, 0.006 * hs, 0), (er * 1.07, er * 0.25, er * 1.07), m_rim, piv, seg=40, rings=16)
        e = sphere(f'{name}_eyew{sx}', 1.0, (0, 0, 0), (er, er * 0.32, er), m_eye, piv, seg=40, rings=20)
        eyes.append(piv)
    # hair
    hair_objs = make_hair(name, hair_style, m_hair, neck, ha, hb, hc, hz, hs)
    if hat:
        make_hat(name, hat, neck, ha, hb, hc, hz, hs)
    rig = dict(root=root, hip=hip, neck=neck, head=head, eyes=eyes, armL=arms['L'], armR=arms['R'],
               handL=arms['handL'], handR=arms['handR'], legL=legs['L'], legR=legs['R'], s=s, eye_mat=m_eye,
               leg_h=leg_h, torso_h=torso_h)
    return rig


def make_hair(name, style, m, parent, ha, hb, hc, hz, hs):
    objs = []
    if style in ('messy', 'bowl', 'pigtails', 'long'):
        # hair shell: slightly larger than the head; front fringe cut above the eyes, back reaches the nape
        cap = sphere(f'{name}_haircap', 1.0, (0, 0.006 * hs, hz + 0.012 * hs), (ha * 1.07, hb * 1.09, hc * 1.05), m, parent, seg=64, rings=40)
        me = cap.data
        import bmesh as _bm
        bm = _bm.new(); bm.from_mesh(me)
        kill = []
        for v in bm.verts:
            x, y, z = v.co
            front = -y  # 0..1 towards the face
            fringe = 0.46 + 0.05 * math.sin(x * 14) ** 2 if front > 0.25 else -0.3 - 0.42 * (1 - abs(x))   # back: down to the nape
            if style == 'long' and front <= 0.25: fringe = -0.9
            side_cut = 0.1 if abs(x) > 0.75 and front > -0.2 else -2
            if z < fringe or (z < side_cut and front > 0.0):
                kill.append(v)
        _bm.ops.delete(bm, geom=kill, context='VERTS')
        bm.to_mesh(me); bm.free()
        sol = cap.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.04; sol.offset = 1
        subsurf(cap, 1)
        objs.append(cap)
        if style == 'messy':
            rng = random.Random(len(name))
            for i in range(9):
                a = rng.uniform(-2.4, 2.4); el = rng.uniform(0.55, 0.95)
                x = math.sin(a) * ha * 0.9 * math.cos(el - 0.6); y = -math.cos(a) * hb * 0.8 * math.cos(el - 0.6) + 0.02 * hs
                z = hz + hc * math.sin(el) * 0.95
                tuft = sphere(f'{name}_tuft{i}', 1.0, (x, y, z), (0.07 * hs, 0.06 * hs, 0.045 * hs), m, parent, seg=16, rings=10)
                tuft.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.6, 0.6), a)
                objs.append(tuft)
        if style == 'pigtails':
            for sx in (-1, 1):
                objs.append(sphere(f'{name}_pig{sx}', 1.0, (sx * ha * 1.05, 0.05 * hs, hz + 0.02 * hs), (0.06 * hs, 0.06 * hs, 0.09 * hs), m, parent, seg=16, rings=12))
        if style == 'long':
            objs.append(box(f'{name}_hairback', (ha * 2.0, 0.09 * hs, hc * 1.9), (0, hb * 0.55, hz - hc * 0.3), m, parent, bevel=0.04 * hs))
    elif style == 'bald':
        pass
    return objs


def make_hat(name, kind, parent, ha, hb, hc, hz, hs):
    if kind == 'tophat':
        m = mat(f'{name}_hat', '#0d0c0e', 0.5, spec=0.35, bump=0.05)
        band = mat(f'{name}_hatband', '#2a0f12', 0.6)
        top = hz + hc * 0.78
        cyl(f'{name}_brim', ha * 1.65, 0.018 * hs, (0, 0, top), m, parent, seg=48)
        cyl(f'{name}_crown', ha * 0.95, hc * 1.1, (0, 0, top + hc * 0.55), m, parent, seg=48, r2=ha * 1.0)
        cyl(f'{name}_band', ha * 0.965, hc * 0.16, (0, 0, top + hc * 0.1), band, parent, seg=48)
    elif kind == 'beanie':
        m = mat(f'{name}_beanie', '#a8874f', 0.95, bump=0.6)
        sphere(f'{name}_beanie', 1.0, (0, 0.01, hz + 0.11 * hs), (ha * 1.07, hb * 1.08, hc * 0.72), m, parent)


def pose_arm(rig, side, x=0, y=0, z=0, frame=None):
    p = rig['arm' + side]; p.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
    if frame is not None: p.keyframe_insert('rotation_euler', frame=frame)


def look(rig, dx=0.0, dz=0.0, frame=None):
    """Gaze: shift iris (texture) — dx/dz in eye radii (-0.4..0.4)."""
    mp = rig['eye_mat'].node_tree.nodes['GAZE']
    mp.inputs['Location'].default_value = (-dx, 0, -dz)
    if frame is not None: mp.inputs['Location'].keyframe_insert('default_value', frame=frame)


def blink(rig, frames):
    """Blink at the given frame numbers (3-frame close/open)."""
    for e in rig['eyes']:
        e.scale = (1, 1, 1); e.keyframe_insert('scale', frame=1)
        for f in frames:
            for df, sz in ((-2, 1.0), (0, 0.08), (1, 0.08), (3, 1.0)):
                e.scale = (1, 1, sz); e.keyframe_insert('scale', frame=f + df)


def head_turn(rig, yaw=0, pitch=0, roll=0, frame=None):
    n = rig['neck']; n.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))
    if frame is not None: n.keyframe_insert('rotation_euler', frame=frame)


def breathe(rig, f0, f1, amp=0.006):
    h = rig['hip']; base = h.location.z
    for f in range(f0, f1 + 1, 12):
        h.location.z = base + amp * math.sin((f - f0) / 45 * 2 * math.pi); h.keyframe_insert('location', index=2, frame=f)


# ============================================================================ the Midnight Man
def midnight_man(name='MM', loc=(0, 0, 0), rot=0.0, height=2.25, eyes_glow=False):
    root = empty(name, loc); root.rotation_euler = (0, 0, rot); s = height
    coat_tex = T.fabric('mm_coat', '#141316', None, seams=False, seed=21)
    m_coat = mat('mm_coat', '#ffffff', 0.85, tex=coat_tex, scale=1.2, bump=0.35)
    m_skin = mat('mm_skin', '#c9c4bd', 0.45, bump=0.02, spec=0.35, sss=0.1)
    # long coat: flared cone
    cyl(f'{name}_coat', 0.27, s * 0.62, (0, 0, s * 0.33), m_coat, root, seg=40, r2=0.2)
    box(f'{name}_shoulders', (0.5, 0.26, 0.16), (0, 0, s * 0.66), m_coat, root, bevel=0.07)
    # lapels
    m_lap = mat('mm_lapel', '#0a090b', 0.6)
    for sx in (-1, 1):
        box(f'{name}_lapel{sx}', (0.07, 0.02, 0.4), (sx * 0.07, -0.205, s * 0.55), m_lap, root, rot=(0, sx * 0.25, 0))
    # very long thin arms
    for sx in (-1, 1):
        piv = empty(f'{name}_arm{sx}', (sx * 0.27, 0, s * 0.68), root)
        piv.rotation_euler = (0, sx * math.radians(4), 0)
        box(f'{name}_sleeve{sx}', (0.1, 0.11, 0.78), (0, 0, -0.39), m_coat, piv, bevel=0.04)
        hand = empty(f'{name}_hand{sx}', (0, 0, -0.8), piv)
        sphere(f'{name}_palm{sx}', 0.05, (0, 0, 0), (0.8, 0.5, 1.1), m_skin, hand)
        for k in range(4):  # long fingers
            cyl(f'{name}_f{sx}{k}', 0.009, 0.2, ((k - 1.5) * 0.02, 0, -0.12), m_skin, hand, rot=(0, (k - 1.5) * 0.05, 0), seg=8, r2=0.005)
    # neck, head (featureless), hat
    neck = empty(f'{name}_neck', (0, 0, s * 0.74), root)
    cyl(f'{name}_neckm', 0.05, 0.1, (0, 0, 0.03), m_skin, neck)
    ha, hb, hc = 0.17, 0.16, 0.22; hz = 0.24
    sphere(f'{name}_head', 1.0, (0, 0, hz), (ha, hb, hc), m_skin, neck, seg=64, rings=48)
    make_hat(name, 'tophat', neck, ha, hb, hc, hz, 0.75)
    if eyes_glow:
        ge = emit('mm_eyeglow', '#ff2a1a', 60)
        for sx in (-1, 1): sphere(f'{name}_glow{sx}', 0.012, (sx * 0.05, -hb + 0.004, hz + 0.03), (1, 0.5, 0.7), ge, neck, seg=12, rings=8)
    return dict(root=root, neck=neck)


# ============================================================================ props
def candle(name, loc=(0, 0, 0), h=0.12, r=0.035, parent=None, light=True, power=6.0, flicker=(1, 240), lit=True,
           color='#ffb35a', holder=True, bounce=0.0):
    root = empty(name, loc, parent)
    wax = mat('wax', '#efe6d2', 0.45, bump=0.1, sss=0.3, spec=0.3)
    cyl(f'{name}_wax', r, h, (0, 0, h / 2), wax, root, seg=32)
    wick = mat('wick', '#1a120c', 0.9, bump=0)
    cyl(f'{name}_wick', 0.003, 0.018, (0, 0, h + 0.008), wick, root, seg=8)
    if holder:
        brass = mat('brass', '#8a6a3a', 0.35, metal=0.8, bump=0.05)
        cyl(f'{name}_dish', r * 2.1, 0.012, (0, 0, 0.006), brass, root, seg=40)
    out = dict(root=root)
    if lit:
        fm = emit('flame', '#ff9a3a', 9.0)
        fl = sphere(f'{name}_flame', 1.0, (0, 0, h + 0.03), (0.008, 0.008, 0.022), fm, root, seg=16, rings=12)
        core = emit('flamecore', '#ffe7b8', 22.0)
        sphere(f'{name}_core', 1.0, (0, 0, h + 0.022), (0.004, 0.004, 0.009), core, root, seg=12, rings=8)
        out['flame'] = fl
        if light:
            ld = bpy.data.lights.new(f'{name}_L', 'POINT'); ld.energy = power; ld.color = srgb(color); ld.shadow_soft_size = 0.02
            lo = bpy.data.objects.new(f'{name}_L', ld); lo.location = (0, 0, h + 0.05); lo.parent = root
            bpy.context.scene.collection.objects.link(lo); out['light'] = lo
            if bounce:
                bd = bpy.data.lights.new(f'{name}_B', 'POINT'); bd.energy = bounce; bd.color = srgb('#ff9f55'); bd.shadow_soft_size = 0.25
                bo = bpy.data.objects.new(f'{name}_B', bd); bo.location = (0, -0.05, h + 0.25); bo.parent = root
                bpy.context.scene.collection.objects.link(bo); out['bounce'] = bo
            rng = random.Random(name)
            for f in range(flicker[0], flicker[1] + 1, 2):
                ld.energy = power * (0.82 + 0.3 * rng.random()); ld.keyframe_insert('energy', frame=f)
                fl.scale = (0.008, 0.008, 0.022 * (0.85 + 0.3 * rng.random())); fl.keyframe_insert('scale', frame=f)
    return out


def fcurves_of(idb):
    """All F-curves of an ID's action (works with Blender 4 legacy and Blender 5 layered actions)."""
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out



def strip_keys(idb, after=None):
    """Delete keyframes of idb with frame > after (all keys if after is None)."""
    for fc in fcurves_of(idb):
        kp = fc.keyframe_points
        for i in reversed(range(len(kp))):
            if after is None or kp[i].co[0] > after: kp.remove(kp[i])


def point_light(name, loc, power=50, color='#ffd6a0', size=0.05, parent=None):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = power; ld.color = srgb(color); ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def spot(name, loc, target, power=200, color='#ffffff', angle=40, blend=0.5, size=0.05):
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = power; ld.color = srgb(color); ld.spot_size = math.radians(angle); ld.spot_blend = blend
    ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; bpy.context.scene.collection.objects.link(o)
    aim(o, target); return o


def area(name, loc, target, power=50, color='#a8c0ff', size=2.0):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = srgb(color); ld.size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; bpy.context.scene.collection.objects.link(o)
    aim(o, target); return o


def aim(o, target):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ============================================================================ camera
def camera(loc, target, lens=35, dof=None, fstop=2.8):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cd.sensor_width = 36 * 9 / 16; cd.clip_start = 0.01; cd.clip_end = 200
    o = bpy.data.objects.new('Cam', cd); bpy.context.scene.collection.objects.link(o)
    o.location = loc; aim(o, target); bpy.context.scene.camera = o
    if dof is not None:
        cd.dof.use_dof = True; cd.dof.focus_distance = dof if isinstance(dof, (int, float)) else (Vector(dof) - Vector(loc)).length
        cd.dof.aperture_fstop = fstop
    return o


def cam_move(cam, f0, f1, loc0, loc1, target0, target1=None, ease=True):
    """Keyframe a dolly from loc0->loc1 aiming target0->target1 (sampled every 3 frames for smooth aim)."""
    target1 = target1 or target0
    for f in range(f0, f1 + 1, 3 if f1 - f0 > 6 else 1):
        t = (f - f0) / max(1, f1 - f0)
        if ease: t = t * t * (3 - 2 * t) * 0.35 + t * 0.65
        p = Vector(loc0).lerp(Vector(loc1), t); tg = Vector(target0).lerp(Vector(target1), t)
        cam.location = p; aim(cam, tg)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    for fc in fcurves_of(cam):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'


def render(out_pattern, f0, f1, step=1):
    sc = bpy.context.scene; sc.frame_start = f0; sc.frame_end = f1; sc.frame_step = step
    sc.render.filepath = out_pattern
    sc.render.use_overwrite = False          # resumable: frames already on disk are skipped
    bpy.ops.render.render(animation=True)


def still(path, frame=1):
    sc = bpy.context.scene; sc.frame_set(frame); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def sit_crossed(rig):
    """Sit on the floor, legs forward/crossed."""
    rig['hip'].location.z = 0.13 * rig['s']
    for nm, sx in (('L', -1), ('R', 1)):
        lp = rig['leg' + nm]; lp.rotation_euler = (math.radians(80), 0, math.radians(sx * 38))


def eyes_closed(rig, closed=True):
    for e in rig['eyes']: e.scale = (1, 1, 0.08 if closed else 1)


def hand_model(name, skin='#e9b893', loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, parent=None, sleeve=None):
    """Big close-up mitten hand for insert shots (palm faces -Y, fingers up +Z)."""
    root = empty(name, loc, parent); root.rotation_euler = rot; root.scale = (scale,) * 3
    m = mat(name + '_skin', skin, 0.8, bump=0.04, spec=0.15)
    sphere(name + '_palm', 1.0, (0, 0, 0), (0.05, 0.03, 0.06), m, root)
    for k in range(4):
        x = (k - 1.5) * 0.024
        o = cyl(name + f'_fing{k}', 0.0115, 0.055 - abs(k - 1.4) * 0.006, (x, -0.002, 0.075), m, root, seg=16)
        sphere(name + f'_tip{k}', 0.0115, (x, -0.002, 0.075 + (0.055 - abs(k - 1.4) * 0.006) / 2), (1, 1, 1), m, root, seg=16, rings=10)
    th = empty(name + '_thp', (-0.045, -0.012, 0.0), root); th.rotation_euler = (0, math.radians(-35), 0)
    cyl(name + '_thumb', 0.013, 0.05, (0, 0, 0.025), m, th, seg=16); sphere(name + '_thtip', 0.013, (0, 0, 0.05), (1, 1, 1), m, th, seg=16, rings=10)
    if sleeve:
        tex = T.fabric(name + '_slv', sleeve[0], sleeve[1], sleeve[2], seed=7)
        ms = mat(name + '_slv', '#ffffff', 0.92, tex=tex, scale=6, bump=0.3, spec=0.15)
        cyl(name + '_sleeve', 0.058, 0.3, (0, 0.0, -0.2), ms, root, seg=32)
    return root
