# hook_celeb_own.py WORKDIR : hook of the celebrity series made only from the narrator voice of the user, so it sounds like one take
# needs (mono 48 kHz) b.wav = "You just won a day with a celebrity", ez.wav = Eazy-E story take, fc.wav = 50 Cent story take -> one.wav, one.json
import sys,json,subprocess,numpy as np,scipy.io.wavfile as w,parselmouth as pm
from parselmouth.praat import call
from hook_celeb_tools import match
W=sys.argv[1]+'/';SR=48000;L=lambda f:w.read(W+f)[1]/32768.
S={n:L(n+'.wav') for n in('b','ez','fc')}
def say(src,a,b,f0,dur): # piece a..b of src with a new melody [(part 0..1, Hz)] and a new length
    p=.15;x=S[src][int((a-p)*SR):int((b+p)*SR)];m=call(pm.Sound(x,SR),'To Manipulation',.005,75,450);t=call('Create PitchTier','p',0,len(x)/SR)
    for k,h in f0:call(t,'Add point',p+k*(b-a),h)
    d=call('Create DurationTier','d',0,len(x)/SR);r=dur/(b-a)
    for q,v in((p-.001,1),(p,r),(p+b-a,r),(p+b-a+.001,1)):call(d,'Add point',q,v)
    call([m,t],'Replace pitch tier');call([m,d],'Replace duration tier');y=call(m,'Get resynthesis (overlap-add)').values[0];return y[int(p*SR):int((p+dur)*SR)]
def raw(src,a,b):return S[src][int(a*SR):int(b*SR)].copy()
def cat(P,k=.006):
    k=int(k*SR);o=P[0].copy()
    for y in P[1:]:y=y.copy();o[-k:]=o[-k:]*np.linspace(1,0,k)+y[:k]*np.linspace(0,1,k);o=np.r_[o,y[k:]]
    return o
def edge(x,a=.005,b=.02):x=x.copy();i,j=int(a*SR),int(b*SR);x[:i]*=np.linspace(0,1,i);x[-j:]*=np.linspace(1,0,j)**1.5;return x
V={'and':cat([say('ez',11.497,11.60,[(0,186),(.5,198),(1,192)],.125)]),
   'its1':cat([say('ez',1.303,1.372,[(0,200),(.6,222),(1,214)],.118),raw('ez',1.366,1.47)]),
   'its2':cat([say('fc',1.640,1.716,[(0,206),(.6,236),(1,228)],.138),raw('fc',1.710,1.752),raw('fc',76.285,76.40)]),
   'its3':cat([say('fc',76.138,76.212,[(0,214),(.5,250),(1,286)],.175),raw('fc',76.206,76.43)])}
b=S['b'];lead=int(1.93*SR)
T={k:edge(match(np.r_[np.zeros(4000),v,np.zeros(4000)],b,.5,5)[4000:-4000]) for k,v in V.items()}
def lev(x):h=480;e=np.sqrt(np.convolve(x**2,np.ones(1440)/1440,'same'));return np.sqrt((x[e>.5*e.max()]**2).mean())
ref=np.median([lev(b[int(s*SR):int(e*SR)]) for s,e in((.04,.17),(.25,.36),(.4,.7),(.78,1.05),(1.1,1.16),(1.28,1.55),(1.6,1.72))])
for k,g in(('and',.85),('its1',.95),('its2',1),('its3',1)):T[k]*=ref*g/lev(T[k])
x=edge(b[:lead]);mk={'celebrity':1.26}
def add(k,gap):
    global x
    x=np.r_[x,np.zeros(max(0,int(gap*SR)))];mk[k]=round(len(x)/SR,3);x=np.r_[x,T[k]]
add('and',.03);x=x[:-int(.012*SR)];add('its1',0);add('its2',.17);add('its3',.2);x=np.r_[x,np.zeros(int(.12*SR))]
# one loudness for every word: slow gain on voiced parts only, then the same finish on the whole line
e=np.sqrt(np.convolve(x**2,np.hanning(int(.14*SR))/np.hanning(int(.14*SR)).sum(),'same'));lo=np.sqrt(np.convolve(x**2,np.ones(1440)/1440,'same'))
r=np.median(e[e>.3*e.max()]);g=np.clip((r/np.maximum(e,1e-4))**.7,.6,1.5);g=np.where(e>.2*r,g,1);k=np.hanning(int(.1*SR));g=np.convolve(np.pad(g,len(k)//2,'edge'),k/k.sum(),'valid')[:len(x)];y=x*g
w.write(W+'one0.wav',SR,(y/abs(y).max()*.8*32767).astype(np.int16))
af='highpass=f=75,acompressor=threshold=-20dB:ratio=2.4:attack=6:release=110,'
q=subprocess.run(['ffmpeg','-hide_banner','-i',W+'one0.wav','-af',af+'loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(q[q.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i',W+'one0.wav','-af',af+f"volume={-14-float(d['input_i']):.2f}dB,alimiter=limit=.84:level=false",'-ar','48000',W+'one.wav'],check=True)
json.dump(mk,open(W+'one.json','w'));print(round(len(x)/SR,2),'s',mk)
