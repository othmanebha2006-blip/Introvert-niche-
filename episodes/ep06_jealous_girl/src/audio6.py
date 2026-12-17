import numpy as np, json, wave, math
import build6 as b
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
prog=[[50,53,57,60],[46,50,53,57],[48,52,55,58],[45,49,52,57]]; bass=[38,34,36,33]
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
for c in b.CUTS[1:]: add(sfx,whoosh(),c-0.15)
reel_ticks(T('dating')+0.1,T('a',T('dating'))-0.06)
reel_ticks(T('dating',T('follow for more'))+0.1,T('a',T('dating',T('follow for more')))-0.06)


def scribble(d=0.5,g=0.05):
    n=int(d*SR); tt=np.arange(n)/SR
    return g*noise(d,1,3)*(0.5+0.5*np.sign(np.sin(2*np.pi*7*tt)))*np.sin(np.pi*tt/d)
def shutter(g=0.12): return np.concatenate([noise(0.04,g,2,80),np.zeros(int(0.03*SR)),noise(0.05,g*0.8,2,70)])
def ring(d=1.2,g=0.04):
    n=int(d*SR); tt=np.arange(n)/SR
    return g*(np.sin(2*np.pi*440*tt)+np.sin(2*np.pi*480*tt))*(np.sin(2*np.pi*tt/0.4)>0)
def dun(g=0.07): return chime([55,54,50],g,0.18,3)
# notebook
add(sfx,chime([72,79],0.04,0.08,7),b.T_LIST)
add(sfx,thud(0.3),b.T_SUS); add(sfx,dun(0.06),b.T_SUS+0.05)
for t0,num,txt in b.ENTRIES:
    add(sfx,scribble(0.45 if num!='#13' else 0.9,0.045),t0)
    add(sfx,thud(0.22),t0+0.2); add(sfx,chime([60,63],0.035,0.1,8),t0+0.22)
# cafe
add(sfx,chime([88,91],0.04,0.05,9),T('heart',T('barista')))
add(sfx,whoosh(0.3,0.06),T('now zoe'))
add(sfx,chime([64,63],0.04,0.15,6),T('same time'))
# lab
add(sfx,whoosh(0.35,0.09),T('zoe joins')); add(sfx,chime([76,79,84],0.04,0.06),T('zoe joins')+0.3)
add(sfx,chime([60,59],0.04,0.18,5),T('school',T('zoe joins')))
# queen call
add(sfx,ring(1.4,0.03),T('zoe calls')+0.2)
add(sfx,chime([84,88,91],0.05,0.06),b.T_MOM); add(sfx,chime([72,76,79,84],0.04,0.08),T('every sunday'))
# mannequin
add(sfx,thud(0.35),T('smiling')); add(sfx,chime([62,61],0.05,0.2,4),T('smiling')+0.1)
# friends laugh
for i in range(6): add(sfx,chime([76+(i%2)*4],0.03,0.05,14),T('your friends laugh')+0.6+i*0.12)
add(sfx,dun(0.05),T('and okay'))
# sick
add(sfx,thud(0.2),T('feel better')+0.4)
for k in range(3): add(sfx,thud(0.2),T('shows up')+k*0.16)
for k in range(3): add(sfx,noise(0.25,0.06,30,8),T('three blankets')+k*0.35)
for k in range(4): add(sfx,tick(0.08),T('four a.m.')+k*0.25)
# emotional
tq=T('one night you ask'); te=T('two years later')-0.2; d=te-tq
rn=noise(d,0.03,6); tt=np.arange(len(rn))/SR; rn*=np.minimum(1,tt/0.8)*np.minimum(1,(d-tt)/0.6); add(sfx,rn,tq)
add(sfx,chime([69,72,76],0.035,0.25,2.5),T('everyone'))
add(sfx,chime([72,76,79,84],0.04,0.12,3),T('she laughs'))
# baby
add(sfx,chime([84,79,81,76],0.04,0.3,2),T('two years later'))
add(sfx,chime([91,96],0.04,0.06,6),T('six pounds'))
add(sfx,chime([79,83,86,91],0.04,0.1,3),T('whole world'))
add(sfx,scribble(0.4,0.05),b.T_CROSS+0.2)
add(sfx,scribble(0.6,0.05),b.T_FAM); add(sfx,chime([72,76,79,84,88,91],0.05,0.07,2.5),b.T_FAM+0.3)
fi=int((DUR-0.6)*SR); mix=0.5*mus+sfx; mix[fi:]*=np.linspace(1,0,N-fi)
mix=np.clip(mix,-1,1); mix=np.stack([mix,mix],1)
with wave.open('bed.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok')
