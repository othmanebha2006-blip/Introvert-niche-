# mix of the Eminem episode. usage: audio_em.py voice.wav spin_stem.wav out.wav   (instruments and scenes as in audio_snoop.py)
import sys,re,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'audio_snoop.py')).read().replace('63.1*SR','64.4*SR')
a=src.index('# --- forty cousins');b=src.index('# --- effects');c=src.index('for t in[5.6,13.88');d=src.index('# --- original beat');e=src.index('SC=[');f=src.index("mu=np.zeros(N);act")
head,inst,tail=src[:a]+src[b:c],src[d:e],src[f:]
exec(head)
def crowd(d,g):n=int(d*SR);return F(R(d),[500,2600],'band')*np.minimum(1,np.linspace(0,d,n)/.25)*np.minimum(1,np.linspace(d,0,n)/.35)*g
sc=lambda d=.34:F(R(d),[700,3800],'band')*(.5+.5*np.sign(np.sin(2*np.pi*19*T(d))))*np.hanning(int(d*SR))
sweep=lambda f0,f1,d,g=1:g*np.sin(2*np.pi*np.cumsum(np.geomspace(f0,f1,int(d*SR)))/SR)*np.hanning(int(d*SR))**.5
pop=lambda f=520:sweep(f,f*1.9,.08)
cricket=lambda:sum((lambda b,o:np.pad(b,(int(o*SR),int((.3-o)*SR)))[:int(.36*SR)])(np.sin(2*np.pi*4300*T(.03))*np.hanning(int(.03*SR)),o) for o in(0,.05,.1,.15))
beep=lambda f,d=.09:np.sign(np.sin(2*np.pi*f*T(d)))*np.hanning(int(d*SR))**.3*.4
click=lambda:F(R(.03),[1500,6000],'band')*np.exp(-T(.03)*160)
motor=lambda d,f0,f1:(lambda f:F(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),1400,'low')*np.hanning(int(d*SR))**.4)(np.linspace(f0,f1,int(d*SR)))
for t in(5.44,14.41,24.46,44.06,57.54):put(fx,whoosh(),t-.12,.30)
put(fx,motor(.42,130,105),7.7,.07)                                   # window down
for t in(10.2,10.55,24.95,25.75,50.55,53.15):put(fx,cricket(),t,.10)
put(fx,F(R(1.4),[1800,7000],'band')*np.hanning(int(1.4*SR))**.5,12.8,.035);put(fx,thud(48,.9,4),12.85,.25)   # rain cloud
put(fx,beep(880),16.02,.12);put(fx,beep(1175),16.12,.12);put(fx,beep(660),26.26,.12)
put(fx,F(R(.95),[600,3800],'band')*np.linspace(0,1,int(.95*SR))**2,17.4,.16)   # deep breath
for i,t in enumerate((19.28,19.42,19.88,20.55,21.3,21.88,21.98,22.08,23.12)):put(fx,pop(430+45*i),t-.02,.16)
for t in(19.96,21.45):put(fx,beep(150,.14),t,.16)
put(fx,F(R(.12),[300,1800],'band')*np.exp(-T(.12)*40),25.45,.5)      # the burger lands
put(fx,thud(50,.8,5),27.7,.45);put(fx,thud(50,.8,5),28.3,.3);put(fx,whoosh(.3),28.75,.35)
put(fx,crowd(2.35,.05),28.85);put(fx,crowd(4.1,.03),31.2);put(fx,crowd(1.6,.13),34.55)
put(fx,sc(),35.24,.28);put(fx,bell(1568,1.1),36.1,.14);put(fx,bell(2093,1.1),36.2,.11)
for k in range(int((40.45-37.2)/.115)):put(fx,click(),37.2+k*.115,.22)  # chain lift
n=int(2.45*SR);put(fx,F(R(2.45),[250,2200],'band')*np.minimum(1,np.linspace(0,2.45,n)/.2),40.45,.20)
def scream(d,f,ph):
    t=T(d);p=f*(1+.07*np.sin(2*np.pi*6.5*t+ph)+.12*np.sin(np.pi*t/d));s=2*np.pi*np.cumsum(p)/SR;x=sum(np.sin(k*s)/k**.8 for k in range(1,7));return F(x,[800,3600],'band')*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.12)
for f_,p in((620,0),(760,1),(890,2),(540,3)):put(fx,scream(2.35,f_,p),40.5,.022)
put(fx,click(),42.86,.7);put(fx,F(R(.25),5000,'high')*np.exp(-T(.25)*14),42.88,.10);put(fx,sweep(1800,5200,.5),42.95,.02)
put(fx,crowd(4.7,.05),44.06);put(fx,crowd(1.3,.05),46.38);put(fx,crowd(1.0,.03),47.6)
put(fx,sweep(1250,1290,.5),48.7,.035);put(fx,thud(44,.35,9),49.9,.35);put(fx,thud(44,.35,9),50.1,.25);put(fx,thud(44,.35,9),50.5,.35);put(fx,thud(44,.35,9),50.7,.25)
put(fx,sweep(180,900,.62)*np.linspace(0,1,int(.62*SR)),54.14,.07)
put(fx,thud(46,.9,5),54.76,.5);put(fx,crowd(2.7,.17),54.76)
for i,m_ in enumerate((523.25,659.25,784,1046.5)):put(fx,bell(m_,1.1),54.78+i*.055,.07)
put(fx,thud(70,.4,9),56.72,.45);put(fx,sweep(900,240,.45),56.25,.05)
for t in np.arange(57.7,63.3,.62):put(fx,cricket(),t,.022)
put(fx,motor(.40,105,135),61.16,.08);put(fx,thud(80,.2,16),61.53,.3)
for t in np.arange(61.95,63.6,.131):put(fx,F(R(.05),[250,1300],'band')*np.exp(-T(.05)*60),t,.16)
put(fx,motor(.22,130,110),63.4,.06)
exec(inst)
SC=[('sneak',5.46,8.80),('sneak',8.84,10.17),('sneak',14.43,17.18),('studio',19.27,24.46),('show',28.86,31.2),('studio',31.24,35.24),('sneak',37.12,40.5),('show',40.5,42.86),('show',44.08,48.7),('show',54.78,57.5),('sneak',57.58,60.8)]
tail=tail.replace("(-7.0 if st=='show' else -8.5)","({28.86:-8,40.5:-9.5,44.08:-8,54.78:-6}.get(a,-8.8))").replace('62.74','64.30')
exec(tail)
