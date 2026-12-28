# recover a metric, upright world from the solve; ray helpers
import pycolmap,numpy as np,sys
S='/tmp/claude-0/s/273458668098/scratchpad'
r=pycolmap.Reconstruction(S+'/an/sf/sub/0');F=list(r.cameras.values())[0].params[0]
IM={int(i.name[:4])-1:i for i in r.images.values()}   # frame index from 0
def pose(f):
    T=IM[f].cam_from_world();M=T.matrix();return M[:,:3],M[:,3]
def pts(f,box=None):
    im=IM[f];o=[]
    for p in im.points2D:
        if p.has_point3D():
            x,y=p.xy
            if box is None or (box[0]<=x<=box[2] and box[1]<=y<=box[3]):
                q=r.points3D[p.point3D_id]
                if q.error<1.5 and q.track.length()>=4:o.append((x,y,*q.xyz))
    return np.array(o)
def plane(P,it=400,th=.02):
    rng=np.random.default_rng(0);best=None
    for _ in range(it):
        a=P[rng.choice(len(P),3,replace=False)];n=np.cross(a[1]-a[0],a[2]-a[0]);l=np.linalg.norm(n)
        if l<1e-6:continue
        n/=l;d=-n@a[0];k=abs(P@n+d)<th
        if best is None or k.sum()>best.sum():best=k
    Q=P[best];c=Q.mean(0);n=np.linalg.svd(Q-c)[2][2];return n,-n@c,best.mean()
def ray(f,x,y):
    R,t=pose(f);return -R.T@t,R.T@np.array([(x-288)/F,(y-512)/F,1.])
def hit(f,x,y,n,d):
    C,D=ray(f,x,y);return C+D*(-(n@C+d)/(n@D))
_n,_d,_=plane(pts(246,(20,60,560,300))[:,2:]);_c=lambda x,y:hit(246,x,y,_n,_d)
_o=_c(288,179);_X=_c(492,179)-_c(82.7,179);_X/=np.linalg.norm(_X)
if _n[2]<0:_n=-_n
_Y=_n-(_n@_X)*_X;_Y/=np.linalg.norm(_Y);_Z=np.cross(_X,_Y)          # x right, y into the scene, z up
A=np.stack([_X,_Y,_Z]);SC=.30/.3715                                   # cube pitch = 0.30 m
W=lambda p:(np.asarray(p)-_o)@A.T*SC
def wray(f,x,y):
    C,D=ray(f,x,y);return W(C),(A@D)
def onplane(f,x,y,ax,v):
    C,D=wray(f,x,y);return C+D*(v-C[ax])/D[ax]
