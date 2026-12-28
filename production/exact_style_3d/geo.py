import sys;sys.path.insert(0,'.')
from figs import *;import time
from concurrent.futures import ProcessPoolExecutor
def sv(n,fn,lo,hi,h,**at):
    t=time.time();V,F=mesh(fn,lo,hi,h);np.savez(f'm_{n}.npz',v=V.astype(np.float32),f=F.astype(np.int32),**{k:g(V).astype(np.float32) for k,g in at.items()});return n,len(V),round(time.time()-t,1)
def job(j):
    if j=='head':return sv('head',head,(-.12,-.14,1.36),(.12,.16,1.77),.003)
    if j=='tunN':return sv('tunN',tunic,(-.44,-.26,.42),(.44,.26,1.5),.0042,trim=lambda V:(1-sleeve_t(V))*.28)
    if j=='tunE':return sv('tunE',lambda P:tunic(P,4,flare=.082,amp=.008,drop=1.19,wide=.268),(-.42,-.24,.6),(.42,.24,1.5),.0042,trim=lambda V:(1-sleeve_t(V,1.19,.268,.082))*.28)
    if j=='arms':return sv('arms',arms_down,(-.36,-.13,.62),(.36,.09,1.42),.0038)
    if j=='toga':return sv('toga',toga,(-.36,-.32,.45),(.46,.26,1.56),.0034,trim=togatrim)
    if j=='emph':return sv('emph',emphand,(-.05,-.40,.98),(.34,.02,1.24),.0022)
    if j=='empa':return sv('empa',emparm,(-.06,-.36,-.12),(.36,.06,.14),.0022)
    k={'p1':('tunic','face',11),'p2':('dress','clasp',22),'p3':('tunic','down',33),'p4':('tunic','down',44),'p5':('dress','clasp',55)}[j[:2]]
    c,s=person(*k)
    if j[2]=='c':return sv(j,c,(-.40,-.26,.03),(.40,.24,1.5),.0050)
    return sv(j,s,(-.36,-.34,0),(.36,.12,1.62),.0044)
J=['toga','tunN','tunE','arms','head','emph','empa']+[f'p{i}{x}' for i in range(1,6) for x in'cs']
if __name__=='__main__':
    with ProcessPoolExecutor(3) as e:
        for r in e.map(job,sys.argv[1:] or J):print(*r,flush=True)
