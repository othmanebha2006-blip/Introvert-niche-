import json,subprocess,numpy as np,soundfile as sf,scipy.signal as ss
from sfx import *
Q=json.load(open("map.json")); D,OFF,EX=Q["D"],Q["OFF"],Q["EX"]; N=int(D*SR); rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
v,sr=sf.read("voice_clean.wav"); assert sr==SR
# hook line: same recording, turned into another voice (higher, a little quicker, brighter)
sf.write("h0.wav",v[:int(1.86*SR)],SR)
subprocess.run('ffmpeg -v error -y -i h0.wav -af "rubberband=pitch=1.26:tempo=1.06:formant=shifted,highpass=f=130,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=0.08:ratio=3:attack=5:release=80:makeup=2" -ar 48000 h1.wav',shell=True,check=True)
h,_=sf.read("h1.wav"); h=h[:,0] if h.ndim>1 else h; i=np.where(np.abs(h)>.01)[0]; h=h[max(0,i[0]-300):i[-1]+2500]; f=900; h[-f:]*=np.linspace(1,0,f); h*=10**(-17/20)/np.sqrt((h[np.abs(h)>.01]**2).mean())
V=np.zeros(N); a=int(.12*SR); V[a:a+len(h)]=np.clip(h,-.9,.9); print("hook voice",.12,"-",round(.12+len(h)/SR,2))
S=np.zeros(N); cuts=[2.02]+[a for a,_ in EX]+[len(v)/SR]; off=OFF
for k in range(len(cuts)-1):
    if k: off+=EX[k-1][1]
    p=v[int(cuts[k]*SR):int(cuts[k+1]*SR)].copy(); g=int(.015*SR); p[:g]*=np.linspace(0,1,g); p[-g:]*=np.linspace(1,0,g); j=int((cuts[k]+off)*SR); m=min(len(p),N-j); S[j:j+m]+=p[:m]; print("join level",round(rm(p[:1500]),1),round(rm(p[-1500:]),1))
S*=10**(-18/20)/np.sqrt((S[np.abs(S)>.01]**2).mean()); V=V+S
tr=np.zeros((N,2)); add=lambda x,t,g=0:place(tr,np.asarray(x),t,g)
def bed(a,b,g,fi=.4,fo=.04,**k):
    x=np.array(drone_bed(b-a,'A',**k),float); i=int(a*SR); x=np.array(duck(x,S[i:i+len(x)])); n=int(fi*SR); x[:n]*=np.linspace(0,1,n)[:,None]; n=int(fo*SR); x[-n:]*=np.linspace(1,0,n)[:,None]; add(x,a,g)
# ---- hook: wheel 3.78 s, pin lands 4.12 s
add(globe_spin(3.78),0,-2); add(hook_drone(4.0),0,-3); add(riser(.95,'A'),3.07,-2); add(whoosh(.2,False),3.9,-7); tr[int(4.06*SR):int(4.12*SR)]=0
q=np.array(stab_impact('A',3.0),float); q*=(10**(np.interp(np.arange(len(q))/SR,[.2,.34],[0,-8])/20))[:,None]; add(q,4.12,-1)
# ---- small dance band, written here (D dorian, 6/8)
TUNE=[62,65,69,74,72,69, 67,69,71,69,67,64, 62,65,69,74,76,77, 76,72,69,74,74,None, 77,76,74,72,71,72, 74,71,67,69,67,65, 64,65,67,69,65,64, 62,62,62,62,None,None]
def tone(m,d,kind):
    t=np.arange(int(d*SR))/SR; fr=440*2**((m-69)/12); vb=1+.004*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.1); ph=2*np.pi*np.cumsum(fr*vb)/SR
    if kind=="fiddle": x=sum(np.sin(k*ph)/k**1.05*(1.0 if k not in (3,4) else 1.35) for k in range(1,12)); x+=np.random.default_rng(m).normal(0,.10,len(t)); x=hp(x,220)
    else: x=np.sin(ph)+.28*np.sin(2*ph)+.10*np.sin(3*ph)+np.random.default_rng(m).normal(0,.05,len(t))
    return x*np.minimum(1,t/.018)*np.minimum(1,(d-t)/.03)
def band(dur,parts,e=.178,start=0):
    x=np.zeros((int(dur*SR)+SR,2)); t=0;k=start
    while t<dur:
        m=TUNE[k%len(TUNE)]
        if m:
            if "fiddle" in parts: q=tone(m+12,e*.96,"fiddle")*.16; i=int(t*SR); x[i:i+len(q)]+=q[:,None]*[1,.7]
            if "pipe" in parts and k%3!=1: q=tone(m+24,e*(1.9 if k%3==2 else 1)*.95,"pipe")*.09; i=int((t+.006)*SR); q=q[:len(x)-i]; x[i:i+len(q)]+=q[:,None]*[.6,1]
        if "drum" in parts and k%3 in (0,2):
            tt=np.arange(int(.22*SR))/SR; q=(np.sin(2*np.pi*(92*tt+3*(1-np.exp(-tt*40))))*np.exp(-tt*17)+.35*lp(np.random.default_rng(k).normal(0,1,len(tt)),2600)*np.exp(-tt*45))*(.5 if k%3==0 else .26); i=int(t*SR); x[i:i+len(q)]+=q[:,None]
        t+=e;k+=1
    x=x[:int(dur*SR)]; r=np.array(reverb(x,.7,.14,tail=False)); r=r[:len(x)]; n=int(.02*SR); r[-n:]*=np.linspace(1,0,n)[:,None]; return r
def tune(a,b,g,parts,start=0):
    x=band(b-a,parts,start=start); i=int(a*SR); x=np.array(duck(x,S[i:i+len(x)],depth_db=5)); add(x,a,g)
# ---- story
bed(5.6,10.55,-2,lift_db=2,end_swell=.2,seed=41)
for t in np.arange(10.62,11.85,.33): add(footsteps(1,.3,'wood',False),t,-9)      # "there is no music": only feet
bed(11.9,17.8,-2,lift_db=2,end_swell=.3,seed=43); add(stab_impact('A',1.6),14.92,-10)
bed(17.85,32.3,-2.5,lift_db=3,end_swell=.5,seed=52)
for t in (18.4,19.27,20.27): add(whoosh(.28,True),t-.22,-13)
add(footsteps(6,.24,'wood',False),22.95,-11); add(whoosh(.3,True),28.2,-9); add(stab_impact('A',1.4),28.39,-12)
for t in np.arange(29.6,31.05,.393): add(knock('door',int(t*10)),t,-9)
tune(31.2,32.37,-8,("drum",)); tune(32.37,39.25,-6.5,("drum","fiddle","pipe"))
bed(33.7,39.25,-9,lift_db=4,end_swell=.2,seed=57); add(knock('ground',3),36.59,-1); add(cloth(.3),36.5,-6)
add(stab_impact('A',1.2),39.25,-8)                                                # the ban: everything stops
for t in np.arange(40.45,41.75,.45): add(footsteps(1,.3,'wood',False),t,-9)
bed(41.85,48.72,-2.5,lift_db=3,end_swell=.2,seed=63)
for t in np.arange(41.9,45.1,.21): add(knock('ground',int(t*100)%97),t,-19)
add(whoosh(.3,True),46.95,-9); add(stab_impact('A',1.3),47.15,-11)
add(room_tone(1.4),48.6)                                                          # she stops: near silence
bed(49.85,54.4,-6,build=False,seed=71); add(title_pop('country'),49.84,-9); add(title_pop('country'),53.12,-9)
tune(54.45,56.0,-13,("drum",)); tune(56.0,58.9,-6,("fiddle",)); 
for k in range(0,40):                                                              # claps follow the hands
    t=(np.pi/2+k*np.pi)/10.5
    while t<57.62: t+=np.pi/10.5*40
    if 57.62<t<58.8:
        q=np.random.default_rng(k).normal(0,1,int(.09*SR)); q=bp(q,900,3800)*np.exp(-np.arange(len(q))/SR*55); add(np.stack([q,q],1)*.22,t,-6)
x=lp(band(2.4,("fiddle",),start=16),420); add(x*np.linspace(1,.15,len(x))[:,None],58.9,-1)   # party heard from far away
add(heartbeat(2.9,84),58.95,-3)
for k in range(400):
    t=(np.pi+2*np.pi*k)/10.5
    if 59.85<t<61.8: add(knock('door',5),t,-4)
bed(61.83,65.4,-3,lift_db=2,end_swell=.2,seed=83); add(stab_impact('A',2.0),62.94,-9)
bed(65.4,71.9,-3,lift_db=4,end_swell=.2,fo=.5,seed=87); add(title_pop('country'),64.5,-10)
for k in range(9):
    t=70.57+.75+(np.pi+2*np.pi*k)/12
    if t<D-.25: add(knock('door',5),t,-5)
fo=int(.3*SR); tr[-fo:]*=np.linspace(1,0,fo)[:,None]
M=tr+V[:,None]
for _ in range(4):
    sf.write("m.wav",M,SR); o=subprocess.run("ffmpeg -hide_banner -i m.wav -af ebur128=peak=true -f null -",shell=True,capture_output=True,text=True).stderr
    L=float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); print("LUFS",L,o.split("Peak:")[-1].strip()[:12]); M=np.array(limit(M*10**((-15.5-L)/20),-1.5))
sf.write("mix.wav",M,SR)
print("voice over music dB:")
for p in range(0,int(D),3):
    q=slice(p*SR,min(N,(p+3)*SR)); z=np.abs(V[q])>.01
    if z.sum()>2000: print(p,round(rm(V[q][z])-rm(tr[q][z]),1),end=" | ")
