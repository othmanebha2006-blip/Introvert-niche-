# mix of the MC Hammer episode. usage: audio_mh.py voice.wav spin_stem.wav out.wav   (instruments and effects come from audio_rk.py)
import sys,os
H_=os.path.dirname(os.path.abspath(__file__));rk=open(os.path.join(H_,'audio_rk.py')).read();END_=86.3
__file__=os.path.join(H_,'audio_rk.py');exec(rk[:rk.index('# --- the secret')].replace('at(107.8)',str(END_)))
def wind(t,d,g=.05):
    x=T(d);fx_(F(R(d),[250,1500],'band')*(.7+.3*np.sin(2*np.pi*3*x))*np.minimum(1,x/.15)*np.minimum(1,(d-x)/.25),t,g)
def steps(t0,t1,g=.16,b=1/2.05):
    # many shoes landing together
    for k in np.arange(t0,t1,b):
        fx_(thud(70,.2,18),k,g)
        for j in range(6):fx_(F(R(.05),[300,2600],'band')*np.exp(-T(.05)*70),k+.008*j,g*.12)
def rip(t,d=.5,g=.3):
    x=T(d);fx_(F(R(d),[900,6000],'band')*(.5+.5*np.sign(np.sin(2*np.pi*(40+50*x/d)*x)))*np.minimum(1,x/.02)*(1-x/d)**.5,t,g)
def paper(t,g=.12):fx_(F(R(.16),[1500,7000],'band')*np.sin(np.pi*T(.16)/.16)**.6,t,g)
def horn(t,d=.35,g=.03):
    x=T(d);fx_((np.sign(np.sin(2*np.pi*392*x))+np.sign(np.sin(2*np.pi*494*x)))*.5*np.minimum(1,x/.02)*np.minimum(1,(d-x)/.05),t,g)
# --- nine in the morning
fx_(creak(.35,350,700),8.72,.16);fx_(thud(70,.3,12),9.08,.2);birds(8.2,9.8,.012);fx_(crowd(1.9,.1),9.95);fx_(pop(620),10.4,.1)
fx_(sc(),12.5,.2);fx_(thud(50,.7,7),12.51,.4);ping(14.3,.06);boing(15.5,.035);fx_(creak(.3,300,600),16.3,.1)
wind(17.2,2.4,.13);flap(17.4,16,.13,.07)
# --- the closet
fx_(pop(360),20.95,.14);fx_(sweep(500,220,.3),21.75,.05);horn(22.5,.16);horn(22.72,.3);wind(22.5,1.1,.1);flap(22.55,9,.11,.05);feet(23.7,8,.12,.09)
for i,m in enumerate((84,88,91,96)):fx_(bell(440*2**((m-69)/12),1.1),24.95+i*.06,.055)
for k in(26.16,26.42,26.68):fx_(click(),k,.3)
fx_(whoosh(.25),27.56,.25);fx_(pop(520),27.7,.2);fx_(bell(1976,.6),27.72,.05)
for k in np.arange(28.65,29.95,.2):fx_(click(),k,.14);fx_(pop(700+((k*137)%200)),k+.05,.05)
fx_(pop(420),30.22,.16);ping(30.6,.05);boing(31.95,.05);munch(32.2,7,.17,.13)
# --- the crossing
horn(33.7,.14,.022);wind(33.5,2.3,.05);fx_(click(),36.72,.5);ping(36.74,.09)
fx_(thud(50,.8,6),37.34,.6);fx_(sc(),37.34,.2);horn(38.5,.3,.022);horn(38.95,.5,.022);steps(39.88,45.6,.2);fx_(crowd(1.6,.08),39.9);horn(40.9,.2,.016)
fx_(sweep(600,1100,.3),42.5,.035);fx_(sweep(1100,600,.3),42.8,.035);fx_(pop(460),43.95,.12)
# --- practice
steps(45.8,47.2,.16);fx_(sc(),47.3,.16);paper(47.5);ping(48.45,.05)
fx_(whoosh(.2),49.0,.2);fx_(thud(60,.5,9),49.1,.4);sneeze(50.5,.16);fx_(whoosh(.2),51.0,.2);fx_(thud(56,.5,9),51.12,.45);steps(51.75,52.55,.14);sneeze(52.7,.14);fx_(thud(50,.7,7),52.7,.6);fx_(brass(58,.3),52.7,.05);fx_(crowd(.6,.08),52.8);paper(53.6,.15);register(53.9)
# --- the show
fx_(crowd(2.0,.16),54.68);fx_(thud(50,.7,7),55.8,.35);steps(56.35,58.2,.18);fx_(whoosh(.45),58.34,.35);fx_(thud(64,.3,12),58.75,.3);fx_(whoosh(.45),59.25,.35);fx_(thud(64,.3,12),59.65,.3);steps(59.9,61.1,.18);fx_(crowd(1.2,.08),59.85)
fx_(sc(),61.22,.22);fx_(creak(.25,500,800),61.9,.14);fx_(sweep(500,180,.7),62.8,.05)
for k in(64.3,64.62,64.94,65.26):fx_(thud(52,.18,16),k,.3);fx_(thud(48,.18,16),k+.12,.2)
rip(65.78,.6,.4);fx_(thud(46,.9,5),65.8,.6);fx_(crowd(1.0,.07),66.7)
fx_(sweep(1200,300,.7),68.55,.055);fx_(thud(70,.4,10),69.3,.5);boing(69.34,.05);munch(69.65,3,.16,.1)
# --- midnight
gong(70.2,.12);paper(70.95,.2);paper(71.4,.14)
for k in np.arange(72.3,73.7,.085):fx_(click(),k,.13);fx_(pop(500+300*(k-72.3)),k,.03)
fx_(thud(50,.6,8),73.85,.35);fx_(pad([41,42,48],1.9,.011),73.9,1);fx_(pop(400),76.05,.12)
for k in(77.12,77.38,77.64):fx_(click(),k,.3)
fx_(sc(),78.45,.16);fx_(crowd(1.1,.1),78.5);fx_(sweep(900,300,.25),78.8,.04);fx_(thud(95,.2,18),79.08,.3);ping(80.3,.1);fx_(bell(2637,.9),80.34,.07)
# --- day eight
fx_(whoosh(.35),80.75,.4);fx_(thud(50,.8,6),80.82,.55);fx_(thud(50,.8,6),81.56,.7);fanfare(81.58,.035,(60,64,67,72));fx_(crowd(1.0,.14),81.6);clip(82.31,.45)
for i in range(13):fx_(click(),82.45+1.0*(1-(1-i/12)**.455),.16)
for k in np.arange(83.6,85.9,.5):fx_(click(),k,.3)
fx_(thud(46,1.1,4),83.45,.6);fx_(pad([41,48,53],2.3,.014),83.45,1)
SC=[('studio',8.0,12.2),('sneak',12.6,19.7),('studio',19.85,24.6),('show',24.9,26.05),('studio',27.7,30.1),('sneak',30.2,33.4),('studio',33.5,37.25),('show',39.85,45.7),('studio',45.8,50.4),('sneak',51.1,52.6),('studio',53.2,54.5),('show',54.7,61.15),('sneak',62.0,65.7),('sneak',70.2,77.0),('sneak',78.5,79.9),('show',80.3,82.3),('sneak',83.45,86.0)];put=put0
exec(src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(80*SR)').replace('62.74','86.0'))
