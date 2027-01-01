# mix of the Lil Jon episode. usage: audio_lj.py voice.wav spin_stem.wav out.wav [cuts.json from tighten.py]   (instruments as in audio_snoop.py, effects as in audio_em.py and audio_sb.py)
import sys,os,json
CUT=json.load(open(sys.argv[4])) if len(sys.argv)>4 else []
def at(t):
    # time in the first voice track -> time after the pauses were cut
    d=0
    for a,b,m in CUT:
        if t>=b:d+=b-a-m
        elif t>a:d+=(t-a)*(1-m/(b-a))
    return t-d
D_=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(D_,'audio_snoop.py')).read().replace('63.1*SR',f'{at(103.35)}*SR');em=open(os.path.join(D_,'audio_em.py')).read();sb=open(os.path.join(D_,'audio_sb.py')).read()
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
# --- the secret
clip(6.53,.2)
for i,m in enumerate((84,79,81,76,77,72)):fx_(bell(440*2**((m-69)/12),.7),6.7+i*.2,.045)
fx_(pop(500),8.3,.1);snore(8.75);fx_(whoosh(1.3,200,1500),9.55,.2)
for i in range(13):fx_(click(),9.6+i*.1,.16)
fx_(whoosh(.3),11.0,.2);fx_(F(R(.45),[400,2400],'band')*np.linspace(0,1,int(.45*SR)),11.45,.07);shout(11.93,1.1)
# --- seven in the morning
clip(13.15,.25);birds(13.2,13.95,.012);fx_(F(R(.4),[400,2400],'band')*np.linspace(0,1,int(.4*SR)),13.55,.06);shout(14.0,1.0,.06);glass(15.2,22,.1);fx_(thud(52,.7,6),15.2,.5);fx_(whoosh(.45),16.5,.35);fx_(thud(80,.3,14),17.2,.3);snore(17.95,.02)
fx_(pad([57,60,64],2.1,.010),18.05,1)
for t in(19.25,19.7):fx_(thud(54,.25,13),t,.35)
# --- the car
clip(20.29,.25);shout(21.0,.85);shout(21.98,1.05,.06);fx_(whoosh(.3),23.1,.2)
for t in np.arange(23.2,24.7,.28):fx_(thud(64,.25,12),t,.45);fx_(F(R(.12),[700,2600],'band')*np.exp(-T(.12)*28),t+.02,.1)
fx_(whoosh(.35),24.85,.3);fx_(sweep(300,1300,.35),25.05,.05);fx_(pop(300),25.1,.15);clip(25.75,.15)
fx_(pad([36,43],2.6,.012),25.8,1);fx_(bell(2093,.6),28.05,.06);snore(28.25,.02);fx_(creak(.3,900,1200),29.05,.2)
for t in(29.75,30.1,30.5,31.0,31.6,32.2):fx_(sweep(420,900,.06),t,.06)
fx_(pad([36,43],2.6,.011),28.95,1);fx_(bell(2637,.6),31.33,.06);fx_(sc(),32.64,.25);fx_(thud(48,.8,6),32.66,.55)
# --- the milk
clip(33.58,.2);fx_(pop(360),33.9,.12);fx_(creak(.35,700,1000),34.5,.18);fx_(whoosh(.3),34.9,.25);fanfare(35.15,.04,(64,67,72));pourm(36.2,1.15);fx_(bell(1568,.9),36.1,.05);fx_(creak(.3,900,1200),37.75,.18);fx_(bell(2093,.6),39.7,.06)
for i in range(4):fx_(thud(120-i*8,.14,26),40.6+i*.14,.4);fx_(sweep(240,420,.07),40.63+i*.14,.07)
fx_(pop(600),41.2,.14);fx_(bell(1976,.7),41.25,.06)
# --- meditation
gong(41.8,.14);birds(42.0,43.6,.008);fx_(whoosh(.35),43.85,.25);fx_(sc(),43.95,.12);fx_(whoosh(.3),44.6,.2)
for i,m in enumerate((72,76,79,84)):fx_(bell(440*2**((m-69)/12),1.2),44.7+i*.22,.05)
x_=T(.95);fx_(F(R(.95),[400,1800],'band')*np.sin(np.pi*x_/.95),46.85,.06)
fx_(bell(1047,1.6),47.9,.05);fx_(bell(1319,1.6),49.2,.05);fx_(pop(500),50.24,.14);fx_(thud(50,.5,8),50.26,.4)
for t in np.arange(50.75,52.9,.17):fx_(F(R(.06),[500,2200],'band')*np.exp(-T(.06)*50),t,.1)
for t in np.arange(50.8,52.6,.34):fx_(thud(58,.22,14),t,.3)
fx_(sweep(300,1000,.5),52.1,.05);fx_(whoosh(.3),52.9,.35);gong(53.23,.55);fx_(thud(44,1.0,4),53.23,.6);snore(55.1,.025);fx_(pop(380),55.97,.18);fx_(thud(46,.8,6),55.97,.5);fx_(creak(.3,900,1200),55.6,.16)
fx_(pad([36,43],3.2,.012),56.0,1);fx_(bell(2093,.6),59.0,.06);fx_(sweep(880,440,.35),59.35,.03)
# --- the show
fx_(crowd(2.3,.16),60.1);fx_(thud(45,1.0,4),60.13,.55);shout(62.3,1.4,.05);fx_(crowd(1.6,.13),62.3);clip(63.88,.15);snore(64.45,.05);snore(65.5-.35,.04)
fx_(crowd(2.0,.1),65.85);fx_(bell(1568,.8),66.4,.07);fx_(bell(2093,.8),66.5,.06);fx_(pad([41,48,53],2.3,.013),67.6,1)
for t in(67.7,68.3,68.9,69.5):fx_(thud(56,.22,14),t,.3);fx_(thud(50,.22,14),t+.14,.2)
fx_(whoosh(.3),70.1,.25);fx_(click(),70.45,.35);fx_(sweep(1900,2100,.35),70.6,.012);clip(71.2,.12);fx_(whoosh(.3),71.95,.2);fx_(crowd(1.0,.05),72.0);fx_(sc(),73.28,.25);fx_(thud(44,1.1,4),73.3,.7)
# silence: only a clock and the blanket
for i in range(5):fx_(click(),74.45+i*.5,.28)
for t in(74.7,74.85,75.2,75.33,75.5):fx_(F(R(.06),[500,2200],'band')*np.exp(-T(.06)*50),t,.14)
fx_(pop(620),75.95,.18);fx_(creak(.3,1200,1700),76.0,.12);fx_(whoosh(.35),77.15,.3);fx_(F(R(.25),[400,2400],'band')*np.linspace(0,1,int(.25*SR)),77.28,.06)
wail(77.52,1.5,.06);fx_(thud(42,1.1,4),77.52,.8);wail(79.05,1.2,.06);wail(81.7,1.0,.045);wail(82.8,1.05,.04)
for t in(79.15,79.31,79.47):fx_(F(R(.45),[1500,9000],'band')*np.exp(-T(.45)*9),t,.16);fx_(thud(60,.4,9),t,.55)
glass(79.2,18,.06);fx_(crowd(1.2,.1),79.3);glass(80.95,7,.08);crunch(80.95,.3);fx_(bell(1319,.6),82.05,.06);fx_(sweep(420,230,.5),82.35,.05)
# --- caught
for i in range(3):fx_(thud(62,.2,18),84.05+i*.33,.45)
fx_(whoosh(.5),85.25,.3);fx_(thud(46,.8,6),85.9,.45);fx_(pad([36,43],5.2,.013),86.0,1);fx_(creak(.3,900,1200),86.4,.18);fx_(bell(2093,.6),88.35,.06)
for t in(88.0,88.5,88.95):fx_(sweep(420,900,.06),t,.05)
for t in(90.1,90.55,91.0):fx_(click(),t,.3);fx_(pop(420),t+.03,.08)
ringtone(91.45,.8);ringtone(92.5,.75);fx_(click(),93.42,.3);fx_(pad([41,48,53],2.1,.013),93.45,1)
for t in(93.6,94.2,94.8):fx_(thud(56,.22,14),t,.3);fx_(thud(50,.22,14),t+.14,.2)
fx_(F(R(.7),[400,2400],'band')*np.linspace(0,1,int(.7*SR)),95.95,.08);shout(96.77,1.0,.07);wail(96.78,.9,.05)
fx_(whoosh(.35),97.72,.4);fx_(thud(50,.8,6),97.85,.6);fx_(thud(50,.8,6),98.72,.8);fx_(brass(50,.3),98.72,.06);fx_(brass(46,.7),99.0,.06);clip(99.3,.5)
for i in range(13):fx_(click(),99.48+1.05*(1-(1-i/12)**.455),.16)
fx_(thud(46,1.1,4),100.5,.6);fx_(pad([41,48,53],2.7,.014),100.5,1)
SC=[('sneak',6.55,11.9),('show',11.95,13.1),('sneak',13.2,15.15),('sneak',16.35,21.0),('sneak',23.1,32.6),('studio',33.6,41.7),('sneak',50.75,52.9),('sneak',56.1,60.0),('show',60.13,63.85),('show',65.85,70.0),('sneak',70.1,73.25),('show',79.1,83.9),('sneak',84.0,95.6),('show',96.77,97.75),('sneak',100.5,103.25)]
SC=[(k,at(a),at(b)) for k,a,b in SC];put=put0
tail=src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(97*SR)').replace('62.74',str(round(at(103.2),3)))
exec(tail)
