import numpy as np
from sdf import *
def head(P):
    f=smin(ell(P,(0,.026,1.654),(.0765,.104,.097)),ell(P,(0,-.022,1.594),(.0635,.071,.095)),.055)
    n=cap(P,(0,.022,1.40),(0,.012,1.57),.054,.047);n=smin(n,cap(P,(0,.02,1.38),(0,.02,1.42),.075,.054),.05)
    return smin(f,n,.028)
def neckcut(P,r=.066):return cap(P,(0,.02,1.36),(0,-.01,1.62),r,r*1.15)
def folds(th,seed=0,n=13):
    r=np.random.default_rng(seed);p=r.uniform(0,6.28,6)
    a=np.sin(n*th+1.6*np.sin(3*th+p[0])+p[1]);b=np.sin((n*1.7)*th+1.2*np.sin(4*th+p[2])+p[3]);c=np.sin(5*th+p[4]);return .62*a+.28*b+.25*c
SK1=[(.35,.27,.19),(.9,.235,.165),(1.12,.208,.148),(1.28,.205,.142),(1.38,.172,.118),(1.445,.095,.085),(1.49,.066,.066)]
def tunic(P,seed=1,flare=.088,amp=.019,drop=1.185,nc=.066,wide=.268):
    th=np.arctan2(P[...,1],P[...,0]);z=P[...,2]
    f=loft(P,[(a,w*(.90 if a<1.3 else .97),d) for a,w,d in SK1]);f=f-amp*ss(-z,-1.40,-1.05)*folds(th,seed)
    for s in(-1,1):
        a,b=(s*.15,.005,1.375),(s*wide,-.01,drop);sl=cap(P,a,b,.068,flare)
        ph=np.arctan2(P[...,1]+.005,(P[...,0]-s*.24)*s);sl=sl-.006*ss(tpar(P,a,b),.2,1.)*np.sin(6*ph+seed+s)
        t=tpar(P,a,b);sl=smax(sl,(t-1.0)*.28,.006)
        f=smin(f,sl,.022)
        inner=cap(P,a,(b[0]+(b[0]-a[0])*.2,b[1],b[2]-.05),.05,flare-.012);f=np.maximum(f,-np.maximum(inner,(.82-t)*.28))
    return np.maximum(np.maximum(f,-neckcut(P,nc)),z-1.485)
def sleeve_t(P,drop=1.185,wide=.268,flare=.088):
    out=np.full(P.shape[:-1],-9.)
    for s in(-1,1):
        a,b=(s*.15,.005,1.375),(s*wide,-.01,drop);t=tpar(P,a,b);m=(s*P[...,0]>.17)&(cap(P,a,b,.068,flare)>-.020)&(loft(P,SK1)>.002);out=np.where(m,t,out)
    return out
def arms_down(P):
    f=9.
    for s in(-1,1):
        f=np.minimum(f,smin(cap(P,(s*.225,.0,1.255),(s*.268,.0,1.09),.044,.041),cap(P,(s*.268,.0,1.09),(s*.275,-.05,.85),.040,.028),.03));f=smin(f,hand(P,(s*.29,-.052,.845),(0,-.12,-1),(-s,0,0),-s),.02)
    return f
# ---- the emperor's toga
PV=(.13,1.50)
def edge(P):   # >0 : below the diagonal border (covered by toga)
    x,z=P[...,0],P[...,2];xx=np.clip(x,-.32,.14);zb=np.interp(xx,np.linspace(-.32,.14,24),1.10+.38*(np.linspace(0,1,24))**1.55);return zb+np.clip(x-.09,0,1)*2.5-z
def toga(P):
    x,y,z=P[...,0],P[...,1],P[...,2]
    base=smax(loft(P,SK1),z-1.435,.03);base=smin(base,cap(P,(.13,.005,1.40),(.20,.0,1.375),.075,.075),.05)
    EL,WR=(.275,-.02,1.155),(.205,-.225,1.150)
    arm=cap(P,(.20,.0,1.37),EL,.075,.085);base=smin(base,arm,.05)
    T0=tpar(P,EL,WR)
    fore=cap(P,EL,WR,.085,.062);sag=cap(P,(.275,-.02,1.04),(.255,-.18,1.0),.07,.055);fo=smin(fore,sag,.09)
    hang=loft(P-v(.27,-.07,0),[(.3,.075,.12),(.9,.07,.115),(1.05,.04,.06)]);hang=smax(hang,z-1.15,.04);fo=smin(fo,hang,.06);fo=smax(fo,(T0-1.08)*.21,.01);base=smin(base,fo,.05)
    dx,dz=x-PV[0],PV[1]-z;rho=np.hypot(dx,dz);ph=np.arctan2(dz,-dx)               # 0 = toward his right, pi/2 = down, pi= outward
    ph2=ph+.55*np.exp(-rho/.25)-.32*rho+.10*np.sin(5*rho+2*ph)
    u=ph2*15+.9*np.sin(ph2*4.3)+.35*np.sin(rho*9);r1=(np.sin(u)**2+.055)**.42;r2=.5+.5*np.sin(u*2.2+1.)
    amp=.030*ss(rho,.02,.22)*(.45+.55*ss(ph,.35,1.0))
    f=base-.016-amp*(r1-.55)-.0035*r2*ss(rho,.05,.2)
    front=ss(-y,-.02,.03)
    f=smax(f,-edge(P)*.8,.008)
    # sleeve opening at the wrist
    d=v(*WR)-v(*EL);t=tpar(P,EL,WR);op=np.maximum(cap(P,EL,tuple(v(*WR)+d*.5),.05,.05),(.6-t)*.2)
    op2=np.maximum(cap(P,(.24,-.10,1.03),(.225,-.30,1.01),.045,.05),-(y+.10));f=np.maximum(f,-np.minimum(op,op2));
    return np.maximum(np.maximum(f,-neckcut(P,.07)),.3-z)
def togatrim(P):       # small near the border
    EL,WR=(.275,-.02,1.155),(.205,-.225,1.150);t=tpar(P,EL,WR);a=edge(P);b=np.where((P[...,2]<1.3)&(P[...,1]<-.17)&(P[...,0]>.13)&(cap(P,EL,WR,0.)<.17),(1.10-t)*.21,9);return np.minimum(a,b)
def emphand(P):
    WR=(.212,-.21,1.150);f=cap(P,(.27,-.05,1.155),WR,.034,.027);return smin(f,hand(P,(.200,-.235,1.145),(-.80,-.55,-.28),(-.2,.45,-.85),1,curl=.45,s=1.02),.02)
def emparm(P):         # right fore-arm, modelled raised: elbow at origin, pointing +x and forward
    f=cap(P,(0,0,0),(.13,-.17,-.01),.040,.027);return smin(f,hand(P,(.135,-.176,-.008),(.84,-.52,.02),(.05,.10,1),1,curl=.30,s=1.06,spread=.35),.02)
# ---- people of the hall
def person(kind,pose,seed,hw=1.):
    long=kind=='dress';hem=.075 if long else .50
    top=[(1.025,.150*hw,.105),(1.07,.178*hw,.135),(1.13,.182*hw,.140),(1.28,.198*hw,.136),(1.375,.172*hw,.112),(1.44,.095,.082),(1.48,.066,.066)]
    sk=[(hem,.235 if long else .205,.185 if long else .165),(.75,.200,.155),(.93,.178*hw,.135),(1.0,.155*hw,.110),(1.03,.150*hw,.105)]
    if not long:sk=[(hem,.215,.165),(.78,.19,.145),(.93,.172*hw,.128),(1.0,.152*hw,.108),(1.03,.150*hw,.105)]
    def cloth(P):
        th=np.arctan2(P[...,1],P[...,0]);z=P[...,2]
        a=np.maximum(loft(P,sk)-(.011 if long else .009)*ss(-z,-1.0,-.6)*folds(th,seed,15)-.003*folds(th,seed+5,23),z-1.03);a=np.maximum(a,hem+.006*folds(th,seed,9)-z)
        b=np.maximum(loft(P,top)-.0045*ss(-z,-1.2,-1.06)*folds(th,seed+3,24)-.004*ss(-z,-1.33,-1.2)*folds(th,seed+7,9),1.02-z)
        f=np.minimum(a,b)
        for s in(-1,1):
            A,B=(s*.14,.005,1.365),(s*.262,-.012 if pose!='face' else -.05,1.165);sl=cap(P,A,B,.066,.076)
            ph=np.arctan2(P[...,1],(P[...,0]-s*.22)*s);t=tpar(P,A,B);sl=smax(sl-.004*np.sin(6*ph+seed)*ss(t,.3,1),(t-1)*.25,.006);f=smin(f,sl,.045)
            f=np.maximum(f,-np.maximum(cap(P,A,tuple(v(*B)+(v(*B)-v(*A))*.3),.05,.066),(.85-t)*.25))
        return np.maximum(np.maximum(f,-neckcut(P,.064)),z-1.47)
    def skin(P):
        f=np.full(P.shape[:-1],9.)
        for s in(-1,1):
            sh=(s*.222,-.004,1.262) if pose!='face' else (s*.218,-.02,1.262)
            if pose=='clasp':el=(s*.268,-.03,1.09);wr=(s*.055,-.205,.985+.012*s);h=dict(dr=(-s*.86,-.10,-.42),nr=(0,1,.1),curl=.35)
            elif pose=='face':el=(s*.235,-.15,1.10);wr=(s*.062,-.20,1.33);h=dict(dr=(-s*.16,.10,1),nr=(-s*.25,1,-.1),curl=.18)
            else:el=(s*.272,.0,1.09);wr=(s*.283,-.055,.85);h=dict(dr=(0,-.12,-1),nr=(-s,0,0),curl=.3)
            a=smin(cap(P,sh,el,.041,.037),cap(P,el,wr,.036,.025),.03);a=smin(a,hand(P,wr,h['dr'],h['nr'],-s if pose!='down' else -s,curl=h['curl'],s=.98,spread=.3 if pose=='face' else 0),.018);f=np.minimum(f,a)
            f=np.minimum(f,smin(cap(P,(s*.085,.01,.60),(s*.095,.015,.10),.055,.032),ell(P,(s*.10,-.055,.035),(.042,.115,.038)),.04))
        return np.maximum(f,.012-P[...,2])
    return cloth,skin
