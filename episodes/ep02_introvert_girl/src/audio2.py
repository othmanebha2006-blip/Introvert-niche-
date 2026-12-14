import numpy as np, json, wave, math
import build2 as b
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
prog=[[50,54,57,61],[47,50,54,57],[43,47,50,54],[45,49,52,55]]; bass=[38,35,31,33]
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
# party: duck music out, add muffled dance beat + crowd
p0=b.CUTS[b.CUTS.index(T('next weekend')-0.2)]; k0=T('she finds you')-0.1; k1=T('on the way home')-0.2
gate=np.ones(N); 
def ramp(a,b_,v0,v1):
    i,j=int(a*SR),int(b_*SR); gate[i:j]=np.linspace(v0,v1,j-i)
gate[int(p0*SR):int(k1*SR)]=0.15; ramp(p0-0.3,p0,1,0.15); ramp(k1,k1+0.5,0.15,1)
mus*=gate
party=np.zeros(N)
pb=60/124
x=p0
while x<k1:
    n=int(0.3*SR); tt=np.arange(n)/SR
    g=1.0 if x<k0 else 0.35
    add(party,g*0.32*np.sin(2*np.pi*(45+90*np.exp(-tt*25))*tt)*np.exp(-tt*9),x)
    n2=int(pb*SR); tt2=np.arange(n2)/SR
    add(party,g*0.07*np.sign(np.sin(2*np.pi*nf(33+[0,0,3,5][int((x-p0)/pb)%4])*tt2))*np.exp(-tt2*5),x)
    x+=pb
crowd=np.convolve(rng.standard_normal(N),np.ones(60)/60,'same')*0.6
cg=np.zeros(N); cg[int(p0*SR):int(k0*SR)]=1; cg[int(k0*SR):int(k1*SR)]=0.3
party+=crowd*cg*(0.5+0.5*np.sin(2*np.pi*0.7*t))*0.6
# lowpass party in kitchen (simple one-pole on that range)
i0,i1=int(k0*SR),int(k1*SR); y=0; seg=party[i0:i1].copy()
for i in range(len(seg)): y+=0.06*(seg[i]-y); seg[i]=y*2.2
party[i0:i1]=seg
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
# reels: tick every card crossing; riser whoosh; landing boom+chime
def reel_ticks(t0,tl,ncards=14,card=780):
    D=card*ncards; f=lambda u:1-(1-u)**3.2
    last=0
    for ms in range(int((tl-t0)*1000)):
        u=ms/1000/(tl-t0); c=int(D*f(u)/card)
        if c>last: add(sfx,tick(),t0+ms/1000); last=c
    add(sfx,whoosh(tl-t0,0.07),t0)
    add(sfx,boom(0.35),tl); add(sfx,chime([79,83,86,91],0.06,0.05),tl)
reel_ticks(T('dating')+0.1,T('an',2)-0.06)
reel_ticks(T('dating',T('follow for more'))+0.1,T('a rich girl')-0.06)
# battery
for (tk,val),(tp,pv) in zip(b.KEYS[1:],b.KEYS[:-1]):
    if val<pv: add(sfx,chime([76,72,67],0.06,0.06,9),tk)
    else: add(sfx,chime([67,72,76],0.06,0.06,9),tk)
add(sfx,chime([72,76,79,84],0.06,0.06),T('battery'))
add(sfx,chime([72,76,79,84,88],0.08,0.07),T('one hundred'))
add(sfx,chime([72,76,79,84,88],0.08,0.07),T('full'))
# drain during party: slow descending warble
td0,td1=b.TDR0,b.TDR1
n=int((td1-td0)*SR); tt=np.arange(n)/SR; f=600-400*tt/(td1-td0)
add(sfx,0.025*np.sin(2*np.pi*np.cumsum(f)/SR)*(0.6+0.4*np.sin(2*np.pi*6*tt)),td0)
# phone ring (mom)
tm,tt_=T('her mom calls'),T('then texts')
x=tm
while x<tt_:
    for k in range(2):
        n=int(0.18*SR); q=np.arange(n)/SR; add(sfx,0.05*(np.sin(2*np.pi*880*q)+np.sin(2*np.pi*1320*q))*np.minimum(1,q*80)*np.exp(-q*4),x+k*0.22)
    x+=1.0
# message sounds
for ts in (T("can't talk"),T('pizza'),T('no talking')): add(sfx,chime([84,91],0.05,0.06,12),ts)
tg=T('the group chat')
for i in range(10): add(sfx,chime([88],0.03,0.05,14),tg+i*0.11)
# light switch, hood rustle, doorbell, knock
n=int(0.03*SR); add(sfx,0.3*rng.standard_normal(n)*np.exp(-np.arange(n)/SR*200),T('lights off'))
add(sfx,whoosh(0.3,0.06),T('hoodie on'))
add(sfx,chime([76,72],0.1,0.4,3),T("she's at your door"))
# walk footsteps
x=T('on the way home')
while x<T('follow for more')-0.3:
    n=int(0.05*SR); add(sfx,0.05*np.convolve(rng.standard_normal(n),np.ones(8)/8,'same')*np.exp(-np.arange(n)/SR*60),x); x+=1/(9/math.pi)/1.0*0.5
add(sfx,chime([84,88],0.06,0.08),T('squeezes'))
for ts in (T('sharks'),T('childhood dog'),T('lighthouse')): add(sfx,chime([86],0.04,0.05,10),ts)
fi=int((DUR-0.6)*SR); mix=0.55*mus+0.8*party+sfx; mix[fi:]*=np.linspace(1,0,N-fi)
mix=np.clip(mix,-1,1); mix=np.stack([mix,mix],1)
with wave.open('bed.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok')
