# Builds audio/mix.wav: voice on top, music and effects ducked under it. All sound is synthesised here.
import numpy as np, soundfile as sf, os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=48000;N=R*10;t=np.arange(N)/R;g=np.random.default_rng(4)
bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),a)
lp=lambda a,f:sosfilt(butter(2,f,fs=R,output='sos'),a)
def put(b,a,s,v=1):
    i=int(s*R);n=min(len(a),N-i);b[i:i+n]+=a[:n]*v
ir=g.standard_normal(int(R*2.2))*np.exp(-np.arange(int(R*2.2))/R*3);ir=lp(ir,3500);ir/=np.sqrt((ir**2).sum())
wet=lambda a,m=.5:a+m*fftconvolve(a,ir)[:len(a)]
v,sr=sf.read('audio/vo.wav');v=resample_poly(v,R//sr if R%sr==0 else 2,1);v/=abs(v).max();vo=np.zeros(N);put(vo,v,.05)
# music: slow minor bed + sparse music-box notes
bed=np.zeros(N)
for f,a in((55,.5),(110,.32),(130.8,.2),(164.8,.16),(220,.07)):
    for d in(-.25,.25):bed+=a*np.sin(2*np.pi*(f+d)*t+f)
bed=lp(bed,500)*np.clip(t/.4,0,1)
box=np.zeros(N)
for k,(s,f)in enumerate([(0,880),(.55,1046.5),(1.1,1318.5),(1.65,1244.5),(2.2,880),(4.2,880),(4.7,1046.5),(5.2,1318.5),(5.7,1396.9),(6.3,1318.5),(6.9,1244.5)]):
    u=np.arange(int(R*1.6))/R;put(box,(np.sin(2*np.pi*f*u)+.35*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*9))*np.exp(-u*4)*np.clip(u/.003,0,1),s)
wind=bp(g.standard_normal(N),250,900)*(.6+.4*np.sin(2*np.pi*.23*t+1))
def howl(d,f0,f1):
    u=np.arange(int(R*d))/R;k=u/d;f=f0+(f1-f0)*np.clip(k/.25,0,1)**.7-(f1-f0)*.55*np.clip((k-.6)/.4,0,1)**1.5+5*np.sin(2*np.pi*5.2*u)*np.clip(k*3,0,1)
    ph=2*np.pi*np.cumsum(f)/R;a=sum(np.sin(n*ph)/n**1.7 for n in range(1,7))+.05*bp(g.standard_normal(len(u)),400,1500)
    return a*np.clip(k/.12,0,1)*np.clip((1-k)/.35,0,1)
fx=np.zeros(N);put(fx,howl(1.35,300,520),2.8,.16);put(fx,howl(1.3,290,560),8.25,.24)
def boom(f=52):
    u=np.arange(int(R*1.4))/R;return np.sin(2*np.pi*(f*u+18*(1-np.exp(-u*18))/18))*np.exp(-u*4)
put(fx,boom(),2.32,.5);put(fx,boom(44),9.28,.8)
u=np.arange(int(R*1.2))/R;put(fx,bp(g.standard_normal(len(u)),400,2600)*(np.sin(np.pi*u/1.2)**3),6.95,.28)          # tilt whoosh
for s in(4.22,4.9,5.6):put(fx,boom(70)*.5,s,.4)
fx=wet(fx,.55);box=wet(box,.7)
env=np.convolve(abs(vo),np.ones(4800)/4800,'same');duck=1-.72*np.clip(env/.06,0,1)
m=vo*.8+duck*(bed*.075+box*.05+wind*.10+fx*.75)
m*=np.clip((10-t)/.18,0,1);m=np.tanh(m*1.05)
sf.write('audio/mix.wav',m,R)
rms=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);sel=env>.03
print('voice over bed dB',round(rms(vo[sel]*.8)-rms((duck*(bed*.075+box*.05+wind*.1+fx*.75))[sel]),1))
