
import numpy as np
from scipy.signal import savgol_filter as sg
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as Ro
z=np.load('../an/cams.npz');R,C,F=z['R'],z['C'],float(z['F']);base=np.array([[1,0,0],[0,0,-1],[0,1,0.]]);r=Ro.from_matrix(R@base.T).as_rotvec();C=C.copy();f=np.arange(450)
def rough(C,r):
    M=Ro.from_rotvec(r).as_matrix()@base;o=[]
    for p in((-.3,-1.,-1.),(1.38,7.3,-1.5)):
        q=np.einsum('nij,nj->ni',M,np.array(p)-C);x=np.c_[q[:,0],q[:,1]]/q[:,2:]*F;o.append(x)
    return [(a,b,round(float(np.abs(np.diff(o[k][a:b],3,axis=0)).max()),2)) for a,b,k in((20,76,0),(92,258,0),(300,352,1),(352,388,1),(390,450,1))]
print('before',rough(C,r))
def bl(lo,hi,e):
    k=np.clip(np.minimum((f-lo)/e,(hi-f)/e),0,1);return (k*k*(3-2*k))[:,None]
C0,r0=C.copy(),r.copy()
from scipy.ndimage import gaussian_filter1d
# variable-width smoothing: width changes gradually, so there are no joins
kn=[0,14,24,40,66,78,90,110,240,256,266,300,345,360,380,392,410,449];sv=[.8,.8,2,5,5,2,2,8,8,2.5,1.5,1.8,1.8,1.6,1.6,3,8,8]
sig=np.interp(f,kn,sv);sig=gaussian_filter1d(sig,3)
def vs(a):
    p=np.r_[2*a[0]-a[40:0:-1],a,2*a[-1]-a[-2:-42:-1]];x=np.arange(-40,490);o=[]
    for t in f:
        w=np.exp(-.5*((x-t)/sig[t])**2);A=np.c_[np.ones(len(x)),x-t,(x-t)**2];W=A*w[:,None];o.append(np.linalg.solve(W.T@A,W.T@p)[0])
    return np.array(o)
C,r=vs(C),vs(r)
def px(C,r,p):
    q=np.einsum('nij,nj->ni',Ro.from_rotvec(r).as_matrix()@base,np.array(p)-C);return q[:,:2]/q[:,2:]*F
for nm,p,a,b in(('desk',(-.3,-1.,-1.),0,262),('hall',(1.38,7.3,-1.5),300,450)):
    d=np.linalg.norm(px(C,r,p)-px(C0,r0,p),axis=1)[a:b];print(nm,'shift from tracked path px: mean',d.mean().round(2),'max',d.max().round(2),'at',a+d.argmax())
print('after ',rough(C,r))
t=np.arange(900)/2;tt=np.minimum(t,449);C6=CubicSpline(f,C)(tt);r6=CubicSpline(f,r)(tt);np.savez('cams60.npz',R=Ro.from_rotvec(r6).as_matrix()@base,C=C6,F=F)
