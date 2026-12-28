import numpy as np
from skimage.measure import marching_cubes
v=lambda *a:np.array(a,float)
def cap(P,a,b,ra,rb=None):
    rb=ra if rb is None else rb;a,b=v(*a),v(*b);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def tpar(P,a,b):
    a,b=v(*a),v(*b);d=b-a;return ((P-a)@d)/(d@d)
def ell(P,c,r):
    q=(P-v(*c))/v(*r);k0=np.linalg.norm(q,axis=-1);k1=np.linalg.norm(q/v(*r),axis=-1)+1e-9;return k0*(k0-1)/k1
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def ss(x,a,b):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def loft(P,keys,zc=(-9,9)):
    z=np.clip(P[...,2],keys[0][0],keys[-1][0]);K=np.array(keys)
    from scipy.interpolate import PchipInterpolator as Pc
    w=Pc(K[:,0],K[:,1])(z);d=Pc(K[:,0],K[:,2])(z);y0=Pc(K[:,0],K[:,3])(z) if K.shape[1]>3 else 0
    x=P[...,0]/w;y=(P[...,1]-y0)/d;n=(np.abs(x)**2.3+np.abs(y)**2.3)**(1/2.3)
    return (n-1)*np.minimum(w,d)
def hand(P,c,dr,nr,side,curl=.25,s=1.,spread=.0):
    """c wrist, dr finger direction, nr palm normal"""
    dr=v(*dr);dr/=np.linalg.norm(dr);nr=v(*nr);nr-=nr@dr*dr;nr/=np.linalg.norm(nr);lt=np.cross(dr,nr)*side
    q=(P-v(*c))/s;Q=np.stack([q@lt,q@dr,q@nr],-1)
    f=ell(Q,(0,.045,0),(.040,.055,.017));f=smin(f,cap(Q,(0,-.03,0),(0,.02,0),.025,.026),.03)
    for i,(x,L) in enumerate([(-.030,.062),(-.010,.076),(.011,.072),(.031,.056)]):
        x2=x*(1+spread);b=(x,.085,0);m=(x2,.085+L*.55,curl*L*.35);e=(x2*1.02,.085+L*(1-.45*curl),curl*L*.95)
        g=np.minimum(cap(Q,b,m,.0098,.0088),cap(Q,m,e,.0088,.0072));f=smin(f,g,.010)
    t=np.minimum(cap(Q,(-.028,.02,.004),(-.058,.058,.014),.0125,.0105),cap(Q,(-.058,.058,.014),(-.066,.092,.018),.0105,.0085))
    return smin(f,t,.016)*s
def mesh(fn,lo,hi,h,chunk=48):
    ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)];V=np.empty([len(a) for a in ax],np.float32)
    X,Y=np.meshgrid(ax[0],ax[1],indexing='ij')
    for k in range(0,len(ax[2]),chunk):
        z=ax[2][k:k+chunk];P=np.empty((*X.shape,len(z),3));P[...,0]=X[...,None];P[...,1]=Y[...,None];P[...,2]=z;V[:,:,k:k+chunk]=fn(P)
    V=np.pad(V,1,constant_values=.05)
    ve,fa,_,_=marching_cubes(V,0,gradient_direction='ascent');return ve*h+np.array(lo)-h,fa
