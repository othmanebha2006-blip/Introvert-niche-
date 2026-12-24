import json,numpy as np,soundfile as sf
from scipy.signal import resample_poly
SR=48000;J=json.load(open('app/ep02.json'));C=[x[0] for x in J['cap']];L=J['len'];TOT=L+1.55
S={}
for v in(1,2,3):
    x,_=sf.read(f'ref/stem{v}_1.wav');S[v]=resample_poly(x,160,147,axis=0)
def clip(v,t,l,fo=.08):
    x=S[v][int(t*SR):int((t+l)*SR)].copy();a=int(.004*SR);b=int(min(fo,l/2)*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None]**1.5;return x
# name: (video, start, length, fade) — every sound is cut from the reference videos
K=dict(boom=(2,.49,.9,.3),bigboom=(1,.45,.6,.2),blast=(2,38.92,1.1,.4),horn=(2,15.92,1.3,.4),whip=(1,16.12,.42,.08),air=(1,61.08,.36,.08),beat=(1,2.55,3.35,.4),beat3=(3,2.9,3.6,.4),tick=(1,9.55,.75,.05),hit=(1,17.68,.75,.25),bell=(1,28.79,.45,.2),ping=(1,62.14,.45,.15),pop=(1,63.55,.3,.05),squeak=(1,19.75,1.35,.15),slide=(1,26.38,.75,.2),drone=(1,30.2,2.4,.3),build=(1,52.3,2.6,.15),pops=(3,59.33,1.0,.1),slam=(3,42.44,.7,.3),tense=(2,68.3,3.2,.2),bpair=(2,79.42,.5,.1),music=(2,6.46,1.3,.3))
# (sound, time, peak dB)
Z=J['shot'];at=lambda n,k=0:C[Z[n]+k]-.05
K['clk']=(1,29.25,.40,.2);K['thud']=(1,1.06,.45,.2);K['tk']=(1,9.55,.2,.05)
E=[('air',.0,-16),('ping',at('dog',1),-14),('blast',.99,-8),('pops',1.05,-12),('hit',1.42,-13),
('whip',at('guy')-.10,-14),('pop',at('guy')+.42,-10),('bigboom',at('guy')+.36,-13),
('whip',at('rack')-.12,-12),('slam',at('rack',1)+.05,-8),
('thud',at('hands')+.42,-10),('hit',at('feet')+.42,-11),('slide',at('turn')+.05,-15),('clk',at('turn')+.5,-9),('clk',at('turn',3)+.0,-7),
('tick',at('m1'),-13),('slam',at('crack')+.03,-6),('bell',at('crack',2),-13),
('tick',at('m10'),-13),('clk',at('m10',1)+.32,-6),('squeak',at('m10',1)+.36,-15),('boom',at('m10',3),-11),
('whip',at('muscle')-.12,-13),('squeak',at('muscle')+.35,-15),('bpair',at('muscle')+.95,-14),('hit',at('muscle',3),-10),
('tk',at('switch')+.45,-10),('pop',at('switch')+.72,-11),('tk',at('switch')+1.12,-10),('pop',at('switch')+1.39,-11),('tk',at('switch',2)+.42,-10),('pop',at('switch',2)+.69,-8),
('whip',at('fight')-.12,-13),('squeak',at('fight')+.2,-14),('drone',at('rope')-.1,-14),('music',at('rope',1),-15),
('tick',at('h2'),-13),('air',at('h2')+.6,-13),('pops',at('numb')+.2,-14),('build',at('goat')-.05,-13),('horn',at('goat',2)-.05,-9),
('tick',at('h4'),-13),('clk',at('h4')+.75,-7),('slide',at('h4')+.78,-14),('ping',at('h4',2),-11),('bell',at('six',3),-11),
('whip',at('astro')-.12,-13),('music',at('astro')+.1,-13),('slide',at('astro',1),-16),('hit',at('ache',2),-10),
('whip',at('worst')-.12,-13),('drone',at('worst')-.1,-10),('clk',at('click')+.32,-4),('thud',at('click')+.33,-9),('clk',at('locked')+.28,-6),('boom',at('locked',3),-9),('hit',at('locked',4),-11),
('whip',at('king')-.12,-13),('horn',at('king'),-13),('beat3',at('king')+.75,-14),('blast',at('king',4),-12),('slam',at('allow')+.70,-6),('air',at('mach')-.08,-14),('slam',at('mach')+.40,-8),
('air',at('sign')-.08,-14),('pop',at('sign',2)-.1,-10),('squeak',at('sign',3)+.1,-19),
('whip',at('h9')-.12,-13),('tick',at('h9'),-13),('squeak',at('h9')+.1,-16),('thud',at('h9',1)+.55,-9),('ping',at('over'),-12),
('boom',at('change'),-9),('air',at('change')+.55,-14),('pop',at('change')+1.38,-10),('clk',at('tell')+.05,-3),('blast',at('tell')+.30,-10),
('tense',at('one')+.1,-13),('drone',at('one')+.6,-14),('boom',at('one',4),-6),('tk',at('what'),-10),('slide',at('what',1),-14),('bpair',at('what',2),-12),
('whip',at('A')-.12,-12),('horn',at('A')+.05,-10),('air',at('B')-.10,-13),('slam',at('B')+.12,-8),('hit',L+.02,-9),('ping',L+.18,-10),('bell',L+.75,-11)]
N=int(TOT*SR);fx=np.zeros((N,2));
for n,t,g in E:
    v,s,l,f=K[n];x=clip(v,s,l,f)
    if n=='tense':x=clip(v,s,1.9,.2)
    x*=10**(g/20)/np.abs(x).max();i=max(0,int(t*SR));m=min(len(x),N-i);fx[i:i+m]+=x[:m]
# underscore: calmest continuous parts of the reference beds
def calm(v,l,a,b,no=None):
    e=(S[v]**2).mean(1);h=int(.05*SR);r=10*np.log10(e[:len(e)//h*h].reshape(-1,h).mean(1)+1e-10);best=None
    for t in np.arange(a,b-l,.25):
        w=r[int(t/.05):int((t+l)/.05)];s=np.percentile(w,99)-np.percentile(w,50)*1.0
        if no and abs(t-no)<l:continue
        if best is None or s<best[0]:best=(s,t,np.median(w))
    return best
bed=np.zeros((N,2));pos=J['music'][0][1]
for v,l in((3,14),(2,12),(3,14)):
    pass
A=calm(3,12,10,68);B=calm(2,12,7,56);A2=calm(3,12,10,68,A[1]);print('beds',A,B,A2)
for v,t in((3,A[1]),(2,B[1]),(3,A2[1]),(2,B[1]),(3,A[1]),(2,B[1])):
    x=clip(v,t,12,.6);f=int(.6*SR);x[:f]*=np.linspace(0,1,f)[:,None];x*=10**(-33/20)/np.sqrt((x**2).mean());i=int(pos*SR);m=min(len(x),N-i)
    if m>0:bed[i:i+m]+=x[:m]
    pos+=11.4
# reference dance music: 12 beats (0.39 s each) from video 3, looped on the beat
P=.39;src=S[3];o0=int(2.927*SR);LB=int(round(12*P*SR));xf=int(.012*SR)
loop=src[o0-xf:o0+LB].copy();loop/=np.sqrt((loop**2).mean())
mus=np.zeros((N,2));gate=np.ones(N)
for a,b in J['music']:
    i=int(a*SR);n=int((b-a)*SR);seg=np.zeros((n+LB+xf,2));q=0
    while q<n:
        z=loop.copy();z[:xf]*=np.linspace(0,1,xf)[:,None];z[-xf:]*=np.linspace(1,0,xf)[:,None];seg[q:q+len(z)]+=z;q+=LB
    seg=seg[xf:n+xf];k=int(.03*SR);seg[-k:]*=np.linspace(1,0,k)[:,None];mus[i:i+n]+=seg;gate[i:i+n]=0
t=np.arange(N)/SR;lv=np.full(N,10**(-20.5/20));lv[(t>=7.62)&(t<8.08)]=10**(-17/20)
sm=np.ones(960)/960;lv=np.convolve(lv,sm,'same');mus*=lv[:,None]
g2=np.ones(9600)/9600;bed*=np.convolve(gate,g2,'same')[:,None]
fz=int(1.2*SR);bed[-fz:]*=np.linspace(1,0,fz)[:,None]
h=(0,0)
from scipy.signal import butter,sosfiltfilt
vo,_=sf.read('ep2/v_clear.wav');vo=vo[:int(L*SR)];vo=vo/np.sqrt((vo[np.abs(vo)>.01]**2).mean())*10**(-16/20)
ev=np.convolve(np.abs(vo),np.ones(1440)/1440,'same');ev=np.pad(ev,(0,N-len(ev)));on=(ev>.02).astype(float)
# hold 0.25 s so the music does not pump between words, then smooth
H=int(.25*SR);cs=np.cumsum(np.r_[0,on]);on=((cs[np.minimum(np.arange(N)+int(.06*SR),N)]-cs[np.maximum(np.arange(N)-H,0)])>0).astype(float)
w_=np.hanning(int(.12*SR));w_/=w_.sum();from scipy.signal import fftconvolve;on=np.clip(fftconvolve(on,w_,'same'),0,1)[:,None]
sos=butter(2,[900,6500],'band',fs=SR,output='sos')
def under(x,db,cut):  # duck by db and carve out the speech range while the voice talks
    m=sosfiltfilt(sos,x,axis=0);return (x-m*(1-10**(-cut/20))*on)*10**(-db*on/20)
mu,fu,bu=under(mus,6,10),under(fx,5,5),under(bed,6,8)
back=mu+fu+bu;V=np.zeros((N,2));V[:len(vo)]=vo[:,None]
o=V+back;sf.write('ep2/pre.wav',o.astype(np.float32),SR,subtype='FLOAT')
def bd(x,a,b):
    y=sosfiltfilt(butter(3,[a,b],'band',fs=SR,output='sos'),x);q=(np.arange(N)>2.5*SR)&(np.arange(N)<11.6*SR)&(on[:,0]>.9);return 10*np.log10((y[q]**2).mean())
for a,b in((300,1000),(1000,2500),(2500,5000),(5000,9000)):print(a,b,'voice over the rest dB',round(bd(V[:,0],a,b)-bd(back.mean(1),a,b),1))
