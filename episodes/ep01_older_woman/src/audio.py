import numpy as np, json, wave
import build
SR=44100; DUR=99.0; N=int(SR*DUR)
rng=np.random.default_rng(3)
def note_f(m): return 440*2**((m-69)/12)
bpm=84; beat=60/bpm; bar=4*beat
prog=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]]; bass=[41,40,38,36]
mus=np.zeros(N); t=np.arange(N)/SR
def add(buf,sig,start):
    i=int(start*SR); j=min(N,i+len(sig))
    if 0<=i<N: buf[i:j]+=sig[:j-i]
def keys(m,dur,vel):
    n=int(dur*SR); tt=np.arange(n)/SR; f=note_f(m); env=np.exp(-tt*1.6)*(1-np.exp(-tt*80))
    return vel*env*(np.sin(2*np.pi*f*tt)+0.35*np.sin(2*np.pi*2*f*tt)*np.exp(-tt*3)+0.12*np.sin(2*np.pi*3*f*tt)*np.exp(-tt*5))
def bassn(m,dur,vel=0.22):
    n=int(dur*SR); tt=np.arange(n)/SR; return vel*np.minimum(1,tt*40)*np.exp(-tt*1.2)*np.sin(2*np.pi*note_f(m)*tt)
def kick(v=0.35):
    n=int(0.25*SR); tt=np.arange(n)/SR; return v*np.sin(2*np.pi*(50+80*np.exp(-tt*30))*tt)*np.exp(-tt*14)
def hat():
    n=int(0.05*SR); x=np.diff(np.concatenate([[0],rng.standard_normal(n)])); return 0.03*x*np.exp(-np.arange(n)/SR*90)
for bb in range(int(DUR/bar)+1):
    st=bb*bar; ch=prog[bb%4]
    for k,m in enumerate(ch): add(mus,keys(m+12,bar*1.1,0.07),st+k*0.03)
    for e in range(8): add(mus,keys(ch[[0,1,2,3,2,1,3,2][e]]+24,beat,0.035),st+e*beat/2)
    add(mus,bassn(bass[bb%4],bar*0.9),st)
    if st>2.8:
        for q in range(4):
            if q in (0,2): add(mus,kick(),st+q*beat)
            add(mus,hat(),st+q*beat+beat/2)
env=np.array(json.load(open('env.json'))); de=np.interp(t,np.arange(len(env))/30,env)
de=np.convolve(de,np.ones(4410)/4410,mode='same'); mus*=(1-0.45*np.clip(de,0,1))
fi=int(97.5*SR); mus[fi:]*=np.linspace(1,0,N-fi)
sfx=np.zeros(N)
def pop():
    n=int(0.06*SR); tt=np.arange(n)/SR; f=900+500*tt/0.06
    return 0.06*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*60)
def whoosh():
    n=int(0.35*SR); x=np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'); tt=np.arange(n)/SR
    return 0.06*x*np.sin(np.pi*tt/0.35)**2
def tick():
    n=int(0.015*SR); return 0.07*rng.standard_normal(n)*np.exp(-np.arange(n)/SR*350)
def ding(f=1760):
    n=int(0.6*SR); tt=np.arange(n)/SR; return 0.04*(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*1.5*tt))*np.exp(-tt*6)
for p in json.load(open('pops.json')): add(sfx,pop(),p)
for c in build.CUTS[1:]: add(sfx,whoosh(),c-0.12)
T=build.T
for a,b in ((0.05,T('older')+0.05),(T('what if you were',90)-0.2,T('introvert girl')+0.1)):
    x=a
    while x<b: add(sfx,tick(),x); x+=0.07+0.12*((x-a)/(b-a))**2
for tt0 in (T('older'),T('red lipstick'),T('remembered'),T('now i know'),T('planner',80),T('introvert girl')): add(sfx,ding(),tt0)
for tt0 in (T('text back'),T('midnight')): add(sfx,kick(0.15),tt0)
mix=np.clip(0.55*mus+sfx,-1,1); mix=np.stack([mix,mix],1)
with wave.open('bed.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
