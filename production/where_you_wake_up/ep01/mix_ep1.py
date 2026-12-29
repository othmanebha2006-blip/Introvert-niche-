# EP01 mix: reference hook + the user's own voice (gain only, no cuts, no effects) + original dark bed
import sys; sys.path.insert(0,"../build")
import numpy as np, soundfile as sf, subprocess
from sfx import *
D=77.2; OFF=2.84; CUT=63.2; EX=1.1
v,sr=sf.read("voice_in.wav"); assert sr==SR==48000
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
N=int(D*SR); V=np.zeros(N)
a,c=int(1.6*SR),int(CUT*SR); f=int(.02*SR)          # 1.6 s: silence between the old hook line and "India"
p1=v[a:c].copy(); p1[:f]*=np.linspace(0,1,f)
s=int((1.6+OFF)*SR); V[s:s+len(p1)]=p1
p2=v[c:]; s=int((CUT+OFF+EX)*SR); m=min(len(p2),N-s); V[s:s+m]=p2[:m]
print("join level dB",rm(v[c-960:c+960]))
sp=np.abs(V)>.01; V*=10**(-18/20)/np.sqrt((V[sp]**2).mean())
tr=np.zeros((N,2))
h,_=sf.read("hook48.wav"); g=np.ones(len(h)); t=np.arange(len(h))/SR
g*=10**(np.interp(t,[4.6,4.75,5.4,5.6],[0,-6,-6,-9])/20)*np.interp(t,[6.2,7.3],[1,0]); tr[:len(h)]+=h*g[:,None]
def seg(t0,t1,gain,**k):
    b=drone_bed(t1-t0,'A',**k); i=int(t0*SR); b=duck(b,V[i:i+len(b)]); tr[i:i+len(b)]+=b*10**(gain/20)
TW=64.86
seg(6.0,49.0,-1,lift_db=2.5,end_swell=.35)             # life at 7 and 15, climbs to HUSBAND EATER
place(tr,stab_impact('A',3.0),48.98,-14)
seg(50.0,TW,-1,lift_db=4,end_swell=.55,seed=21)       # 25: climbs, stops dead before "It's in front of you"
i=int(TW*SR); tr[i-f:i]*=np.linspace(1,0,f)[:,None]; tr[i:]=0
q=stab_impact('A',3.0); q=q*(np.interp(np.arange(len(q))/SR,[.9,1.5,3],[1,.35,0])[:,None] if q.ndim>1 else np.interp(np.arange(len(q))/SR,[.9,1.5,3],[1,.35,0])); place(tr,q,66.1,-2)               # the silent beat
seg(67.2,74.2,-4,build=False,seed=33)
M=tr+V[:,None]
for _ in range(4):
    sf.write("m.wav",M,SR); o=subprocess.run("ffmpeg -hide_banner -i m.wav -af ebur128=peak=true -f null -",shell=True,capture_output=True,text=True).stderr
    L=float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); print("LUFS",L,o.split("Peak:")[-1].strip()[:12]); k=10**((-15.5-L)/20); M=limit(M*k,-1.5)
sf.write("mix.wav",M,SR); sf.write("bed_only.wav",tr,SR)
for p in range(5,77,4):
    q=slice(p*SR,(p+4)*SR); w=V[q][np.abs(V[q])>.01]; print(p,"voice",round(rm(w),1),"bed",round(rm(tr[q]),1),"diff",round(rm(w)-rm(tr[q][np.abs(V[q])>.01]),1))
