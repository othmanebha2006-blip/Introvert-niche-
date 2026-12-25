# ep02/mix.wav: the (louder, otherwise untouched) voice plus a synthesised bed and effects ducked under it
import numpy as np,soundfile as sf,json,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=48000;J=json.load(open('words.json'));L=J['lines'];D=round(J['dur']+.45,2);N=int(R*D);t=np.arange(N)/R;g=np.random.default_rng(8)
def st(l,w=None):return L[l][0][1] if w is None else next(a[1] for a in L[l] if a[0].lower()==w)
bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),a)
lp=lambda a,f:sosfilt(butter(2,f,fs=R,output='sos'),a)
def put(b,a,s,v=1):
    i=max(0,int(s*R));n=min(len(a),N-i)
    if n>0:b[i:i+n]+=a[:n]*v
U=lambda d:np.arange(int(R*d))/R
ir=g.standard_normal(int(R*2.4))*np.exp(-U(2.4)*2.8);ir=lp(ir,3500);ir/=np.sqrt((ir**2).sum());wet=lambda a,m:a+m*fftconvolve(a,ir)[:len(a)]
v,_=sf.read('voice.wav');vo=np.zeros(N);put(vo,v,0)
env=lambda p:np.interp(t,[a for a,_ in p],[b for _,b in p])
bed=np.zeros(N);CH=[(49,98,146.8,233.1,293.7),(38.9,77.8,155.6,233.1,311.1),(43.65,87.3,130.8,174.6,261.6),(36.7,73.4,146.8,185,293.7)]
for k in range(int(D/7)+1):
    u=U(8.6);e=np.clip(u/1.6,0,1)*np.clip((8.6-u)/1.8,0,1);put(bed,sum(a*(np.sin(2*np.pi*(f-.3)*u)+np.sin(2*np.pi*(f+.3)*u)) for f,a in zip(CH[k%4],(.5,.34,.2,.16,.08)))*e,k*7-.8 if k else 0)
bed=lp(bed,620)
A=[(392,466.2,587.3,698.5),(311.1,466.2,587.3,784),(349.2,440,523.3,698.5),(293.7,370,440,587.3)];box=np.zeros(N)
for k in range(int(D/.875)):
    s=k*.875
    if s>D-3.5:break
    f=A[int(s//7)%4][[0,2,3,1,2,0,3,2][k%8]]*2;u=U(1.6);put(box,(np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*9))*np.exp(-u*3.6)*np.clip(u/.003,0,1),s,.6 if k%2 else 1)
box*=env([(0,1),(st(20),1),(st(21),0),(st(23)-.1,0),(st(23)+1,.8),(st(29),.8),(st(30),.5),(st(34)-.3,.5),(st(34),0),(D,0)])
water=bp(g.standard_normal(N),180,700)*(.6+.4*np.sin(2*np.pi*.23*t))*env([(0,1),(st(21),1),(st(21)+.2,0),(st(30)-.1,0),(st(30)+.2,.8),(D,.8)])
wind=bp(g.standard_normal(N),350,1100)*(.6+.4*np.sin(2*np.pi*.15*t))*env([(0,0),(st(17)-.3,0),(st(17)+.5,1),(st(21),.8),(st(21)+.2,0),(st(30),0),(st(30)+.3,1),(D,1)])
def boom(f=46,d=1.5):u=U(d);return np.sin(2*np.pi*(f*u+1-np.exp(-u*18)))*np.exp(-u*4)
def whoosh(d,lo=300,hi=1800):u=U(d);return bp(g.standard_normal(len(u)),lo,hi)*np.sin(np.pi*u/d)**3
def plop(f=520):u=U(.22);return np.sin(2*np.pi*(f*u+1500*u*u))*np.exp(-u*22)
def spl(d=.6):u=U(d);return bp(g.standard_normal(len(u)),700,5000)*np.exp(-u*9)*np.clip(u/.006,0,1)
def pop(f=420):u=U(.11);return np.sin(2*np.pi*(f*u+1100*u*u))*np.exp(-u*32)
def buzz():u=U(.32);return (np.sign(np.sin(2*np.pi*165*u))*.4+np.sin(2*np.pi*165*u))*np.clip(u/.01,0,1)*np.clip((.32-u)/.03,0,1)
def crack():
    u=U(.5);a=np.zeros(len(u))
    for s in (0,.05,.13,.2):i=int(s*R);m=len(u)-i;a[i:]+=bp(g.standard_normal(m),1800,7000)*np.exp(-U(.5)[:m]*60)
    return a
def croak():u=U(.42);return bp(np.sign(np.sin(2*np.pi*(95-40*u)*u))*(.7+.3*g.standard_normal(len(u))),250,1500)*np.sin(np.pi*u/.42)**.6
fx=np.zeros(N)
def drop(s,v=1):put(fx,plop(),s,.5*v);put(fx,spl(),s+.02,.45*v)
put(fx,boom(),.02,.5);drop(st(0,'fed')+.42);put(fx,pop(300),st(0,'fed')+1.37,.3);put(fx,whoosh(1.1,120,800),st(1)+.1,.4)
drop(st(2,'dropped')+.35);put(fx,whoosh(.9,150,900),st(2,'so'),.3);put(fx,croak(),st(3,'nothing')+.05,.16);put(fx,boom(40),st(3,'nothing'),.5)
put(fx,whoosh(.4),st(5)-.1,.3);put(fx,whoosh(.4),st(5)+.35,.3);drop(st(5,'two')+.3);drop(st(5,'two')+.54,.8);drop(st(6,'forgot'),.7);drop(st(6,'forgot')+.92,.9)
put(fx,boom(42),st(8,'teaching'),.9);put(fx,boom(38),st(10,'waiting'),.7)
drop(st(11,'brought')+.35);put(fx,croak(),st(12,'nothing'),.15);put(fx,boom(40),st(13,'looked'),.4)
for i in range(4):put(fx,whoosh(.36),st(13,'flew')-.3+i*.27,.35)
for i in range(4):put(fx,pop(250),st(16,'going')+[0,.3,.6,1.08][i],.4)
put(fx,crack(),st(17)+.6,.55);put(fx,crack(),st(17)+1.5,.6);put(fx,pop(),st(20)+.3,.3);put(fx,boom(42),st(20,'today'),.7);put(fx,boom(34,2.2),st(22),1)
for i in range(10):put(fx,pop(460 if i%2 else 380),st(24)-.02+i*.17,.22)
put(fx,pop(),st(25),.2);put(fx,pop(),st(25)+.2,.2);put(fx,pop(),st(25)+.6,.25);put(fx,boom(40),st(25,'nothing'),.5);put(fx,pop(),st(27,'wrong')-.3,.3);put(fx,boom(42),st(27,'wrong'),.6)
put(fx,buzz(),st(28,'leave')+.5,.12);put(fx,buzz(),st(28,'i')-.03,.12);put(fx,pop(520),st(28,'i')-.03,.4);put(fx,boom(36,2),st(29)+.8,.7)
for i in range(4):put(fx,whoosh(.36),st(31)+.1+i*.3,.35)
put(fx,boom(44),st(31,'back')+.1,.7);put(fx,crack(),st(31,'back')+.12,.4);put(fx,whoosh(1.7,150,1100),st(32),.5)
for i in range(4):
    h=st(33)+.2+i*.68;put(fx,boom(52,.4),h,.4);put(fx,boom(48,.4),h+.17,.28)
h=st(34,'him');put(fx,whoosh(.3,400,3000),h-.22,.7);put(fx,spl(1.0),h-.02,1.0);put(fx,boom(34,2),h,1.1);put(fx,plop(400),h+.3,.35)
fx=wet(fx,.4);box=wet(box,.7)
e=np.convolve(abs(vo),np.ones(6000)/6000,'same');k=np.clip(e/.06,0,1);duck=1-.62*k
back=duck*(bed*.075*env([(0,0),(.3,1),(D,1)])+box*.062+water*.10+wind*.085)+(1-.4*k)*fx*.55
m=vo+back;m*=np.clip((D-t)/.1,0,1)
C=10**(-1.2/20);pk=abs(resample_poly(m,4,1))[:4*N].reshape(-1,4).max(1);w=97;q=uniform_filter1d(uniform_filter1d(minimum_filter1d(np.minimum(1,C/np.maximum(pk,1e-9)),2*w+1),w),w)
sf.write('mix.wav',m*q,R,subtype='PCM_24');sel=e>.04;rms=lambda a:20*np.log10(np.sqrt((a**2).mean()))
print('len',D,'voice over the rest',round(rms(vo[sel])-rms(back[sel]),1),'dB; mean limiting on voice',round(20*np.log10(q[sel]).mean(),2),'dB')
