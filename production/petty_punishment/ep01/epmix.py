import json,numpy as np,soundfile as sf
from scipy.signal import resample_poly
SR=48000;J=json.load(open('app/ep01.json'));C=[x[0] for x in J['cap']];L=J['len'];TOT=L+2.6
S={}
for v in(1,2,3):
    x,_=sf.read(f'ref/stem{v}_1.wav');S[v]=resample_poly(x,160,147,axis=0)
def clip(v,t,l,fo=.08):
    x=S[v][int(t*SR):int((t+l)*SR)].copy();a=int(.004*SR);b=int(min(fo,l/2)*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None]**1.5;return x
# name: (video, start, length, fade) — every sound is cut from the reference videos
K=dict(boom=(2,.49,.9,.3),bigboom=(1,.45,.6,.2),blast=(2,38.92,1.1,.4),horn=(2,15.92,1.3,.4),whip=(1,16.12,.42,.08),air=(1,61.08,.36,.08),beat=(1,2.55,3.35,.4),beat3=(3,2.9,3.6,.4),tick=(1,9.55,.75,.05),hit=(1,17.68,.75,.25),bell=(1,28.79,.45,.2),ping=(1,62.14,.45,.15),pop=(1,63.55,.3,.05),squeak=(1,19.75,1.35,.15),slide=(1,26.38,.75,.2),drone=(1,30.2,2.4,.3),build=(1,52.3,2.6,.15),pops=(3,59.33,1.0,.1),slam=(3,42.44,.7,.3),tense=(2,68.3,3.2,.2),bpair=(2,79.42,.5,.1),music=(2,6.46,1.3,.3))
# (sound, time, peak dB)
E=[('boom',0,-7),('hit',C[3],-12),('air',C[5]-.12,-12),('pop',C[5]+.06,-11),('bigboom',C[7],-10),('beat',C[8]-.05,-11),('slam',C[9]+.05,-9),('whip',C[10]-.12,-13),
('tick',C[13],-13),('squeak',C[16]+.1,-15),('whip',C[18]-.12,-14),('slide',C[18]+.15,-13),('bigboom',C[18]+.70,-8),('whip',C[20]-.14,-13),('tick',C[20],-13),('ping',C[21],-10),('hit',C[22],-12),
('build',C[23]-.02,-11),('bell',C[26]+.95,-9),('air',C[27]-.12,-13),('music',C[27]+.05,-13),('bell',C[29],-10),('whip',C[30]-.12,-13),('horn',C[32]-.02,-12),
('tick',C[33],-13),('pops',C[35]-.05,-13),('pop',C[36],-12),('pop',C[37],-12),('air',C[38]-.1,-14),('pops',C[39],-13),('air',C[43]-.1,-12),('bell',C[45],-10),('slam',C[46]+.12,-7),
('blast',C[47]-.05,-11),('beat3',C[47]+.35,-14),('tick',C[51],-15),('squeak',C[52]+.1,-16),('squeak',C[54]+.1,-15),('air',C[56],-12),('air',C[57]+.4,-13),
('tick',C[58],-13),('ping',C[59],-10),('drone',C[60],-11),('bpair',C[65]-.02,-10),('pops',C[65]+.25,-12),('pops',C[66]+.3,-14),('bell',C[69],-9),('bell',C[70],-8),('blast',C[71]-.03,-8),
('tense',L-.1,-13),('pop',L+.93,-8),('boom',L+.97,-6),('bell',L+1.55,-11)]
N=int(TOT*SR);fx=np.zeros((N,2));
for n,t,g in E:
    v,s,l,f=K[n];x=clip(v,s,l,f)
    if n=='tense':x=clip(v,s,1.05,.05)
    x*=10**(g/20)/np.abs(x).max();i=max(0,int(t*SR));m=min(len(x),N-i);fx[i:i+m]+=x[:m]
# underscore: calmest continuous parts of the reference beds
def calm(v,l,a,b,no=None):
    e=(S[v]**2).mean(1);h=int(.05*SR);r=10*np.log10(e[:len(e)//h*h].reshape(-1,h).mean(1)+1e-10);best=None
    for t in np.arange(a,b-l,.25):
        w=r[int(t/.05):int((t+l)/.05)];s=np.percentile(w,99)-np.percentile(w,50)*1.0
        if no and abs(t-no)<l:continue
        if best is None or s<best[0]:best=(s,t,np.median(w))
    return best
bed=np.zeros((N,2));pos=6.5
for v,l in((3,14),(2,12),(3,14)):
    pass
A=calm(3,12,10,68);B=calm(2,12,7,56);A2=calm(3,12,10,68,A[1]);print('beds',A,B,A2)
for v,t in((3,A[1]),(2,B[1]),(3,A2[1]),(2,B[1])):
    x=clip(v,t,12,.6);f=int(.6*SR);x[:f]*=np.linspace(0,1,f)[:,None];x*=10**(-33/20)/np.sqrt((x**2).mean());i=int(pos*SR);m=min(len(x),N-i)
    if m>0:bed[i:i+m]+=x[:m]
    pos+=11.4
bed[int((L-.05)*SR):]=0
h=(C[47]-.05,C[58]-.05)
vo,_=sf.read('ep/voice.wav');vo=vo/np.sqrt((vo[np.abs(vo)>.01]**2).mean())*10**(-17/20)
env=np.convolve(np.abs(vo),np.ones(2400)/2400,'same');duck=1-.45*np.clip(env/.06,0,1);duck=np.pad(duck,(0,max(0,N-len(duck))),constant_values=1)[:N,None]
o=(fx*duck+bed)*1.0;o[:len(vo)]+=vo[:,None];o=np.tanh(o*1.05)
sf.write('ep/mix.wav',o,SR);print('peak',np.abs(o).max(),'len',len(o)/SR, 'fx/vo dB',20*np.log10(np.sqrt((fx*duck)[:len(vo)].std()**2)/vo.std()))
