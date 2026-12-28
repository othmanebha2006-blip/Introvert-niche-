import bpy,numpy as np,addon_utils,math
addon_utils.enable('cycles')
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable('cycles')
def mk(name,V,F,mat=None,smooth=True,attrs={},parent=None,loc=(0,0,0),rot=(0,0,0),scale=1):
    m=D.meshes.new(name);V=np.asarray(V,np.float32);F=np.asarray(F)
    m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel());k=F.shape[1]
    m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel().astype(np.int32));m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    for a,x in attrs.items():
        t=m.attributes.new(a,'FLOAT','POINT');t.data.foreach_set('value',np.asarray(x,np.float32))
    m.update(calc_edges=True);m.validate()
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if mat:m.materials.append(mat)
    return ob(name,m,parent,loc,rot,scale)
def ob(name,m,parent=None,loc=(0,0,0),rot=(0,0,0),scale=1):
    o=D.objects.new(name,m);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.scale=(scale,)*3 if np.isscalar(scale) else scale
    if parent:o.parent=parent
    return o
def npz(n,mat,sm=True,**k):
    d=np.load(f'm_{n}.npz');return mk(n,d['v'],d['f'],mat,sm,{a:d[a] for a in d.files if a not in'vf'},**k)
class N:
    """tiny node helper"""
    def __init__(s,name):
        s.m=D.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=s.t.nodes.get('Principled BSDF') or next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED');s.out=next(n for n in s.t.nodes if n.type=='OUTPUT_MATERIAL')
    def n(s,ty,**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        for a,b in k.items():
            if a=='i':
                for q,w in b.items():s.put(x.inputs[q],w)
            else:setattr(x,a,b)
        return x
    def put(s,sock,w):
        if hasattr(w,'links') or isinstance(w,bpy.types.NodeSocket):s.t.links.new(w,sock)
        else:sock.default_value=w
    def set(s,**k):
        for a,b in k.items():s.put(s.b.inputs[a.replace('_',' ')],b)
        return s
    def math(s,op,a,b=0.,clamp=False):return s.n('Math',operation=op,use_clamp=clamp,i={0:a,1:b}).outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode);s.put(x.inputs[0],f);s.put(x.inputs[6],a);s.put(x.inputs[7],b);return x.outputs[2]
    def noise(s,scale,detail=4,vec=None,rough=.55,dist=0.):
        x=s.n('TexNoise',i={'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist})
        if vec is not None:s.put(x.inputs['Vector'],vec)
        return x.outputs[0]
    def ramp(s,f,pts):
        x=s.n('ValToRGB');e=x.color_ramp.elements
        while len(e)<len(pts):e.new(.5)
        for q,(p,c) in zip(e,pts):q.position=p;q.color=(*c,1) if len(c)==3 else c
        s.put(x.inputs[0],f);return x.outputs[0]
    def obj(s,scale=(1,1,1),kind='Object',loc=(0,0,0)):
        t=s.n('TexCoord').outputs[kind];m=s.n('Mapping',i={'Vector':t,'Scale':scale,'Location':loc});return m.outputs[0]
    def attr(s,n):return s.n('Attribute',attribute_name=n).outputs['Fac']
    def bump(s,h,st=.3,d=.002):s.put(s.b.inputs['Normal'],s.n('Bump',i={'Strength':st,'Distance':d,'Height':h}).outputs[0]);return s
    def step(s,x,a,b):return s.n('MapRange',i={0:x,1:a,2:b,3:0.,4:1.},clamp=True).outputs[0]
def rgb(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c)
def C(h):return(*rgb(h),1)
def flat(name,h,rough=.6,metal=0.,**k):return N(name).set(Base_Color=C(h),Roughness=rough,Metallic=metal,**k).m
def light(kind,name,loc,energy,color='#ffffff',size=1.,target=None,spot=None,blend=.5,size_y=None):
    l=D.lights.new(name,kind);l.energy=energy;l.color=rgb(color)
    if kind=='AREA':l.shape='RECTANGLE';l.size=size;l.size_y=size_y or size
    else:l.shadow_soft_size=size
    if spot:l.spot_size=math.radians(spot);l.spot_blend=blend
    o=ob(name,l,loc=loc)
    if target is not None:
        from mathutils import Vector;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cube(name,lo,hi,mat,bevel=0.):
    lo,hi=np.array(lo,float),np.array(hi,float);V=np.array([[x,y,z] for x in(0,1) for y in(0,1) for z in(0,1)])*(hi-lo)-(hi-lo)/2
    o=mk(name,V,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],mat,False,loc=(lo+hi)/2)
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=3;o.data.polygons.foreach_set('use_smooth',np.ones(6,bool));o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def setup(w=576,h=1024,samples=24,look='AgX - Medium High Contrast'):
    s=bpy.context.scene;s.render.engine='CYCLES';s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;c=s.cycles;c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True
    try:c.denoiser='OPENIMAGEDENOISE'
    except Exception:pass
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=2;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False
    s.render.fps=30;s.view_settings.view_transform='AgX'
    try:s.view_settings.look=look
    except Exception as e:print(e)
    return s
