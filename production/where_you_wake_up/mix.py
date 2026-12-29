import numpy as np, soundfile as sf, scipy.signal as ss, librosa, subprocess
from sfx import *
D=10.0; HIT=2.25; TW=9.02
v,_=sf.read("voice_deep.wav"); v=v[:int(D*SR)]
f0,_,_=librosa.pyin(ss.resample_poly(v,1,3).astype(np.float32),fmin=60,fmax=300,sr=16000); print("median f0",np.nanmedian(f0))
# voice chain
v=ss.sosfilt(ss.butter(2,80,'hp',fs=SR,output='sos'),v)
def peq(x,f,g,q):
    A=10**(g/40);w=2*np.pi*f/SR;a=np.sin(w)/2/q;c=np.cos(w)
    return ss.lfilter(np.array([1+a*A,-2*c,1-a*A])/(1+a/A),np.array([1,-2*c/(1+a/A),(1-a/A)/(1+a/A)]),x)
v=peq(v,270,-2,1);v=peq(v,3400,2.5,.9)
env=np.sqrt(ss.lfilter([1-np.exp(-1/(.02*SR))],[1,-np.exp(-1/(.02*SR))],v**2)+1e-12); lev=20*np.log10(env/ (env.max()))
gr=np.minimum(0,-(lev+16)*(1-1/3)); gr=ss.filtfilt(*ss.butter(1,12,fs=SR),gr); v=v*10**(gr/20)
sp=np.abs(v)>.01; v*=10**(-18/20)/np.sqrt((v[sp]**2).mean())
v=np.clip(v,-.8,.8)
tr=np.zeros((int(D*SR),2))
def add(x,t,g=0): place(tr,x,t,g)
add(globe_spin(1.95),0.03); 
h=hook_drone(2.1,'A'); add(h,0)
add(riser(1.0,'A'),1.05)
tr[int(2.07*SR):int(HIT*SR)]=0
add(stab_impact('A',3.0),HIT)
bed=drone_bed(TW-3.8,'A'); bed=duck(bed,v[int(3.8*SR):int(TW*SR)]); n=int(.5*SR); bed[:n]*=np.linspace(0,1,n)[:,None]; add(bed,3.8,-3); print("bed rms",20*np.log10(np.sqrt((bed[SR:]**2).mean())*10**(-3/20)), "voice rms",20*np.log10(np.sqrt((v[np.abs(v)>.01]**2).mean())))
add(cloth(.3),7.22,-2); add(low_growl(.9),8.28,-7)
a=int(TW*SR); f=int(.02*SR); tr[a-f:a]*=np.linspace(1,0,f)[:,None]; tr[a:]=0
m=tr+v[:,None]*1.0
for _ in range(3):
    sf.write("m.wav",m,SR); o=subprocess.run("ffmpeg -hide_banner -i m.wav -af ebur128=peak=true -f null -",shell=True,capture_output=True,text=True).stderr
    L=float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); print("LUFS",L, o.split("Peak:")[-1].strip()[:12]); m=limit(m*10**((-15.5-L)/20),-1.5)
sf.write("mix.wav",m,SR)
