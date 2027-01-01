# NOTE: not the chosen version. The user chose the first mixed version on 2027-01-01, see hook_celeb_clean.py
# hook_celeb.py WORKDIR : spoken hook of the celebrity series, one effect on the whole line
# needs (mono 48 kHz) b.wav = the user's "You just won a day with a celebrity", h.wav = rapper hook ("and it's, it's, it's" has a soft reverb) -> fx.wav, fx.json
# the same reverb is measured on "it's" and put on the user's sentence; the rapper part keeps its own
import sys,json,subprocess,numpy as np,scipy.io.wavfile as w
from scipy.signal import butter,sosfiltfilt,fftconvolve
from hook_celeb_tools import match
W=sys.argv[1]+'/';SR=48000;L=lambda f:w.read(W+f)[1]/32768.
h,b=L('h.wav'),L('b.wav');BANDS=((150,700),(700,1500),(1500,3000),(3000,9000));T60=1.15
def bp(x,lo,hi):return sosfiltfilt(butter(3,[lo,hi],'band',fs=SR,output='sos'),x)
def env(x):return 10*np.log10(np.convolve(x**2,np.ones(720)/720,'same')+1e-10)
def tail(x,t,a=.045,c=.085): # level just after a vowel stops, against the vowel
    e=env(x);i=int(t*SR);return e[i+int(a*SR):i+int(c*SR)].mean()-e[i-int(.1*SR):i].max()
b=match(b,h,.75,7);b=np.r_[b[:int(1.93*SR)],np.zeros(int(1.2*SR))]
rng=np.random.default_rng(3);n=int(1.3*SR);t=np.arange(n)/SR;ir=rng.standard_normal(n)*10**(-3*t/T60);ir*=np.minimum(1,np.maximum(0,(t-.008)/.012));wet=np.zeros(len(b))
for lo,hi in BANDS:
    d=bp(b,lo,hi);q=fftconvolve(b,bp(ir,lo,hi))[:len(b)];goal=np.mean([tail(bp(h,lo,hi),k) for k in(2.43,3.08,3.90)]) if lo<3000 else None
    if goal is not None:
        g0,g1=1e-5,1.
        for _ in range(40):
            g=(g0*g1)**.5
            if tail(d+g*q,.70,.02,.06)<goal:g0=g
            else:g1=g
        print(lo,hi,'reverb after a vowel: hook',round(goal,1),'dB, take before',round(tail(d,.70,.02,.06),1),'after',round(tail(d+g*q,.70,.02,.06),1))
    else:g*=.7
    wet+=g*q
A=b+wet;k=int(.25*SR);A=A[:int(2.6*SR)];A[-k:]*=np.linspace(1,0,k)**2
B=h[int(1.995*SR):int(4.40*SR)].copy();B[:480]*=np.linspace(0,1,480);B[-960:]*=np.linspace(1,0,960)
def lev(x):e=np.sqrt(np.convolve(x**2,np.ones(1440)/1440,'same'));return np.sqrt((x[e>.5*e.max()]**2).mean())
B*=lev(A[:int(1.93*SR)])/lev(B);at=int(1.93*SR);x=np.zeros(at+len(B));x[:min(len(A),len(x))]+=A[:len(x)];x[at:]+=B
# same loudness for every word
H=np.hanning(int(.14*SR));e=np.sqrt(np.convolve(x**2,H/H.sum(),'same'));r=np.median(e[e>.3*e.max()]);g=np.clip((r/np.maximum(e,1e-4))**.7,.6,1.5);g=np.where(e>.25*r,g,1);K=np.hanning(int(.1*SR));g=np.convolve(np.pad(g,len(K)//2,'edge'),K/K.sum(),'valid')[:len(x)];x=x*g
w.write(W+'fx0.wav',SR,(x/abs(x).max()*.8*32767).astype(np.int16));af='highpass=f=75,acompressor=threshold=-20dB:ratio=2:attack=8:release=140,'
q=subprocess.run(['ffmpeg','-hide_banner','-i',W+'fx0.wav','-af',af+'loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(q[q.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i',W+'fx0.wav','-af',af+f"volume={-14-float(d['input_i']):.2f}dB,alimiter=limit=.84:level=false",'-ar','48000',W+'fx.wav'],check=True)
o=1.93-1.995;m={'celebrity':1.26,'and':round(2.04+o,3),'its1':round(2.24+o,3),'its2':round(2.71+o,3),'its3':round(3.38+o,3)};json.dump(m,open(W+'fx.json','w'));print(round(len(x)/SR,2),'s',m)
