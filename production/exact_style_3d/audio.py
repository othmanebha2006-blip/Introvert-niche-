# python3 audio.py voice.wav mix.wav : temporary voice + synthesised effects + quiet lyre bed
import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
SR=48000;N=int(15.0*SR);rng=np.random.default_rng(3)
v,sr=sf.read(sys.argv[1]);v=resample_poly(v,SR,sr);vo=np.zeros(N);vo[:min(N,len(v))]=v[:N];vo*=.8/abs(vo).max()
fx=np.zeros(N)
def add(t,s,g):
    i=int(t*SR);s=s[:max(0,N-i)];fx[i:i+len(s)]+=s*g
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def whoosh(d,a=300,b=2500):
    t=T(d);n=rng.standard_normal(len(t));k=np.sin(np.pi*t/d)**2;return (bp(n,a,(a+b)/2)*(1-t/d)+bp(n,(a+b)/2,b)*(t/d))*k*2
def clack(f=1900):
    t=T(.06);return (np.sin(2*np.pi*f*t)*.5+np.sin(2*np.pi*f*1.52*t)*.3+rng.standard_normal(len(t))*.3)*np.exp(-t*90)
def thump(f=70,d=.5):
    t=T(d);return np.sin(2*np.pi*(f*t+f*1.6*(1-np.exp(-t*25))/25))*np.exp(-t*8)+bp(rng.standard_normal(len(t)),200,2200)*np.exp(-t*45)*.8
def boing(f=210,d=.5):
    t=T(d);return np.sin(2*np.pi*f*t+5*np.sin(2*np.pi*9*t)*np.exp(-t*4)+3*t)*np.exp(-t*7)
def pluck(f,d=.9):
    n=int(SR/f);b=rng.uniform(-1,1,n);o=np.empty(int(d*SR));
    for i in range(0,len(o),n):
        m=min(n,len(o)-i);o[i:i+m]=b[:m];b=.5*(b+np.roll(b,1))*.996
    return o*np.exp(-T(d)*2.5)
def tick(g=1.):
    return clack(1500+rng.integers(0,500))*g
add(0,whoosh(.65),.40);add(2.55,whoosh(.55,250,1600),.28)
for i in range(10):
    t0=(115+i*3)/30;add(t0,whoosh(.16,500,3000),.10);add(t0+.20,tick(),.26);add(t0+.21,thump(150,.10),.10)
for i in range(10):
    t0=((187 if i<5 else 199)+i%5)/30;add(t0,whoosh(.16,500,3000),.10);add(t0+.20,tick(),.26);add(t0+.21,thump(140,.10),.10)
t=T(.7);add(6.93,sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((1320,6),(1980,8),(2640,11)))*.3,.16)
add(8.72,whoosh(1.0,200,2600),.60);add(9.75,thump(50,.7),.55)
t=T(2.2);add(9.7,sum(np.sin(2*np.pi*f*t+1.2*np.sin(2*np.pi*f*1.41*t)*np.exp(-t*3))*np.exp(-t*k) for f,k in((98,1.6),(147,2),(233,2.6)))*.3,.35)
n=bp(rng.standard_normal(int(4.6*SR)),2500,9000);cr=(rng.random(len(n))<.0009)*rng.uniform(.4,1,len(n));cr=np.convolve(cr,np.exp(-np.arange(400)/70),'same');add(10.3,(n*.05+n*cr*1.6)*np.interp(np.arange(len(n))/SR,[0,.4,1.4,4.6],[0,1,.45,.15]),.30)
add(11.75,whoosh(.85,250,2900),.60);add(12.55,thump(58,.5),.45)
w=bp(rng.standard_normal(int(2.9*SR)),350,1100);add(12.2,w*np.sin(np.pi*np.arange(len(w))/len(w))*.9,.20)
add(14.55,whoosh(.25,600,4500),.30);add(14.82,thump(95,.2),.5)
bed=np.zeros(N+SR);sc=[146.8,174.6,220,196,174.6,220,261.6,220];b=.268
for i in range(int(15.0/b)):
    for f,g in((sc[i%8]*2,.5),)+(((sc[0] if i%16<8 else 130.8,.7),) if i%4==0 else ()):
        s=pluck(f);j=int(i*b*SR);bed[j:j+len(s)]+=s[:len(bed)-j]*g
bed=bed[:N]
env=np.convolve(abs(vo),np.ones(4800)/4800,'same');duck=1-.55*np.clip(env/.06,0,1)
m=vo+fx*.5*(1-.3*np.clip(env/.06,0,1))+bed*.11*duck
f=int(.15*SR);m[-f:]*=np.linspace(1,0,f);m=np.tanh(m*1.15)*.9
sf.write(sys.argv[2],np.stack([m,m],1),SR);print('peak',abs(m).max())
