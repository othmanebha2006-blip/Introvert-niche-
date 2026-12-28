import numpy as np,json
from world import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(suppress=True,precision=3)
CL={300:dict(WTR=(255,303),WBR=(256,601),r2=(383,253),r3=(457,226),r4=(547,182),t3=(49,563),t4=(149,582),t5=(240,622)),
312:dict(WTR=(243,230),WBR=(246,565),b1=(329,590),b2=(382,637),b3=(463,711),r2=(400,163),r3=(487,118),MBR=(225,615),MFR=(375,878),FE=(0,955),t4=(109,558),f4=(112,768),t5=(217,609),f5=(202,838),pan=(370,736)),
325:dict(WTR=(219,178),WBR=(224,549),b1=(313,572),b2=(382,617),b3=(486,705),r2=(397,42),MBR=(197,598),MFR=(410,982),t5=(134,525),f5=(145,885),pan=(386,723),t4=(12,478)),
341:dict(WTR=(219,190),WBR=(221,560),b1=(313,580),b2=(381,622),b3=(502,705),r1=(315,136),r2=(394,43),MBR=(192,604),MFR=(424,965),t5=(111,468),f5=(127,866),pan=(396,664)),
355:dict(WTR=(249,202),WBR=(250,575),b1=(343,599),b2=(408,650),b3=(500,739),r1=(341,148),r2=(416,66),MBR=(221,622),t5=(130,541),f5=(138,912),t4=(10,497),pan=(381,750)),
360:dict(WTR=(345,192),WBR=(345,577),b1=(430,612),b2=(480,677),r1=(446,137),r2=(518,74),MBR=(302,631),t4=(91,554),f4=(97,829),t5=(187,619),f5=(193,930),pan=(375,839)),
365:dict(WTR=(507,131),WBR=(487,545),t2=(67,470),f2=(71,633),t3=(127,505),f3=(139,712),t4=(213,559),f4=(213,800),t5=(288,638),f5=(288,902),pan=(428,846),MBR=(421,608),MFR=(436,1018),FE=(0,962)),
370:dict(WBL=(75,430),t1=(106,340),f1=(117,508),t2=(176,385),f2=(182,552),t3=(238,434),f3=(242,635),t4=(316,500),f4=(310,731),t5=(381,585),f5=(374,828),pan=(498,788),MFR=(505,943),FE=(0,848),LE=(0,570)),
375:dict(WBL=(93,313),t1=(128,223),f1=(135,405),t2=(203,272),f2=(207,453),t3=(267,330),f3=(270,547),t4=(347,405),f4=(337,643),t5=(415,496),f5=(403,737),pan=(515,697),MFR=(512,848),FE=(0,742)),
440:dict(WBL=(81,234),t1=(116,137),f1=(127,331),t2=(190,189),f2=(198,382),t3=(269,250),f3=(269,481),t4=(352,326),f4=(343,580),t5=(419,422),f5=(407,673),pan=(520,630),MFR=(523,793),FE=(0,686),LE=(0,402))}
FR=sorted(CL)
def cam0(f):
    g=min(IM,key=lambda k:abs(k-(f-1)));R,t=pose(g);return R@A.T,W(-R.T@t)
# structure vector
N=['zf','yw','xr','xl','zt','zb','xc','yc','dy','zr','mx0','mx1','my0','my1','px','py','pz']+[f'{a}{i}' for i in range(1,6) for a in('X','Y','H')]
s0=dict(zf=-3,yw=13,xr=1.5,xl=-4,zt=1.5,zb=-2.2,xc=4,yc=12,dy=-1.8,zr=1.5,mx0=-4,mx1=2.5,my0=6,my1=11.5,px=3,py=7,pz=-2)
for i in range(1,6):s0.update({f'X{i}':-2+i*.8,f'Y{i}':11.5-i*.9,f'H{i}':1.75})
def P3(s,k):
    zf=s['zf']
    if k[0]=='W':return(s['xl'] if k[2]=='L' else s['xr'],s['yw'],s['zt'] if k[1]=='T' else s['zb'])
    if k[0]=='b':return(s['xc'],s['yc']+(int(k[1])-1)*s['dy'],zf)
    if k[0]=='r':return(s['xc'],s['yc']+(int(k[1])-1)*s['dy'],s['zr'])
    if k[0]=='M':return(s['mx1'],s['my1'] if k[1]=='B' else s['my0'],zf)
    if k=='pan':return(s['px'],s['py'],s['pz'])
    i=k[1];return(s['X'+i],s['Y'+i],zf+(s['H'+i] if k[0]=='t' else 0))
nS=len(N)
x0=[s0[n] for n in N];C0={}
for f in FR:
    R,C=cam0(f);C0[f]=C;x0+=[*Ro.from_matrix(R).as_rotvec(),*C]
def unpack(x):
    s=dict(zip(N,x));c={f:(Ro.from_rotvec(x[nS+6*i:nS+6*i+3]).as_matrix(),x[nS+6*i+3:nS+6*i+6]) for i,f in enumerate(FR)};return s,c
def proj(R,C,p):
    q=R@(np.array(p)-C);z=max(q[2],.1);return np.array([288+F*q[0]/z,512+F*q[1]/z]),q[2]
def res(x,full=False):
    s,c=unpack(x);e=[];lab=[]
    for f in FR:
        R,C=c[f]
        for k,uv in CL[f].items():
            if k in('FE','LE'):   # lies on the front / left map edge
                d=R.T@np.array([(uv[0]-288)/F,(uv[1]-512)/F,1]);T=(s['zf']-C[2])/(d[2] if abs(d[2])>1e-3 else -1e-3);p=C+T*d
                e+=[(p[1]-s['my0'])*60] if k=='FE' else [(p[0]-s['mx0'])*60];lab.append((f,k,abs(e[-1])))
            else:
                p,z=proj(R,C,P3(s,k));d=(p-uv);d=d if z>.1 else d+500;e+=list(d);lab.append((f,k,np.hypot(*d)))
        if f==300:e+=list((C-C0[f])*150)
        if f==312:e+=list((C-C0[f])*15)
    e+=[(s[f'H{i}']-1.74)*80 for i in range(1,6)]+[(s['zb']-s['zf']-.12)*400]
    return lab if full else np.array(e)
x=np.array(x0,float)
for fs in(60,15,4):
    r=least_squares(res,x,loss='soft_l1',f_scale=fs,x_scale='jac',max_nfev=400);x=r.x;print('cost',r.cost)
s,c=unpack(x)
print({k:round(v,2) for k,v in s.items()})
L=res(x,True)
for f in FR:print(f,'C',c[f][1],'fwd',c[f][0][2],'px',{k:round(v,1) for g,k,v in L if g==f})
json.dump(dict(s={k:float(v) for k,v in s.items()},cams={str(f):[c[f][0].tolist(),c[f][1].tolist()] for f in FR}),open('hall.json','w'))
print('median px',np.median([v for _,_,v in L]))
