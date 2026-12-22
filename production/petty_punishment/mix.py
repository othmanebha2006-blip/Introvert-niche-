import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;N=10*SR;rng=np.random.default_rng(4);vo=np.zeros(N);fx=np.zeros(N);mu=np.zeros(N)
def add(b,s,t,g=1.):
    i=int(t*SR);s=s[:max(0,N-i)];b[i:i+len(s)]+=s*g
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def whoosh(d,lo=300,hi=3500):
    t=T(d);x=rng.normal(size=len(t));n=6;o=np.zeros(len(t))
    for k in range(n):
        c=lo*(hi/lo)**(k/(n-1));o+=filt(x,c*.7,c*1.3)*np.exp(-((t/d-(.2+.6*k/(n-1)))/.16)**2)
    return o/abs(o).max()
def thud(f=70,d=.3):t=T(d);return np.sin(2*np.pi*(f*t+f*.08*(1-np.exp(-t*30))))*np.exp(-t*14)+.25*filt(rng.normal(size=len(t)),200,1800)*np.exp(-t*60)
def tick(f=2600):t=T(.04);return (np.sin(2*np.pi*f*t)+.6*rng.normal(size=len(t)))*np.exp(-t*220)
def pizz(f,d=.45):
    t=T(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+3.5*k))/k**1.1 for k in range(1,8))*np.minimum(1,t/.003)
def bleat(d=.75,f0=430):
    t=T(d);f=f0*(1+.10*np.sin(np.pi*t/d))*(1+.045*np.sign(np.sin(2*np.pi*9*t))*np.minimum(1,t/.1));ph=2*np.pi*np.cumsum(f)/SR
    s=sum(np.sin(k*ph)/k**.6 for k in range(1,16));s=filt(s,700,1300)*1.3+filt(s,1900,2900)*.9+filt(s,300,600)*.4+.05*rng.normal(size=len(t))
    return s*(.55+.45*np.sin(2*np.pi*9*t))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.18)/3
def lick():
    t=T(.2);x=rng.normal(size=len(t));return (filt(x,500,1500)*np.exp(-((t-.05)/.04)**2)+filt(x,1500,4200)*np.exp(-((t-.12)/.045)**2))*(1+.7*np.sin(2*np.pi*38*t))
def boing(d=.55):t=T(d);return np.sin(2*np.pi*np.cumsum(240+130*np.sin(2*np.pi*11*t)*np.exp(-t*4)+160*t)/SR)*np.exp(-t*6)
def bell(f,d=1.):t=T(d);return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*(4+2*i))/(i+1) for i,r in enumerate((1,2.76,5.4)))
for i,s in enumerate([.1,1.78,2.9,4.12,5.5,7.72]):
    a,sr=sf.read(f'out/am_michael_{i}.wav');add(vo,resample_poly(a,2,1)/abs(a).max(),s)
add(fx,thud(110,.2),.46,.5);add(fx,whoosh(.4),.68,.55);add(fx,thud(60),1.74,.8);add(fx,bell(196,.8),1.76,.18)
for k in range(3):add(fx,filt(rng.normal(size=int(.07*SR)),900,5000)*np.exp(-T(.07)*50),1.85+.16*k,.35)
add(fx,whoosh(.35,200,2200),2.78,.4);add(fx,thud(55,.4),3.50,.8);add(fx,bleat(),3.62,.5);add(fx,bell(1500,.5),3.52,.08)
for k in range(9):
    t=(2*np.pi*k+np.pi/2)/13
    if 4.2<t<5.4:add(fx,lick(),t-.1,.55)
for k in range(40):
    t=(2*np.pi*k+np.pi/2)/13
    if 4.2<t<5.4:add(fx,tick(),t+.05,.10)
add(fx,whoosh(.3),5.32,.45);add(fx,thud(50,.4),5.46,.8)
for k in range(12):add(fx,tick(1900+60*k),5.5+k*.058,.16)
for k in range(12):
    t=(2*np.pi*k+np.pi/2)/9
    if 5.6<t<7.5:add(fx,lick(),t-.1,.42)
t=T(2.3);dr=(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*58.3*t)+.4*np.sin(2*np.pi*82*t))*np.minimum(1,t/.3)*np.minimum(1,(2.3-t)/.25);add(fx,dr,7.66,.13);add(fx,thud(45,.5),7.66,.8)
add(fx,boing(),8.42,.32);add(fx,bleat(.55,470),9.2,.42)
for k in range(5):add(fx,filt(rng.normal(size=int(.09*SR)),700,4500)*np.exp(-T(.09)*40),8.75+.21*k,.25)
m=lambda n:440*2**((n-69)/12);b=.25;L=[45,None,52,None,48,None,52,51,50,None,53,None,52,None,47,44]
for k in range(int(5.5/b)):
    n=L[k%16];s=1.74+k*b
    if n and s<7.6:add(mu,pizz(m(n)),s,.5)
    if k%4==2 and s<7.6:add(mu,pizz(m(69),.2)+pizz(m(72),.2),s,.13)
e=np.convolve(abs(vo),np.ones(4800)/4800,'same');duck=1-.45*np.minimum(1,e/.12)
o=vo*.8+fx*.42*(.5+.5*duck)+mu*.30*duck;o=np.tanh(o*1.1);o/=abs(o).max()/.95;sf.write('out/mix.wav',np.stack([o,o],1),SR)
