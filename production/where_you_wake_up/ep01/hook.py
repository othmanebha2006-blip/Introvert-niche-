# reference hook (user's request): voice line + wheel clicks + riser + hit; voice of the old place name removed after the hit
import numpy as np, soundfile as sf, scipy.signal as ss
a,sr=sf.read("../ref/v1_44k.wav"); b,_=sf.read("../ref/v3_44k.wav")
if a.ndim==1:a=np.c_[a,a];b=np.c_[b,b]
n=int(7.6*sr); a=a[:n]; b=b[:n]
x=slice(int(4.41*sr),int(4.7*sr)); m=ss.correlate(b[x,0],a[x,0],'full'); lag=m.argmax()-(len(a[x])-1)
g=(a[x]*b[x]).sum()/(a[x]**2).sum(); print("lag",lag,"gain dB",20*np.log10(g),"resid dB",10*np.log10(((b[x]-g*a[x])**2).sum()/(b[x]**2).sum()))
a=a*g
f=dict(nperseg=2048,noverlap=1536)
out=b.copy()
for c in (0,1):
    _,_,A=ss.stft(a[:,c],sr,**f);_,_,B=ss.stft(b[:,c],sr,**f)
    M=np.where(np.abs(A)<np.abs(B),A,B); _,y=ss.istft(M,sr,**f); out[:,c]=y[:n]
s=int(4.62*sr); w=int(.04*sr); mix=np.zeros(n); mix[s:]=1; mix[s-w:s]=np.linspace(0,1,w)
h=b*(1-mix[:,None])+out*mix[:,None]
h=ss.resample_poly(h,160,147,axis=0); sf.write("hook48.wav",h,48000)
def r(y,p,q,fs): z=y[int(p*fs):int(q*fs)];return round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)
for p,q in ((0,1.75),(1.8,3.3),(4.22,4.38),(4.39,4.6),(4.72,5.2),(5.3,5.9),(6,6.96),(7,7.2),(7.25,7.5)): print(p,q,"v1",r(a,p,q,sr),"v3",r(b,p,q,sr),"clean",r(h,p,q,48000))
