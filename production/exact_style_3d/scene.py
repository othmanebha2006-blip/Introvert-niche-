from bl import *
import json,sys
from mathutils import Matrix,Vector
S='/tmp/claude-0/s/273458668098/scratchpad/';z=np.load(S+'an/cams.npz');R,CC,Fo=z['R'],z['C'],float(z['F']);H=json.load(open(S+'an/hall.json'))['s']
FT='/home/user/Introvert-niche-/production/ancient_opinions/fonts/'
z6=np.load(S+'b/cams60.npz');R6,C6=z6['R'],z6['C'];R,CC=R6[::2],C6[::2]
reset();s=setup();s.frame_start=0;s.frame_end=449
def ray(f,x,y):   # f = file number
    return CC[f-1],R[f-1].T@np.array([(x-288)/Fo,(y-512)/Fo,1.])
def key(o,path,f,val,i=-1):
    if i>=0:getattr(o,path)[i]=val
    else:setattr(o,path,val)
    o.keyframe_insert(path,frame=f,index=i) if i>=0 else o.keyframe_insert(path,frame=f)
def fcs(o):
    a=o.animation_data.action
    try:return list(a.fcurves)
    except AttributeError:return [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
def interp(o,k='LINEAR'):
    for c in fcs(o):
        for p in c.keyframe_points:p.interpolation=k
# ---------------------------------------------------------------- materials
def stone(name,c1,c2,streak=(1.2,1.2,9),pits=True,rough=.62):
    m=N(name);p=m.obj(kind='Generated') if 0 else m.n('NewGeometry').outputs['Position'];q=m.n('Mapping',i={'Vector':p,'Scale':streak}).outputs[0]
    a=m.noise(2.2,6,q,.6,.6);b=m.noise(9,5,q,.6);col=m.ramp(m.math('ADD',m.math('MULTIPLY',a,.65),m.math('MULTIPLY',b,.35)),[(.32,rgb(c1)),(.62,rgb(c2))]);h=b
    if pits:
        q2=m.n('Mapping',i={'Vector':p,'Scale':(16,16,42)}).outputs[0];v=m.n('TexVoronoi',i={'Vector':q2,'Scale':1.3,'Randomness':1.}).outputs[0];g=m.noise(3,2,p);pit=m.math('MULTIPLY',m.step(v,.17,.07),m.step(g,.52,.60));col=m.mix(pit,col,C('#3a2c1c'));h=m.math('SUBTRACT',b,m.math('MULTIPLY',pit,1.5))
    ao=m.n('AmbientOcclusion',samples=4,i={'Distance':.03}).outputs['AO'];col=m.mix(m.step(ao,.25,.85),C('#4a3a26'),col)
    return m.set(Base_Color=col,Roughness=rough).bump(h,.35,.004).m
TR=stone('trav','#9d917a','#d3c9b2');TRd=stone('travb','#7f745f','#b4a88f')
def gold(name,c='#dcb458',rough=.27,b=.12,sc=60):
    m=N(name);return m.set(Base_Color=C(c),Metallic=1.,Roughness=rough).bump(m.noise(sc,3),b,.002).m
GO=gold('gold');GOd=gold('goldd','#a8762a',.35)
def tile():
    m=N('tile');p=m.obj();x=m.n('SeparateXYZ',i={0:p}).outputs
    A=[m.math('ABSOLUTE',c) for c in x]          # middle of the three = distance to nearest edge on a face
    mx=m.math('MAXIMUM',A[0],m.math('MAXIMUM',A[1],A[2]));mn=m.math('MINIMUM',A[0],m.math('MINIMUM',A[1],A[2]));md=m.math('SUBTRACT',m.math('SUBTRACT',m.math('ADD',A[0],m.math('ADD',A[1],A[2])),mx),mn)
    r=m.n('ObjectInfo').outputs['Random'];pv=m.n('VectorMath',operation='ADD',i={0:p,1:m.n('CombineXYZ',i={0:m.math('MULTIPLY',r,31.),1:m.math('MULTIPLY',r,17.),2:r}).outputs[0]}).outputs[0]
    n1=m.noise(9,6,pv,.7);n2=m.noise(34,5,pv,.75);n3=m.noise(4,3,pv)
    e=m.math('ADD',md,m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),.022));rim=m.step(e,.1185,.1225)
    wear=m.math('MULTIPLY',m.step(m.math('ADD',n2,m.math('MULTIPLY',m.step(md,.06,.125),.13)),.655,.70),m.step(n1,.42,.55));k=m.math('MAXIMUM',rim,wear)
    navy=m.ramp(m.math('ADD',m.math('MULTIPLY',n3,.6),m.math('MULTIPLY',n1,.4)),[(.35,rgb('#10204a')),(.65,rgb('#28438a'))]);cr=m.ramp(n1,[(.3,rgb('#8f7a58')),(.7,rgb('#cbb48c'))])
    return m.set(Base_Color=m.mix(k,navy,cr),Roughness=m.n('MapRange',i={0:k,3:.42,4:.75}).outputs[0]).bump(m.math('ADD',m.math('MULTIPLY',rim,1.),m.math('MULTIPLY',n2,.35)),.5,.004).m
TI=tile()
def cloth(name,c1,c2,rough=.72,trim=None,w=.02,sheen=.12,tc='#c9973c',pattern=False,weave=700):
    m=N(name);g=m.noise(5,3,m.obj());col=m.mix(g,C(c1),C(c2));met=0.;ro=rough
    if trim:
        a=m.attr(trim);k=m.math('MULTIPLY',m.step(a,-.0004,.0004),m.step(a,w+.0004,w-.0004));tr=C(tc)
        if pattern:
            q=m.noise(260,1,m.obj());ed=m.math('MAXIMUM',m.step(a,.004,.0032),m.step(a,w-.004,w-.0032));tr=m.mix(m.math('MAXIMUM',ed,m.step(q,.53,.56)),C('#4a1c22'),C(tc))
        col=m.mix(k,col,tr);met=m.math('MULTIPLY',k,.75);ro=m.n('MapRange',i={0:k,3:rough,4:.34}).outputs[0]
    m.set(Base_Color=col,Roughness=ro,Metallic=met,Sheen_Weight=sheen,Sheen_Roughness=.45)
    return m.bump(m.math('ADD',m.noise(weave,2,m.obj()),m.math('MULTIPLY',m.noise(38,3,m.n('Mapping',i={'Vector':m.obj(),'Scale':(1,1,.25)}).outputs[0]),.9)),.16,.0012).m
def gloss(name,c,rough=.22,coat=.4,sss=0.):
    m=N(name);m.set(Base_Color=C(c),Roughness=rough,Coat_Weight=coat,Coat_Roughness=.12)
    if sss:m.set(Subsurface_Weight=sss,Subsurface_Radius=(.02,.012,.008),Subsurface_Scale=1.)
    return m.m
# ---------------------------------------------------------------- board wall
W=[];Hl=[]                                       # objects of the board set / of the hall
def reg(l,*o):l.extend(o);return o[0]
def box(l,a,b,m=TR,bv=.004):return reg(l,cube('box',a,b,m,bv))
box(W,(-.80,.02,-.36),(.80,.30,.34),flat('blk','#050506',.9),0)         # dark recess
for sx in(-1,1):
    box(W,(sx*.795-.027,-.165,-.37),(sx*.795+.027,.12,.335),TR,.006)
    for k,(a,b) in enumerate([(-.45,-.145),(-.14,.10),(.105,.335)]):box(W,(min(sx*.825,sx*1.9),-.06,a),(max(sx*.825,sx*1.9),.25,b),TR,.006)
box(W,(-1.9,-.07,.33),(1.9,.3,.41),TR);box(W,(-1.9,-.125,.41),(1.9,.3,.495),TR,.006);box(W,(-1.9,-.09,.495),(1.9,.3,.585),TRd);box(W,(-1.9,-.235,.585),(1.9,.3,.668),TR,.014);box(W,(-1.9,-.215,.565),(1.9,.3,.587),TR,.006)
for i in range(48):
    x=-1.87+i*.079;box(W,(x,-.165,.502),(x+.046,-.05,.562),TR,.003)
box(W,(-.83,-.175,-.405),(.83,.25,-.362),TR,.008);box(W,(-.87,-.205,-.452),(.87,.25,-.405),TR,.010)
box(W,(-1.9,-.02,-.50),(-.80,.25,-.45),TRd,.006);box(W,(.80,-.02,-.50),(1.9,.25,-.45),TRd,.006)
for sx in(-1,1):box(W,(min(sx*.90,sx*1.05),.06,-2.4),(max(sx*.90,sx*1.05),.25,-.5),TRd,.01)
# top of the wall as seen from above (dark slabs), then the lower ledge behind it
def oldstone(name,c1,c2,edge):
    m=N(name);p=m.n('NewGeometry').outputs['Position'];M=lambda op,*x,**k:m.math(op,*x,**k)
    big=m.noise(3.2,6,p,.65,.8);fine=m.noise(38,6,p,.7);str_=m.noise(11,5,m.n('Mapping',i={'Vector':p,'Scale':(5,.7,1),'Rotation':(0,0,.5)}).outputs[0],.65)
    col=m.ramp(M('ADD',M('MULTIPLY',big,.45),M('ADD',M('MULTIPLY',fine,.3),M('MULTIPLY',str_,.25))),[(.36,rgb(c1)),(.5,rgb(c2)),(.66,rgb(edge))])
    w=m.n('VectorMath',operation='ADD',i={0:p,1:m.n('VectorMath',operation='SCALE',i={0:m.n('TexNoise',i={'Vector':p,'Scale':5.,'Detail':4.}).outputs[1],'Scale':.22}).outputs[0]}).outputs[0]
    d=m.n('TexVoronoi',feature='DISTANCE_TO_EDGE',i={'Vector':w,'Scale':2.1}).outputs['Distance'];cr=M('MULTIPLY',M('SUBTRACT',1.,m.step(d,.004,.014)),m.step(big,.44,.52))
    col=m.mix(cr,col,C('#05050a'));h=M('SUBTRACT',M('ADD',M('MULTIPLY',fine,.7),str_),M('MULTIPLY',cr,1.2))
    return m.set(Base_Color=col,Roughness=.68).bump(h,.55,.006).m
DK=oldstone('dks','#0b0c14','#22232f','#4b4a55');gl=flat('seam','#a08a5c',.6)
for i,x in enumerate(np.arange(-3,3.6,.82)):box(W,(x+.004,-.02,.60),(x+.812,1.07,.671),DK,.006)
box(W,(-3,.0,-.30),(3,1.06,.60),DK,0);box(W,(-3,.45,-2.3),(3,1.06,-.30),DK,0);box(W,(-1.9,-.24,.60),(1.9,-.02,.67),TRd,.01)
for sx in(-1,1):box(W,(min(sx*1.05,sx*3),.0,-2.4),(max(sx*1.05,sx*3),.4,-.45),DK,0)
BL=oldstone('blueslab','#121830','#202a48','#3a466a');reg(Hl,cube('ledge',(.42,1.22,-2.34),(3.0,2.62,-.28),BL,.02))
def ellm(c,r,n=18,k=12):
    u=np.linspace(0,2*np.pi,n,False);w=np.linspace(0,np.pi,k+1);V=np.array([[c[0]+r[0]*np.sin(b)*np.cos(a),c[1]+r[1]*np.sin(b)*np.sin(a),c[2]+r[2]*np.cos(b)] for b in w for a in u]);F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(k) for j in range(n)];return V,np.array(F)
def join(L):
    o=0;V=[];F=[]
    for a,b in L:V.append(a);F.append(b+o);o+=len(a)
    return np.concatenate(V),np.concatenate(F)
def tube(P,r,n=8,closed=False):
    P=np.array(P,float);T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0);T/=np.linalg.norm(T,axis=1)[:,None];up=np.array([0,0,1.]) if abs(T[:,2]).mean()<.9 else np.array([1.,0,0]);A=np.cross(T,up);A/=np.linalg.norm(A,axis=1)[:,None]+1e-9;B=np.cross(T,A);r=np.broadcast_to(r,len(P))
    u=np.linspace(0,2*np.pi,n,False);V=(P[:,None]+r[:,None,None]*(np.cos(u)[None,:,None]*A[:,None]+np.sin(u)[None,:,None]*B[:,None])).reshape(-1,3);m=len(P);q=m if closed else m-1
    return V,np.array([[i*n+j,((i+1)%m)*n+j,((i+1)%m)*n+(j+1)%n,i*n+(j+1)%n] for i in range(q) for j in range(n)])
egg=[ellm((0,0,0),(.0205,.016,.027))]
a=np.linspace(math.radians(140),math.radians(400),20);egg.append(tube(np.c_[.0285*np.cos(a),-.004*np.ones(20),.0345*np.sin(a)],.0042,8));egg.append(tube([(.033,-.006,.036),(.033,-.01,0),(.033,-.004,-.036)],[.004,.0032,.0008],6));egg.append(ellm((.033,-.008,.03),(.007,.007,.011),10,6))
V,F=join(egg);me=mk('egg',V,F,TR,loc=(-1.9,-.082,.368));reg(W,me)
for i in range(1,58):reg(W,ob('egg',me.data,loc=(-1.9+i*.066,-.082,.368)))
bd=join([ellm((-.012,0,0),(.0125,.0125,.0125),12,8),ellm((.0065,0,0),(.0028,.0115,.0115),12,6),ellm((.0135,0,0),(.0028,.0115,.0115),12,6)]);me=mk('bead',*bd,TR,loc=(-.755,-.150,-.347));reg(W,me)
for i in range(1,46):reg(W,ob('bead',me.data,loc=(-.755+i*.0337,-.150,-.347)))
box(W,(-.79,-.145,-.364),(.79,.05,-.335),TRd,0)
# rosette
def petal(L,w,h,z0,n=26,m=18):
    V=[];
    for i in range(n+1):
        for j in range(m+1):
            t=i/n;q=j/m*2-1;wd=w*(.30+.70*np.sin(np.pi*min(1,t*.62+.0))**1.1)*np.sqrt(max(0,1-max(0,(t-.70)/.30)**2.2));x=q*wd;hh=h*(1-q**2)**.5*(.35+.65*np.sin(np.pi*min(1,.12+t*.80)))-.0042*np.abs(np.cos(q*7.))**.6*(1-t*.3)+z0-.006*t**3+.0016*np.sin(9*q+3)*t
            V.append((x,-hh,.016+t*(L-.016)))
    return np.array(V),np.array([[i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j] for i in range(n) for j in range(m)])
def ry(V,a):
    c,q=np.cos(a),np.sin(a);return np.c_[V[:,0]*c+V[:,2]*q,V[:,1],-V[:,0]*q+V[:,2]*c]
P=petal(.108,.0305,.024,.0);ros=[(ry(P[0],i*np.pi/4),P[1]) for i in range(8)];P=petal(.064,.0165,.017,.014);ros+=[(ry(P[0],(i+.5)*np.pi/4),P[1]) for i in range(8)]
RO=stone('ros','#c0b496','#e6dcc2',(6,6,6),False,.7);ROm=mk('ros',*join(ros),RO,loc=(0,0,-400)).data
cb=[ellm((0,-.036,0),(.0085,.0085,.0085),14,8)]+[ellm((.0145*np.cos(a),-.031,.0145*np.sin(a)),(.0052,.0052,.0052),10,6) for a in np.linspace(0,6.283,9)[:-1]];CBm=mk('cb',*join(cb),GO,loc=(0,0,-400)).data
fnt=D.fonts.load(FT+'Cinzel-Bold.ttf') if __import__('os').path.exists(FT+'Cinzel-Bold.ttf') else None
if fnt is None:
    import glob;from fontTools.ttLib import TTFont;from fontTools.varLib.instancer import instantiateVariableFont as iv,OverlapMode
    f=iv(TTFont(glob.glob(FT+'Cinzel*')[0]),{'wght':700},overlap=OverlapMode.REMOVE);f.save(S+'b/cz.ttf');fnt=D.fonts.load(S+'b/cz.ttf')
m=N('lett');LG=m.set(Base_Color=C('#dcb65c'),Metallic=.72,Roughness=.48).bump(m.noise(45,3),.12,.002).m
def letter(ch):
    c=D.curves.new('L','FONT');c.body=ch;c.font=fnt;c.size=.335;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.0085;c.bevel_depth=.0045;c.bevel_resolution=2;c.materials.append(LG);return c
W1,W2='SEPTENTRIO','SEVENOXEN*'
cubes=[]
CUB=cube('cube',(-.135,-.135,-.135),(.135,.135,.135),TI,.008).data;D.objects.remove(D.objects['cube'])
for i in range(10):
    c=ob(f'cube{i}',CUB,loc=((i%5-2)*.30,0,.15 if i<5 else -.15));b=c.modifiers.new('b','BEVEL');b.width=.007;b.segments=2;cubes.append(c);reg(W,c)
    for k,ch in enumerate(['*',W1[i],W2[i]]):
        e=ob('piv',None,parent=c,rot=(-k*math.pi/2,0,0));e.hide_render=True
        if ch=='*':
            for d in(ROm,CBm):reg(W,ob('r',d,parent=e,loc=(0,-.133,0)))
        else:
            L=ob('L',letter(ch),parent=e,loc=(0,-.143,0),rot=(math.pi/2,0,0));reg(W,L)
    t1=115+i*3;c.rotation_euler=(0,0,0)
    # half-turns, start fast and settle with a tiny over-shoot like the original
    def roll(t,a0,a1,d=7):
        for q in np.arange(0,d+3,.5):
            u=min(1,q/d);e=1-(1-u)**2.2;ov=.05*math.sin(math.pi*max(0,(q-d+1.5)/3.5)) if q>d-2 else 0;c.rotation_euler=(a0+(a1-a0)*(e+ov),0,0);c.keyframe_insert('rotation_euler',frame=t+q)
        c.rotation_euler=(a1,0,0);c.keyframe_insert('rotation_euler',frame=t+d+3)
    c.keyframe_insert('rotation_euler',frame=0);roll(t1,0,math.pi/2);roll((187 if i<5 else 199)+(i%5),math.pi/2,math.pi);interp(c)
for o in list(W):
    if o.parent is None:o.location.y+=.133
for o in W:
    if o.type=='MESH' and o.data.materials and o.data.materials[0]==DK:
        z0=o.location.z
        for f,v in((0,0),(299,0),(302,-.13),(304,-.21),(306,-.27),(308,-.48),(311,-1.0)):key(o,'location',f,z0+v,2)
# ---------------------------------------------------------------- curtain, counter
nx,nz=900,24;X=np.linspace(-1.25,1.25,nx);r=np.random.default_rng(3);ph=r.uniform(0,6.28,6)
yy=.010*np.sin(46*X+1.3*np.sin(7*X+ph[0]))+.006*np.sin(81*X+2*np.sin(5*X+ph[1]))+.012*np.sin(17*X+ph[2])
Zc=np.linspace(-2.35,-.40,nz);V=np.array([[x,.33+y,zz] for zz in Zc for x,y in zip(X,yy)]);F=np.array([[i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j] for i in range(nz-1) for j in range(nx-1)])
m=N('curt');p=m.n('NewGeometry').outputs['Position'];x=m.n('SeparateXYZ',i={0:p}).outputs[0];ax=m.math('ABSOLUTE',m.math('SUBTRACT',x,-.03));q=m.n('Mapping',i={'Vector':p,'Scale':(60,1,.6)}).outputs[0]
col=m.mix(m.math('MULTIPLY',m.noise(1,3,q),.5),m.ramp(m.math('DIVIDE',ax,1.),[(.0,rgb('#d8ad58')),(.22,rgb('#c08c3c')),(.5,rgb('#8f4c20')),(.8,rgb('#561c10'))]),C('#7a3413'))
reg(W,mk('curt',V,F,m.set(Base_Color=col,Roughness=.7,Sheen_Weight=.1).m))
m=N('wood');p=m.n('NewGeometry').outputs['Position'];q=m.n('Mapping',i={'Vector':p,'Scale':(2,2,9)}).outputs[0];WD=m.set(Base_Color=m.mix(m.noise(4,6,q),C('#2c0c12'),C('#541a24')),Roughness=.55,Specular_IOR_Level=.25).m
WT=N('woodt').set(Base_Color=C('#2a1112'),Roughness=.22,Coat_Weight=.5,Coat_Roughness=.08).m
box(W,(-1.9,-1.36,-1.290),(1.9,-1.23,-1.268),WT,.008);box(W,(-1.9,-1.335,-1.315),(1.9,-1.24,-1.290),WD,.006);reg(W,cube('gl',(-1.9,-1.332,-1.330),(1.9,-1.24,-1.320),GOd,.002));box(W,(-1.9,-1.300,-2.34),(1.9,-1.24,-1.330),WD,0)
for a,b in[(-1.2,-.70),(-.60,-.135),(-.035,.62),(.72,1.3)]:   # raised frames of the panels
    zt,zb=-1.505,-2.2
    for A,B in[((a,zt-.02),(b,zt)),((a,zb),(b,zb+.02)),((a,zb),(a+.02,zt)),((b-.02,zb),(b,zt))]:box(W,(A[0],-1.313,A[1]),(B[0],-1.295,B[1]),WD,.006)
# ---------------------------------------------------------------- two hosts behind the counter
ZF=-.622-1.752
PIV=(0,.015,1.45)
def headat(mat,par):
    o=npz('head',mat,parent=par,loc=PIV);n=len(o.data.vertices);a=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3)-np.array(PIV,np.float32);o.data.vertices.foreach_set('co',a.ravel());o.data.update();return o
def host(nm,x,y):
    e=ob(nm,None,loc=(x,y,ZF));W.append(e);return e
emp=host('emp',-.362,-.85);nor=host('nor',.316,-.80)
MAR=gloss('marble','#d8cfbf',.42,.12,.15)
hE=reg(W,headat(MAR,emp));reg(W,npz('tunE',cloth('purA','#521a72','#622488',trim='trim',w=.022,pattern=True),parent=emp),npz('emph',MAR,parent=emp),npz('toga',cloth('purT','#33104f','#47186a',trim='trim',w=.027,pattern=True,sheen=.10),parent=emp))
a=np.linspace(0,2*np.pi,60,False);nk=np.c_[.072*np.cos(a),.02+.070*np.sin(a),1.462+.018*np.sin(a)-0*a];TRIM=cloth('trimm','#7a4a22','#c9973c',.4,sheen=0);
def ringband(par,rad,zc,tilt,w,mat,y0=.02):
    V=np.array([[rad*np.cos(t)*(1+q*w*7),y0+rad*.98*np.sin(t)*(1+q*w*7),zc+tilt*np.sin(t)-q*w*.8+.004*(1-(2*q-1)**2)] for t in a for q in np.linspace(0,1,6)]);F=np.array([[i*6+j,i*6+j+1,((i+1)%60)*6+j+1,((i+1)%60)*6+j] for i in range(60) for j in range(5)]);o=mk('band',V,F,mat,parent=par);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.006;q.offset=0;W.append(o)
TR2=flat('brownband','#3c1a14',.6);ringband(emp,.088,1.494,.008,.034,TR2,.004)
u=np.linspace(0,2*np.pi,360,False)
def loop(rad,zc,ph,am,n_,r_):
    k=n_*u+ph;rr=rad+.0016*np.cos(2*k);return tube(np.c_[rr*np.cos(u),.004+rr*.98*np.sin(u),zc+.008*np.sin(u)+am*np.sin(k)],r_,7,True)
reg(W,mk('braid',*join([loop(.1015,1.478,p_,.0072,26,.0030) for p_ in(0,2.09,4.19)]+[loop(.0935,1.4925,0,0,1,.0026),loop(.1085,1.4635,0,0,1,.0026)]),GO,parent=emp))
# laurel
t=np.linspace(0,1,8);lf=[]
for u in t:
    w=.0125*np.sin(np.pi*(.06+.94*u)**.8)
    for q in(-1,0,1):lf.append((q*w,.004*(1-q*q)-.006*u*u,u*.046))
LV=np.array(lf);LF=np.array([[i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j] for i in range(7) for j in(0,1)]);r=np.random.default_rng(5);L=[]
for sd in(-1,1):
    for k in range(30):
        an=math.radians(-84+k*6.2);row=(k%3-1)
        th=sd*(an+math.pi/2);n=np.array([np.sin(th),-np.cos(th),0]);tg=np.array([np.cos(th),np.sin(th),0])*(-sd) ;tg=-tg*(1 if True else 0)
        c=np.array([0,.012,1.700+.006*(1-np.cos(th))-.012*abs(np.sin(th))])+n*np.array([.083,.103,0]);d=tg*(-1)*(.75)+np.array([0,0,.55*row+r.uniform(-.2,.2)])+n*r.uniform(.12,.42);d/=np.linalg.norm(d);bn=np.cross(d,n);bn/=np.linalg.norm(bn);no=np.cross(bn,d)
        L.append((c+LV[:,:1]*bn+LV[:,1:2]*no+LV[:,2:]*d,LF))
    L+= [ellm(tuple(np.array([0,.012,1.70])+np.array([.090*np.sin(sd*q),-.109*np.cos(sd*q),r.uniform(-.012,.012)])),(.0052,)*3,8,6) for q in np.linspace(.1,1.6,7)]
u=np.linspace(0,2*np.pi,50,False);L.append(tube(np.c_[.081*np.sin(u),.012-.101*np.cos(u),1.700-.012*abs(np.sin(u))],.004,6,True))
lau=mk('laurel',*join(L),GO,parent=hE,loc=tuple(-np.array(PIV)));lau.modifiers.new('s','SOLIDIFY').thickness=.0012;W.append(lau)
# raised right hand of the emperor (palm up on "but that wasn't...")
em=ob('elbow',None,parent=emp,loc=(-.330,-.13,1.185));W.append(em);fa=reg(W,npz('empa',MAR,parent=em))
for f,v in[(0,1.45),(205,1.45),(214,.55),(220,-.07),(224,.0),(250,.03),(300,.0)]:key(em,'rotation_euler',f,(0,v,-.25+.25*(1-min(1,abs(v)/1.45))))
# the northerner
PALE=gloss('pale','#e3e6ea',.13,.9);hN=reg(W,headat(PALE,nor));reg(W,npz('tunN',cloth('wool','#b9b7a6','#d6d3c2',trim='trim',w=.022,sheen=.12),parent=nor),npz('arms',PALE,parent=nor))
u=np.linspace(math.radians(-62),math.radians(242),80);T=np.c_[.079*np.cos(u),.02-.080*np.sin(u),1.478-.040*np.clip(np.sin(u),-1,1)];wire=[tube(T+.0062*np.c_[np.cos(u*22+k)*np.cos(u),-np.cos(u*22+k)*np.sin(u),np.sin(u*22+k)],.0068,8) for k in(0,2.09,4.19)]+[ellm(tuple(T[i]),(.0155,)*3) for i in(0,-1)]
sys.path.insert(0,'.');import figs
def onto(az,el):
    d=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],-1);o=np.array([0,.012,1.325]);lo=np.zeros(len(az));hi=np.full(len(az),.42)
    for _ in range(18):
        md_=(lo+hi)/2;ins=figs.tunic(o+d*md_[:,None],nc=.03)<0;lo=np.where(ins,md_,lo);hi=np.where(ins,hi,md_)
    return o+d*lo[:,None],d
r=np.random.default_rng(8);nh=15000;th=r.uniform(0,2*np.pi,nh);q=r.uniform(0,1,nh)**.85
elo=lambda th:np.radians(20+16*np.abs(np.cos(th))**1.5-10*np.clip(-np.sin(th),0,1)**3);ehi=np.radians(66)
B,dn=onto(th,ehi+(elo(th)-ehi)*q)
O=dn*.75+np.c_[np.zeros(nh),np.zeros(nh),-.95*np.ones(nh)]+r.normal(size=(nh,3))*.30;O/=np.linalg.norm(O,axis=1)[:,None];B=B+dn*.006;ln=r.uniform(.018,.040,nh)[:,None];sd=np.cross(O,r.normal(size=(nh,3)));sd/=np.linalg.norm(sd,axis=1)[:,None];wd=.00125
s2=np.cross(O,sd);md=B+O*ln*.5+np.array([0,0,.003]);tp=B+O*ln+np.array([0,0,-.004]);V=np.stack([B+sd*wd,B-sd*wd*.5+s2*wd*.86,B-sd*wd*.5-s2*wd*.86,md+sd*wd*.8,md-sd*wd*.4+s2*wd*.7,md-sd*wd*.4-s2*wd*.7,tp],1).reshape(-1,3)
F=np.concatenate([np.stack([np.arange(nh)*7+i for i in t],1) for t in[(0,1,4),(0,4,3),(1,2,5),(1,5,4),(2,0,3),(2,3,5),(3,4,6),(4,5,6),(5,3,6)]])
m=N('fur');at=m.attr('tone');FUR=m.set(Base_Color=m.ramp(at,[(0,rgb('#2a1b10')),(.55,rgb('#5b3d22')),(1,rgb('#a98457'))]),Roughness=.55,Sheen_Weight=.3).m
tone=np.repeat(np.clip(r.normal(.42,.2,nh),0,1),7)+np.tile([0,0,0,.1,.1,.1,.28],nh);reg(W,mk('fur',V,F,FUR,attrs={'tone':np.clip(tone,0,1)},parent=nor))
uu=np.linspace(0,2*np.pi,64,False);K_=np.linspace(0,1,10);A_=np.tile(uu,10);Q_=np.repeat(K_,64);und,dd_=onto(A_,ehi+(elo(A_)-ehi)*Q_);und=und+dd_*(.012*np.sin(np.pi*np.clip(Q_*.9+.05,0,1)))[:,None];uf=np.array([[i*64+j,i*64+(j+1)%64,(i+1)*64+(j+1)%64,(i+1)*64+j] for i in range(9) for j in range(64)]);reg(W,mk('und',und,uf,flat('fu','#2e1f13',.9),parent=nor))
reg(W,mk('torc',*join(wire),GO,parent=nor))
# head acting read off the original
def yaw(o,K,pitch={}):
    for f,v in K:key(o,'rotation_euler',f,(math.radians(pitch.get(f,0)),0,math.radians(v)))
yaw(hN,[(0,0),(48,0),(76,-46),(148,-46),(162,-4),(228,-4),(246,-42),(300,-42)],{76:3,148:3});yaw(hE,[(0,0),(60,2),(120,-3),(200,0),(240,6),(300,6)])
# ---------------------------------------------------------------- the hall
zf,yw,xr,xl,zt,zb,xc,yc,dy=[H[k] for k in('zf','yw','xr','xl','zt','zb','xc','yc','dy')];ZC=3.95
m=N('navy');p=m.n('NewGeometry').outputs['Position'];NV=m.set(Base_Color=m.mix(m.noise(1.2,5,p),C('#222a4c'),C('#2f3a63')),Roughness=.75,Emission_Color=C('#26305a'),Emission_Strength=.10).m
m=N('floor');p=m.n('NewGeometry').outputs['Position'];br=m.n('TexBrick',offset=0.,i={'Vector':p,'Color1':C('#1d2440'),'Color2':C('#252d4c'),'Mortar':C('#0b0e1a'),'Scale':1.,'Mortar Size':.006,'Brick Width':.95,'Row Height':.95});FLm=m.set(Base_Color=m.mix(.35,br.outputs[0],m.mix(m.noise(1.4,6,p),C('#161c34'),C('#333c60'))),Roughness=.30).m
reg(Hl,cube('floor',(-9,1.1,zf-.2),(9,17,zf-.012),FLm))
fr=.17
for a,b in[((-9,yw,zf-.1),(xl,yw+.3,ZC)),((xr,yw,zf-.1),(9,yw+.3,ZC)),((xl,yw,zf-.1),(xr,yw+.3,zb)),((xl,yw,zt),(xr,yw+.3,ZC)),((7.0,0,zf-.1),(7.3,yw,ZC)),((-7.8,0,zf-.1),(-7.5,yw,ZC))]:reg(Hl,cube('wall',a,b,NV))
FRm=flat('frame','#6f7898',.5)
for a,b in[((xl-fr,yw-.12,zt),(xr+fr,yw+.05,zt+fr)),((xl-fr,yw-.12,zb-fr*.6),(xr+fr,yw+.05,zb)),((xl-fr,yw-.12,zb),(xl,yw+.05,zt)),((xr,yw-.12,zb),(xr+fr,yw+.05,zt))]:reg(Hl,cube('fr',a,b,FRm,.02))
reg(Hl,cube('fg',(xl-fr,yw-.135,zt+.10),(xr+fr,yw-.12,zt+.115),GO))
reg(Hl,cube('ceil',(-9,-.5,ZC),(9,17,ZC+.1),flat('ce','#0a0f26',.8)));BM=flat('beam','#1c2650',.7)
gx,gy=1.20,1.62
for i in range(-7,8):reg(Hl,cube('b',(i*gx+.46,-.5,ZC-.20),(i*gx+.66,17,ZC),BM,.01))
for j in range(0,14):reg(Hl,cube('b',(-9,j*gy-.1,ZC-.17),(9,j*gy+.1,ZC),BM,.01))
st=[];
for k in range(16):
    a=k*np.pi/8;q=.15 if k%4==0 else(.105 if k%2==0 else .042);st.append((q*np.cos(a),q*np.sin(a),0))
V=np.array(st+[(0,0,-.03)]);F=np.array([[k,(k+1)%16,16] for k in range(16)]);sm=mk('star',V,F,N('star').set(Base_Color=C('#d8b060'),Metallic=.6,Roughness=.4,Emission_Color=C('#ffe2a0'),Emission_Strength=.45).m,False,loc=(0,0,-400)).data
for i in range(-7,8):
    for j in range(0,13):reg(Hl,ob('star',sm,loc=(i*gx-.005,j*gy+.65,ZC-.03),rot=(0,0,0)))
m=N('colm');p=m.n('NewGeometry').outputs['Position'];CM=m.set(Base_Color=m.mix(m.noise(1.5,6,p,.6,1.),C('#737a9c'),C('#979db8')),Roughness=.5).m
nf=20;a=np.linspace(0,2*np.pi,nf*8,False);fl=lambda rr:rr-.022*np.abs(np.sin(a*nf/2))**.7
ztc=H['zr']+.02;zz=np.linspace(zf+.26,ztc,14);prof=[(np.interp(q,[zz[0],zz[-1]],[.335,.285])) for q in zz];V=np.array([[fl(r_)[k]*np.cos(a[k]),fl(r_)[k]*np.sin(a[k]),q] for q,r_ in zip(zz,prof) for k in range(len(a))]);n=len(a);F=np.array([[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(13) for j in range(n)]);cs=mk('shaft',V,F,CM,loc=(0,0,-400)).data
def lathe(pr,n=64):
    a=np.linspace(0,2*np.pi,n,False);V=np.array([[r_*np.cos(t),r_*np.sin(t),q] for r_,q in pr for t in a]);return V,np.array([[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(pr)-1) for j in range(n)])
t=np.linspace(-np.pi/2,np.pi/2,9);base=[(.40+.055*np.cos(q),zf+.145+.045*np.sin(q)) for q in t]+[(.375,zf+.195)]+[(.355+.035*np.cos(q),zf+.228+.032*np.sin(q)) for q in t]+[(.33,zf+.27)];cap_=[(.28,ztc),(.30,ztc+.03),(.30,ztc+.05),(.32,ztc+.08),(.40,ztc+.17),(.42,ztc+.19),(.0,ztc+.19)];cb1=mk('cbase',*lathe(base),CM,loc=(0,0,-400)).data;cc1=mk('ccap',*lathe(cap_),CM,False,loc=(0,0,-400)).data;gr=mk('cgr',*lathe([(.297,ztc-.02),(.305,ztc-.005),(.297,ztc+.012)]),GOd,loc=(0,0,-400)).data
for sx,xx in((1,xc),(-1,-6.4)):
    for k in range(0,7):
        y=yc+k*dy
        if sx<0 and k>4:continue
        for d in(cs,cb1,cc1,gr):reg(Hl,ob('col',d,loc=(xx,y,0)))
        reg(Hl,cube('pl',(xx-.45,y-.45,zf-.01),(xx+.45,y+.45,zf+.105),CM,.012),cube('ab',(xx-.43,y-.43,ztc+.19),(xx+.43,y+.43,ztc+.28),CM,.01))
    reg(Hl,cube('arch',(xx-.36,-1,ztc+.28),(xx+.36,yw,ztc+.56),CM,.01),cube('arch',(xx-.40,-1,ztc+.56),(xx+.40,yw,ztc+.59),GOd,0),cube('arch',(xx-.44,-1,ztc+.59),(xx+.44,yw,ztc+.86),CM,.01),cube('arch',(xx-.36,-1,ztc+.86),(xx+.36,yw,ZC),NV,0))
# short column with a slab, low in the foreground on the left
def onz(f,x,y,zz):
    c,d=ray(f,x,y);return c+d*(zz-c[2])/d[2]
q=onz(440,62,900,-1.35);FG=[];q1=onz(440,178,790,-1.6);FG.append(cube('fs',(q1[0]-3,q1[1]-1.0,-1.9),(q1[0],q1[1],-1.6),BL,.02))
# floor map
def img(m,f,sock='Color',nc=False,vec=None):
    i=D.images.load(S+'b/'+f);i.colorspace_settings.name='Non-Color' if nc else 'sRGB';x=m.n('TexImage',image=i,extension='EXTEND')
    if vec is not None:m.put(x.inputs[0],vec)
    return x.outputs[sock]
def quad(name,p,mat,uv=True):
    o=mk(name,p,[[0,1,2,3]],mat,False);l=o.data.uv_layers.new();[setattr(l.data[i],'uv',c) for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)])];return o
mx0,mx1,my0,my1=[H[k] for k in('mx0','mx1','my0','my1')]
m=N('map');g=img(m,'mapg.png',nc=True);m.set(Specular_IOR_Level=.15,Base_Color=img(m,'map.png'),Roughness=m.n('MapRange',i={0:g,3:.62,4:.3}).outputs[0],Metallic=m.step(g,.6,.9));reg(Hl,cube('mapb',(mx0,my0,zf-.02),(mx1,my1,zf+.006),flat('mb','#14161c')),quad('map',[(mx0,my0,zf+.008),(mx1,my0,zf+.008),(mx1,my1,zf+.008),(mx0,my1,zf+.008)],m.m))
p1=(H['X1'],H['Y1']);m=N('snow');a_=img(m,'snow.png',nc=True);m.set(Base_Color=C('#eef3fb'),Roughness=.8,Alpha=a_,Subsurface_Weight=.2).bump(m.noise(30,5),.4,.02)
n=90;g_=np.linspace(-1,1,n);sn=__import__('cv2').imread(S+'b/snow.png',0)/255.;V=[];r=np.random.default_rng(2)
for j in range(n):
    for i in range(n):V.append((p1[0]-.1+g_[i]*1.0,p1[1]-.08+g_[j]*.8,zf+.010+.045*__import__('cv2').GaussianBlur(sn,(0,0),30)[int((1-(j+.5)/n)*1023),int((i+.5)/n*1023)] if False else 0))
bl_=__import__('cv2').GaussianBlur(sn,(0,0),28);V=np.array(V);ij=[(j,i) for j in range(n) for i in range(n)];V[:,2]=[zf+.012+.05*bl_[int((1-(j+.5)/n)*1023),int((i+.5)/n*1023)] for j,i in ij]
F=np.array([[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(n-1) for i in range(n-1)]);o=mk('snow',V,F,m.m);l=o.data.uv_layers.new();uv=np.array([(i/(n-1),j/(n-1)) for j,i in ij]);l.data.foreach_set('uv',uv[F.ravel()].ravel().astype(np.float32));reg(Hl,o)
# the row of five
SKIN=[('#e9e6e2',.45),('#dcbf97',.42),('#a67a54',.42),('#74402a',.38),('#2a1a16',.20)];RED=cloth('red','#8a1f28','#9c2c34',.85,sheen=.12);SAN=flat('sandal','#5c2413',.6);ROPE=flat('rope','#d8c7a0',.8);RED2=cloth('red2','#7a1a22','#8a2229',.85,sheen=.1)
heads=[]
for i in range(1,6):
    hgt=H[f'H{i}']/1.75;e=ob(f'per{i}',None,loc=(H[f'X{i}'],H[f'Y{i}'],zf+.012+(.02 if i==1 else 0)),scale=hgt)
    c=CC[439];e.rotation_euler=(0,0,math.atan2(H[f'X{i}']-c[0],-(H[f'Y{i}']-c[1]))*-.35 if 0 else math.radians(8));Hl.append(e)
    sk=gloss(f'skin{i}',SKIN[i-1][0],SKIN[i-1][1],.25 if i<5 else .8);he=reg(Hl,headat(sk,e));heads.append(he);reg(Hl,npz(f'p{i}c',RED,parent=e),npz(f'p{i}s',sk,parent=e))
    u=np.linspace(0,2*np.pi,72,False);bw,bd_=.158,.118;ce=lambda t,p=2/2.3:np.sign(t)*np.abs(t)**p
    rp=[tube(np.c_[bw*ce(np.cos(u)),bd_*ce(np.sin(u)),1.022+.003*np.sin(3*u)],.0072,8,True)]
    if i in(1,3,4):rp+=[tube([(x_,-bd_-.006,1.02),(x_*1.7,-bd_-.028,.985),(x_*2.0,-bd_-.040,.93),(x_*1.8,-bd_-.045,.875-.02*(x_>0))],.0048,6) for x_ in(-.008,.010)]+[ellm((0,-bd_-.006,1.02),(.014,.010,.012),10,6)]
    reg(Hl,mk('belt',*join(rp),ROPE if i in(1,3,4) else RED2,parent=e))
    sd=[]
    for sx in(-1,1):
        q=np.linspace(0,np.pi,16)
        for yy_,zz_,wx,hz in[(-.105,.012,.044,.036),(-.065,.012,.046,.048),(-.01,.012,.044,.075)]:sd.append(tube(np.c_[sx*.10+wx*np.cos(q),np.full(16,yy_),zz_+hz*np.sin(q)],.0055,6))
        sd.append(tube(np.c_[sx*.0965+.038*np.cos(u),.013+.038*np.sin(u),np.full(72,.105)],.0055,6,True));V,F=ellm((sx*.10,-.055,.008),(.050,.125,.010),24,8);sd.append((V,F))
    if i!=2 and i!=5:reg(Hl,mk('sandal',*join(sd),SAN,parent=e))
yaw(heads[4],[(280,0),(318,0),(336,30),(352,30),(366,0),(449,-4)],{336:-30,352:-30});yaw(heads[3],[(280,0),(322,0),(342,24),(354,24),(370,0),(449,3)],{342:-20,354:-20});yaw(heads[2],[(280,0),(449,0)])
yaw(heads[0],[(280,4)]+[(f,4+3*math.sin(f*1.7)) for f in range(372,450,3)]);yaw(heads[1],[(280,0),(400,0),(430,6)])
# hammered sun, placed at its measured screen position on every frame
SR=.28;m=N('sunf');rl=m.n('VectorMath',operation='LENGTH',i={0:m.obj()}).outputs['Value'];rg_=m.math('MULTIPLY',m.math('SINE',m.math('MULTIPLY',rl,150.)),.35);vd=m.n('TexVoronoi',i={'Vector':m.obj(),'Scale':44.}).outputs[0];SUNf=m.set(Base_Color=C('#f0c44e'),Metallic=.8,Roughness=.32,Emission_Color=C('#ffc840'),Emission_Strength=.34).bump(m.math('ADD',vd,rg_),.22,.008).m
m=N('sunr');SUNr=m.set(Base_Color=C('#dfae50'),Metallic=.8,Roughness=.36,Emission_Color=C('#e0b050'),Emission_Strength=.30).bump(m.noise(30,4),.15,.004).m
sun=ob('sun',None);Hl.append(sun);V,F=lathe([(0,-.030),(.10,-.028),(.2,-.020),(.252,-.010)],96);rot=lambda V:np.c_[V[:,0],V[:,2],V[:,1]];reg(Hl,mk('sf',rot(V),F,SUNf,parent=sun));V,F=lathe([(.246,-.012),(.254,-.026),(.270,-.028),(.281,-.016),(.281,.015),(.24,.03),(0,.03)],96);reg(Hl,mk('sr',rot(V),F,SUNr,parent=sun))
rv=[ellm((.263*np.cos(a),-.029,.263*np.sin(a)),(.0055,.004,.0055),10,6) for a in np.linspace(0,2*np.pi,48,False)];reg(Hl,mk('riv',*join(rv),SUNr,parent=sun))
rays=[]
for k in range(16):
    a_=k*np.pi/8;T=np.linspace(0,1,14);L_=.150 if k%2==0 else .125;w0=.046 if k%2==0 else .034;ct=.020*np.sin(T*np.pi*1.9)*(k%2);wv=w0*(1-T)**(1. if k%2==0 else .75)+.0012;V=[]
    for q,c_,w_ in zip(T,ct,wv):
        x=.272+q*L_
        for o_,d_ in((-w_,0),(0,-.018*(1-q*.8)),(w_,0),(0,.010*(1-q))):V.append((x,d_,c_+o_))
    V=np.array(V);c_,s_=np.cos(a_),np.sin(a_);V=np.c_[V[:,0]*c_-V[:,2]*s_,V[:,1],V[:,0]*s_+V[:,2]*c_];rays.append((V,np.array([[i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j] for i in range(13) for j in range(4)])))
reg(Hl,mk('rays',*join(rays),SUNr,False,parent=sun))
IR=gold('iron','#4a3a28',.42,.3);u=np.linspace(0,2*np.pi,28,False);lk=[tube(np.c_[.030*np.cos(u),0*u,.455+.030*np.sin(u)],.0062,8,True)]
for k in range(52):
    q=np.c_[.0125*np.cos(u),0*u,.022*np.sin(u)+np.sign(np.sin(u))*.008];q=q if k%2 else q[:,[1,0,2]];lk.append(tube(q+np.array([0,0,.515+k*.049]),.0044,6,True))
reg(Hl,mk('chain',*join(lk),IR,parent=sun))
SP=np.array([(284,410,326,43),(291,367,342,46),(300,352,339,49),(312,358,273,66.5),(325,361,243,101),(341,359,284,106),(355,360,370,102),(360,390,486,91),(365,466,543,80),(370,556,502,77),(375,558,424,75),(440,585,353,76.5),(450,586,353,76.5)],float)
from scipy.interpolate import PchipInterpolator as Pc
ip=Pc(SP[:,0],SP[:,1:])
for h in range(550,900):
    f=h/2+1;x,y,rr=ip(np.clip(f,284,450));c=C6[h];d=R6[h].T@np.array([(x-288)/Fo,(y-512)/Fo,1.]);p=c+d*(Fo*SR/rr);sun.location=p;t_=(p-c);sun.rotation_euler=(0,0,-math.atan2(t_[0],t_[1])*.8);sun.keyframe_insert('location',frame=f-1);sun.keyframe_insert('rotation_euler',frame=f-1)
interp(sun)
V,F=lathe([(0,-.05),(.15,-.05),(.17,-.03),(.15,0),(.17,.03),(.15,.05),(0,.05)],40);reg(Hl,mk('pul',np.c_[V[:,2],V[:,0],V[:,1]],F,IR,loc=(2.0,6.1,3.05)));box(Hl,(1.975,6.075,3.05),(2.025,6.125,ZC),IR,.004)
# frying pan on its stand; the egg sets during the shot
pn=ob('pan',None,loc=(H['px'],H['py'],H['pz']),rot=(math.radians(13),0,0));Hl.append(pn);pst=ob('pst',None,loc=(H['px'],H['py'],H['pz']-.045));Hl.append(pst);BR=N('brass').set(Base_Color=C('#dcae58'),Metallic=.65,Roughness=.30).m
V,F=lathe([(0,0),(.165,0),(.185,.010),(.212,.050),(.220,.052),(.193,.004),(.17,-.010),(0,-.010)]);reg(Hl,mk('pan',V,F,BR,parent=pn))
hd=mathutils=None
V,F=tube([(.20,-.02,.040),(.30,-.06,.055),(.47,-.14,.065)],[.012,.010,.012],8);reg(Hl,mk('hnd',V,F,BR,parent=pn))
r=np.random.default_rng(4);a=np.linspace(0,2*np.pi,72,False);wob=1+.10*np.sin(3*a+1)+.06*np.sin(5*a+2)+.04*np.sin(9*a);V=[];K=12
for k in range(K):
    q=k/(K-1);V+=[(.128*q*w_*np.cos(t),.128*q*w_*np.sin(t),.006+.010*(1-q**4)) for t,w_ in zip(a,wob)]
F=np.array([[i*72+j,i*72+(j+1)%72,(i+1)*72+(j+1)%72,(i+1)*72+j] for i in range(K-1) for j in range(72)]);m=N('white');rd=m.math('DIVIDE',m.n('VectorMath',operation='LENGTH',i={0:m.obj()}).outputs['Value'],.128);br_=m.step(m.math('ADD',rd,m.math('MULTIPLY',m.noise(40,4,m.obj()),.35)),1.02,1.2);EG=m.set(Base_Color=m.mix(m.math('MULTIPLY',br_,.8),C('#f6f0e2'),C('#a8703a')),Roughness=.3,Subsurface_Weight=.3,Subsurface_Radius=(.01,.008,.005)).m
al=EG.node_tree.nodes['Principled BSDF'].inputs['Alpha'];al.default_value=.12;al.keyframe_insert('default_value',frame=325);al.default_value=1;al.keyframe_insert('default_value',frame=356)
reg(Hl,mk('white',np.array(V),F,EG,parent=pn));V,F=ellm((.012,.01,.018),(.033,.033,.020),28,14);reg(Hl,mk('yolk',V,F,gloss('yolk','#f7c92e',.15,.6),parent=pn))
hz=H['pz']-zf;lg=[]
for a_ in(.5,2.6,4.7):
    P_=[((.155+.03*np.sin(q*np.pi)*-1+.12*q**3)*np.cos(a_),(.155+.03*np.sin(q*np.pi)*-1+.12*q**3)*np.sin(a_),-.008-q*(hz-.02)) for q in np.linspace(0,1,16)];lg.append(tube(P_,.009,8));lg.append(ellm(P_[-1],(.018,.018,.012),12,6))
u=np.linspace(0,2*np.pi,48,False);lg.append(tube(np.c_[.150*np.cos(u),.150*np.sin(u),np.full(48,-hz*.5)],.006,6,True));lg.append(tube(np.c_[.160*np.cos(u),.160*np.sin(u),np.full(48,-.014)],.007,6,True));reg(Hl,mk('stand',*join(lg),IR,parent=pst))
# view outside: sea + sky pictures, self-lit
def emi(name,build):
    m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();h=N.__new__(N);h.m=m;h.t=t;e=h.n('Emission');o=h.n('OutputMaterial');t.links.new(e.outputs[0],o.inputs[0]);c,st_=build(h);h.put(e.inputs[0],c);h.put(e.inputs[1],st_);return m
SKm=emi('sky',lambda h:(img(h,'sky.png'),1.75));d_=420.
hz_=-.1;reg(Hl,quad('sky',[(-190,d_,hz_-2.5),(150,d_,hz_-2.5),(150,d_,hz_+128),(-190,d_,hz_+128)],SKm))
def seab(h):
    p=h.n('NewGeometry').outputs['Position'];q=h.n('Mapping',i={'Vector':p,'Scale':(.10,.55,1)}).outputs[0];dd=h.n('SeparateXYZ',i={0:p}).outputs[1];g=h.ramp(h.n('MapRange',i={0:h.math('LOGARITHM',dd,10.),1:1.2,2:2.3}).outputs[0],[(0,rgb('#4d7bb0')),(.35,rgb('#6b99c8')),(.7,rgb('#bcd6ee')),(1,rgb('#eef5fc'))]);n_=h.noise(1.0,4,q,.5,.4);return h.mix(h.math('MULTIPLY',h.step(n_,.42,.62),.11),g,C('#dcebf9')),1.2
se=reg(Hl,quad('sea',[(-190,0,0),(150,0,0),(150,d_,1.0),(-190,d_,1.0)],emi('sea',seab)));se.location=(0,yw+.4,-3.6)
for f,v in[(0,0),(361,0),(369,14),(449,14)]:key(se,'rotation_euler',f,(math.radians(v),0,0))
sk_=D.objects['sky']
for f,v in[(0,0),(361,0),(369,112),(449,112)]:key(sk_,'location',f,v,2)
# a little snow in the air around the first figure
r=np.random.default_rng(6);fk=mk('fl',*ellm((0,0,0),(.0075,)*3,8,6),flat('flk','#ffffff',.9,Emission_Color=(1,1,1,1),Emission_Strength=.8),loc=(0,0,-400)).data
for k in range(46):
    x,y,ph_=p1[0]+r.normal(0,.42),p1[1]+r.normal(-.1,.4),r.uniform(0,2.2);o=ob('flake',fk,scale=r.uniform(.5,1.2));Hl.append(o)
    for f in range(350,453,6):
        zz_=(ph_-.011*(f-350))%2.2;o.location=(x+.05*math.sin(f*.07+k),y,zf+zz_);o.keyframe_insert('location',frame=f);
        for c in fcs(o):c.keyframe_points[-1].interpolation='CONSTANT' if ((ph_-.011*(f+6-350))%2.2)>zz_ else 'LINEAR'
# BRITANNIA plate rising at the end
bp=ob('plate',None,loc=(p1[0]+.02,p1[1]-.66,zf-.3),rot=(math.radians(-24),0,math.radians(8)),scale=1.3);Hl.append(bp);reg(Hl,cube('pb',(-.42,-.02,0),(.42,.02,.19),flat('pg','#3a1014',.5),.012));Hl[-1].parent=bp;c=D.curves.new('B','FONT');c.body='BRITANNIA';c.font=fnt;c.size=.135;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.006;c.materials.append(flat('pl','#f0cf80',.4,.3,Emission_Color=C('#f0c870'),Emission_Strength=.35));reg(Hl,ob('pt',c,parent=bp,loc=(0,-.026,.095),rot=(math.pi/2,0,0)))
for f,v in[(436,-.30),(446,.19),(449,.17)]:key(bp,'location',f,zf+v,2)
# ---------------------------------------------------------------- light
w=D.worlds.new('w');s.world=w;w.use_nodes=True;BG=w.node_tree.nodes['Background'];BG.inputs[0].default_value=C('#5c668c')
def ek(l,K):
    for f,v in K:l.data.energy=v;l.data.keyframe_insert('energy',frame=f)
L1=light('AREA','key',(-1.1,-2.6,.55),42,'#fff3e2',.8,(0,-.7,-.9));L2=light('AREA','fill',(1.7,-2.9,-.3),15,'#fff0dd',1.0,(0,-.6,-.9));L3=light('AREA','board',(-.3,-1.7,1.25),26,'#fff6ea',1.3,(0,0,-.05),size_y=.5)
L4=light('POINT','cglow',(-.03,.02,-.92),6,'#fff4e0',.10);L5=light('AREA','rimL',(-1.35,-.15,-.75),9,'#fff2e0',.5,(0,-.85,-1.0));L6=light('AREA','rimR',(1.35,-.15,-.75),9,'#fff2e0',.5,(0,-.85,-1.0))
W+= [L1,L2,L3,L4,L5,L6];ek(L3,[(0,30),(60,28),(100,11),(255,11),(268,17),(279,15),(292,3)]);ek(L1,[(0,42),(276,42),(292,8)]);ek(L2,[(0,15),(276,15),(292,3)])
for o in(L1,L2):o.visible_glossy=True
SUNL=light('POINT','sunl',(-.5,-.95,.35),34,'#ffc887',.25);SUNL.visible_glossy=False;SUNL.parent=sun;Hl.append(SUNL)
A1=light('AREA','win',((xl+xr)/2,yw-.3,.1),110,'#c4d6f5',7,(0,6,-1.6),size_y=4);A2=light('AREA','front',(2.6,1.2,2.6),420,'#fff6ec',2.2,(-.3,9.3,-1.6));A3=light('AREA','colL',(-1.5,5.5,2.7),110,'#a9b4e6',3.5,(3.6,9,-.5));A4=light('SPOT','warm',(-.6,8.2,2.7),0,'#ffe6c4',.3,(.25,8.4,zf),62,.9);A5=light('SPOT','cold',(-1.2,9.5,2.8),150,'#eef4ff',.3,(p1[0],p1[1],zf+.9),30,.8)
Hl+=[A1,A2,A3,A4,A5];ek(A4,[(392,0),(440,950)]);ek(A2,[(300,330),(352,330),(378,420)])
# camera: the measured path, one key per frame
cd=D.cameras.new('cam');cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.lens=Fo/1024*36;cd.clip_end=2000;cd.clip_start=.02;cd.dof.use_dof=True;cam=ob('cam',cd);s.camera=cam;cam.rotation_mode='QUATERNION';fl_=np.diag([1,-1,-1.]);pq=None
for h in range(900):
    f=h/2;q=Matrix((R6[h].T@fl_).tolist()).to_quaternion()
    if pq and q.dot(pq)<0:q.negate()
    pq=q;cam.location=C6[h];cam.rotation_quaternion=q;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
interp(cam)
for f,d_,n_ in[(0,.98,13),(17,1.8,16),(90,2.05,24),(258,2.05,24),(276,2.8,20),(290,6,30),(320,3.6,30),(352,3.6,30),(372,6.6,45),(449,6.8,45)]:cd.dof.focus_distance=d_;cd.dof.keyframe_insert('focus_distance',frame=f);cd.dof.aperture_fstop=n_;cd.dof.keyframe_insert('aperture_fstop',frame=f)
def hide(l,K):
    for o in l:
        if o.name.startswith('piv'):continue
        for f,v in K:o.hide_render=v;o.keyframe_insert('hide_render',frame=f)
        for c in fcs(o):
            if c.data_path=='hide_render':
                for p in c.keyframe_points:p.interpolation='CONSTANT'
hide(FG,[(0,True),(367,False)]);hide([o for o in Hl if o.type!='EMPTY'],[(0,True),(258,False)])
for o in D.objects:
    if o.name in('sky','sea'):o.visible_diffuse=False
    if o.type=='LIGHT':o.visible_camera=False
0;isd=lambda o:o.type=='MESH' and len(o.data.materials)>0 and o.data.materials[0]==DK
hide([o for o in W if o.type!='EMPTY' and not isd(o)],[(0,False),(299,True)]);hide([o for o in W if isd(o)],[(0,False),(310,True)])
for f,v in[(0,.10),(262,.10),(282,.80),(449,.80)]:BG.inputs[1].default_value=v;BG.inputs[1].keyframe_insert('default_value',frame=f)
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.30
print('objects',len(D.objects))
bpy.ops.wm.save_as_mainfile(filepath=S+'b/scene.blend')
