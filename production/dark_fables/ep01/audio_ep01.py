# ep01/mix.wav: the voice on top; synthesised bed, hits and wind ducked under it
import numpy as np,soundfile as sf,json,os
from scipy.signal import butter,sosfilt,fftconvolve
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=48000;J=json.load(open('words.json'));L=J['lines'];D=round(J['dur']+.35,2);N=int(R*D);t=np.arange(N)/R;g=np.random.default_rng(4)
def st(l,w=None):return L[l][0][1] if w is None else next(a[1] for a in L[l] if a[0].lower()==w)
bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),a)
lp=lambda a,f:sosfilt(butter(2,f,fs=R,output='sos'),a)
def put(b,a,s,v=1):
    i=max(0,int(s*R));n=min(len(a),N-i);b[i:i+n]+=a[:n]*v
ir=g.standard_normal(int(R*2.2))*np.exp(-np.arange(int(R*2.2))/R*3);ir=lp(ir,3500);ir/=np.sqrt((ir**2).sum())
wet=lambda a,m:a+m*fftconvolve(a,ir)[:len(a)]
v,_=sf.read('voice.wav');vo=np.zeros(N);put(vo,v*.95/abs(v).max(),0);vo=sosfilt(butter(2,75,'high',fs=R,output='sos'),vo)
def env(p):  # piecewise volume curve
    return np.interp(t,[a for a,_ in p],[b for _,b in p])
# slow chord bed: Am - F - Dm - E, 6 s each
bed=np.zeros(N);CH=[(55,110,130.8,164.8,220),(43.65,87.3,130.8,174.6,220),(36.7,73.4,146.8,174.6,220),(41.2,82.4,123.5,164.8,207.7)]
for k in range(int(D/6)+1):
    u=np.arange(int(R*7.5))/R;e=np.clip(u/1.4,0,1)*np.clip((7.5-u)/1.6,0,1);c=sum(a*(np.sin(2*np.pi*(f-.3)*u)+np.sin(2*np.pi*(f+.3)*u)) for f,a in zip(CH[k%4],(.5,.34,.2,.16,.08)));put(bed,c*e,k*6-.7 if k else 0)
bed=lp(bed,600)
A=[(440,523.25,659.25,622.25),(349.2,440,523.25,659.25),(293.7,440,587.3,698.5),(329.6,415.3,493.9,659.25)]
box=np.zeros(N)
for k in range(int(D/.75)):
    s=k*.75
    if s>D-3:break
    f=A[int(s//6)%4][[0,2,1,3,2,1,0,3][k%8]]*2;u=np.arange(int(R*1.5))/R;put(box,(np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*9))*np.exp(-u*4)*np.clip(u/.003,0,1),s,.6 if k%2 else 1)
box*=env([(0,1),(st(17),1),(st(19),.25),(st(20),0),(st(22)-.1,0),(st(22)+1,.8),(st(27),.5),(st(29),1),(st(33)-.3,1),(st(33),0),(D,0)])
wind=bp(g.standard_normal(N),250,900)*(.6+.4*np.sin(2*np.pi*.17*t))*env([(0,1),(4.2,1),(4.6,.25),(st(11),.25),(st(11)+.2,1),(st(12),.3),(st(20),.6),(st(22),0),(st(29),.3),(st(33),1),(D,1)])
def boom(f=50,d=1.4):
    u=np.arange(int(R*d))/R;return np.sin(2*np.pi*(f*u+1.0*(1-np.exp(-u*18))))*np.exp(-u*4)
def whoosh(d,lo=300,hi=1800):
    u=np.arange(int(R*d))/R;return bp(g.standard_normal(len(u)),lo,hi)*np.sin(np.pi*u/d)**3
def scr():
    u=np.arange(int(R*.24))/R;return bp(g.standard_normal(len(u)),1500,5200)*np.sin(np.pi*u/.24)*(.6+.4*np.sin(2*np.pi*46*u))
def hoot(d,f):
    u=np.arange(int(R*d))/R;k=u/d;ph=2*np.pi*np.cumsum(f*(1+.05*np.sin(np.pi*k)))/R;return (np.sin(ph)+.18*np.sin(2*ph)+.04*bp(g.standard_normal(len(u)),300,900))*np.clip(k/.18,0,1)*np.clip((1-k)/.4,0,1)
def pop():
    u=np.arange(int(R*.12))/R;return np.sin(2*np.pi*(380*u+900*u*u))*np.exp(-u*30)
fx=np.zeros(N)
def owl(s,v):put(fx,hoot(.28,330),s,v);put(fx,hoot(.62,300),s+.36,v)
put(fx,boom(46),.02,.55);owl(2.1,.14);put(fx,whoosh(.5),st(2)-.45,.4)
for a,b in((4,5),(6,7),(8,9)):
    e=st(b)-.07;s=e-.62 if a!=8 else e-.75;put(fx,scr(),s,.5);put(fx,boom(60,.8),s,.35)
put(fx,boom(40),st(8,'anything'),.5);put(fx,pop(),st(9,'noticed'),.3);owl(st(11)+.35,.15)
put(fx,whoosh(.6),st(12),.4);put(fx,boom(44),st(12,'small'),.8);put(fx,scr(),st(13)+.5,.45);put(fx,scr(),st(13)+.95,.4);put(fx,whoosh(.6),st(13)+.1,.35)
put(fx,pop(),st(15),.3);put(fx,pop(),st(16),.3)
for i in range(3):put(fx,hoot(.9,440-i*50),st(18,'killed')-.5+i*.22,.05)
put(fx,boom(42),st(19,'her'),1.0);put(fx,boom(36,2),st(21),1.0)
put(fx,pop(),st(25,'this'),.3);put(fx,whoosh(1.6,120,700),st(27)+1.1,.5);put(fx,boom(38,2),st(27,'cruel'),.7);put(fx,boom(44),st(28,'them'),.7)
a,b=st(29)+.2,st(31)-.35
for i in range(3,28):
    # same easing as the picture, so each scratch lands with its line
    u=np.linspace(0,1,2000);q=u**3*(u*(6*u-15)+10);k=u[np.searchsorted(q,(i-3)/25)];put(fx,scr(),a+k*(b-a),.2)
s=st(33);put(fx,whoosh(.35),s,.5);put(fx,whoosh(.35),s+.35,.55);put(fx,boom(42),st(33,'landed')+.1,1.0)
for i in range(3):
    h=st(33,'landed')+.95+i*.62;put(fx,boom(52,.4),h,.45);put(fx,boom(48,.4),h+.17,.3)
put(fx,boom(34,2),st(33,'choose')+.4,.9)
fx=wet(fx,.45);box=wet(box,.7)
e=np.convolve(abs(vo),np.ones(6000)/6000,'same');duck=1-.68*np.clip(e/.05,0,1)
bg=bed*.06*env([(0,0),(.3,1),(D,1)])+box*.05+wind*.085
back=duck*bg+(1-.45*(1-duck)/.68)*fx*.46
m=vo*.8+back;m*=np.clip((D-t)/.12,0,1);m=np.tanh(m*1.02)
sf.write('mix.wav',m,R);sel=e>.03;rms=lambda a:20*np.log10(np.sqrt((a**2).mean()))
print('len',D,'voice over everything else',round(rms(vo[sel]*.8)-rms(back[sel]),1),'dB')
