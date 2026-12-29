# mix: voice + the reference spin sound + original beat + effects. usage: audio_snoop.py voice.wav spin_stem.wav out.wav
# spin_stem = the reference video with its voice removed; only the spin (first 4.4 s) and the reveal hit are used
import sys,numpy as np,scipy.io.wavfile as w
from scipy.signal import butter,sosfilt,resample,fftconvolve
SR=44100;L=lambda f:(lambda s,x:(x/32768. if x.dtype==np.int16 else x).astype(float))(*w.read(f));v=L(sys.argv[1]);N=int(63.1*SR);rng=np.random.default_rng(4)
V=np.zeros(N);V[:min(N,len(v))]=v[:N];sp=L(sys.argv[2]);sp=sp.mean(1) if sp.ndim>1 else sp
F=lambda x,f,k,o=2:sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x);T=lambda d:np.arange(int(d*SR))/SR;R=lambda d:rng.standard_normal(int(d*SR))
def put(b,x,t,g=1):
    i=int(t*SR);x=x[max(0,-i):];i=max(0,i);e=min(N,i+len(x))
    if e>i:b[i:e]+=g*x[:e-i]
def fade(x,a=.004,b=.02):x=x.copy();n=int(a*SR);m=int(b*SR);x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m);return x
rms=lambda x:np.sqrt((x**2).mean())
fx=np.zeros(N)
# --- his spin, frame-locked to our wheel (voice was cut in 0.05 s later), then his hit on our reveal zoom
spin=np.zeros(N);put(spin,fade(sp[int(.05*SR):int(4.44*SR)],.002,.05),0);put(spin,fade(sp[int(5.10*SR):int(5.30*SR)],.003,.1),4.84)
spin*=10**(-7.0/20)*rms(V[:int(4.3*SR)])/rms(spin[:int(4.0*SR)])
bell=lambda f,d=.9:np.exp(-T(d)*5)*(np.sin(2*np.pi*f*T(d))+.3*np.sin(2*np.pi*2*f*T(d)))*np.minimum(1,T(d)/.002)
put(fx,bell(1046.5),4.88,.05);put(fx,bell(1568),4.98,.045)
# --- forty cousins
seg=V[int(45.62*SR):int(46.6*SR)].copy();cr=np.zeros(N)
for i in range(16):put(cr,F(resample(seg,int(len(seg)*rng.uniform(.84,1.2))),3800,'low'),45.62+rng.uniform(0,.06),.17)
V=V+cr
# --- effects
def whoosh(d=.35,lo=400,hi=3500):n=R(d);return F(n,[lo,hi],'band')*np.sin(np.pi*np.linspace(0,1,len(n)))**2
def thud(f=58,d=.4,k=9):t=T(d);return np.exp(-t*k)*np.sin(2*np.pi*(f*t+3*(1-np.exp(-t*28))))
for t in[5.6,13.88,26.2,46.7]:put(fx,whoosh(),t-.12,.32)
put(fx,F(R(1.8),[500,5000],'band')*np.linspace(1,0,int(1.8*SR))**1.6,7.86,.07);put(fx,bell(1250,.5),21.95,.05)
for k in range(3):put(fx,F(R(.07),[900,4200],'band')*np.hanning(int(.07*SR)),16.58+k*.24,.16)
for t,f in((25.14,52),(37.05,60),(58.0,46),(62.0,40)):put(fx,thud(f,.6,6),t,.42)
def crowd(d,g):n=int(d*SR);return F(R(d),[500,2600],'band')*np.minimum(1,np.linspace(0,d,n)/.25)*np.minimum(1,np.linspace(d,0,n)/.35)*g
put(fx,crowd(5.2,.055),46.72);put(fx,crowd(2.0,.02),51.8);put(fx,crowd(1.7,.11),53.9)
sc=lambda d=.34:F(R(d),[700,3800],'band')*(.5+.5*np.sign(np.sin(2*np.pi*19*T(d))))*np.hanning(int(d*SR))
put(fx,sc(),31.42,.30)                                       # beat stops: "we ain't started yet"
# --- original beat, 120 bpm, C minor. every scene starts on its own downbeat and stops dead on the punchline
B=.5;note=lambda m:440*2**((m-69)/12)
def bass(m,d):t=T(d);f=note(m);x=np.sin(2*np.pi*f*t+.8*np.exp(-t*30));x=np.tanh(2.2*x)+.25*np.sin(4*np.pi*f*t);return fade(x*np.exp(-t*2.2),.003,.03)
def kick():t=T(.28);return np.sin(2*np.pi*(48*t+5.2*(1-np.exp(-t*32))))*np.exp(-t*11)+.25*F(R(.28),3000,'high')*np.exp(-t*300)
def clap():t=T(.2);return F(R(.2),[900,6500],'band')*(np.exp(-t*24)+.7*np.exp(-np.abs(t-.012)*260))
def hat(k=80):t=T(.09);return F(R(.09),7500,'high')*np.exp(-t*k)
def mar(m,d=.45):t=T(d);f=note(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*9)+.35*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*28)+.12*np.sin(2*np.pi*2*f*t)*np.exp(-t*12))*np.minimum(1,t/.002)
def brass(m,d=.3):t=T(d);f=note(m);x=sum(np.sin(2*np.pi*f*k*(1+.0015*z)*t)/k for k in range(1,9) for z in(-1,1));return F(fade(x*np.exp(-t*4),.008,.05),2600,'low')
BL=[36,36,32,31];ML={'sneak':[(0,72),(1.5,75),(2,74),(3,67),(4,72),(5.5,79),(6,78),(7,75)],'studio':[(0,75),(.5,72),(1.5,70),(2.5,72),(4,75),(4.5,77),(5.5,79),(6.5,75)],'show':[]}
def scene(style,a,b):
    dr=np.zeros(N);me=np.zeros(N);n=int((b-a)/(B/2))+1
    for i in range(n):
        t=a+i*B/2;s=i%8;bar=i//8;r=BL[(bar//1)%4]
        if t>=b:break
        if style=='show':
            if s%2==0:put(dr,kick(),t,.95)
            if s in(2,6):put(dr,clap(),t,.55)
            if s%2:put(dr,hat(45),t,.4)
            put(dr,bass(r,.22),t+(.0 if s%2 else .02),.30 if s%2 else .12)
            if s in(0,3,6):
                for q in(24,27 if r==36 else 28,31):put(me,brass(r+q),t,.10)
        else:
            if s in((0,3,5) if style=='sneak' else (0,3,6)):put(dr,kick(),t,.8)
            if s==4:put(dr,clap(),t,.5)
            put(dr,hat(),t,.20 if s%2 else .32)
            if style=='studio' and s in(1,7):put(dr,hat(),t+B/4,.18)
            if s in(0,3,5):put(dr,bass(r+(12 if s==5 else 0),.45),t,.42)
    if ML[style]:
        k=0
        while a+k*8*B/1<b:
            for o,m in ML[style]:
                t=a+(k*8+o)*B
                if t<b:put(me,mar(m,.5),t,.26);put(me,mar(m-12,.4),t,.12)
            k+=1
    ir=R(.5)*np.exp(-T(.5)*11);ir/=np.sqrt((ir**2).sum());wet=fftconvolve(me,ir)[:N];x=dr+me+.22*wet
    m=np.zeros(N);i,j=int(a*SR),min(N,int(b*SR));m[i:j]=1;c=int(.012*SR);m[j-c:j]=np.linspace(1,0,c);return x*m
SC=[('sneak',5.64,9.02),('sneak',10.14,11.74),('sneak',13.92,19.13),('studio',26.27,31.55),('studio',34.85,36.36),('sneak',37.82,45.58),('show',46.74,51.62)]
mu=np.zeros(N);act=np.zeros(N,bool)
vr=rms(V[int(5.7*SR):int(57*SR)])
for st,a,b in SC:
    x=scene(st,a,b);i,j=int(a*SR),int(b*SR);x*=10**((-7.0 if st=='show' else -8.5)/20)*vr/rms(x[i:j]);mu+=x;act[i:j]=1
env=np.sqrt(np.maximum(0,F(V*V,6,'low',1)));duck=1-.30*np.clip(env/.12,0,1)
mu*=duck;mix=V+mu+spin+fx*.85;mix[int(62.74*SR):]*=np.linspace(1,0,N-int(62.74*SR))
D=lambda x:round(20*np.log10(rms(x)+1e-9),1);h=slice(0,int(4.3*SR))
print('peak',abs(mix).max().round(2),'| spin vs voice',D(spin[h])-D(V[h]),'| music vs voice (where it plays)',round(D(mu[act])-D(V[act]),1))
w.write(sys.argv[3],SR,(mix/max(1,abs(mix).max()/.97)*32767).astype(np.int16))
