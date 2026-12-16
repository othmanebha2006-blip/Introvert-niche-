import numpy as np, json, wave, math
import build5 as b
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
prog=[[53,57,60,64],[55,59,62,65],[52,55,59,64],[45,48,52,57]]; bass=[41,43,40,33]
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

# meter: tape slide + ding
def tape(d=0.5,g=0.05):
    n=int(d*SR); tt=np.arange(n)/SR
    return g*np.sign(np.sin(2*np.pi*(30+40*tt/d)*tt))*np.exp(-((tt%0.033)*120))*np.sin(np.pi*tt/d)
add(sfx,chime([79,86],0.05,0.06,8),b.T_GAP)
for tk,v in b.GKEYS:
    add(sfx,tape(0.55,0.035),tk); add(sfx,chime([84,91],0.045,0.05,9),tk+0.6)
add(sfx,chime([84],0.04,0.05,9),b.T_STILL+0.1)
add(sfx,chime([72,76,72],0.035,0.1,7),T('it changes'))
# shoes squeak + boing
n=int(0.25*SR); tt=np.arange(n)/SR
add(sfx,0.05*np.sin(2*np.pi*np.cumsum(300+500*tt/0.25)/SR)*np.sin(np.pi*tt/0.25),T('thickest sneakers'))
# kiss: smooch then sad trombone-ish
n=int(0.12*SR); tt=np.arange(n)/SR; add(sfx,0.1*np.sin(2*np.pi*np.cumsum(1200-800*tt/0.12)/SR)*np.exp(-tt*20),T('kiss',T('and',T('first kiss'))))
add(sfx,chime([67,66,65],0.04,0.18,4),T('chin')+0.15)
# concert: crowd cheer noise bed + lift whoosh
tc=T('at a concert'); te=T('in every photo')-0.2; d=te-tc
cr=noise(d,0.05,25); tt=np.arange(len(cr))/SR; cr*=np.minimum(1,tt/0.5)*np.minimum(1,(d-tt)/0.3)*(0.7+0.3*np.sin(tt*2))
add(sfx,cr,tc); add(sfx,whoosh(0.4,0.1),T('lifts you')+0.1); add(sfx,chime([72,76,79,84],0.05,0.05),T('shoulders'))
# camera shutters
def shutter(g=0.12):
    return noise(0.05,g,2,60)+np.concatenate([np.zeros(int(0.06*SR)),noise(0.05,g*0.8,2,60)])[:int(0.05*SR)] if False else np.concatenate([noise(0.04,g,2,80),np.zeros(int(0.03*SR)),noise(0.05,g*0.8,2,70)])
for w_ in (T('every',T('curb')),T('single'),T('time',T('single'))): add(sfx,shutter(),w_)
# party laugh + bass thumps under
tp=T('then a guy'); te=T("but there's one")-0.2
k=tp
while k<te:
    n=int(0.2*SR); tt=np.arange(n)/SR; add(sfx,0.12*np.sin(2*np.pi*(55+40*np.exp(-tt*30))*tt)*np.exp(-tt*12),k); k+=0.5
for i in range(4): add(sfx,chime([76+(i%2)*3],0.03,0.05,14),T('laughs',tp)+0.1+i*0.13)
add(sfx,chime([79,84,88],0.05,0.06),T('biggest',T('yeah')))
# heels: buzzer at "not once"
n=int(0.35*SR); tt=np.arange(n)/SR; add(sfx,0.04*np.sign(np.sin(2*np.pi*110*tt))*np.exp(-tt*4),T('not once'))
add(sfx,chime([69,65],0.035,0.2,4),T('because'))
# beach: waves bed
tb=T('so one night'); te=T('at the wedding')-0.2; d=te-tb
wv=noise(d,0.06,60); tt=np.arange(len(wv))/SR; wv*=(0.4+0.6*np.sin(tt*0.9)**2)*np.minimum(1,tt/1.0)*np.minimum(1,(d-tt)/0.5)
add(sfx,wv,tb)
add(sfx,thud(0.2),T('one knee'))
add(sfx,chime([84,88,91,96],0.05,0.06),T('open the box')+0.2)
add(sfx,chime([76,79,83],0.04,0.1,4),T('the note'))
add(sfx,chime([72,76,79,84,88],0.05,0.08,3),T('zero'))
add(sfx,chime([79,83,86,91],0.04,0.12,3),T('down here'))
# wedding bells + shutter
for i,m in enumerate((84,79,81,76)): add(sfx,chime([m],0.05,0.05,2.5),T('at the wedding')+i*0.35)
add(sfx,shutter(0.15),T('best photo')); add(sfx,chime([84,88,91,96],0.05,0.06),T('best photo')+0.1)
fi=int((DUR-0.6)*SR); mix=0.5*mus+sfx; mix[fi:]*=np.linspace(1,0,N-fi)
mix=np.clip(mix,-1,1); mix=np.stack([mix,mix],1)
with wave.open('bed.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok')
