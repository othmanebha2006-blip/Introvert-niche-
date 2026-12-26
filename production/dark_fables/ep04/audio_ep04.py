# ep04/mix.wav: the (louder, otherwise untouched) voice plus a synthesised bed and effects ducked under it
import numpy as np,soundfile as sf,json,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=48000;J=json.load(open('words.json'));L=J['lines'];D=round(J['dur']+.45,2);N=int(R*D);t=np.arange(N)/R;g=np.random.default_rng(14)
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
def creak(d=.7,f=300):
    u=U(d);w=f*(1+.35*np.sin(np.pi*u/d)+.05*np.sin(2*np.pi*7*u));return bp(np.sign(np.sin(2*np.pi*np.cumsum(w)/R))*(.5+.5*np.sin(2*np.pi*31*u))+.3*g.standard_normal(len(u)),500,2600)*np.sin(np.pi*u/d)**1.2
def clink(f=2100,d=.7):u=U(d);return sum(np.sin(2*np.pi*f*q*u)*np.exp(-u*(6+4*i)) for i,q in enumerate((1,1.51,2.32)))/2.5
def squeak(f=2900):u=U(.12);return np.sin(2*np.pi*(f*u+2600*u*u))*np.sin(np.pi*u/.12)**1.5
def tap(f=900):u=U(.05);return bp(g.standard_normal(len(u)),f*.7,f*2.4)*np.exp(-u*70)
def purr(d=1.2):u=U(d);return lp(g.standard_normal(len(u)),420)*(np.sin(2*np.pi*24*u)>0)*np.sin(np.pi*u/d)
E4=st(29,'locked')
box*=env([(0,1),(st(18),1),(st(19),0),(st(20)-.1,0),(st(20)+1,.8),(st(25),.8),(st(26),.5),(E4-.3,.5),(E4,0),(D,0)])
night=bp(g.standard_normal(N),3800,5200)*(np.sin(2*np.pi*11*t)>.2)*(np.sin(2*np.pi*.55*t)>-.1)*env([(0,1),(st(18)-.2,1),(st(18)+.3,0),(D,0)]);night=lp(night,6500)
wind=bp(g.standard_normal(N),300,1000)*(.6+.4*np.sin(2*np.pi*.17*t))*env([(0,.15),(st(11)-.2,.15),(st(11)+.4,.6),(st(12),.2),(st(26)-.2,.1),(st(26)+.3,1),(st(28)-.2,1),(st(28)+.2,.15),(E4,.1),(D,.05)])
fx=np.zeros(N)
A=lambda f,s,v:put(fx,f,s,v)
def run(a,b,k,v=.3):
    for i in range(int((b-a)*k)):A(tap(850+120*(i%2)),a+i/k,v)
A(boom(),.02,.5);A(purr(1.3),.2,.5);A(squeak(),.45,.08);A(tap(500),st(0,'cage')+.05,.6)
A(creak(.6),st(1,'open')-.25,.5);A(clink(),st(1,'open')+.1,.22)
run(st(2,'she')-.05,st(3,'caught')-.1,9);A(whoosh(.3,300,2500),st(3,'caught')-.25,.5);A(boom(44),st(3,'caught'),.8);A(squeak(3100),st(3,'caught')+.08,.1)
for i in range(4):A(tap(300),st(3,'and')+.1+i*.35,.45)
run(st(4,'she')-.05,st(5,'caught')-.1,14,.33);A(whoosh(.3,300,2500),st(5,'caught')-.25,.55);A(boom(42),st(5,'caught'),.85);A(squeak(3300),st(5,'caught')+.08,.1);A(rust(.4),st(5,'step')+.15,.35)
A(creak(.8,250),st(6,'looked')-.2,.3);A(purr(1.4),st(7)-.05,.6);A(boom(38),st(7,"wasn't"),.7)
A(clink(1500,.4),st(8,'locked')-.05,.4);A(tap(1500),st(8,'locked')+.02,.8)
for i in range(4):A(clink(1900+90*(i%2),.25),st(8,'cage')+i*.24,.1)
A(creak(.6),st(9)-.05,.35);A(boom(34,2),st(9,'herself')-.1,.9)
for i in range(6):A(tap(280),st(10)+i*.4,.42*(1-i*.12))
A(whoosh(1.6,120,600),st(11)-.1,.3);A(creak(.9,230),st(11,'never'),.25)
run(st(12),st(13)-.15,7,.22);A(creak(.4,340),st(13)+.2,.18);A(pop(),st(14,'walk'),.2);run(st(14)-.05,st(14,'walk')+.1,8,.2)
A(rust(.3),st(15,'shook'),.25);A(boom(40),st(17,'tried'),.6);A(plop(900),st(17,'tried')+.75,.2)
A(boom(34,2.2),st(19),1);A(purr(1.2),st(19,'helplessness'),.4)
A(pop(),st(20,"can't")-.05,.35);A(boom(44),st(20,"can't"),.5);A(pop(460),st(21,'again')-.15,.35);A(boom(44),st(21,'again'),.4)
for i in range(5):A(pop(380+35*i),st(22)+.05+i*.2,.3)
A(whoosh(.5,150,900),st(23)-.05,.35);A(whoosh(.8,150,900),st(24,'nobody')-.1,.3);A(pop(420),st(25)+.3,.3);A(clink(1100,.8),st(25,'yourself')-.1,.25);A(boom(36,2),st(25,'yourself'),.8)
A(tap(1200),st(27,'out'),.35)
for i in range(4):A(chirp([2300,2700,2450,2800][i]),st(28)-.05+i*.55,.055)
run(st(28)+.1,st(28,'spring')+.2,7,.18);A(boom(40),st(28,'one')+.1,.5)
A(creak(.9,260),st(29)-.05,.4);A(clink(900,1.2),E4,.35);A(boom(34,2),E4,1.1)
fx=wet(fx,.4);box=wet(box,.7)
e=np.convolve(abs(vo),np.ones(6000)/6000,'same');k=np.clip(e/.06,0,1);duck=1-.62*k
back=duck*(bed*.075*env([(0,0),(.3,1),(D,1)])+box*.062+night*.012+wind*.085)+(1-.4*k)*fx*.55
m=vo+back;m*=np.clip((D-t)/.1,0,1)
C=10**(-1.2/20);pk=abs(resample_poly(m,4,1))[:4*N].reshape(-1,4).max(1);w=97;q=uniform_filter1d(uniform_filter1d(minimum_filter1d(np.minimum(1,C/np.maximum(pk,1e-9)),2*w+1),w),w)
sf.write('mix.wav',m*q,R,subtype='PCM_24');sel=e>.04;rms=lambda a:20*np.log10(np.sqrt((a**2).mean()))
print('len',D,'voice over the rest',round(rms(vo[sel])-rms(back[sel]),1),'dB; mean limiting on voice',round(20*np.log10(q[sel]).mean(),2),'dB')
