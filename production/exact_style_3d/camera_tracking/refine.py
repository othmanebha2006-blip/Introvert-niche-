import cv2,numpy as np,json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from scipy.signal import savgol_filter as sg
z=np.load('../an/cams.npz');R,C,F=z['R'].copy(),z['C'].copy(),float(z['F']);H=json.load(open('../an/hall.json'))['s'];zf=H['zf'];F0=300
g=[cv2.imread(f'../an/f/{i+1:04d}.jpg',0) for i in range(F0,450)]
def plane(f,p,ax,v):
    D=R[f].T@np.array([(p[0]-288)/F,(p[1]-512)/F,1]);return C[f]+D*((v-C[f][ax])/D[ax])
def ok(p):x,y=p;return 6<x<570 and 6<y<1016 and not(745<y<810 and 80<x<520) and not(765<y<875 and x>395) and not(y>970 and x<145)
obs={f:[] for f in range(F0,450)}
def seed(f0,lo,hi,mask,ax,v,n=140):
    m=np.zeros((1024,576),np.uint8);cv2.fillPoly(m,[np.array(mask,np.int32)],255);p=cv2.goodFeaturesToTrack(g[f0-F0],n,.01,9,mask=m)[:,0]
    p=np.array([q for q in p if ok(q)],np.float32);W=np.array([plane(f0,q,ax,v) for q in p])
    for st in(1,-1):
        q=p.copy();al=np.ones(len(p),bool);f=f0
        while lo<=f+st<=hi:
            a,s,_=cv2.calcOpticalFlowPyrLK(g[f-F0],g[f+st-F0],q[:,None],None,winSize=(25,25),maxLevel=4);b,s2,_=cv2.calcOpticalFlowPyrLK(g[f+st-F0],g[f-F0],a,None,winSize=(25,25),maxLevel=4);a=a[:,0]
            al&=(s[:,0]>0)&(np.linalg.norm(b[:,0]-q,axis=1)<1.);al&=np.array([ok(t) for t in a]);f+=st;q=a
            for i in np.where(al)[0]:obs[f].append((*a[i],*W[i]))
    for i in range(len(p)):obs[f0].append((*p[i],*W[i]))
# map floor seen from the settled shot; windows/columns/floor seen from the sun shot
seed(439,360,449,[(0,470),(230,560),(300,640),(360,700),(500,760),(470,560),(560,530),(560,470),(390,360),(0,400)],2,zf)
seed(341-1,304,366,[(150,760),(335,980),(330,1015),(150,1015),(20,960),(20,800)],2,zf);seed(340,304,366,[(230,560),(560,560),(560,740),(440,740),(300,620),(230,620)],2,zf);seed(340,304,366,[(0,190),(215,190),(215,560),(140,560),(140,455),(0,440)],1,H['yw']+30 if 0 else 420.)
# window frame / column corners measured by hand keep the far field honest
print({f:len(o) for f,o in obs.items() if f%12==0})
base=np.array([[1,0,0],[0,0,-1],[0,1,0.]]);r0=Ro.from_matrix(R@base.T).as_rotvec();r1,c1=r0.copy(),C.copy();er={}
def solve(f,rp,cp,wr,wc):
    o=np.array(obs[f])
    def res(x):
        Rm=Ro.from_rotvec(x[:3]).as_matrix()@base;q=(o[:,2:]-x[3:])@Rm.T;u=np.c_[288+F*q[:,0]/q[:,2],512+F*q[:,1]/q[:,2]]-o[:,:2];return np.r_[u.ravel()/np.sqrt(len(o)),(x[:3]-rp)*wr,(x[3:]-cp)*wc]
    s=least_squares(res,np.r_[rp,cp],loss='soft_l1',f_scale=1.);o_=res(s.x)[:2*len(o)]*np.sqrt(len(o));return s.x[:3],s.x[3:],np.median(np.hypot(*o_.reshape(-1,2).T))
for f in range(449,303,-1):
    if len(obs[f])>=8:
        first=f in(439,340);r1[f],c1[f],er[f]=solve(f,r0[f],C[f],25,2.5)
k=sorted(er)
from scipy.interpolate import PchipInterpolator as Pc
f=np.arange(450)
def fuse(a0,a1):
    d=a1-a0;kn=[285,296]+list(range(318,351,4))+list(range(368,450,3));v=[np.zeros(3) if q<300 else np.median(d[max(q-2,304):q+3],0) for q in kn]
    dd=Pc(kn,np.array(v))(np.clip(f,285,kn[-1]));return a0+dd
r2,c2=fuse(r0,r1),fuse(c0:=C.copy(),c1)
def S(a,w):return sg(a,w,2,axis=0,mode='interp')
bl=lambda lo,hi,e:(lambda k:(k*k*(3-2*k))[:,None])(np.clip(np.minimum((f-lo)/e+.001,(hi-f)/e+.001),0,1))
for lo,hi,e,w in((322,354,5,11),(296,326,5,9),(350,392,5,9),(386,470,8,25)):
    q=bl(lo,hi,e);r2=r2*(1-q)+S(r2,w)*q;c2=c2*(1-q)+S(c2,w)*q
Rn=Ro.from_rotvec(r2).as_matrix()@base
E=[];
for ff in k:
    o=np.array(obs[ff]);q_=(o[:,2:]-c2[ff])@Rn[ff].T;E.append((ff,np.median(np.hypot(288+F*q_[:,0]/q_[:,2]-o[:,0],512+F*q_[:,1]/q_[:,2]-o[:,1]))))
E=np.array(E);print('final err: 304-350',E[E[:,0]<=350,1].mean().round(2),'351-380',E[(E[:,0]>350)&(E[:,0]<=380),1].mean().round(2),'381-449',E[E[:,0]>380,1].mean().round(2),'max',E[:,1].max().round(1),'at',E[E[:,1].argmax(),0])
print('step at 303/304 mm',np.linalg.norm(np.diff(c2[298:310],axis=0),axis=1).round(3)*1000)
np.savez('../an/cams_ref.npz',R=Rn,C=c2,F=F)
P=np.array([H['X5'],H['Y5'],zf+.8]);q_=np.einsum('nij,nj->ni',Rn,P-c2);y=512+F*q_[:,1]/q_[:,2];x=288+F*q_[:,0]/q_[:,2];print('P5 y',y[300:450:5].round(0).tolist());print('rough',[(a,b,round(float(max(np.abs(np.diff(x[a:b],2)).max(),np.abs(np.diff(y[a:b],2)).max())),1)) for a,b in((300,320),(320,352),(352,388),(388,450))])
