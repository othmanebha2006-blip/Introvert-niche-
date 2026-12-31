# audio.py SCRATCH : music and effects for the three samples, everything made here from plain waves. The voice is a temporary computer voice
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
D=sys.argv[1];SR=48000;rg=np.random.default_rng(3);T=lambda d:np.arange(int(d*SR))/SR;N=lambda d:rg.standard_normal(int(d*SR))
F=lambda x,f,k:sosfilt(butter(2,f,k,fs=SR,output='sos'),x);hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=.5):t=T(d);return sum(np.sin(2*np.pi*hz(m)*k*t)*np.exp(-t*(6+4*k))/k**1.3 for k in range(1,7))*np.minimum(1,t*400)
def tuba(m,d=.3):t=T(d);return F(np.sign(np.sin(2*np.pi*hz(m)*t))*np.minimum(1,t*80)*np.exp(-t*6),420,'low')
def sq(m,d=.12,du=.25,v=5):t=T(d);return (((hz(m)*t)%1<du)*2.-1)*np.exp(-t*v)*np.minimum(1,(d-t)*200)
def tri(m,d=.2):t=T(d);return (2*abs(2*((hz(m)*t)%1)-1)-1)*np.minimum(1,(d-t)*100)
def noise(d,f,k,e):return F(N(d),f,k)*np.exp(-T(d)*e)
def sweep(a,b,d):t=T(d);return np.sin(2*np.pi*np.cumsum(np.geomspace(a,b,len(t)))/SR)*np.sin(np.pi*t/d)**.5
flip=lambda:noise(.09,[1500,7000],'band',38)*1.1
thud=lambda f=60,d=.3:np.sin(2*np.pi*f*T(d)*(1+.6*np.exp(-T(d)*30)))*np.exp(-T(d)*11)
clap=lambda:noise(.12,[900,3800],'band',34);whoosh=lambda d=.35:F(N(d),[300,2600],'band')*np.sin(np.pi*T(d)/d)**2
def cheer(d):n=F(N(d),[500,2600],'band');t=T(d);return n*(.7+.3*np.sin(2*np.pi*5*t))*np.minimum(1,t*6)*np.minimum(1,(d-t)*4)
class Mx:
    def __init__(s,k,L):s.n=int(L*SR);s.L=L;s.m=np.zeros(s.n);s.f=np.zeros(s.n);v,r=sf.read(f'{D}/cel/v/{k}.wav');v=resample_poly(v,SR,r);s.v=np.zeros(s.n);s.v[:len(v)]=v[:s.n];s.v/=abs(s.v).max();s.k=k;s.t=[x[0] for x in json.load(open(f'{D}/cel/v/{k}.json'))]
    def put(s,b,t,x,g):i=int(t*SR);j=min(s.n,i+len(x));j>i>=0 and b.__setitem__(slice(i,j),b[i:j]+x[:j-i]*g)
    def save(s):
        r=lambda x:np.sqrt(np.mean(x[abs(x)>1e-4]**2)+1e-12);on=np.convolve(abs(s.v),np.ones(4800)/4800,'same')>.02;duck=1-.35*np.convolve(on,np.ones(4800)/4800,'same')
        m=s.m*duck*(r(s.v)*10**(-9.5/20)/r(s.m));x=s.v+m+s.f;x[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR));x=np.tanh(x*.9/abs(x).max()*1.25)*.8;sf.write(f'{D}/cel/{s.k}_mix.wav',np.stack([x,x],1),SR);print(s.k,round(s.L,2),'music vs voice dB',round(20*np.log10(r(m)/r(s.v)),1))
# --- A paper: plucked strings, pages, scissors
a=Mx('a',9.22);A=a.t;b=60/126
for i in range(int(9.2/b*2)):
    t=i*b/2;c=[[60,64,67],[57,60,64],[65,69,72],[67,71,74]][int(t/b/4)%4]
    a.put(a.m,t,pluck(c[[0,2,1,2][i%4]]+(12 if i%8==7 else 0)),.5);i%4==0 and a.put(a.m,t,pluck(c[0]-24,.6),.7);i%4==2 and a.put(a.m,t,clap(),.25)
for i in range(int(A[3]*12)):
    t=i/12
    if i%2==0:a.put(a.f,t,flip(),.16)
for i in(1,2,3):a.put(a.f,A[i]+.02,flip(),.5);a.put(a.f,A[i]+.08,thud(90,.2),.5)
a.put(a.f,A[3],thud(52,.6),.7)
for i,m in enumerate((72,76,79,84)):a.put(a.f,A[3]+i*.06,pluck(m,.8),.16)
a.put(a.f,A[4]-.05,whoosh(),.3);a.put(a.f,A[5]+.15,sweep(300,1100,.4),.14);a.put(a.f,A[6]+.05,sweep(500,1900,1.4),.10);a.put(a.f,A[6]+.35,whoosh(.25),.35)
for i in range(7):a.put(a.f,A[6]+.65+i*.17,noise(.1,[700,2500],'band',25),.22)
a.save()
# --- B puppets: tuba and claps like a puppet show
a=Mx('b',9.58);A=a.t;b=60/132
for i in range(int(9.5/b)):
    r=[43,43,48,50][(i//4)%4];a.put(a.m,i*b,tuba(r-(5 if i%2 else 0)),1.0);a.put(a.m,(i+.5)*b,clap(),.45)
    for q in(4,7,12):a.put(a.m,(i+.5)*b,pluck(r+12+q,.25),.22)
    if i%8>4:a.put(a.m,(i+.25)*b,pluck(r+36,.3),.25)
for i in(1,2,3):a.put(a.f,A[i]-.3,whoosh(.5),.5);a.put(a.f,A[i]+.05,noise(.25,[300,900],'band',9)*np.sin(2*np.pi*23*T(.25)),.35)
a.put(a.f,A[3],thud(55,.6),.8);a.put(a.f,A[3]+.02,cheer(1.2),.10)
for i,m in enumerate((67,71,74,79)):a.put(a.f,A[3]+i*.07,pluck(m,.8),.16)
for i in range(3):a.put(a.f,A[5]+.02+i*.13,thud(120,.12),.4)
a.put(a.f,A[5]+.6,thud(150,.15),.6);a.put(a.f,A[5]+.6,pluck(91,.4),.08)
for i in range(70):a.put(a.f,A[6]+.55+2.0*(i/70)**1.1+rg.uniform(0,.04),thud(rg.uniform(110,240),.09),rg.uniform(.12,.3))
a.put(a.f,A[6]+.7,noise(1.9,[80,500],'band',.6),.16);a.save()
# --- C pixel game: square waves
a=Mx('c',9.55);A=a.t;b=60/138
for i in range(int(9.5/b*4)):
    t=i*b/4;c=[[62,66,69,74],[59,62,66,71],[55,59,62,67],[57,61,64,69]][int(t/b/4)%4];a.put(a.m,t,sq(c[[0,1,2,3,2,1,2,1][i%8]]+12,.09),.22);i%2==0 and a.put(a.m,t,tri(c[0]-24+(12 if i%4==2 else 0),.16),.6)
    i%8==4 and a.put(a.m,t,noise(.09,3000,'high',40),.35)
for s,e in((.05,.8),(A[1],A[1]+.35),(A[2],A[2]+.35),(A[3],A[3]+.4),(A[4],A[4]+.6),(A[5],A[5]+.4),(A[6],A[6]+.7)):
    for t in np.arange(s,e,1/17):a.put(a.f,t,sq(88,.022,.5,40),.05)
a.put(a.f,.1,noise(.9,[80,400],'band',1.5),.45)
for t in(A[1]-.15,A[1]+.45,A[2]-.12,A[2]+.42):
    for k in range(6):a.put(a.f,t+k*.03,noise(.03,[1000,5000],'band',60),.3)
for i in range(6):a.put(a.f,A[2]+.5+i*.066,thud(80,.06),.35)
for i,m in enumerate((69,74,78,81,86)):a.put(a.f,A[3]+i*.065,sq(m,.14 if i<4 else .5,.5,4),.13)
a.put(a.f,A[4]+.5,sq(83,.07,.5),.1);a.put(a.f,A[4]+.57,sq(88,.3,.5,8),.1)
for i in range(4):a.put(a.f,A[5]+i*.1,sq(76+(i%2)*4,.08,.5),.08)
a.put(a.f,A[6],cheer(2.3),.16)
for i,m in enumerate((74,78,81,86,81,86,90)):a.put(a.f,A[6]+.15+i*b/2,sq(m,.2,.5,6),.10)
a.save()
