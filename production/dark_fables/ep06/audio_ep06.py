# ep06/mix.wav: the (louder, otherwise untouched) voice plus a synthesised bed and effects ducked under it
import numpy as np,soundfile as sf,json,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import minimum_filter1d,uniform_filter1d
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=48000;J=json.load(open('words.json'));L=J['lines'];D=round(J['dur']+.45,2);N=int(R*D);t=np.arange(N)/R;g=np.random.default_rng(16)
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
def crack(d=.5):
    u=U(d);a=bp(g.standard_normal(len(u)),1200,7000)*np.exp(-u*30)
    for q in (.05,.09,.16,.22):
        i=int(q*R);a[i:]+=bp(g.standard_normal(len(u)-i),1800,8000)*np.exp(-u[:len(u)-i]*60)*.6
    return a
def snap():
    a=crack(.6);u=U(.6);return 1.2*a+np.sin(2*np.pi*(90*u+3*(1-np.exp(-u*30))))*np.exp(-u*12)
def bleat(f=520,d=.42):u=U(d);return bp(np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.05*np.sin(2*np.pi*17*u)))/R)),500,2600)*(.6+.4*np.sin(2*np.pi*17*u))*np.sin(np.pi*u/d)**.8
def growl(d=1.2,f=62):u=U(d);return lp(np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.08*np.sin(2*np.pi*3*u)))/R))+.8*g.standard_normal(len(u)),520)*(.55+.45*np.sin(2*np.pi*27*u))*np.sin(np.pi*u/d)**.7
def roar(d=1.3):u=U(d);return bp(np.sign(np.sin(2*np.pi*np.cumsum(95*(1.2-.35*u/d))/R))+1.3*g.standard_normal(len(u)),110,1500)*(.7+.3*np.sin(2*np.pi*31*u))*np.sin(np.pi*np.clip(u/d,0,1)**.6)
def step():u=U(.09);return bp(g.standard_normal(len(u)),500,2600)*np.exp(-u*45)
E6=st(30,'him')
box*=env([(0,1),(st(10,'bear')-.3,1),(st(10,'bear'),.2),(st(13),.2),(st(14),.9),(st(22)-.3,1),(st(22)+.2,0),(st(24)-.1,0),(st(24)+1,.8),(st(27),.8),(st(28),.45),(E6-.2,.45),(E6,0),(D,0)])
night=np.zeros(N)
wind=bp(g.standard_normal(N),300,1000)*(.6+.4*np.sin(2*np.pi*.17*t))*env([(0,.45),(st(2)-.1,.45),(st(2),.12),(st(4)-.2,.12),(st(4),.4),(st(7)-.1,.4),(st(7)+.3,1),(st(8)-.1,.9),(st(8)+.1,.4),(st(17),.4),(st(18),.7),(st(22)-.2,.6),(st(22)+.1,0),(st(27)-.1,0),(st(27)+.2,.7),(E6-.05,.9),(E6,.15),(D,.05)])
fx=np.zeros(N)
A=lambda f,s,v:put(fx,f,s,v)
def walk(a,b,k,v=.3):
    for i in range(int((b-a)*k)):A(step(),a+i/k,v)
A(boom(),.02,.5);A(growl(1.2),.1,.22);A(bleat(),.75,.05)
for i in range(3):A(pop(400+60*i),st(0,'saved')+.03+i*.28,.3);A(pop(400+60*i),st(19,'everything')-.12+i*.25,.22)
A(pop(360),st(1,'thank')-.1,.25)
A(spl(.9),st(2)-.05,.5);A(boom(42),st(2,'under'),.5)
for i in range(6):A(plop(300+40*(i%3)),st(2)+.4+i*.32,.12)
for h in (st(3,'broke'),st(3,'horns')):A(whoosh(.3,250,1500),h-.3,.35);A(crack(),h,.55);A(boom(58,.6),h,.55)
A(whoosh(.3,250,1500),st(3,'cracked')-.75,.35);A(crack(),st(3,'cracked')-.45,.6);A(boom(55,.7),st(3,'cracked')-.45,.6);A(crack(.7),st(3,'cracked')-.05,.75);A(clink(1500,.6),st(3,'cracked'),.2)
A(spl(.7),st(4)-.05,.4);A(bleat(560),st(4)+.05,.045);A(pop(360),st(5,'said')-.1,.3)
A(growl(1,48),st(6)+.4,.25);A(boom(40),st(6,'sick'),.4)
walk(st(7),st(7,'cure')+.1,6,.32);A(clink(1700,1.1),st(7,'cure')+.05,.22);walk(st(7,'and')+.05,st(8)-.2,3.2,.4)
A(rust(.3),st(8)+.1,.25);A(pop(340),st(9)-.05,.3)
A(roar(1.5),st(10,'bear')-.15,.55);A(boom(36,2),st(10,'bear')-.05,1)
walk(st(11)-.05,st(12,'broke')-.15,11,.42);A(whoosh(.6,200,1500),st(12,'broke')-.6,.5);A(snap(),st(12,'broke')-.12,1);A(boom(40,2),st(12,'broke')-.12,1.1);A(roar(.9),st(12,'broke')+.05,.35);A(clink(1250,.7),st(12,'broke')+.75,.2)
walk(st(13)-.05,st(14)-.2,4,.3);A(boom(38),st(13,'nothing'),.5);A(growl(1,55),st(14,'shy')-.1,.35);A(boom(40),st(14,'shy'),.5)
A(rust(.25),st(15,'thank')-.2,.35);A(boom(44),st(15,'debt'),.45);A(whoosh(.35,300,1800),st(16)-.05,.4);A(rust(.25),st(16)+.05,.4);A(tap(700),st(16,'nothing')-.12,.5);A(pop(420),st(4)+.1,.2);A(pop(420),st(8)+.1,.2);A(rust(.2),st(14,'shy')-.1,.4);A(boom(38),st(16,'nothing'),.6)
walk(st(17),st(18)-.2,4.5,.25);A(growl(1.4,50),st(18,'showed')-.1,.6);A(boom(36,2),st(18,'teeth'),.9)
A(bleat(480,.5),st(19)-.02,.05);A(plop(900),st(19)+1.3,.16);A(boom(40),st(20,'wolf'),.6);A(growl(.9,46),st(20,'answered'),.3)
A(boom(34,2.2),st(21,'asked'),.9);A(boom(34,2.2),st(23,'savior'),1)
A(growl(1,50),st(24,'wolf')-.2,.3);A(pop(520),st(24,'you')-.1,.25);A(pop(360),st(24,'wolf')-.05,.25);A(plop(300),st(26,'less')-.05,.25)
for w in ('time','sleep','peace'):A(pop(420),st(25,w)-.3,.3);A(tap(500),st(25,w)+.45,.4)
for i in range(4):A(pop(420+30*i),st(26,'harder')-.15+i*.27,.28);A(tap(500),st(26,'harder')+.2+i*.27,.35)
walk(st(27),st(28)-.2,3,.25);A(whoosh(.4,250,1600),st(28,'turned')-.1,.35);A(rust(.3),st(28,'fight')-.1,.4);A(growl(1.2,50),st(28,'fight')-.1,.45)
A(clink(1900,1),st(29,'no')-.05,.16);A(boom(42),st(29,'no'),.4);A(whoosh(1.3,120,700),E6-1.3,.6);A(growl(1.4,48),E6-1.4,.5);A(boom(34,2),E6,1.1);A(clink(1300,1),E6+.02,.25)
fx=wet(fx,.4);box=wet(box,.7)
e=np.convolve(abs(vo),np.ones(6000)/6000,'same');k=np.clip(e/.06,0,1);duck=1-.62*k
back=duck*(bed*.075*env([(0,0),(.3,1),(D,1)])+box*.062+night*.012+wind*.085)+(1-.4*k)*fx*.42
m=vo+back;m*=np.clip((D-t)/.1,0,1)
C=10**(-1.2/20);pk=abs(resample_poly(m,4,1))[:4*N].reshape(-1,4).max(1);w=97;q=uniform_filter1d(uniform_filter1d(minimum_filter1d(np.minimum(1,C/np.maximum(pk,1e-9)),2*w+1),w),w)
sf.write('mix.wav',m*q,R,subtype='PCM_24');sel=e>.04;rms=lambda a:20*np.log10(np.sqrt((a**2).mean()))
print('len',D,'voice over the rest',round(rms(vo[sel])-rms(back[sel]),1),'dB; mean limiting on voice',round(20*np.log10(q[sel]).mean(),2),'dB')
