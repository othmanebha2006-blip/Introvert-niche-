# mix of the The Rock episode. usage: audio_rk.py voice.wav spin_stem.wav out.wav [cuts.json from tighten.py]   (instruments as in audio_snoop.py, effects as in audio_em.py and audio_sb.py)
import sys,os,json
CUT=json.load(open(sys.argv[4])) if len(sys.argv)>4 else []
def at(t):
    # time in the first voice track -> time after the pauses were cut
    d=0
    for a,b,m in CUT:
        if t>=b:d+=b-a-m
        elif t>a:d+=(t-a)*(1-m/(b-a))
    return t-d
D_=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(D_,'audio_snoop.py')).read().replace('63.1*SR',f'{at(107.8)}*SR');em=open(os.path.join(D_,'audio_em.py')).read();sb=open(os.path.join(D_,'audio_sb.py')).read()
a=src.index('# --- forty cousins');b=src.index('# --- effects');c=src.index('for t in[5.6,13.88');d=src.index('# --- original beat');e=src.index('SC=[');f=src.index("mu=np.zeros(N);act")
exec(src[:a]+src[b:c]);exec(em[em.index('def crowd'):em.index('for t in(5.44')]);exec(src[d:e]);exec(sb[sb.index('clip=lambda'):sb.index('# --- bedroom')])
put0=put
def put(b,x,t,g=1):put0(b,x,at(t),g)
def fx_(x,t,g=1):put(fx,x,t,g)
def fanfare(t,g,L=(60,64,67,72)):
    for i,m in enumerate(L):fx_(brass(m,.28 if i<len(L)-1 else .8),t+i*.1,g)
def printer(t,d,g):
    for k in np.arange(0,d,.052):fx_(F(R(.035),[1400,5200],'band')*np.exp(-T(.035)*70),t+k,g*(.7+.3*np.sin(k*9)))
def neigh(d=.9):
    t=T(d);fr=np.interp(t,[0,.12,.5,d],[620,1050,820,430])*(1+.09*np.sin(2*np.pi*13*t));ph=2*np.pi*np.cumsum(fr)/SR
    return F(np.tanh(1.6*(np.sin(ph)+.6*np.sin(2*ph)+.4*np.sin(3*ph)))+.25*R(d),[500,3600],'band')*np.minimum(1,t/.04)*np.minimum(1,(d-t)/.3)
def hoof(t,n,s=.13,g=.22):
    for i in range(n):fx_(F(R(.05),[500,1900],'band')*np.exp(-T(.05)*80),t+i*s+(i%2)*.03,g)
def register(t):fx_(click(),t,.35);fx_(bell(1976,.9),t+.05,.10);fx_(bell(2637,.9),t+.09,.09)
def boing(t,g=.05):fx_(sweep(140,520,.16),t,g);fx_(sweep(520,150,.2),t+.16,g*.8);fx_(thud(60,.25,14),t+.36,g*4)
def sob(t,g=.022):fx_(sweep(620,430,.16),t,g);fx_(sweep(560,380,.22),t+.2,g)
def crunch(t,g=.12):fx_(F(R(.07),[900,4200],'band')*np.exp(-T(.07)*45),t,g)
def bite(t0,n,s=.17):
    for i in range(n):crunch(t0+i*s,.10)
def snore(t,g=.03):fx_(F(R(.55),[90,420],'band')*(.6+.4*np.sin(2*np.pi*26*T(.55)))*np.sin(np.pi*T(.55)/.55),t,g*6);fx_(sweep(700,1100,.35)*np.sin(np.pi*T(.35)/.35),t+.62,g*.35)
def shout(t,d=.9,g=.05):
    # no words: a low wall of air when he opens his mouth
    x=T(d);fx_(F(R(d),[200,1500],'band')*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.25),t,g*1.5);fx_(thud(46,.8,5),t,.45);fx_(thud(70,.3,12),t,.3)
def glass(t,n=16,g=.07):
    fx_(F(R(.35),[2800,9800],'band')*np.exp(-T(.35)*12),t,g*2)
    for i in range(n):
        k=(i/n)**1.5*.9;fx_(bell(2300+((i*977)%2900),.35),t+.02+k,g*.55*(1-k*.7))
def gong(t,g=.3):
    d=3.6;x=T(d);y=sum(a*np.sin(2*np.pi*f*x+p)*np.exp(-x*q) for f,a,p,q in((92,1,0,.9),(137,.8,1,1.1),(181,.6,2,1.3),(246,.5,.4,1.7),(331,.35,1.2,2.2),(447,.25,2.2,3),(612,.16,.3,4)));fx_(y*np.minimum(1,x/.012)*(1+.18*np.sin(2*np.pi*4.3*x))*np.minimum(1,(d-x)/.6)*.3,t,g);fx_(F(R(.5),[900,5200],'band')*np.exp(-T(.5)*7),t,.05)
def wail(t,d,g=.05):
    # cartoon baby cry: wobbling tone with a hard mouth shape
    x=T(d);f=np.interp(x,[0,.12,d*.6,d],[430,690,640,470])*(1+.035*np.sin(2*np.pi*7*x));p=2*np.pi*np.cumsum(f)/SR;y=np.tanh(1.8*(np.sin(p)+.7*np.sin(2*p)+.5*np.sin(3*p)+.25*np.sin(5*p)));fx_(F(y,[600,3600],'band')*np.minimum(1,x/.06)*np.minimum(1,(d-x)/.12),t,g)
def ringtone(t,d,g=.05):
    for k in np.arange(0,d,.09):fx_(bell(1319 if int(k/.09)%2 else 1661,.12),t+k,g)
def pourm(t,d,g=.07):
    x=T(d);fx_(F(R(d),[500,2600],'band')*np.minimum(1,x/.08)*np.minimum(1,(d-x)/.1),t,g);[fx_(sweep(300+i*40,520+i*50,.05),t+i*.11,.05) for i in range(int(d/.11))]
def trim_(t,d,g=.05):
    # electric razor: low buzz with a hard edge
    x=T(d);fx_(F(np.sign(np.sin(2*np.pi*118*x))*.5+.25*R(d),[110,2600],'band')*(1+.12*np.sin(2*np.pi*9*x))*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.05),t,g)
def sneeze(t,g=.16):
    # breath in, then a burst of air (no voice)
    fx_(F(R(.5),[700,3200],'band')*np.linspace(0,1,int(.5*SR))**2,t-.55,g*.35);fx_(F(R(.32),[900,7500],'band')*np.exp(-T(.32)*11),t,g*1.5);fx_(thud(70,.3,13),t,.4)
def munch(t0,n,s=.16,g=.1):
    for i in range(n):crunch(t0+i*s,g)
def feet(t0,n,s=.08,g=.1):
    for i in range(n):fx_(pop(620+(i%2)*140),t0+i*s,g)
def flap(t0,n,s=.12,g=.12):
    for i in range(n):fx_(F(R(.08),[200,1300],'band')*np.sin(np.pi*T(.08)/.08),t0+i*s,g*(1-i/n*.5))
def clink(t,g=.1):fx_(bell(1760,.35),t,g*.5);fx_(bell(2480,.3),t+.01,g*.4);fx_(thud(90,.18,18),t,g*3)
def ping(t,g=.06):fx_(bell(2093,.6),t,g)
# --- the secret
trim_(6.5,1.25,.05);sneeze(8.28);fx_(sweep(900,300,.4),8.4,.04);fx_(pop(300),8.75,.14);fx_(whoosh(.25),9.45,.22);fx_(thud(48,.8,6),9.65,.5)
fx_(sweep(300,180,.16),10.45,.07);fx_(pop(620),11.36,.18);ping(11.42,.07);fx_(pad([36,43],1.4,.012),12.25,1);fx_(pop(420),12.95,.1)
# --- the idea
fx_(whoosh(.3),13.72,.2);birds(13.8,14.7,.008);ping(14.3,.06);feet(14.9,11,.09,.09);fx_(pop(260),15.95,.2);fx_(sc(),16.72,.2);fx_(thud(48,.7,7),17.3,.45);fx_(bell(2093,.5),18.2,.05);fx_(bell(2637,.5),18.55,.05)
# --- five in the morning
clip(19.05,.2)
for t in(19.2,19.85,20.5):clink(t,.1)
fx_(whoosh(.3),20.65,.15);boing(22.15,.035);fx_(bell(2637,.6),22.35,.06);fx_(pad([36,43],1.5,.011),23.5,1)
for t in(25.45,25.75,26.05,26.3):fx_(sweep(900,500,.07),t,.05)
fx_(sweep(1100,260,1.45),26.4,.035);fx_(pop(240),28.02,.2);boing(28.25,.04);fx_(sweep(280,1000,.6),29.6,.045);fx_(pop(500),30.28,.16);ping(30.75,.08)
# --- breakfast
clip(31.42,.2);fx_(thud(70,.3,12),31.6,.35);munch(33.7,7,.15,.1);feet(34.95,8,.09,.08);munch(35.85,8,.145,.13);fx_(pop(300),37.0,.1);fx_(creak(.25,900,1200),38.15,.12);fx_(whoosh(.25),39.15,.2);fx_(thud(48,.7,7),39.8,.5);fx_(sc(),39.76,.2);ping(40.3,.05)
# --- the movie
clip(41.0,.2);birds(41.1,43.5,.01)
for t in np.arange(42.85,43.55,.17):fx_(thud(70,.2,16),t,.3)
fx_(F(R(.06),[900,6000],'band')*np.exp(-T(.06)*60),43.9,.5);fx_(thud(160,.15,26),43.9,.35);ping(44.95,.06);fx_(pad([36,43],2.2,.011),46.95,1);fx_(pop(420),48.8,.1);fx_(whoosh(.25),51.2,.18);fx_(pop(500),52.55,.1);feet(53.4,12,.1,.08);fx_(whoosh(.25),55.1,.18)
fx_(creak(.35,500,800),56.66,.18);clink(56.75,.14);clink(57.15,.1);fx_(sc(),57.33,.2);fx_(thud(46,.8,6),57.36,.55);fx_(pad([36,43],1.4,.012),57.75,1);fanfare(59.35,.03,(60,64,67))
# --- the nap
clip(60.66,.2);fx_(sweep(700,240,.6),61.9,.035);fx_(pop(360),62.35,.16)
for i,m in enumerate((84,79,81,76)):fx_(bell(440*2**((m-69)/12),.9),63.2+i*.3,.045)
snore(63.9,.016);fx_(whoosh(.25),66.8,.14)
for i,m in enumerate((76,72,67,64)):fx_(bell(440*2**((m-69)/12),1.0),68.3+i*.38,.04)
# --- the ring
gong(70.0,.2);fx_(crowd(2.0,.09),70.05);fx_(thud(45,1.0,4),70.05,.55);fx_(crowd(1.5,.12),72.0);fx_(crowd(1.7,.09),73.46)
for t in(73.5,73.95,74.4,74.85):fx_(thud(56,.22,14),t,.3)
fx_(sc(),75.17,.2);fx_(thud(50,.7,7),75.45,.45);fx_(whoosh(.3),77.35,.2);fx_(crowd(1.0,.07),77.4);fx_(thud(44,1.0,5),78.3,.6)
# --- the eyebrow
fx_(pad([36,43],2.3,.014),79.25,1);fx_(thud(50,.5,8),79.35,.4);fx_(creak(.6,300,700),80.85,.2);fx_(sweep(220,700,.6),80.85,.05)
for t in(81.6,81.68,81.74):crunch(t,.18)
crunch(81.8,.35);fx_(pop(300),81.8,.2)
for i,m in enumerate((72,76,79,84,88)):fx_(bell(440*2**((m-69)/12),1.1),82.45+i*.09,.06)
flap(82.5,7,.12,.14);flap(83.5,11,.1,.16);fx_(sweep(600,1500,.9),83.55,.025)
# silence, one cough and a cricket
for i in range(3):
    for k in range(3):fx_(bell(4200,.05),84.98+i*.36+k*.055,.035)
fx_(pop(500),86.5,.12);fx_(whoosh(.25),87.65,.15);fx_(pad([36,43],3.0,.012),87.6,1)
for t in np.arange(89.5,90.9,.24):fx_(thud(70,.18,16),t,.25)
fx_(creak(.3,900,1200),91.5,.12);sneeze(93.0,.18);fx_(sweep(1300,300,1.15),93.62,.045);fx_(thud(80,.3,14),94.87,.5);fx_(pop(260),94.87,.2);fx_(pop(300),95.2,.1);fx_(sc(),96.55,.2);fx_(thud(44,1.0,5),96.6,.6)
# --- my turn
fx_(pad([36,43],4.9,.014),97.3,1);fx_(bell(1976,.6),98.6,.05);trim_(99.35,1.25,.055);trim_(100.7,1.6,.05)
fx_(whoosh(.35),102.42,.4);fx_(thud(50,.8,6),102.5,.55);fx_(thud(50,.8,6),103.14,.8);fx_(brass(50,.3),103.14,.06);fx_(brass(46,.7),103.4,.06);clip(103.75,.45)
for i in range(13):fx_(click(),103.98+1.05*(1-(1-i/12)**.455),.16)
fx_(thud(46,1.1,4),105.0,.6);fx_(pad([41,48,53],2.6,.014),105.0,1)
SC=[('sneak',6.5,8.2),('sneak',10.3,16.7),('studio',19.1,30.5),('studio',31.45,39.7),('studio',41.05,57.3),('sneak',57.75,60.6),('show',70.05,75.15),('show',75.2,78.25),('sneak',79.3,81.75),('show',82.45,84.85),('sneak',87.6,92.4),('sneak',97.3,102.4),('sneak',105.0,107.6)]
SC=[(k,at(a),at(b)) for k,a,b in SC];put=put0
tail=src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(102*SR)').replace('62.74',str(round(at(107.6),3)))
exec(tail)
