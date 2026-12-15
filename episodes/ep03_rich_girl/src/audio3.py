import numpy as np, json, wave, math
import build3 as b
T=b.T
SR=44100; DUR=b.END; N=int(SR*DUR)
rng=np.random.default_rng(7)
t=np.arange(N)/SR
def add(buf,sig,st,g=1.0):
    i=int(st*SR); j=min(N,i+len(sig))
    if 0<=i<N: buf[i:j]+=g*sig[:j-i]
def nf(m): return 440*2**((m-69)/12)
def env_ad(n,a=0.005,d=8):
    tt=np.arange(n)/SR; return np.minimum(1,tt/a)*np.exp(-tt*d)
# ---------- music: soft lofi in D, ducked under voice, out during party
bpm=80; beat=60/bpm; bar=4*beat
prog=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]]; bass=[41,40,38,36]
mus=np.zeros(N)
def keys(m,dur,vel):
    n=int(dur*SR); tt=np.arange(n)/SR; f=nf(m); e=np.exp(-tt*1.5)*(1-np.exp(-tt*60))
    return vel*e*(np.sin(2*np.pi*f*tt)+0.3*np.sin(4*np.pi*f*tt)*np.exp(-tt*3))
for k in range(int(DUR/bar)+1):
    st=k*bar; ch=prog[k%4]
    for i,m in enumerate(ch): add(mus,keys(m+12,bar*1.1,0.065),st+i*0.03)
    for e in range(8): add(mus,keys(ch[[0,2,1,3,2,1,3,2][e]]+24,beat,0.03),st+e*beat/2)
    n=int(bar*0.9*SR); tt=np.arange(n)/SR; add(mus,0.2*np.minimum(1,tt*40)*np.exp(-tt*1.2)*np.sin(2*np.pi*nf(bass[k%4])*tt),st)
    if st>3.5:
        for q in range(4):
            n=int(0.25*SR); tt=np.arange(n)/SR
            if q in (0,2): add(mus,0.3*np.sin(2*np.pi*(50+80*np.exp(-tt*30))*tt)*np.exp(-tt*14),st+q*beat)
            n2=int(0.05*SR); x=np.diff(np.concatenate([[0],rng.standard_normal(n2)])); add(mus,0.025*x*np.exp(-np.arange(n2)/SR*90),st+q*beat+beat/2)
venv=np.array(json.load(open('env.json'))); de=np.interp(t,np.arange(len(venv))/30,venv); de=np.convolve(de,np.ones(4410)/4410,'same')
mus*=(1-0.45*np.clip(de,0,1))
# ---------- sfx
sfx=np.zeros(N)
def pop():
    n=int(0.07*SR); tt=np.arange(n)/SR; f=700+700*tt/0.07
    return 0.11*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*50)
def whoosh(d=0.35,g=0.09):
    n=int(d*SR); x=np.convolve(rng.standard_normal(n),np.ones(30)/30,'same'); tt=np.arange(n)/SR
    return g*x*np.sin(np.pi*tt/d)**2
def tick(g=0.16):
    n=int(0.02*SR); tt=np.arange(n)/SR
    return g*(rng.standard_normal(n)*0.5+np.sin(2*np.pi*2400*tt))*np.exp(-tt*300)
def chime(notes,g=0.07,step=0.07,dec=5):
    out=np.zeros(int((step*len(notes)+0.9)*SR))
    for i,m in enumerate(notes):
        n=int(0.9*SR); tt=np.arange(n)/SR; s=np.sin(2*np.pi*nf(m)*tt)+0.4*np.sin(2*np.pi*nf(m)*2*tt)*np.exp(-tt*6)
        k=int(i*step*SR); out[k:k+n]+=g*s*np.exp(-tt*dec)
    return out
def boom(g=0.4):
    n=int(0.5*SR); tt=np.arange(n)/SR
    return g*np.sin(2*np.pi*(40+120*np.exp(-tt*18))*tt)*np.exp(-tt*6)

for p in json.load(open('pops.json')): add(sfx,pop(),p)
for c in b.CUTS[1:]: add(sfx,whoosh(),c-0.15)
def reel_ticks(t0,tl,ncards=14,card=780):
    D=card*ncards; f=lambda u:1-(1-u)**3.2
    last=0
    for ms in range(int((tl-t0)*1000)):
        u=ms/1000/(tl-t0); c=int(D*f(u)/card)
        if c>last: add(sfx,tick(),t0+ms/1000); last=c
    add(sfx,whoosh(tl-t0,0.07),t0)
    add(sfx,boom(0.35),tl); add(sfx,chime([79,83,86,91],0.06,0.05),tl)
reel_ticks(T('dating')+0.1,T('a rich girl')-0.06)
reel_ticks(T('dating',T('follow for more'))+0.1,T('your best friend')-0.06)
# receipt printer + cash register
def printer(d):
    n=int(d*SR); tt=np.arange(n)/SR
    x=np.convolve(rng.standard_normal(n),np.ones(6)/6,'same')
    return 0.05*x*(0.5+0.5*np.sign(np.sin(2*np.pi*38*tt)))*np.minimum(1,tt*30)*np.minimum(1,(d-tt)*30)
def kaching(g=0.09):
    out=np.zeros(int(0.9*SR))
    n=int(0.04*SR); out[:n]+=0.25*rng.standard_normal(n)*np.exp(-np.arange(n)/SR*80)
    c=chime([93,100,105],g,0.05,6); out[int(0.03*SR):int(0.03*SR)+len(c)]+=c[:len(out)-int(0.03*SR)]
    return out
def thud(g=0.3):
    n=int(0.25*SR); tt=np.arange(n)/SR
    return g*np.sin(2*np.pi*(60+80*np.exp(-tt*30))*tt)*np.exp(-tt*14)+0.05*rng.standard_normal(n)*np.exp(-tt*60)
for (tp,nrows) in ((T('receipt'),3),(T('receipt',T('rooftop')),3),(T('receipt',T('just for lunch')),4),(T('receipt',T('her favorite')),3)):
    add(sfx,printer(0.35+0.12*nrows),tp)
for tt_ in (T('nine hundred'),T('fourteen thousand'),T('eleven dollars')): add(sfx,kaching(),tt_)
add(sfx,thud(0.35),T('cents')); add(sfx,chime([84,88,91],0.05,0.06),T('cents')+0.05)
# car: engine rumble while driving in + horn
tp=T('picks you up'); ta=T('convertible')+0.25
n=int((ta-tp)*SR); tt=np.arange(n)/SR
add(sfx,0.06*np.sign(np.sin(2*np.pi*(48+10*tt)*tt))*np.convolve(np.ones(n),np.ones(1),'same')[:n]*np.minimum(1,tt*4)*np.exp(-np.maximum(0,tt-(ta-tp)+0.3)*6),tp)
for k in range(2):
    n=int(0.12*SR); q=np.arange(n)/SR; add(sfx,0.05*(np.sign(np.sin(2*np.pi*415*q))+np.sign(np.sin(2*np.pi*523*q)))*np.minimum(1,q*200),ta+0.1+k*0.17)
# wallet moth flutter
x=T('wallet')
for i in range(10):
    n=int(0.02*SR); add(sfx,0.03*rng.standard_normal(n)*np.exp(-np.arange(n)/SR*150),x+i*0.06)
# jet flyby
tj=T('private jet')
n=int(2.4*SR); tt=np.arange(n)/SR; xx=np.convolve(rng.standard_normal(n),np.ones(18)/18,'same')
add(sfx,0.11*xx*np.sin(np.pi*tt/2.4)**2,tj-0.6)
add(sfx,chime([74,79,83,86],0.05,0.08),T('paris'))
# phone notifications on flight
tc=T('checks her phone')
for i in range(4):
    for r in range(2): add(sfx,chime([93],0.025,0.05,16),tc+0.3+i*0.45+r*1.8)
add(sfx,chime([60,55],0.05,0.18,6),T('bored'))
# icons ding, pop away, crosses
for w_ in (T('watch'),T('car',T('watch')),T('name it')): add(sfx,chime([86,91],0.05,0.05,9),w_)
add(sfx,whoosh(0.3,0.1),T('your saturday'))
for w_ in (T('no card'),T('no driver')): add(sfx,thud(0.18),w_+0.1)
add(sfx,chime([79,84,88,91,96],0.05,0.06),T('nobody has ever'))
# bus engine + bell
tb0=b.CUTS[9]; tb1=b.CUTS[10]
n=int((tb1-tb0)*SR); tt=np.arange(n)/SR
add(sfx,0.035*np.sin(2*np.pi*55*tt)*(0.7+0.3*np.sin(2*np.pi*3*tt))+0.012*np.convolve(rng.standard_normal(n),np.ones(40)/40,'same'),tb0)
add(sfx,chime([88,88],0.06,0.25,8),T('bus')+0.05)
add(sfx,chime([72,76,79,84],0.05,0.05),T('roller coaster'))
# sauce splat
n=int(0.15*SR); q=np.arange(n)/SR
add(sfx,0.12*np.convolve(rng.standard_normal(n),np.ones(12)/12,'same')*np.exp(-q*25)+0.15*np.sin(2*np.pi*90*q)*np.exp(-q*30),T('sauce drips')+0.45)
# quacks
def quack(g=0.06,f0=520):
    n=int(0.16*SR); q=np.arange(n)/SR; f=f0*(1-0.35*q/0.16)
    ph=2*np.pi*np.cumsum(f)/SR
    x=np.sign(np.sin(ph))*0.5+np.sin(2*ph)*0.5
    return g*x*np.minimum(1,q*80)*np.exp(-q*8)
for w_,f0 in ((T('ducks'),520),(T('ducks')+0.3,600),(T('a name'),560),(T('gerald'),480),(T('gerald',T('note'))+0.1,500)): add(sfx,quack(0.05,f0),w_)
# night: soft chime on line 2
add(sfx,chime([76,79,84],0.04,0.12,3),T('you just wanted'))
# dad text: message in, typing clicks, out whoosh
add(sfx,chime([84,91],0.05,0.06,12),T('who is this boy'))
x=T('she types')
while x<T('the only one'):
    n=int(0.012*SR); add(sfx,0.05*rng.standard_normal(n)*np.exp(-np.arange(n)/SR*300),x); x+=0.09+0.05*rng.random()
add(sfx,whoosh(0.2,0.06),T('the only one')); add(sfx,chime([79,86],0.05,0.06,12),T('the only one')+0.05)
# heartbeat, box open, bus pass, note
th=T('heart stops')
for k in range(3):
    add(sfx,thud(0.28),th+k*0.45); add(sfx,thud(0.18),th+k*0.45+0.16)
add(sfx,thud(0.2),T('tiny box'))
add(sfx,chime([79,83,86,91,95],0.06,0.05),T('inside'))
add(sfx,chime([84,88,91],0.05,0.06),T('bus pass'))
add(sfx,whoosh(0.25,0.06),T('note'))
# emotion sfx
def chirp(f0,f1,d=0.12,g=0.05):
    n=int(d*SR); q=np.arange(n)/SR; f=f0+(f1-f0)*q/d
    return g*np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,q*200)*np.exp(-q*14)
for kind,t0 in json.load(open('emotes.json')):
    if kind in ('!','!!'): add(sfx,chirp(700,1500,0.1,0.05),t0); 
    if kind=='!!': add(sfx,chirp(800,1700,0.1,0.045),t0+0.1)
    if kind=='?': add(sfx,chirp(500,800,0.18,0.04),t0)
    if kind=='sweat': add(sfx,chirp(900,400,0.14,0.035),t0)
    if kind=='hearts': add(sfx,chime([84,88],0.03,0.07,8),t0)
    if kind=='sparkle': add(sfx,chime([96,100],0.025,0.05,10),t0)
    if kind=='blush': add(sfx,chirp(600,900,0.2,0.02),t0)
fi=int((DUR-0.6)*SR); mix=0.5*mus+sfx; mix[fi:]*=np.linspace(1,0,N-fi)
mix=np.clip(mix,-1,1); mix=np.stack([mix,mix],1)
with wave.open('bed.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok')
