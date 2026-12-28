import json,numpy as np,cv2
from scipy.ndimage import gaussian_filter as G,distance_transform_edt as edt
import sys;sys.path.insert(0,'../an')
z=np.load('../an/cams.npz');R,Cc,F=z['R'],z['C'],z['F'];H=json.load(open('../an/hall.json'))['s']
def fl(f,x,y):
    D=R[f-1].T@np.array([(x-288)/F,(y-512)/F,1]);c=Cc[f-1];return (c+D*(H['zf']-c[2])/D[2])[:2]
# reference landmarks -> lon/lat, to seat the coast under the same feet
L=[((440,452,572),(32.55,29.95)),((440,517,752),(43,12.8)),((440,498,525),(33.3,35.1)),((440,228,432),(14,37.5)),((440,285,530),(19,30.3)),((440,2,455),(-5.5,36)),((440,435,440),(29,41.2)),((440,190,408),(9.5,42))]
W=np.array([fl(*a) for a,_ in L]);G0=np.array([b for _,b in L])
Mx=np.linalg.lstsq(np.c_[G0,np.ones(len(L))],W,rcond=None)[0];print('fit',Mx.T,'\nresid m',np.round(W-np.c_[G0,np.ones(len(L))]@Mx,2).tolist())
for i in range(1,6):
    p=np.array([H[f'X{i}'],H[f'Y{i}']]);print(i,np.linalg.solve(Mx[:2].T,p-Mx[2]))
x0,x1,y0,y1=H['mx0'],H['mx1'],H['my0'],H['my1'];S=4096;sx=S/(x1-x0);Hh=int((y1-y0)*sx)
t=json.load(open('../wa/package/land-50m.json'));tr=t['transform'];arcs=[np.cumsum(np.array(a),0)*tr['scale']+tr['translate'] for a in t['arcs']]
def ring(r):
    o=[]
    for i in r:
        a=arcs[i] if i>=0 else arcs[~i][::-1];o.append(a if not o else a[1:])
    return np.concatenate(o)
land=np.zeros((Hh,S),np.uint8)
for g in t['objects']['land']['geometries']:
    P=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]
    for poly in P:
        rs=[]
        for r in poly:
            q=ring(r)
            if q[:,0].max()<-35 or q[:,0].min()>75 or q[:,1].max()<-5:continue
            w=np.c_[q,np.ones(len(q))]@Mx;rs.append(np.c_[(w[:,0]-x0)*sx,(y1-w[:,1])*sx].astype(np.int32))
        if rs:cv2.fillPoly(land,rs,255)
b=30;L_=G(land.astype(float),3)/255>.5
rng=np.random.default_rng(1);n=lambda s:(lambda a:(a-a.mean())/a.std())(cv2.resize(rng.normal(size=(Hh//s+2,S//s+2)),(S,Hh),interpolation=cv2.INTER_CUBIC))
yy=np.linspace(0,1,Hh)[:,None]*np.ones((1,S))
c=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
def lerp(t,st):
    o=np.zeros((*t.shape,3))
    for k in range(3):o[...,k]=np.interp(t,[a for a,_ in st],[c(h)[k] for _,h in st])
    return o
sand=lerp(np.clip(yy+.02*n(300),0,1),[(0,'aaa594'),(.28,'b8a681'),(.52,'b99a66'),(.74,'ae7c4c'),(1,'985434')])
Q=15;r_,c_=np.mgrid[0:Hh,0:S];row_=r_//Q;off=(rng.integers(0,Q,Hh//Q+2)[row_]);col_=(c_+off)//Q
rv=rng.normal(size=(Hh//Q+2,S//Q+3));tile=rv[row_,col_];hue=rng.normal(size=rv.shape)[row_,col_];gx_=(c_+off)%Q;gy_=r_%Q;grout=((gx_<2)|(gy_<2));bev=1+.06*((gx_==2)|(gy_==2))-.05*((gx_==Q-1)|(gy_==Q-1))
sand*=(1+.105*tile+.02*n(120))[...,None]*bev[...,None];sand*=(1+hue[...,None]*np.array([.022,0,-.03]));sand=np.where(grout[...,None],sand*.80,sand)
ds=edt(~L_);dl=edt(L_)
sea=lerp(np.clip(ds/170,0,1),[(0,'6fc4c4'),(.10,'3aa0a8'),(.4,'1f6f80'),(1,'174f63')]);sea*=((1+.10*tile+.06*n(60))*bev)[...,None];sea=np.where(grout[...,None],sea*.82,sea)
im=np.where(L_[...,None],sand,sea)
im=np.where(((dl<18)&L_)[...,None],c('2c2620'),im);im=np.where((ds<8)&(~L_)&True,1,0)[...,None]*c('a6dcd6')+np.where((ds<8)&(~L_),0,1)[...,None]*im
g3=sand.mean(-1,keepdims=True);im=np.where((L_&(dl>=18))[...,None],sand*.68+g3*.32*np.array([1.03,1.,.94]),im).astype(np.float32).copy()
for _ in range(420):          # little wave marks
    px,py=rng.integers(0,S),rng.integers(0,Hh)
    if ds[py,px]>50:
        w=rng.integers(18,34);pts=np.array([[px+i*w/2,py+(6 if i%2 else -6)] for i in range(rng.integers(3,6))],np.int32);cv2.polylines(im,[pts],False,(150,205,210),4,cv2.LINE_AA)
def geo(P,col,w,dbl=False):
    q=np.array(P,float);q=np.c_[q,np.ones(len(q))]@Mx;q=np.c_[(q[:,0]-x0)*sx,(y1-q[:,1])*sx]
    from scipy.interpolate import splprep,splev
    tck,_=splprep(q.T,s=0,k=min(3,len(q)-1));q=np.array(splev(np.linspace(0,1,300),tck)).T;q+=np.c_[G(rng.normal(size=300),4),G(rng.normal(size=300),4)]*26
    q=q.astype(np.int32);cv2.polylines(im,[q],False,col,w,cv2.LINE_AA)
    if dbl:cv2.polylines(im,[q],False,tuple(float(k) for k in c('bfa06a')),max(2,w-9),cv2.LINE_AA)
nile=tuple(float(k) for k in c('3f9f9d'));dk=(66.,54.,40.)
geo([(31.2,31.3),(31.2,29.5),(32.7,26),(32.9,24),(31.2,21.7),(32.4,18.8),(33.9,18.5),(32.6,15.6),(32.7,12.5),(33,8)],nile,22);geo([(32.6,15.6),(35,12.2),(37.4,11.8)],nile,16)
geo([(-9,30),(0,33.2),(6,34),(9,31.5),(15,28.6),(22,29.4),(28,29.6),(31.4,24)],dk,22,True);geo([(4.5,52),(8,48.5),(13,48.6),(18,47.5),(20,44.5),(28.5,45)],dk,20,True);geo([(41,41),(39,36.5),(40,33),(35.5,29.5)],dk,20,True)
# border
m=np.minimum(np.minimum(np.arange(S)[None],np.arange(S)[::-1][None]),np.minimum(np.arange(Hh)[:,None],np.arange(Hh)[::-1][:,None]))
im=np.where((m<150)[...,None],c('14161c'),im);gold=((m>8)&(m<20))|((m>104)&(m<122))|((m>140)&(m<150));im=np.where(gold[...,None],c('c9a24a'),im)
cv2.imwrite('map.png',np.clip(im,0,255).astype(np.uint8)[...,::-1]);gm=np.where(gold,255,np.where(m<150,90,0)).astype(np.uint8);cv2.imwrite('mapg.png',gm)
np.save('mapfit.npy',Mx)
# snow blob alpha
q=1024;Y,X=np.mgrid[0:q,0:q]/q*2-1;r=np.hypot(X,Y);a=np.arctan2(Y,X);N1=lambda s:cv2.resize(rng.normal(size=(q//s+2,q//s+2)),(q,q),interpolation=cv2.INTER_CUBIC)
h=.72-r+.07*N1(120)+.05*N1(45)+.03*N1(16);cv2.imwrite('snow.png',(np.clip(h*9,0,1)*255).astype(np.uint8))
# view through the window: sky + hills (alpha-free picture, horizon at bottom)
w,hh=4096,1024;yv=np.linspace(1,0,hh)[:,None]*np.ones((1,w));sky=lerp(yv,[(0,'f4f9ff'),(.10,'e6f2ff'),(.3,'a9cdf7'),(.7,'5b8fdc'),(1,'3f72c8')])
xs=np.arange(w);hl=lambda s,A:A*G(rng.normal(size=w),s,mode='wrap')*np.sqrt(s)*1.9
h1=42+hl(110,14)+hl(38,5);h2=9+hl(16,4)
row=np.arange(hh)[::-1][:,None];k=G((row<h1[None]).astype(float),1.2)[...,None];sky=sky*(1-k)+c('8ba6cd')*k
tr_=h2.copy()
for _ in range(60):
    p=rng.integers(20,w-20);g=rng.integers(6,17);u=np.arange(w)-p;tr_=np.maximum(tr_,h2+(20+g*.6)*np.clip(1-np.abs(u/g)**1.5,0,1))
k=G((row<tr_[None]).astype(float),1.)[...,None];sky=sky*(1-k)+c('5f7cab')*k;cv2.imwrite('sky.png',sky[...,::-1].astype(np.uint8))
