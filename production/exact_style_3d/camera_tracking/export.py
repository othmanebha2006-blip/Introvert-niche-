from world import *
import json
from scipy.spatial.transform import Rotation as Ro
from scipy.interpolate import PchipInterpolator as Pc
from scipy.signal import savgol_filter as sg
np.set_printoptions(suppress=True,precision=3)
H=json.load(open('hall.json'));K=sorted(map(int,H['cams']))
ks=sorted(IM);Rs=[];Cs=[]
for f in ks:
    R,t=pose(f);Rs.append(R@A.T);Cs.append(W(-R.T@t))
Rs=np.array(Rs);Cs=np.array(Cs)
kf=np.array(ks)+1
dC=[];dR=[]
for k in K:
    i=np.argmin(abs(kf-k)) 
    # interpolate sub pose at k
    j=np.searchsorted(kf,k);j=min(max(j,1),len(kf)-1);a=(k-kf[j-1])/(kf[j]-kf[j-1]);a=min(max(a,0),1)
    C=Cs[j-1]*(1-a)+Cs[j]*a;q=Ro.from_matrix(Rs[j]@Rs[j-1].T).as_rotvec();R=Ro.from_rotvec(q*a).as_matrix()@Rs[j-1]
    R1,C1=map(np.array,H['cams'][str(k)]);dC.append(C1-C);dR.append(Ro.from_matrix(R1@R.T).as_rotvec())
K2=[292]+K;dC=np.array([[0,0,0]]+dC);dR=np.array([[0,0,0]]+dR)
pc,pr=Pc(K2,dC),Pc(K2,dR);R2=[];C2=[]
for f,R,C in zip(kf,Rs,Cs):
    g=np.clip(f,292,440);C2.append(C+pc(g));R2.append(Ro.from_rotvec(pr(g)).as_matrix()@R)
R2=np.array(R2);C2=np.array(C2)
from scipy.spatial.transform import Slerp
F_=np.arange(1,451);g=np.clip(F_,kf[0],kf[-1])
Ci=np.stack([Pc(kf,C2[:,i])(g) for i in range(3)],1)
rv=[];base=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
q=Ro.from_matrix(R2@base.T).as_rotvec();Ri=np.stack([Pc(kf,q[:,i])(g) for i in range(3)],1)
Cg=sg(Ci,7,2,axis=0);Rg=sg(Ri,7,2,axis=0)
print('jitter mm',np.abs(np.diff(Cg,2,axis=0)).max(0)*1000)
Rm=Ro.from_rotvec(Rg).as_matrix()@base
np.savez('cams.npz',R=Rm,C=Cg,F=F)
def ry(f,x,y):
    R=Rm[f-1];return Cg[f-1],R.T@np.array([(x-288)/F,(y-512)/F,1.])
def tri(o):
    M=np.zeros((3,3));b=np.zeros(3)
    for f,x,y in o:
        C,D=ry(f,x,y);D=D/np.linalg.norm(D);P=np.eye(3)-np.outer(D,D);M+=P;b+=P@C
    return np.linalg.solve(M,b)
def pj(f,p):
    q=Rm[f-1]@(np.array(p)-Cg[f-1]);return np.round([288+F*q[0]/q[2],512+F*q[1]/q[2],q[2]],2)
sun=[(284,410,326,43),(291,367,342,42),(300,352,339,47),(312,358,273,66),(325,361,243,100),(341,359,284,105),(355,360,370,101),(360,390,486,90),(365,466,543,80),(370,556,502,76),(440,585,353,75)]
p=tri([s[:3] for s in sun]);print('sun',p)
for f,x,y,r in sun:
    c=pj(f,p);print(f,(x,y),c,'R est',round(r*c[2]/F,3))
def pl(f,x,y,ax,v):
    C,D=ry(f,x,y);return C+D*(v-C[ax])/D[ax]
for f in(1,22,101,246,270):print('cam',f,Cg[f-1])
print('emp head',pl(101,107,341,1,-.85),pl(101,107,463,1,-.85),pl(22,82,254,1,-.85))
print('r head',pl(101,428,348,1,-.85),pl(101,428,462,1,-.85),pl(22,457,260,1,-.85),pl(1,257,272,1,-.85))
print('tri emp top',tri([(22,82,254),(101,107,341),(246,115,347),(270,87,515)]),'r top',tri([(1,257,272),(22,457,260),(101,428,348),(246,435,355),(270,415,517)]),'collar bottom',tri([(1,257,718),(22,457,483),(101,430,534),(270,415,718)]),'counter?',tri([(22,288,685),(101,288,702),(246,288,709),(270,288,943)]))
print('counter panel',pl(101,268,830,1,-1.3),pl(101,210,830,1,-1.3),pl(22,248,850,1,-1.3),pl(22,172,850,1,-1.3))
print('ceil stars',tri([(277,280-10,73),(284,203,78),(291,142,72),(300,97,31)]),tri([(277,400,77),(284,338,86),(291,290,83),(300,267,47)]),tri([(284,190,134),(291,132,128),(300,92,99),]),tri([(284,305,140),(291,256,136),(300,228,109)]))
print('wall top',tri([(277,288,130),(284,288,355)]),'opening right edge', pl(277,533,615,1,0),pl(270,560,440,1,0),'wall top front',pl(277,288,130,1,-.15),'dentil bot',pl(277,288,240,1,-.1),pl(277,288,205,1,-.1))
print('pulley',tri([(277,460,120),(284,402,135),(291,355,140),(300,337,113)]))
