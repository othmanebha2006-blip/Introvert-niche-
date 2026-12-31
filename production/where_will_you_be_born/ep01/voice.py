# clean + smooth voice: no cuts, no speed change. rumble filter, less boom, more clarity, even lines, soft compression, softer "s"
import numpy as np, soundfile as sf, scipy.signal as ss, re, subprocess
v,sr=sf.read("voice_in.wav"); raw=v.copy()
def peq(x,f,g,q):
    A=10**(g/40);w=2*np.pi*f/sr;a=np.sin(w)/2/q;c=np.cos(w)
    return ss.lfilter(np.array([1+a*A,-2*c,1-a*A])/(1+a/A),np.array([1,-2*c/(1+a/A),(1-a/A)/(1+a/A)]),x)
v=ss.sosfiltfilt(ss.butter(2,65,'hp',fs=sr,output='sos'),v)
for f,g,q in((170,-1.5,.8),(400,-1.2,1.0),(3300,-2.2,.8),(9500,1.0,.7)): v=peq(v,f,g,q)
def env(x,ms):
    n=int(ms/1000*sr); k=np.hanning(n); return np.sqrt(ss.fftconvolve(x**2,k/k.sum(),'same').clip(1e-12))
# even out the lines (half way to the middle level, at most 2.5 dB)
e=subprocess.run("ffmpeg -hide_banner -i voice_in.wav -af silencedetect=n=-38dB:d=0.25 -f null -",shell=True,capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",e)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",e)]
seg=[(a,b) for a,b in zip([0]+en,st+[len(v)/sr]) if b-a>.15]
L=[20*np.log10(np.sqrt((v[int(a*sr):int(b*sr)]**2).mean())) for a,b in seg]; m=np.median(L); g=np.ones(len(v)); print("line levels before",round(min(L)-m,1),round(max(L)-m,1))
pts=[];val=[]
for (a,b),l in zip(seg,L):
    c=float(np.clip((m-l)*.6,-2.5,2.5)); pts+=[a-.03,b+.03]; val+=[c,c]
g=10**(np.interp(np.arange(len(v))/sr,pts,val)/20); v=v*g
L2=[20*np.log10(np.sqrt((v[int(a*sr):int(b*sr)]**2).mean())) for a,b in seg]; print("after",round(min(L2)-np.median(L2),1),round(max(L2)-np.median(L2),1))
# soft compression 2:1
lev=20*np.log10(env(v,30)); th=np.percentile(lev[lev>-45],55); v=v*10**(np.minimum(0,-(lev-th)*.5)/20)
# de-ess: only when 5.5-10 kHz jumps out
b=ss.sosfiltfilt(ss.butter(2,[5500,10500],'bp',fs=sr,output='sos'),v); r=20*np.log10(env(b,8))-20*np.log10(env(v,60)); 
eb=20*np.log10(env(b,8)); t0=np.percentile(eb[lev>-45],93); red=np.minimum(0,-(eb-t0)*.65).clip(-8,0); red=ss.fftconvolve(red,np.hanning(240)/np.hanning(240).sum(),'same'); v=v+b*(10**(red/20)-1)
v*=10**(-18/20)/np.sqrt((v[np.abs(v)>.01]**2).mean()); print("peak",np.abs(v).max(),"max de-ess",red.min())
v=np.tanh(v/.95)*.95*1.0 if np.abs(v).max()>.95 else v
sf.write("voice_clean.wav",v,sr)
def sp(x):
    X=(np.abs(np.fft.rfft(x[:len(x)//4096*4096].reshape(-1,4096)*np.hanning(4096),axis=1))**2).mean(0);f=np.fft.rfftfreq(4096,1/sr);T=X.sum()
    return [round(10*np.log10(X[(f>=a)&(f<b)].sum()/T),1) for a,b in((20,65),(65,300),(300,1000),(1000,2500),(2500,5500),(5500,10500))]
print("raw  ",sp(raw));print("clean",sp(v)); print("same length",len(raw)==len(v))
