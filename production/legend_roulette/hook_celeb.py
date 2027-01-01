# hook_celeb.py WORKDIR : the spoken hook of the celebrity series, "You just won a day with a celebrity, and it's... it's... it's..."
# needs h.wav (hook of the rapper series), a.wav and b.wav (the user's two takes of the new sentence), all mono 48 kHz
# writes merged.wav ("You just won a" and "and it's" from the rapper hook, "day with a celebrity" from the user: joined in the silent stop before "day", where both voices have the same pitch) and own.wav (whole sentence from the user, "and it's" from the rapper hook)
import sys,json,subprocess,numpy as np,scipy.io.wavfile as w
from scipy.signal import welch,firwin2,fftconvolve
W=sys.argv[1]+'/';SR=48000;L=lambda f:w.read(W+f)[1]/32768.
h,a,b=L('h.wav'),L('a.wav'),L('b.wav')
def zero(x,t,r=.006): # quietest zero crossing near t
    i=int(t*SR);k=int(r*SR);z=[j for j in range(max(96,i-k),min(len(x)-2,i+k)) if x[j]<=0<x[j+1]];return min(z,key=lambda j:abs(x[max(0,j-96):j+96]).mean()) if z else i
def spec(x):
    f,p=welch(x,SR,nperseg=4096);q=10*np.log10(p+1e-14);c=np.geomspace(90,15000,26);return c,np.array([q[(f>=k/1.25)&(f<=k*1.25)].mean() for k in c])
def match(x,ref,amt=.75,cap=7): # same tone colour as ref
    c,p=spec(x);_,r=spec(ref);d=r-p;d=np.clip((d-np.median(d))*amt,-cap,cap);d=np.convolve(np.pad(d,1,'edge'),[.25,.5,.25],'valid');t=firwin2(1025,np.r_[0,c,SR/2],10**(np.r_[d[0],d,d[-1]]/20),fs=SR);return fftconvolve(x,t,'same')
def rms(x):x=x[abs(x)>.02*abs(x).max()];return np.sqrt((x**2).mean())
def join(P): # [(signal,start,end,gap before)], crossfade 8 ms
    k=int(.008*SR);o=np.zeros(0);marks=[]
    for x,s,e,g in P:
        y=x[zero(x,s):zero(x,e)].copy();y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k)
        if g<=0 and len(o):o=np.r_[o[:-k],o[-k:]+y[:k],y[k:]];marks.append(len(o)/SR-len(y)/SR)
        else:o=np.r_[o,np.zeros(int(g*SR)),y];marks.append((len(o)-len(y))/SR)
    return o,[round(m,3) for m in marks]
B=match(b,h);B*=rms(h[int(.9*SR):int(1.9*SR)])/rms(B[int(.9*SR):int(1.85*SR)])
A=match(a,h);A*=rms(h[:int(1.9*SR)])/rms(A)
out={'merged':join([(h,.03,.868,0),(B,.752,1.94,0),(h,2.0,4.37,.02)]),'own':join([(A,0,1.93,0),(h,2.0,4.37,.02)])}
for n,(x,m) in out.items():
    w.write(W+n+'0.wav',SR,(x/abs(x).max()*.8*32767).astype(np.int16));af='acompressor=threshold=-20dB:ratio=2.4:attack=6:release=110,'
    r=subprocess.run(['ffmpeg','-hide_banner','-i',W+n+'0.wav','-af',af+'loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(r[r.rindex('{'):])
    subprocess.run(['ffmpeg','-v','error','-y','-i',W+n+'0.wav','-af',af+f"volume={-16-float(d['input_i']):.2f}dB,alimiter=limit=.84:level=false",'-ar','48000',W+n+'.wav'],check=True);print(n,round(len(x)/SR,2),'s, pieces start at',m)
