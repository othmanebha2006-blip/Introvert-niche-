# mix: voice + original light beat + effects. usage: audio_snoop.py voice.wav out.wav [voice level stays on top]
import sys,numpy as np,scipy.io.wavfile as w
from scipy.signal import butter,sosfilt,resample
SR=44100;sr,v=w.read(sys.argv[1]);v=v/32768.;N=int(63.1*SR);rng=np.random.default_rng(4)
V=np.zeros(N);V[:min(N,len(v))]=v[:N]
F=lambda x,f,k,o=2:sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x)
def put(buf,x,t,g=1):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    e=min(N,i+len(x));buf[i:e]+=g*x[:e-i]
T=lambda d:np.arange(int(d*SR))/SR
fx=np.zeros(N);mu=np.zeros(N)
# forty cousins: pitch-shifted copies of the third "Relax, nephew", slightly out of step
a,b=int(45.62*SR),int(46.6*SR);seg=V[a:b].copy();cr=np.zeros(N)
for i in range(16):
    r=rng.uniform(.84,1.2);c=resample(seg,int(len(seg)*r));put(cr,F(c,3800,'low'),45.62+rng.uniform(0,.06),.17)
V+=cr
# effects
def whoosh(d=.35,lo=400,hi=3500):
    n=rng.standard_normal(int(d*SR));t=np.linspace(0,1,len(n));return F(n,[lo,hi],'band')*np.sin(np.pi*t)**2
tick=np.exp(-T(.03)*220)*np.sin(2*np.pi*1900*T(.03));bell=lambda f,d=.9:np.exp(-T(d)*5)*(np.sin(2*np.pi*f*T(d))+.4*np.sin(2*np.pi*2.76*f*T(d)))
thud=lambda f=58,d=.4:np.exp(-T(d)*9)*np.sin(2*np.pi*(f*T(d)+22*(1-np.exp(-T(d)*28))/28*4))
V24=[175-1.9*i for i in range(88)];pos=0;last=0
for i,q in enumerate(V24):
    pos+=max(4,q)/288
    if int(pos)!=last: last=int(pos);put(fx,tick,(i+.5)/24-.05,.10)
put(fx,thud(),4.40,.45);put(fx,bell(880),4.42,.07);put(fx,bell(1320),4.5,.06)
for t in[5.6,13.88,26.2,46.7]:put(fx,whoosh(),t-.12,.32)
hz=F(rng.standard_normal(int(1.8*SR)),[500,5000],'band')*np.linspace(1,0,int(1.8*SR))**1.6;put(fx,hz,7.86,.07) # fog hiss
put(fx,bell(1250,.5),21.95,.05)                                                                 # glasses off
for k in range(3):put(fx,F(rng.standard_normal(int(.07*SR)),[900,4200],'band')*np.hanning(int(.07*SR)),16.58+k*.24,.16) # bites
for t,f in((25.14,52),(37.05,60),(58.0,46)):put(fx,thud(f),t,.4)
def crowd(d,g):
    n=int(d*SR);x=F(rng.standard_normal(n),[500,2600],'band')*(1+.35*F(rng.standard_normal(n),6,'low',1)*60).clip(.3,1.8);e=np.minimum(1,np.linspace(0,d,n)/.25)*np.minimum(1,np.linspace(d,0,n)/.35);return x*e*g
put(fx,crowd(4.95,.05),46.72);put(fx,crowd(1.6,.10),53.9)
sc=F(rng.standard_normal(int(.38*SR)),[700,3800],'band')*(.5+.5*np.sign(np.sin(2*np.pi*19*T(.38)[:int(.38*SR)])))*np.hanning(int(.38*SR));put(fx,sc,57.78,.30) # record scratch
# beat: slow bounce, 88 bpm, E minor, own pattern
bt=60/88;kick=lambda:thud(50,.3);sn=lambda:F(rng.standard_normal(int(.16*SR)),[1200,7000],'band')*np.exp(-T(.16)*26);hat=lambda:F(rng.standard_normal(int(.04*SR)),7000,'high')*np.exp(-T(.04)*90)
def tone(f,d,k=6,h=(1,.3,.12)):t=T(d);return sum(a*np.sin(2*np.pi*f*(i+1)*t) for i,a in enumerate(h))*np.exp(-t*k)*np.minimum(1,t/.004)
root=[41.2,41.2,32.7,36.7];ch=[(329.6,392,493.9),(329.6,392,587.3),(261.6,329.6,392),(293.7,370,440)]
on=lambda t:(5.6<=t<23.2) or (26.2<=t<37.0) or (39.2<=t<57.75)   # silent under the staring beats and the last joke
t0=5.62;n=0
while t0+n*bt/2<62:
    t=t0+n*bt/2+(bt*.06 if n%2 else 0);s=n%8;bar=n//8%4
    if on(t):
        if s in(0,3,6):put(mu,kick(),t,.8)
        if s in(2,6):put(mu,sn(),t,.35)
        put(mu,hat(),t,.12 if n%2 else .18)
        if s in(0,3,5):put(mu,tone(root[bar]*2,.42,4),t,.42)
        if s in(1,4):
            for f in ch[bar]:put(mu,tone(f,.5,7),t,.085)
        if s==7 and bar%2:put(mu,tone(987.8,.35,8,(1,.1)),t,.05)
    n+=1
env=np.sqrt(np.maximum(0,F(V*V,5,'low',1)));duck=1-.55*np.clip(env/.12,0,1)
mix=V+.17*mu*duck+fx*(.6+.4*duck);mix[int(62.74*SR):]*=np.linspace(1,0,N-int(62.74*SR))
w.write(sys.argv[2],SR,(np.clip(mix/max(1,abs(mix).max()/.97),-1,1)*32767).astype(np.int16));print('peak',abs(mix).max().round(2),'music rms dB vs voice',round(20*np.log10(np.std(.17*mu*duck)/np.std(V)),1))
