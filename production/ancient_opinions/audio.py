# python3 audio.py voice.wav mix.wav : temporary voice + synthesised effects + quiet lyre bed
import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
SR=48000;N=int(10.6*SR);rng=np.random.default_rng(3)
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
add(0,whoosh(.8),.35)
for t0 in(.98,2.72,5.22):
    for i in range(10):add(t0+i*.028+.12,clack(1700+rng.integers(0,500)),.2)
add(2.5,whoosh(.4,500,4000),.35);add(2.92,thump(85,.4),.55);add(2.97,boing(),.16)
add(5.12,whoosh(.25,600,5000),.4);add(5.36,thump(52,.8),.95)
add(5.9,whoosh(.65,250,2200),.5);add(6.72,whoosh(.25,900,6000),.35);add(6.76,boing(330,.4),.16)
for d in(0,.05):
    t=T(.5);add(7.05+d,sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((2310,9),(3720,12),(5480,16)))*.3,.22)
add(7.74,thump(120,.2),.35);add(7.8,whoosh(.7,300,3500),.5)
add(8.62,whoosh(.42,200,2600),.55);add(9.04,thump(60,.6),1.0)
t=T(.62);add(9.1,np.sin(2*np.pi*(1250*t-700*t*t))*np.exp(-t*2.2)*np.minimum(1,t*30),.09)
add(9.72,thump(75,.4),.35);add(9.95,thump(48,.6),.6);add(10.33,boing(180,.27),.16)
bed=np.zeros(N+SR);sc=[146.8,174.6,220,196,174.6,220,261.6,220];b=.268
for i in range(int(10.6/b)):
    for f,g in((sc[i%8]*2,.5),)+(((sc[0] if i%16<8 else 130.8,.7),) if i%4==0 else ()):
        s=pluck(f);j=int(i*b*SR);bed[j:j+len(s)]+=s[:len(bed)-j]*g
bed=bed[:N]
env=np.convolve(abs(vo),np.ones(4800)/4800,'same');duck=1-.55*np.clip(env/.06,0,1)
m=vo+fx*.5*(1-.3*np.clip(env/.06,0,1))+bed*.11*duck
f=int(.15*SR);m[-f:]*=np.linspace(1,0,f);m=np.tanh(m*1.15)*.9
sf.write(sys.argv[2],np.stack([m,m],1),SR);print('peak',abs(m).max())
