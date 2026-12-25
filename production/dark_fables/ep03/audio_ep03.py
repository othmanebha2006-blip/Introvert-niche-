# ep03/mix.wav: the (louder, otherwise untouched) voice plus a synthesised bed and effects ducked under it
import numpy as np,soundfile as sf,json,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=48000;J=json.load(open('words.json'));L=J['lines'];D=round(J['dur']+.45,2);N=int(R*D);t=np.arange(N)/R;g=np.random.default_rng(12)
def st(l,w=None):return L[l][0][1] if w is None else next(a[1] for a in L[l] if a[0].lower().strip('.,?!')==w)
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
box*=env([(0,1),(st(21),1),(st(22),0),(st(24)-.1,0),(st(24)+1,.8),(st(30),.8),(st(31),.5),(st(37,'ask')-.3,.5),(st(37,'ask'),0),(D,0)])
night=bp(g.standard_normal(N),3800,5200)*(np.sin(2*np.pi*11*t)>.2)*(np.sin(2*np.pi*.55*t)>-.1)*env([(0,1),(st(14)-.2,1),(st(14)+.3,0),(D,0)]);night=lp(night,6500)
wind=bp(g.standard_normal(N),300,1000)*(.6+.4*np.sin(2*np.pi*.17*t))*env([(0,.15),(st(14)-.1,.15),(st(14)+.4,.8),(st(21),.7),(st(22),0),(st(31)-.1,0),(st(31)+.4,1),(st(37,'ask')-.05,1),(st(37,'ask'),.25),(D,.1)])
def boom(f=46,d=1.5):u=U(d);return np.sin(2*np.pi*(f*u+1-np.exp(-u*18)))*np.exp(-u*4)
def whoosh(d,lo=300,hi=1800):u=U(d);return bp(g.standard_normal(len(u)),lo,hi)*np.sin(np.pi*u/d)**3
def plop(f=520):u=U(.22);return np.sin(2*np.pi*(f*u+1500*u*u))*np.exp(-u*22)
def spl(d=.6):u=U(d);return bp(g.standard_normal(len(u)),700,5000)*np.exp(-u*9)*np.clip(u/.006,0,1)
def pop(f=420):u=U(.11);return np.sin(2*np.pi*(f*u+1100*u*u))*np.exp(-u*32)
def hiss(d=.55):u=U(d);return bp(g.standard_normal(len(u)),3500,8500)*np.sin(np.pi*u/d)**1.5*(.75+.25*np.sin(2*np.pi*27*u))
def rust(d=.3):u=U(d);return bp(g.standard_normal(len(u)),900,3800)*np.sin(np.pi*u/d)**2
def chirp(f=2300):
    a=np.zeros(int(R*.42))
    for k,s in enumerate((0,.1,.21)):
        u=U(.085);b=np.sin(2*np.pi*((f+k*160)*u+2600*u*u))*np.sin(np.pi*u/.085)**1.5;i=int(s*R);a[i:i+len(b)]+=b
    return a
def flap():u=U(.15);return bp(g.standard_normal(len(u)),180,1300)*np.sin(np.pi*u/.15)**2
fx=np.zeros(N)
A=lambda f,s,v:put(fx,f,s,v)
A(boom(),.02,.5);A(hiss(),.25,.16);A(pop(),st(0,'one')-.1,.3);A(chirp(),2.55,.08)
for i in range(3):A(flap(),st(2)-.05+i*.16,.4)
A(rust(),st(3,'to'),.35);A(rust(),st(4)+.05,.25);A(whoosh(.7,200,900),st(5)-.1,.35);A(pop(),st(5,'two')-.2,.3)
A(rust(),st(6,'one')-.15,.4);A(rust(),st(6,'more')-.15,.4)
A(boom(42),st(7,"wasn't"),.8);A(hiss(.5),st(8)-.5,.2)
A(whoosh(.3,300,2500),st(8,'catch')-.15,.5)
for i in range(9):A(flap(),st(8,'catch')-.1+i*.24,.32)
A(boom(38),st(9),.6);A(hiss(.6),st(10,'little')-.05,.16);A(rust(.5),st(10,'more'),.3)
A(chirp(2500),st(11,'yes')+.4,.07);A(rust(),st(11,'yes'),.35);A(rust(),st(12,'yes'),.35);A(hiss(.5),st(12,'already')+.1,.14);A(boom(44),st(12,'already')+.2,.4)
A(whoosh(.28,300,2800),st(13,"didn't")-.18,.6);A(rust(.22),st(13,"didn't")+.05,.7);A(boom(44),st(13,"didn't")+.05,.7);A(chirp(3000),st(13,"didn't")+.12,.09)
for i in range(10):A(flap(),st(14)+i*.21,.2)
for i in range(3):A(chirp([2100,2600,2350][i]),st(15)-.02+i*.42,.07)
for i in range(6):A(flap(),st(16)+i*.2,.35)
A(hiss(.6),st(17,'whispered')-.05,.14);A(whoosh(1.6,120,600),st(17)+.3,.35);A(pop(),st(18),.25);A(boom(40),st(19,'now'),.8)
for i in range(6):A(flap(),st(20)+i*.24,.16)
A(rust(.4),st(21,'gave'),.35);A(boom(42),st(21,'one')+.2,.4);A(boom(34,2.2),st(23,'footinthedoor'),1);A(hiss(.6),st(23,'technique')+.15,.16)
A(boom(40),st(24,'like'),.45);A(pop(),st(25)+.1,.25);A(pop(520),st(25,'favor'),.25);A(rust(.35),st(26,'weekend')+.25,.7);A(rust(.35),st(27,'money')+.2,.55)
for q in (st(28),st(28,'only')-.1,st(28,'little')-.05):A(pop(380),q+.4,.28)
A(pop(560),st(29,'no')-.05,.4);A(boom(42),st(30,'selfish'),.7);A(hiss(.6),st(30,'selfish')-.1,.2)
A(pop(560),st(32,'no')-.05,.35)
for i in range(3):A(flap(),st(33,'opened')+i*.13,.35)
A(whoosh(.5,150,900),st(34)-.1,.4)
for i in range(5):A(flap(),st(34)+.4+i*.14,.18)
A(boom(36,2),st(34,'nothing'),.7);A(hiss(.6),st(35,'smiled')+.35,.2)
for i in range(3):
    h=st(37)+.1+i*.68;A(boom(52,.4),h,.4);A(boom(48,.4),h+.17,.28)
h=st(37,'ask');A(whoosh(1.4,120,700),h-1.4,.6);A(boom(34,2),h,1.1)
fx=wet(fx,.4);box=wet(box,.7)
e=np.convolve(abs(vo),np.ones(6000)/6000,'same');k=np.clip(e/.06,0,1);duck=1-.62*k
back=duck*(bed*.075*env([(0,0),(.3,1),(D,1)])+box*.062+night*.012+wind*.085)+(1-.4*k)*fx*.55
m=vo+back;m*=np.clip((D-t)/.1,0,1)
C=10**(-1.2/20);pk=abs(resample_poly(m,4,1))[:4*N].reshape(-1,4).max(1);w=97;q=uniform_filter1d(uniform_filter1d(minimum_filter1d(np.minimum(1,C/np.maximum(pk,1e-9)),2*w+1),w),w)
sf.write('mix.wav',m*q,R,subtype='PCM_24');sel=e>.04;rms=lambda a:20*np.log10(np.sqrt((a**2).mean()))
print('len',D,'voice over the rest',round(rms(vo[sel])-rms(back[sel]),1),'dB; mean limiting on voice',round(20*np.log10(q[sel]).mean(),2),'dB')
