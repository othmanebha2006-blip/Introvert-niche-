import numpy as np, json, wave, math
import build4 as b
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
prog=[[52,55,59,60],[45,48,52,55],[53,57,60,64],[55,59,62,65]]; bass=[36,33,41,43]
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

def reel_ticks(t0,tl,ncards=14,card=780):
    D=card*ncards; f=lambda u:1-(1-u)**3.2
    last=0
    for ms in range(int((tl-t0)*1000)):
        u=ms/1000/(tl-t0); c=int(D*f(u)/card)
        if c>last: add(sfx,tick(),t0+ms/1000); last=c
    add(sfx,whoosh(tl-t0,0.07),t0)
    add(sfx,boom(0.35),tl); add(sfx,chime([79,83,86,91],0.06,0.05),tl)

def thud(g=0.3):
    n=int(0.18*SR); tt=np.arange(n)/SR
    return g*np.sin(2*np.pi*(70+60*np.exp(-tt*40))*tt)*np.exp(-tt*20)
def noise(d,g,lp=12,dec=0):
    n=int(d*SR); x=np.convolve(rng.standard_normal(n),np.ones(lp)/lp,'same'); tt=np.arange(n)/SR
    return g*x*np.exp(-tt*dec) if dec else g*x
def clang(g=0.1):
    n=int(0.7*SR); tt=np.arange(n)/SR
    return g*(np.sin(2*np.pi*620*tt)+0.6*np.sin(2*np.pi*1470*tt)+0.4*np.sin(2*np.pi*2210*tt))*np.exp(-tt*7)+noise(0.7,0.2,3,30)
for p in json.load(open('pops.json')): add(sfx,pop(),p)
for c in b.CUTS[1:]:
    if c not in (b.T('you pull')-0.2,b.T('she covers')-0.2): add(sfx,whoosh(),c-0.15)
reel_ticks(T('dating')+0.1,T('your best friend')-0.06)
reel_ticks(T('dating',T('follow for more'))+0.1,T("a girl who's way taller")-0.06)
# counter: soft click run + ding at every key
for tk,v in b.KEYS[1:]:
    for i in range(7): add(sfx,tick(0.07),tk+i*0.085*(1+i*0.12))
    add(sfx,chime([84,91],0.045,0.05,9),tk+0.62)
add(sfx,chime([79,86],0.05,0.06,8),b.T_CNT)
add(sfx,chime([72],0.05,0.05,6),T('zero'))
# car: engine hum, crash at mailbox
ta=T('age sixteen'); hit=T('mailbox')+0.15
n=int((hit-ta)*SR); tt=np.arange(n)/SR
add(sfx,0.05*np.sin(2*np.pi*(55+6*np.sin(tt*3))*tt)*np.minimum(1,tt*3)*(1+0.3*np.sin(2*np.pi*11*tt)),ta)
add(sfx,thud(0.35),hit); add(sfx,clang(0.06),hit); add(sfx,chime([88,84,79],0.04,0.07,7),T('you laugh so')+0.1)
# 2am: knocks, heartbreak low tone
add(sfx,chime([64,60],0.04,0.25,4),T('her heart gets broken')+0.2)
for k in range(3): add(sfx,thud(0.22),T('you show up')+k*0.18)
add(sfx,chime([76,79,84],0.04,0.07),T('ice cream'))
# hoodie / girl
add(sfx,whoosh(0.25,0.06),T('hoodie'))
add(sfx,chime([60,61],0.05,0.12,5),T("she's not fine"))
# rain ambience from rainy night until end of napkin/win scenes (low), thunder
tr=T('then one rainy'); tend=T('follow for more')-0.2
n=int((tend-tr)*SR); rn=noise((tend-tr),0.05,6); tt=np.arange(n)/SR
rn*=np.minimum(1,tt/0.8)*np.minimum(1,(tend-tr-tt)/0.6)
add(sfx,rn[:n],tr)
add(sfx,boom(0.3),T('rainy night')+0.3); add(sfx,noise(1.2,0.12,40,3),T('rainy night')+0.3)
# power down
tp=T('power goes out')+0.5; n=int(0.5*SR); tt=np.arange(n)/SR
add(sfx,0.08*np.sin(2*np.pi*np.cumsum(220*np.exp(-tt*5))/SR)*np.exp(-tt*4),tp-0.3); add(sfx,thud(0.25),tp)
# match strike
add(sfx,noise(0.25,0.12,2,12),T('one candle')-0.05); add(sfx,noise(0.6,0.04,20,4),T('one candle')+0.15)
add(sfx,chime([67,64],0.035,0.2,5),T('never mind'))
add(sfx,chime([71,74],0.04,0.1,6),T('she freezes'))
# napkin rustle + stamp
for k in range(4): add(sfx,noise(0.08,0.07,3,30),T('you pull')+0.25+k*0.09)
add(sfx,thud(0.4),T('two hundred and fifty')+0.95 if False else T('fifty',T('the number'))); add(sfx,chime([79,84,88,91],0.05,0.06),T('fifty',T('the number'))+0.05)
add(sfx,chime([72,76,79],0.04,0.07),T('you beat me'))
add(sfx,chime([84,88,91,96],0.05,0.06),T('i always win'))
add(sfx,chime([76,79,83,88],0.05,0.1,3),T('she finally says it')+0.2)
# reset whir + sparkle
tr_=T('reset'); n=int(0.7*SR); tt=np.arange(n)/SR
add(sfx,0.05*np.sin(2*np.pi*np.cumsum(900-600*tt/0.7)/SR)*np.sin(np.pi*tt/0.7),tr_)
add(sfx,chime([84,88,91,96,100],0.05,0.06),tr_+0.3)

fi=int((DUR-0.6)*SR); mix=0.5*mus+sfx; mix[fi:]*=np.linspace(1,0,N-fi)
mix=np.clip(mix,-1,1); mix=np.stack([mix,mix],1)
with wave.open('bed.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok')
