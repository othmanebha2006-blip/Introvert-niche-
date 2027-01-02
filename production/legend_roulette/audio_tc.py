# mix of the Tom Cruise episode. usage: audio_tc.py voice.wav spin_stem.wav out.wav   (instruments and effects come from audio_rk.py)
import sys,os
H_=os.path.dirname(os.path.abspath(__file__));rk=open(os.path.join(H_,'audio_rk.py')).read();END_=69.4
__file__=os.path.join(H_,'audio_rk.py');exec(rk[:rk.index('# --- the secret')].replace('at(107.8)',str(END_)))
def rotor(t,d,g=.1):
    # helicopter: soft low chops
    for k in np.arange(0,d,.085):fx_(F(R(.07),[60,700],'band')*np.sin(np.pi*T(.07)/.07)**2,t+k,g*min(1,(d-k)/.3))
def wind(t,d,g=.05):
    x=T(d);fx_(F(R(d),[250,1500],'band')*(.7+.3*np.sin(2*np.pi*.9*x))*np.minimum(1,x/.15)*np.minimum(1,(d-x)/.25),t,g)
def belt(t):fx_(click(),t,.4);fx_(bell(1480,.18),t+.02,.07)
# --- the secret
for t in np.arange(6.5,7.5,.11):fx_(creak(.08,500,900),t,.05)
fx_(pop(360),7.75,.16);fx_(bell(1976,.5),7.9,.05);fx_(whoosh(.3),8.68,.2)
for t in(9.2,9.45):fx_(thud(95,.15,20),t,.25)
fx_(sweep(300,180,.16),10.05,.06);fx_(pop(620),10.52,.1);fx_(pop(700),10.92,.1)
# --- the window
fx_(whoosh(.25),11.3,.15);rotor(11.5,6.7,.11);fx_(sc(),12.02,.2);fx_(thud(50,.7,7),12.03,.4);fx_(whoosh(.35),12.73,.22);fx_(pop(500),15.15,.1);boing(17.05,.035)
# --- lunch
clip(18.37,.2);birds(18.5,21.1,.009);ping(20.3,.06);fx_(sc(),21.66,.2);fx_(thud(48,.8,6),21.68,.5);wind(22.18,.95,.13);fx_(sweep(900,260,.8),22.25,.04);wind(23.1,15.4,.022)
fx_(pop(420),23.15,.1)
for t in np.arange(25.1,26.5,.13):fx_(pop(900),t,.018)
ping(26.0,.05);fx_(whoosh(.2),26.75,.12);ping(28.77,.07);fx_(pop(300),29.58,.12);fx_(thud(60,.5,9),30.88,.35);fx_(pop(460),32.15,.12);fx_(bell(2637,.6),32.75,.05);fx_(pop(420),33.55,.1)
fx_(sc(),35.68,.2);fx_(thud(50,.7,7),35.7,.45);fx_(pop(360),36.65,.1);ping(38.47,.07)
# --- the cinema
clip(38.85,.2);fx_(pad([41,48,53],1.5,.012),39.4,1);fx_(whoosh(.25),41.05,.15);fx_(thud(85,.3,12),41.32,.35);fx_(pad([53,57,60],.9,.012),41.35,1);belt(43.15);fx_(pop(300),43.3,.08)
munch(44.0,7,.16,.09);fx_(crowd(1.2,.07),45.25);boing(45.35,.03)
for i in range(9):fx_(pop(700+(i*97)%300),45.55+i*.05,.05)
fx_(pad([36,43],1.4,.013),46.5,1)
for t in(46.95,47.35,47.68):fx_(thud(58,.22,14),t,.35)
fx_(sweep(1500,160,1.0),48.15,.06);fx_(thud(42,1.0,5),48.3,.55);wind(48.2,.9,.10)
for t in np.arange(49.15,50.0,.14):fx_(creak(.1,500,1000),t,.09)
fx_(creak(.12,1100,1900),50.34,.16);fx_(whoosh(.6),50.48,.5);flap(50.55,7,.11,.3);fx_(thud(44,1.0,5),50.55,.6);flap(51.1,4,.13,.15)
fx_(pop(360),51.55,.14);fx_(pop(520),51.8,.1)
for t in np.arange(53.5,55.1,.13):fx_(pop(900),t,.018)
# --- the cake
for i,m in enumerate((84,88,91,96)):fx_(bell(440*2**((m-69)/12),1.0),55.78+i*.055,.055)
fanfare(56.6,.03,(60,64,67,72));fx_(whoosh(.25),58.2,.15);ping(59.1,.07)
fx_(creak(.35,500,800),60.45,.2);fx_(thud(50,.5,8),60.5,.35)
# --- the plane
fx_(creak(.3,250,500),60.8,.25);fx_(thud(40,1.3,4),60.82,.8);wind(60.84,4.5,.16);rotor(61.48,.55,.07);fx_(sc(),61.5,.12);fx_(pop(460),62.25,.1);fx_(whoosh(.45),63.05,.3);fx_(sweep(1200,260,.8),63.2,.045);flap(63.1,3,.12,.1)
# --- day two
fx_(whoosh(.35),64.02,.4);fx_(thud(50,.8,6),64.12,.55);fx_(thud(50,.8,6),65.1,.8);fx_(brass(50,.3),65.1,.06);fx_(brass(46,.7),65.36,.06);clip(65.66,.45)
for i in range(13):fx_(click(),65.8+1.0*(1-(1-i/12)**.455),.16)
fx_(thud(46,1.1,4),66.8,.6);fx_(pad([41,48,53],2.3,.014),66.8,1)
SC=[('sneak',6.5,11.3),('studio',11.4,18.3),('studio',18.45,21.6),('sneak',22.2,35.6),('sneak',36.5,38.75),('studio',38.9,46.4),('show',50.55,51.35),('sneak',51.4,55.2),('show',56.5,60.0),('show',60.85,64.0),('sneak',66.8,69.1)];put=put0
exec(src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(63.5*SR)').replace('62.74','69.1'))
