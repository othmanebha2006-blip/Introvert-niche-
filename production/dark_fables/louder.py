# louder.py <in.wav 48k mono> <out.wav> <gain dB> : same voice, only louder. No timing, tone or pause change.
# One fixed gain; the few peaks that would distort are turned down for about 2 ms each.
import sys,numpy as np,soundfile as sf
from scipy.ndimage import minimum_filter1d,uniform_filter1d
from scipy.signal import resample_poly
a,R=sf.read(sys.argv[1]);dB=float(sys.argv[3]);y=a*10**(dB/20);C=10**(-1.3/20)
pk=abs(resample_poly(y,4,1))[:4*len(y)].reshape(-1,4).max(1)
need=np.minimum(1,C/np.maximum(pk,1e-9));w=97
g=uniform_filter1d(uniform_filter1d(minimum_filter1d(need,2*w+1),w),w)
y=y*g;sf.write(sys.argv[2],y,R,subtype='PCM_24')
k=len(a)//2400;f=lambda z:np.sqrt((z[:k*2400].reshape(k,2400)**2).mean(1));m=f(a)>.01;d=20*np.log10(f(y)[m]/f(a)[m])
print('length identical',len(a)==len(y),'| gain per 50 ms: median %.2f, min %.2f, max %.2f dB'%(np.median(d),d.min(),d.max()),'| untouched samples %.1f%%'%(100*(g>.999).mean()))
