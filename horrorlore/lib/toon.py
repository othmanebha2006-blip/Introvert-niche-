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


# ============================================================================ ink outlines (Freestyle)
INK = True            # drawn black contour lines like the refs (silhouettes, borders, creases)
INK_PX = 3.2          # line width in px at 1920 px frame height (scaled for other resolutions)
INK_COLOR = (0.018, 0.012, 0.01)


def no_ink(*objs):
    """Keep these objects out of the ink pass (mass detail: grass/rice, haze cards, water, debris)."""
    c = bpy.data.collections.get('noink')
    if c is None:
        c = bpy.data.collections.new('noink'); bpy.context.scene.collection.children.link(c)
    for o in objs:
        if o is None: continue
        for oc in list(o.users_collection):
            if oc != c: oc.objects.unlink(o)
        if o.name not in c.objects: c.objects.link(o)
        for ch in o.children: no_ink(ch)
    return objs[0] if objs else None


def _ink_update():
    """Called right before rendering: set up/refresh Freestyle for the current resolution and camera focus."""
    sc = bpy.context.scene; vl = bpy.context.view_layer
    sc.render.use_freestyle = INK; vl.use_freestyle = INK
    if not INK: return
    sc.render.line_thickness_mode = 'ABSOLUTE'
    px = max(0.8, INK_PX * sc.render.resolution_y / 1920)
    fs = vl.freestyle_settings; fs.crease_angle = math.radians(128); fs.use_smoothness = True
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('ink')
    ls.select_by_visibility = True; ls.select_by_edge_types = True
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; ls.select_external_contour = True
    nc = bpy.data.collections.get('noink')
    if nc is not None and len(nc.objects):
        ls.select_by_collection = True; ls.collection = nc; ls.collection_negation = 'EXCLUSIVE'
    else:
        ls.select_by_collection = False
    st = ls.linestyle or bpy.data.linestyles.new('ink'); ls.linestyle = st
    st.color = INK_COLOR; st.alpha = 0.92; st.thickness = px; st.thickness_position = 'CENTER'
    st.caps = 'ROUND'; st.use_chaining = True
    for m in list(st.alpha_modifiers): st.alpha_modifiers.remove(m)
    for m in list(st.thickness_modifiers): st.thickness_modifiers.remove(m)
    cam = sc.camera
    d0, d1 = 400.0, 800.0          # no DOF: lines everywhere
    if cam and cam.data.dof.use_dof:
        cd = cam.data; f = cd.lens / 1000; N = max(0.3, cd.dof.aperture_fstop); s_ = max(cd.dof.focus_distance, f * 2)
        k = f * f / (N * (s_ - f)) / (cd.sensor_height / 1000) * 1920   # CoC px at 1920 rows for d -> inf
        def _d(c): return s_ / (1 - c / k) if c < k * 0.98 else 400.0
        d0, d1 = _d(3.0), _d(10.0)    # blur 3 px: start fading, 10 px: gone (crisp lines on a blurred wall look wrong)
        d1 = max(d1, d0 + 0.05)
    am = st.alpha_modifiers.new('fade', 'DISTANCE_FROM_CAMERA'); am.range_min = d0; am.range_max = d1
    am.mapping = 'LINEAR'; am.invert = True; am.blend = 'MULTIPLY'; am.influence = 1.0
    near = d0 - 0.6
    tm = st.thickness_modifiers.new('thin', 'DISTANCE_FROM_CAMERA'); tm.range_min = min(near + 0.6, 6.0); tm.range_max = min(near + 0.6, 6.0) + 6.0
    tm.value_min = px; tm.value_max = px * 0.45; tm.blend = 'MIX'; tm.influence = 1.0
    # wobble like a drawn line
    if 'wob' not in [g.name for g in st.geometry_modifiers]:
        try:
            g = st.geometry_modifiers.new('wob', 'PERLIN_NOISE_1D'); g.frequency = 8; g.amplitude = 0.6 * px / 2.3
        except Exception:
            pass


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


def _cut_below(o, zcut):
    """Delete mesh verts below normalised height zcut (object-space sphere of radius 1)."""
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(o.data)
    _bm.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < zcut], context='VERTS')
    bm.to_mesh(o.data); bm.free()
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.02; sol.offset = -1


def _egg(o, jaw=0.10, top=0.07, flat=0.86):
    """Reshape a unit-sphere head mesh into the refs' egg/bean head: wider cheeks, narrower crown, flatter face."""
    for v in o.data.vertices:
        x, y, z = v.co
        k = 1.0 + jaw * max(0.0, 0.15 - z) - top * max(0.0, z - 0.35)
        x *= k
        if y < 0: y *= flat
        v.co = (x, y, z)


def character(name, skin='#e9b893', hair='#5b3a24', hair_style='messy', iris='#3d6a8c',
              shirt=('#4b5d7a', 'stripes', '#cfd3db'), pants=('#3a3f4c', None, '#ffffff'), shoes='#2a2622',
              height=1.0, mouth='line', brows='calm', freckles=0.5, stubble=False, blush=True,
              head_scale=1.0, build=1.0, loc=(0, 0, 0), rot=0.0, hat=None, trim='#e9dfc6', lids='normal'):
    """Puppet-style character in the refs' proportions (head ~26% of height, long body, egg head,
    almond eyes under heavy lids, piped pajamas). Rig dict: root, hip, neck (head pivot), head, eyes[],
    armL/armR (shoulder pivots), handL/handR, legL/legR. height=1 -> ~1.45 m kid, head centre ~1.28 m."""
    s = height
    root = empty(name, loc); root.rotation_euler = (0, 0, rot)
    f = T.fabric(f'{name}_shirt', shirt[0], shirt[1], shirt[2], seed=hash(name) % 97)
    fp = T.fabric(f'{name}_pants', pants[0], pants[1], pants[2], seed=hash(name) % 89 + 1)
    m_sh = mat(f'{name}_shirt', '#ffffff', 0.9, tex=f, scale=2.6, bump=0.3, spec=0.12)
    m_pa = mat(f'{name}_pants', '#ffffff', 0.9, tex=fp, scale=2.6, bump=0.3, spec=0.12)
    m_tr = mat(f'{name}_trim', trim, 0.85, bump=0.15, spec=0.1)
    m_shoe = mat(f'{name}_shoe', shoes, 0.6, spec=0.35)
    m_skin = mat(f'{name}_skinb', skin, 0.72, bump=0.02, spec=0.2)
    m_hair = mat(f'{name}_hair', hair, 0.5, bump=0.35, spec=0.5)
    leg_h = 0.56 * s; torso_h = 0.5 * s; tw = 0.32 * s * build; td = 0.19 * s * build
    hip = empty(f'{name}_hip', (0, 0, leg_h), root)
    legs = {}
    for sx, nm in ((-1, 'L'), (1, 'R')):
        lp = empty(f'{name}_legp{nm}', (sx * tw * 0.26, 0, 0.02), hip)
        cyl(f'{name}_leg{nm}', 0.062 * s * build, leg_h - 0.05 * s, (0, 0, -leg_h / 2 + 0.01 * s), m_pa, lp, seg=28, r2=0.055 * s * build)
        cyl(f'{name}_cuffL{nm}', 0.058 * s * build, 0.03 * s, (0, 0, -leg_h + 0.085 * s), m_tr, lp, seg=28)
        sh = sphere(f'{name}_shoe{nm}', 1.0, (0, -0.035 * s, -leg_h + 0.045 * s), (0.065 * s, 0.11 * s, 0.045 * s), m_shoe, lp, seg=24, rings=12)
        legs[nm] = lp
    torso = box(f'{name}_torso', (tw, td, torso_h), (0, 0, torso_h / 2), m_sh, hip, bevel=0.07 * s)
    # piping: placket down the front, V collar flaps, breast pocket, hem
    box(f'{name}_placket', (0.03 * s, 0.01, torso_h * 0.86), (0, -td / 2 - 0.003, torso_h * 0.47), m_tr, hip, bevel=0.004)
    for sx in (-1, 1):
        cf = cyl(f'{name}_collar{sx}', 0.046 * s, 0.007, (sx * 0.05 * s, -td / 2 - 0.004, torso_h - 0.04 * s), m_tr, hip,
                 rot=(math.pi / 2, 0, 0), seg=32)
        cf.scale = (1.15, 0.85, 1); cf.rotation_euler = (math.pi / 2, sx * math.radians(18), 0)
    box(f'{name}_pocket', (0.075 * s, 0.01, 0.07 * s), (-tw * 0.26, -td / 2 - 0.004, torso_h * 0.66), m_sh, hip, bevel=0.006)
    box(f'{name}_pockettrim', (0.077 * s, 0.012, 0.012 * s), (-tw * 0.26, -td / 2 - 0.006, torso_h * 0.66 + 0.035 * s), m_tr, hip, bevel=0.003)
    m_btn = mat(f'{name}_btn', '#f1ebdb', 0.35)
    for i in range(4):
        cyl(f'{name}_btn{i}', 0.011 * s, 0.008, (0.026 * s, -td / 2 - 0.008, torso_h * (0.8 - i * 0.2)), m_btn, hip, rot=(math.pi / 2, 0, 0), seg=14)
    arms = {}
    for sx, nm in ((-1, 'L'), (1, 'R')):
        piv = empty(f'{name}_arm{nm}', (sx * (tw / 2 + 0.035 * s), 0, torso_h - 0.07 * s), hip)
        al = 0.47 * s
        sphere(f'{name}_shoulder{nm}', 0.053 * s * build, (0, 0, 0), (1, 1, 1), m_sh, piv, seg=24, rings=14)
        cyl(f'{name}_upper{nm}', 0.052 * s * build, al - 0.04 * s, (0, 0, -al / 2 + 0.01 * s), m_sh, piv, seg=24, r2=0.046 * s * build)
        cyl(f'{name}_cuff{nm}', 0.049 * s * build, 0.028 * s, (0, 0, -al + 0.035 * s), m_tr, piv, seg=24)
        hand_e = empty(f'{name}_hand{nm}', (0, 0, -al), piv)
        sphere(f'{name}_handm{nm}', 0.046 * s, (0, 0, -0.01 * s), (0.85, 0.62, 1.12), m_skin, hand_e, seg=24, rings=16)
        sphere(f'{name}_thumb{nm}', 0.017 * s, (-sx * 0.034 * s, -0.02 * s, 0.006 * s), (1, 1, 1.5), m_skin, hand_e, seg=12, rings=8)
        arms[nm] = piv; arms['hand' + nm] = hand_e
        piv.rotation_euler = (0, sx * math.radians(5), 0)
    neck = empty(f'{name}_neck', (0, 0, torso_h), hip)
    cyl(f'{name}_neckm', 0.05 * s, 0.08 * s, (0, 0, 0.015 * s), m_skin, neck, seg=20)
    hs = head_scale * s
    ha, hb, hc = 0.155 * hs, 0.15 * hs, 0.19 * hs
    hz = hc + 0.022 * s
    EX, EY = 0.37, 0.06                           # eye centre in head-normalised coords (x, z)
    er = 0.036 * hs
    decal = T.face_decal(f'{name}_face_{mouth}_{brows}', skin, mouth, brows, freckles, blush, stubble, seed=hash(name) % 50,
                         eye=(EX, EY, er * 1.12 / ha, er / hc))
    m_face = decal_mat(f'{name}_face_{mouth}_{brows}', skin, decal, rough=0.78)
    head = sphere(f'{name}_head', 1.0, (0, 0, hz), (ha, hb, hc), m_face, neck, seg=64, rings=48)
    _egg(head, jaw=0.32, top=0.12, flat=0.84)
    for sx in (-1, 1):
        sphere(f'{name}_ear{sx}', 1.0, (sx * ha * 1.02, 0.012 * hs, hz + 0.005 * hs), (0.022 * hs, 0.032 * hs, 0.045 * hs), m_skin, neck, seg=20, rings=12)
    m_eye = eye_mat(f'{name}_eye', iris); m_lash = mat(f'{name}_lash', '#1c1210', 0.6, bump=0)
    m_lid = mat(f'{name}_lid', skin, 0.72, bump=0.0, spec=0.2)
    ez = hz + EY * hc; eyes = []
    for sx in (-1, 1):
        ex = sx * EX * ha * 1.06
        t = 1 - (ex / (ha * 1.06)) ** 2 - ((ez - hz) / hc) ** 2; ey = -hb * 0.86 * math.sqrt(max(t, 0.05)) + 0.004 * hs
        piv = empty(f'{name}_eyepiv{sx}', (ex, ey, ez), neck)
        piv.rotation_euler = (math.radians(-4), 0, sx * math.radians(14))
        sphere(f'{name}_eyew{sx}', 1.0, (0, 0, 0), (er * 1.12, er * 0.42, er), m_eye, piv, seg=40, rings=20)
        lid_z = {'wide': 0.95, 'normal': 0.42, 'heavy': 0.12}.get(lids, 0.42)
        if lids != 'wide':
            # skin lid = a slightly bigger copy of the eyeball, cut off below the lid line (hugs the eye, no goggles)
            lid = sphere(f'{name}_lid{sx}', 1.0, (0, 0, 0), (er * 1.17, er * 0.5, er * 1.06), m_lid, piv, seg=40, rings=24)
            _cut_below(lid, lid_z / 1.06)
        # dark upper lash line on the lid edge (the refs' heavy black upper lid)
        lz = er * lid_z
        lw = math.sqrt(max(0.05, 1 - (lid_z) ** 2))
        sphere(f'{name}_lash{sx}', 1.0, (0, -er * 0.12, lz), (er * 1.17 * lw + er * 0.08, er * 0.42 * lw + er * 0.08, er * 0.17), m_lash, piv, seg=32, rings=10)
        eyes.append(piv)
    hair_objs = make_hair(name, hair_style, m_hair, neck, ha, hb, hc, hz, hs)
    if hat:
        make_hat(name, hat, neck, ha, hb, hc, hz, hs)
    rig = dict(root=root, hip=hip, neck=neck, head=head, eyes=eyes, armL=arms['L'], armR=arms['R'],
               handL=arms['handL'], handR=arms['handR'], legL=legs['L'], legR=legs['R'], s=s, eye_mat=m_eye,
               leg_h=leg_h, torso_h=torso_h, head_z=leg_h + torso_h + hz, hs=hs, ha=ha, hb=hb, hc=hc, hz=hz, er=er,
               skin_mat=m_skin, shirt_mat=m_sh)
    return rig


def make_hair(name, style, m, parent, ha, hb, hc, hz, hs):
    objs = []
    if style in ('messy', 'bowl', 'pigtails', 'long', 'slick', 'short'):
        # hair shell: slightly larger than the head; front fringe cut above the eyes, back reaches the nape
        cap = sphere(f'{name}_haircap', 1.0, (0, 0.006 * hs, hz + 0.012 * hs), (ha * 1.07, hb * 1.09, hc * 1.05), m, parent, seg=64, rings=40)
        me = cap.data
        import bmesh as _bm
        bm = _bm.new(); bm.from_mesh(me)
        kill = []
        for v in bm.verts:
            x, y, z = v.co
            front = -y  # 0..1 towards the face
            fringe = (0.42 + (0.09 * abs(math.sin(x * 9.5)) if style == 'messy' else 0.03 * math.sin(x * 14) ** 2)) if front > 0.25 else -0.3 - 0.42 * (1 - abs(x))   # back: down to the nape
            if style == 'slick' and front > 0.25: fringe = 0.66 - 0.25 * x * x          # high, swept-back hairline (older men)
            if style == 'short' and front > 0.25: fringe = 0.55 + 0.02 * math.sin(x * 20)  # cropped soldier cut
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
            k = ha / (0.27 * hs)
            cw = sphere(f'{name}_cowlick', 1.0, (0.02 * hs, 0.03 * hs, hz + hc * 1.02), (0.05 * hs * k, 0.03 * hs * k, 0.035 * hs * k), m, parent, seg=16, rings=10)
            cw.rotation_euler = (0.5, 0.3, 0.6); objs.append(cw)
        if style == 'pigtails':
            for sx in (-1, 1):
                k = ha / (0.27 * hs); objs.append(sphere(f'{name}_pig{sx}', 1.0, (sx * ha * 1.08, 0.05 * hs * k, hz + 0.02 * hs * k), (0.06 * hs * k, 0.06 * hs * k, 0.09 * hs * k), m, parent, seg=16, rings=12))
        if style == 'long':
            objs.append(box(f'{name}_hairback', (ha * 2.0, 0.09 * hs * ha / (0.27 * hs), hc * 1.9), (0, hb * 0.55, hz - hc * 0.3), m, parent, bevel=0.04 * hs * ha / (0.27 * hs)))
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
    elif kind in ('mao', 'army', 'peaked'):
        # soft cloth cap with a short visor (mao), or a military peaked cap with a hard crown (army/peaked)
        col = {'mao': '#3c4632', 'army': '#4a5236', 'peaked': '#2f3a2a'}[kind]
        m = mat(f'{name}_cap', col, 0.85, bump=0.4); vis = mat(f'{name}_visor', '#121410', 0.4, spec=0.5)
        if kind == 'mao':
            sphere(f'{name}_cap', 1.0, (0, 0.005, hz + hc * 0.55), (ha * 1.1, hb * 1.12, hc * 0.5), m, parent, seg=40, rings=20)
            sphere(f'{name}_capstar', 1.0, (0, -hb * 1.02, hz + hc * 0.62), (0.012 * hs, 0.004 * hs, 0.012 * hs), emit(f'{name}_star', '#c41e1e', 1.5), parent, seg=10, rings=6)
        else:
            cyl(f'{name}_band', ha * 1.06, hc * 0.32, (0, 0, hz + hc * 0.62), m, parent, seg=48)
            top = cyl(f'{name}_crown', ha * 1.32, hc * 0.18, (0, 0.02 * hs, hz + hc * 0.86), m, parent, seg=48, r2=ha * 1.2)
            top.rotation_euler = (math.radians(-6), 0, 0)
            cyl(f'{name}_capband', ha * 1.075, hc * 0.1, (0, 0, hz + hc * 0.58), mat(f'{name}_capred', '#8a1a1a', 0.6), parent, seg=48)
            sphere(f'{name}_badge', 1.0, (0, -ha * 1.12, hz + hc * 0.78), (0.022 * hs, 0.006 * hs, 0.02 * hs), mat('goldbadge', '#c9a23a', 0.3, metal=0.9), parent, seg=12, rings=8)
        v = sphere(f'{name}_visor', 1.0, (0, -hb * 0.98, hz + hc * 0.5), (ha * 0.8, hb * 0.42, 0.008 * hs), vis, parent, seg=32, rings=12)
        v.rotation_euler = (math.radians(-12), 0, 0)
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
    m_skin = mat('mm_skin', '#8a9196', 0.45, bump=0.02, spec=0.35)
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
           color='#ffcf9a', holder=True, bounce=0.0):
    root = empty(name, loc, parent)
    wax = mat('wax', '#efe6d2', 0.45, bump=0.1, sss=0.3, spec=0.3)
    cyl(f'{name}_wax', r, h, (0, 0, h / 2), wax, root, seg=32)
    wick = mat('wick', '#1a120c', 0.9, bump=0)
    cyl(f'{name}_wick', 0.003, 0.018, (0, 0, h + 0.008), wick, root, seg=8)
    if holder:
        brass = mat('brass', '#8a6a3a', 0.35, metal=0.8, bump=0.05)
        cyl(f'{name}_dish', r * 2.1, 0.012, (0, 0, 0.006), brass, root, seg=40)
    out = dict(root=root)
    power *= CANDLE_K; bounce = max(bounce, 8.0) * THROW_K   # soft long-throw fill: the room glows amber around the flame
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
                bd = bpy.data.lights.new(f'{name}_B', 'POINT'); bd.energy = bounce; bd.color = srgb('#ffbf85'); bd.shadow_soft_size = 0.35
                linear_falloff(bd)
                # sits below the flame (towards the floor) so it fills the room without burning the face above
                bpy.context.view_layer.update()
                wz = root.matrix_world.translation.z
                bo = bpy.data.objects.new(f'{name}_B', bd); bo.location = (0, -0.05, h + 0.05 - min(0.4, max(0.0, wz - 0.15))); bo.parent = root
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


# ---- global light palette ("targeted colour"): interiors are warm practicals with deep falloff; cool light
# is only an accent (window glints, rims). Applied to every light helper so episodes inherit the look.
COOL_K = 0.45       # power factor for cool (blue) lights
COOL_TINT = '#4c7f86'   # cool lights are pulled toward this muted teal
COOL_MIX = 0.45
WARM_K = 1.2        # power factor for warm practicals (candles, lamps, bulbs)
CANDLE_K = 0.8      # candle flame (key) light factor
THROW_K = 9.0      # candle throw light factor (linear falloff light: fills the room around the flame)


def linear_falloff(ld):
    """Light decays ~1/d instead of 1/d^2: a practical that fills the room around it without burning
    whatever is right next to it (the refs' long candle throw)."""
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); ld.use_nodes = True
    nt = ld.node_tree; em = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission'][0]
    lf = nt.nodes.new('ShaderNodeLightFalloff'); lf.inputs['Strength'].default_value = 1.0
    nt.links.new(lf.outputs['Linear'], em.inputs['Strength'])
    return ld


RAW_LIGHTS = ('mm',)   # light-name prefixes that keep their colour/power (the monster stays cold-lit on purpose)


def _tone(color, power, name=''):
    c = srgb(color)
    if name.startswith(RAW_LIGHTS): return c, power
    if c[2] > c[0] * 1.6:
        t = srgb(COOL_TINT); c = tuple(a * (1 - COOL_MIX) + b * COOL_MIX for a, b in zip(c, t)); power *= COOL_K
    elif c[0] > c[2] * 1.2:
        power *= WARM_K
    return c, power


def point_light(name, loc, power=50, color='#ffd6a0', size=0.05, parent=None):
    col, power = _tone(color, power, name)
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = power; ld.color = col; ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def spot(name, loc, target, power=200, color='#ffffff', angle=40, blend=0.5, size=0.05):
    col, power = _tone(color, power, name)
    ld = bpy.data.lights.new(name, 'SPOT'); ld.energy = power; ld.color = col; ld.spot_size = math.radians(angle); ld.spot_blend = blend
    ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; bpy.context.scene.collection.objects.link(o)
    aim(o, target); return o


def area(name, loc, target, power=50, color='#a8c0ff', size=2.0):
    col, power = _tone(color, power, name)
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = col; ld.size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; bpy.context.scene.collection.objects.link(o)
    aim(o, target); return o


def aim(o, target):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ============================================================================ camera
DOF_K = 0.6   # global aperture factor: <1 = shallower depth of field (refs have strong background blur)


def camera(loc, target, lens=35, dof=None, fstop=2.8):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cd.sensor_width = 36 * 9 / 16; cd.clip_start = 0.01; cd.clip_end = 200
    o = bpy.data.objects.new('Cam', cd); bpy.context.scene.collection.objects.link(o)
    o.location = loc; aim(o, target); bpy.context.scene.camera = o
    if dof is not None:
        cd.dof.use_dof = True; cd.dof.focus_distance = dof if isinstance(dof, (int, float)) else (Vector(dof) - Vector(loc)).length
        cd.dof.aperture_fstop = fstop * DOF_K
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
    _ink_update()
    sc.render.use_overwrite = False          # resumable: frames already on disk are skipped
    bpy.ops.render.render(animation=True)


def still(path, frame=1):
    sc = bpy.context.scene; sc.frame_set(frame); sc.render.filepath = path
    _ink_update()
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
