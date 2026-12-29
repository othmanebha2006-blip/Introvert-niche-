import sys; sys.path.insert(0,"../build")
import numpy as np, soundfile as sf, subprocess
from sfx import *
import json;Q=json.load(open('map.json'));D,OFF,CUT,EX=Q['D'],Q['OFF'],Q['CUT'],Q['EX'];mp=lambda x:float(np.interp(x,[a for a,b in Q['A']],[b for a,b in Q['A']])); N=int(D*SR)
v,sr=sf.read("voice_tight.wav"); assert sr==SR
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
V=np.zeros(N); f=int(.02*SR); A=1.6
p1=v[int(A*SR):int(CUT*SR)].copy(); p1[:f]*=np.linspace(0,1,f); i=int((A+OFF)*SR); V[i:i+len(p1)]=p1
p2=v[int(CUT*SR):]; i=int((CUT+OFF+EX)*SR); m=min(len(p2),N-i); V[i:i+m]=p2[:m]; print("cut",m<len(p2),"join",rm(v[int(CUT*SR)-900:int(CUT*SR)+900]),"start",rm(v[int(A*SR)-900:int(A*SR)+900]))
V*=10**(-18/20)/np.sqrt((V[np.abs(V)>.01]**2).mean())
tr=np.zeros((N,2)); h,_=sf.read("hook48_v3.wav"); t=np.arange(len(h))/SR
tr[:len(h)]+=h*(10**(np.interp(t,[3.93,4.08,4.7,4.9],[0,-6,-6,-9])/20)*np.interp(t,[5.5,6.6],[1,0]))[:,None]
def seg(a,b,gain,**k):
    x=drone_bed(b-a,'A',**k); i=int(a*SR); x=duck(x,V[i:i+len(x)]); tr[i:i+len(x)]+=x*10**(gain/20)
seg(5.4,mp(45.2),-1,lift_db=1,end_swell=.2,seed=41); TW=mp(61.95)
seg(mp(44.9),TW,-1.5,lift_db=2.5,end_swell=.35,seed=52)
i=int(TW*SR); tr[i-f:i]*=np.linspace(1,0,f)[:,None]; tr[i:]=0
q=np.asarray(stab_impact('A',3.0)); e=np.interp(np.arange(len(q))/SR,[.8,1.4,3],[1,.3,0]); q=q*(e[:,None] if q.ndim>1 else e); place(tr,q,mp(63.4),-6)
seg(mp(64.4),mp(75.0),-4,build=False,seed=63)
for x in(47.24,47.5,47.76): place(tr,knock('door'),mp(x),-13)
M=tr+V[:,None]
for _ in range(4):
    sf.write("m.wav",M,SR); o=subprocess.run("ffmpeg -hide_banner -i m.wav -af ebur128=peak=true -f null -",shell=True,capture_output=True,text=True).stderr
    L=float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); print("LUFS",L,o.split("Peak:")[-1].strip()[:12]); M=limit(M*10**((-15.5-L)/20),-1.5)
sf.write("mix.wav",M,SR)
for p in range(4,int(D)-1,4):
    q=slice(p*SR,min(N,(p+4)*SR)); z=np.abs(V[q])>.01; print(p,round(rm(V[q][z])-rm(tr[q][z]),1),end=" | ")
