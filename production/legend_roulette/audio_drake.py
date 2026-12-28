# python3 audio_drake.py voice_stem.wav mix.wav : split voice (gain only) + synthesised effects + quiet beat
import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt
SR=48000;DUR=97.15;N=int(DUR*SR);rng=np.random.default_rng(3);fx=np.zeros(N);bed=np.zeros(N)
v,sr=sf.read(sys.argv[1]);v=resample_poly(v,160,147,axis=0)[:N];v=np.pad(v,((0,N-len(v)),(0,0)));v*=.85/abs(v).max();vm=v.mean(1)
def put(b,t,s,g):
    i=int(t*SR);s=s[:max(0,N-i)];b[i:i+len(s)]+=s*g
T=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
nz=lambda t:rng.standard_normal(len(t));S=lambda f,t:np.sin(6.2832*f*t)
def whoosh(d,a=300,b=3000):
    t=T(d);n=nz(t);return(bp(n,a,(a+b)/2)*(1-t/d)+bp(n,(a+b)/2,b)*t/d)*np.sin(np.pi*t/d)**2*2
def tick(f):t=T(.05);return(S(f,t)+.4*S(f*2.7,t))*np.exp(-t*95)
def boom(f=55,d=.9):t=T(d);return np.sin(6.2832*(f*t+f*2*(1-np.exp(-t*22))/22))*np.exp(-t*5)+bp(nz(t),200,3000)*np.exp(-t*30)*.6
def ding(fs,d=.8):t=T(d);return sum(S(f,t)*np.exp(-t*(5+i*2)) for i,f in enumerate(fs))/len(fs)
def pop(f=420):t=T(.12);return np.sin(6.2832*(f*t+f*3*t*t))*np.exp(-t*28)
def scroll(t):  # same curve as drake.js
    s=5.2*t if t<2.6 else 5.2*2.6+2.6*(1-(1-min(1,(t-2.6)/1.52))**2.6)
    if t>4.42:u=min(1,(t-4.42)/.32);s-=.98*(1+2.2*(u-1)**3+1.2*(u-1)**2)
    return s
p=round(scroll(0))
for i in range(1,4900):
    q=round(scroll(i/1000))
    if q!=p:put(fx,i/1000,tick(1250 if i<2600 else 1500),.26);p=q
put(fx,4.42,whoosh(.32,500,5000),.35);put(fx,4.76,boom(),.55);put(fx,4.8,ding((880,1108,1318,1760)),.28);put(fx,5.2,whoosh(.2,900,7000),.4)
for i,f in enumerate((1568,1976,2349)):put(fx,5.4+i*.07,ding((f,f*2),.5),.12)
t=T(1.5);put(fx,6.2,bp(nz(t),50,260)*np.sin(np.pi*t/1.5)*1.2,.6)                      # car
for c in(6.25,21.58,34.17,78.83):put(fx,c-.12,whoosh(.26,300,4000),.35);put(fx,c+.02,tick(900),.22)
put(fx,10.3,whoosh(.35,500,4500),.4);[put(fx,10.32+i*.13,boom(120,.1),.25) for i in range(4)]  # slides in
put(fx,14.55,whoosh(.3,300,2500),.3);put(fx,16.2,pop(520),.4);put(fx,20.0,tick(700),.2)
put(fx,24.62,whoosh(.4,1500,6000),.25);put(fx,25.05,whoosh(.4,1500,6000),.25)              # sniffs
put(fx,27.85,whoosh(1.0,400,5000),.4)
t=T(3);put(fx,31.05,(S(330,t+.012*np.sin(6.28*5*t))+.5*S(660,t+.006*np.sin(6.28*5*t)))*np.sin(np.pi*t/3)**.7,.05)   # float hum
put(fx,37.75,whoosh(1.5,200,3500),.45);put(fx,38.35,boom(48,1.1),.45)                       # the reveal
put(fx,57.5,pop(260),.35);put(fx,66.2,ding((2093,3136),.5),.12);put(fx,67.0,ding((2637,3951),.5),.12)
t=T(1.4);put(fx,67.7,bp(nz(t),500,2600)*np.minimum(1,t*12)*np.exp(-t*2.2),.35)             # room cheers
put(fx,71.3,boom(80,.3),.3);put(fx,76.3,whoosh(.2,600,5000),.35);put(fx,76.5,boom(60,.5),.35)
t=T(1.9);put(fx,76.95,bp(nz(t),700,2400)*(.5+.5*S(11,t))*np.sin(np.pi*t/1.9),.12)          # chair wheels
t=T(DUR-78.8);cr=bp(nz(t),400,2200)*(.7+.3*S(.7,t))*np.minimum(1,t*3);cr[int(3.1*SR):int(11.9*SR)]*=.45;put(fx,78.8,cr,.16)
put(fx,82.1,bp(nz(T(1.3)),500,3000)*np.exp(-T(1.3)*2),.35);put(fx,95.0,pop(700),.22);put(fx,96.25,pop(700),.22)
b=60/92;mute=[(4.4,4.8),(19.95,21.5),(24.5,29.4),(38.3,43.5),(52.3,58.5),(69.0,76.9),(82.0,83.4),(90.7,94.3)]
for i in range(int(DUR/b*2)):
    t0=i*b/2
    if any(a<=t0<c for a,c in mute):continue
    if i%8 in(0,5):put(bed,t0,boom(46,.3),.6)
    if i%8==4:put(bed,t0,bp(nz(T(.16)),1200,5000)*np.exp(-T(.16)*24),.5)
    put(bed,t0,bp(nz(T(.04)),6500,13000)*np.exp(-T(.04)*100),.25)
    if i%4==0:
        r=[196,174.6,155.6,174.6][(i//8)%4];tt=T(b*1.8);put(bed,t0,sum(S(r*k,tt) for k in(1,1.189,1.498,1.782))/4*np.exp(-tt*2.6)*np.minimum(1,tt*60),.5);put(bed,t0,np.tanh(1.6*S(r/4,tt))*np.exp(-tt*3),.35)
k=np.clip(np.convolve(abs(vm),np.ones(4800)/4800,'same')/.05,0,1)
o=fx*.5*(1-.4*k)+bed*.15*(1-.5*k);f=int(.1*SR);m=v+o[:,None];m[-f:]*=np.linspace(1,0,f)[:,None]
pk=abs(m).max();m*=.95/max(pk,.95);sf.write(sys.argv[2],m,SR)
print('peak',round(pk,2),'voice over the rest, dB:',round(20*np.log10(np.sqrt((vm[k>.9]**2).mean())/np.sqrt((o[k>.9]**2).mean())),1))
