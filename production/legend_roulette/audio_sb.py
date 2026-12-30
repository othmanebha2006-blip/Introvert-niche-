# mix of the Soulja Boy episode. usage: audio_sb.py voice.wav spin_stem.wav out.wav   (instruments as in audio_snoop.py, effects as in audio_em.py)
import sys,os
D_=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(D_,'audio_snoop.py')).read().replace('63.1*SR','54.1*SR');em=open(os.path.join(D_,'audio_em.py')).read()
a=src.index('# --- forty cousins');b=src.index('# --- effects');c=src.index('for t in[5.6,13.88');d=src.index('# --- original beat');e=src.index('SC=[');f=src.index("mu=np.zeros(N);act")
exec(src[:a]+src[b:c]);exec(em[em.index('def crowd'):em.index('for t in(5.44')]);exec(em[em.index('def scream'):em.index('for f_,p in((620')]);exec(src[d:e])
clip=lambda t,s=.35:put(fx,whoosh(),t-.12,s)
pad=lambda ms,d,g:g*F(sum(np.sin(2*np.pi*note(m)*(1+z)*T(d)) for m in ms for z in(-.002,0,.002)),1500,'low')*np.minimum(1,T(d)/.6)*np.minimum(1,(d-T(d))/.5)
def chirp(f):return sum(np.pad(sweep(f*r,f*r*1.25,.06),(int(o*SR),int((.3-o)*SR)))[:int(.35*SR)] for o,r in((0,1),(.09,1.15),(.18,.95)))
def birds(a,b,g):
    for i,t in enumerate(np.arange(a,b,.43)):put(fx,chirp(2500+330*((i*3)%5)),t,g)
def engine(d,f0,f1,g):
    fr=np.linspace(f0,f1,int(d*SR))*(1+.03*np.sin(2*np.pi*9*T(d)));ph=2*np.pi*np.cumsum(fr)/SR;return g*F(np.tanh(2*np.sin(ph)+.8*np.sin(2*ph)+.4*np.sin(.5*ph)),1700,'low')*np.minimum(1,T(d)/.06)*np.minimum(1,(d-T(d))/.08)
def roar(d,g):return g*(F(R(d),420,'low')*1.6+F(R(d),[400,2400],'band')*.5)*np.minimum(1,T(d)/.1)*np.minimum(1,(d-T(d))/.25)
def creak(d,f0,f1):
    n=int(d*SR);p=np.cumsum(np.linspace(24,52,n)*(1+.35*np.sin(2*np.pi*3.1*T(d))))/SR;tr=np.diff(np.floor(p),prepend=0);x=np.zeros(n);x[tr>0]=1
    k=np.exp(-T(.05)*90)*np.sin(2*np.pi*np.linspace(f0,f1,int(.05*SR))*T(.05));return fftconvolve(x,k)[:n]*np.hanning(n)**.4
# --- bedroom
put(fx,sweep(300,1100,.4),5.86,.03);clip(6.62,.2);put(fx,thud(52,.7,6),6.62,.4);birds(6.7,8.0,.012)
put(fx,sweep(420,260,.16),8.96,.03);put(fx,whoosh(.45),10.95,.3);put(fx,bell(1568,.8),11.42,.07);put(fx,bell(1175,.8),11.5,.05)
put(fx,sweep(110,420,.7)*np.linspace(0,1,int(.7*SR)),13.35,.08);put(fx,thud(56,.5,7),14.02,.5)
# --- school
clip(14.58)
for k in range(8):put(fx,thud(120,.07,40),14.62+k*.125,.16)
for k in range(9):put(fx,bell(2350+60*(k%2),.16),15.0+k*.062,.022)
put(fx,sc(),16.2,.18);put(fx,F(R(.3),[900,5000],'band')*np.hanning(int(.3*SR)),17.55,.12);put(fx,thud(70,.3,12),18.15,.3);put(fx,whoosh(.6,200,1800),18.9,.28)
for t in(18.9,20.0,21.1,22.2):put(fx,thud(62,.6,6),t,.30);put(fx,thud(88,.3,10),t+.55,.15)
put(fx,pad([36,43,48],4.6,.018),18.8);put(fx,sweep(700,520,.6),19.7,.018);put(fx,sweep(620,780,.7),20.9,.016);put(fx,whoosh(.5),21.55,.25)
put(fx,crowd(.8,.07),24.25);put(fx,thud(50,.7,6),24.25,.4)
for t in(25.35,25.85,26.35):put(fx,F(R(.16),[1500,5200],'band')*np.linspace(0,1,int(.16*SR))**2,t,.05)
for i,m in enumerate((60,64,67,72)):put(fx,brass(m,1.0),26.95+i*.02,.045)
for t in np.arange(26.95,27.8,.043):put(fx,F(R(.03),[900,4500],'band')*np.exp(-T(.03)*120),t+rng.uniform(0,.02),.07)
# --- karts
put(fx,F(np.concatenate([engine(.18,60,110,1),engine(.3,110,70,1)]),1700,'low'),27.9,.05)
put(fx,beep(660,.12),28.5,.12);put(fx,beep(660,.12),28.75,.12);put(fx,beep(1320,.3),29.0,.12)
put(fx,engine(.55,70,80,.035),28.42);put(fx,engine(2.15,95,210,.05),29.02);put(fx,F(R(.4),[1200,4200],'band')*np.hanning(int(.4*SR)),29.05,.10)
for i in range(3):put(fx,bell(1046*1.19**i,.5),29.95+i*.34,.07)
put(fx,crowd(1.7,.13),31.2)
for i,m in enumerate((60,64,67,72)):put(fx,brass(m,.3 if i<3 else .7),31.2+i*.1,.09)
put(fx,sc(),32.84,.28);put(fx,engine(.4,120,55,.05),32.86);put(fx,crowd(1.5,.15),34.45);put(fx,thud(50,.8,5),34.6,.5)
for i,m in enumerate((67,72,76)):put(fx,bell(note(m+12),1.0),34.62+i*.06,.07)
# --- rocket and moon
put(fx,sweep(90,300,.55)*np.linspace(0,1,int(.55*SR)),36.05,.10);clip(36.6);put(fx,roar(1.35,.13),36.62);put(fx,thud(38,1.0,3),36.72,.5);put(fx,roar(1.1,.045),37.62);put(fx,sweep(400,1300,.9),37.7,.02)
put(fx,pad([48,55,62,67],4.4,.012),38.6);put(fx,thud(75,.35,10),39.2,.6);put(fx,F(R(.12),[300,1500],'band')*np.exp(-T(.12)*35),39.2,.3)
for i,m in enumerate((72,76,79,84)):put(fx,bell(note(m),1.0),41.72+i*.07,.05)
put(fx,creak(.42,900,1150),44.08,.55);put(fx,thud(46,.9,5),44.42,.5)
for t in(45.42,45.5,45.58):put(fx,pop(300),t,.05)
# --- scream, waking up, the last bed shot
for f_,p in((640,0),(785,1),(930,2)):put(fx,scream(1.12,f_,p),45.68,.03)
put(fx,sweep(200,1600,.5)*np.linspace(0,1,int(.5*SR)),46.36,.06);put(fx,F(R(.4),[300,2000],'band')*np.exp(-T(.4)*9),46.86,.25);put(fx,thud(60,.5,8),46.86,.4);birds(47.4,50.3,.016)
for i in range(6):put(fx,click(),47.85+i*.5,.10)
put(fx,F(R(.35),[300,1800],'band')*np.hanning(int(.35*SR)),51.9,.09);put(fx,whoosh(.3),52.6,.3);put(fx,thud(44,1.1,4),53.72,.7)
SC=[('sneak',6.64,9.1),('sneak',11.8,14.55),('studio',14.62,18.7),('show',23.4,25.0),('show',28.42,31.18),('show',34.5,35.92),('show',36.62,38.6)]
tail=src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(53*SR)').replace('62.74','53.98')
# soft music box under "it was all just a dream"
for i,m in enumerate((79,76,72,76,79)):put(fx,mar(m,.7),50.6+i*.36,.10)
exec(tail)
