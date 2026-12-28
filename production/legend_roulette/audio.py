# python3 audio.py VOICE_DIR mix.wav : temporary voice clips + synthesised effects + light beat
import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
SR=48000;DUR=10.4;N=int(DUR*SR);rng=np.random.default_rng(3);vo=np.zeros(N);fx=np.zeros(N);bed=np.zeros(N)
def put(b,t,s,g):
    i=int(t*SR);s=s[:max(0,N-i)];b[i:i+len(s)]+=s*g
for n,t in(('n1',.1),('n2',2.35),('n3',3.35),('n4',4.65),('n5',6.75),('r1',8.4)):
    a,sr=sf.read(f'{sys.argv[1]}/{n}.wav');a=resample_poly(a,SR,sr);put(vo,t,a/np.sqrt((a[abs(a)>.02]**2).mean())*.16,1)
T=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
noise=lambda t:rng.standard_normal(len(t))
def whoosh(d,a=300,b=3000):
    t=T(d);n=noise(t);return(bp(n,a,(a+b)/2)*(1-t/d)+bp(n,(a+b)/2,b)*t/d)*np.sin(np.pi*t/d)**2*2
def tick(f):
    t=T(.05);return(np.sin(6.283*f*t)+.4*np.sin(6.283*f*2.7*t))*np.exp(-t*95)
def boom(f=55,d=.9):
    t=T(d);return np.sin(6.283*(f*t+f*2*(1-np.exp(-t*22))/22))*np.exp(-t*5)+bp(noise(t),200,3000)*np.exp(-t*30)*.6
def ding(fs,d=.8):
    t=T(d);return sum(np.sin(6.283*f*t)*np.exp(-t*(5+i*2)) for i,f in enumerate(fs))/len(fs)
def scroll(t):  # same curve as main.js
    v,d,D,fk=6,1.6,2.4,2.72;s=v*t if t<d else v*d+D*(1-(1-min(1,(t-d)/(fk-d)))**2.4)
    if t>2.98:
        u=min(1,(t-2.98)/.28);b=1+2.2*(u-1)**3+1.2*(u-1)**2;s-=b
    return s
p=round(scroll(0))
for i in range(1,3400):
    t=i/1000;q=round(scroll(t))
    if q!=p:put(fx,t,tick(1250 if t<2 else 1500),.28);p=q
put(fx,2.98,whoosh(.3,500,5000),.35);put(fx,3.26,boom(),.6);put(fx,3.3,ding((880,1108,1318,1760)),.3);put(fx,3.9,whoosh(.2,900,7000),.4)
for i,f in enumerate((1568,1976,2349)):put(fx,4.12+i*.07,ding((f,f*2),.5),.12)
put(fx,4.5,whoosh(.25,300,3500),.35);put(fx,4.68,tick(900),.25)
for t0 in(5.36,5.6):
    t=T(.16);put(fx,t0,np.sin(6.283*(320*t+1700*t*t))*np.exp(-t*14),.22)
put(fx,6.55,whoosh(.18,400,4000),.3)
t=T(DUR-6.95);r=bp(noise(t),45,190)*(.5+.5*abs(np.sin(6.283*7*t)))*np.minimum(1,t/1.6);put(fx,6.95,r,.75)
for i in range(170):put(fx,7.0+rng.random()*3.3,boom(95+rng.random()*50,.09),.05+.05*rng.random())
put(fx,8.3,boom(62,.5),.4)
for i in range(9):put(fx,9.04+i/6.6,boom(110,.12),.3)
# beat: kick, hat, bouncing bass (drops out on "Wait")
b=60/116
for i in range(int(DUR/b*2)):
    t0=i*b/2
    if 6.55<t0<8.3:continue
    if i%2==0:put(bed,t0,boom(48,.25),.5)
    else:put(bed,t0,bp(noise(T(.04)),6000,12000)*np.exp(-T(.04)*90),.4)
    if i%4==2:put(bed,t0,bp(noise(T(.14)),1200,5000)*np.exp(-T(.14)*28),.5)
    f=[55,55,82.4,65.4][(i//4)%4]*(2 if i%4==3 else 1);t=T(b*.45);put(bed,t0,np.tanh(2*np.sin(6.283*f*t))*np.exp(-t*7),.35)
env=np.convolve(abs(vo),np.ones(4800)/4800,'same');k=np.clip(env/.05,0,1)
m=vo*1.5+fx*.55*(1-.35*k)+bed*.2*(1-.5*k);f=int(.12*SR);m[-f:]*=np.linspace(1,0,f);m=np.tanh(m*1.1)*.9
sf.write(sys.argv[2],np.stack([m,m],1),SR);print('peak',abs(m).max().round(3),'voice/other dB in speech',(20*np.log10(np.sqrt(((vo*1.5)[k>.9]**2).mean())/np.sqrt(((m-vo*1.5)[k>.9]**2).mean()))).round(1))
