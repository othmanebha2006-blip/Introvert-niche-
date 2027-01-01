# mix of the Future episode. usage: audio_fu.py voice.wav spin_stem.wav out.wav [cuts.json from tighten.py]   (instruments as in audio_snoop.py, effects as in audio_em.py and audio_sb.py)
import sys,os,json
CUT=json.load(open(sys.argv[4])) if len(sys.argv)>4 else []
def at(t):
    # time in the first voice track -> time after the pauses were cut
    d=0
    for a,b,m in CUT:
        if t>=b:d+=b-a-m
        elif t>a:d+=(t-a)*(1-m/(b-a))
    return t-d
D_=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(D_,'audio_snoop.py')).read().replace('63.1*SR',f'{at(121.3)}*SR');em=open(os.path.join(D_,'audio_em.py')).read();sb=open(os.path.join(D_,'audio_sb.py')).read()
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
def heartb(t,n=2,g=.3):
    for i in range(n):fx_(thud(58,.2,16),t+i*.55,g);fx_(thud(50,.2,16),t+i*.55+.16,g*.7)
def knob(t,n,d):
    for i in range(n):fx_(click(),t+d*i/n,.16)
def paper(t,g=.1):fx_(F(R(.12),[1800,7500],'band')*np.exp(-T(.12)*28),t,g)
def arp(t,L,s=.09,g=.05,d=.9):
    for i,m in enumerate(L):fx_(bell(440*2**((m-69)/12),d),t+i*s,g)
# --- the girlfriend
birds(6.3,7.4,.006);arp(7.5,(72,76,79,84),.14,.045);fx_(pop(620),8.55,.14);ping(8.62,.06);arp(9.9,(76,79,84,88),.07,.055);fx_(pop(420),9.86,.14)
fx_(whoosh(.25),11.3,.2);fx_(pad([36,43],1.5,.014),11.05,1);feet(11.2,6,.22,.06)
# --- nine in the morning
clip(12.6,.2);birds(12.7,15.8,.008);feet(14.4,10,.09,.1);fx_(pop(500),15.96,.12);fx_(pad([36,43],2.1,.012),17.65,1);fx_(pop(300),18.95,.14);fx_(sc(),19.95,.2);fx_(thud(48,.7,7),20.02,.5);fx_(sweep(520,280,.25),22.35,.05);feet(23.2,10,.09,.07);fx_(pop(620),23.5,.14)
# --- eleven, the studio
clip(24.2,.2);fx_(creak(.25,700,1000),24.5,.06)
for k in np.arange(26.05,27.7,.085):fx_(click(),k,.12)
fx_(thud(70,.3,12),27.72,.5)
for k in np.arange(28.5,29.95,.07):fx_(click(),k,.08)
ping(30.0,.09);boing(30.55,.03)
for a,p in((31.6,420),(31.75,500),(31.9,620)):fx_(pop(p),a,.14)
fx_(pop(300),34.55,.1);fx_(bell(1319,.5),36.3,.05);fx_(sweep(300,1300,.35),37.32,.045)
for k in range(6):paper(37.35+k*.07,.12)
fx_(thud(60,.3,12),37.85,.35);snore(38.95,.012);fx_(whoosh(.35),40.1,.2);fx_(thud(46,.9,5),40.7,.55)
for k in range(13):paper(41.75+k*.1,.14)
# --- lunch
clip(43.15,.2);clink(43.4,.07);ringtone(44.5,.5,.035);fx_(F(R(.4),[90,260],'band')*(1+np.sign(np.sin(2*np.pi*27*T(.4)))),44.5,.14);ping(45.0,.06)
fx_(pad([36,43],1.5,.013),45.65,1);fx_(pop(500),47.2,.12);fx_(pop(360),48.65,.14);fx_(pad([36,43],1.3,.012),49.8,1);fx_(sc(),52.67,.2);fx_(thud(48,.8,6),52.72,.6)
fx_(creak(.2,900,1300),54.25,.08);heartb(55.75,3,.3);fx_(pad([36,43],1.4,.013),57.3,1)
for a,m in((59.55,79),(59.8,83),(60.05,86)):arp(a,(m,),.1,.08);fx_(pop(620),a,.12)
clink(61.36,.16);heartb(61.85,2,.35);fx_(thud(42,1.1,4),62.62,.38)
# --- five, the booth
clip(63.2,.2);fx_(whoosh(.25),64.2,.14);fx_(creak(.3,500,800),66.3,.07);fx_(bell(880,.4),66.95,.05);heartb(67.9,2,.28);arp(69.75,(84,88,91),.12,.035)
knob(71.2,13,.85);fx_(sweep(140,900,.95),71.2,.05);fx_(thud(50,.8,6),72.35,.6)
for i,m in enumerate((45,45,48,43)):fx_(thud(440*2**((m-57)/12)/2,.45,6),72.45+i*.56,.42)
fx_(pad([45,52,57],2.3,.014),72.4,1)
for a in(74.9,75.4,75.9):sob(a,.02)
fx_(sc(),76.2,.12);fanfare(76.25,.045,(60,64,67))
# --- ten, Atlanta
clip(77.3,.2);fx_(crowd(2.2,.13),77.35);fx_(thud(45,1.0,4),77.35,.5);fx_(crowd(1.0,.06),79.5)
for k in range(9):fx_(pop(700+40*(k%3)),80.75+k*.16,.07)
for k in range(7):fx_(click(),83.3+k*.09,.14)
ping(84.02,.08);ping(84.4,.06);feet(85.1,8,.1,.08);fx_(crowd(1.4,.09),85.1);fx_(bell(1976,.4),87.2,.02)
fx_(pad([36,43],1.4,.013),87.4,1);fx_(crowd(1.2,.05),89.0);fx_(sc(),89.55,.14);arp(89.7,(76,79,84),.09,.045);heartb(90.75,2,.4);fx_(pop(620),91.97,.14);fx_(whoosh(.25),92.0,.2);fx_(sc(),92.42,.2);fx_(thud(48,.8,6),92.47,.6)
fx_(sweep(1100,300,.85),93.25,.045);fx_(thud(70,.3,12),94.08,.4);arp(94.1,(88,84,79),.08,.05);fx_(creak(.2,900,1300),94.75,.08);fx_(pad([33,40],3.0,.015),94.7,1);heartb(95.85,1,.4);fx_(thud(42,1.1,4),96.55,.38)
# --- you say it
fx_(whoosh(.3),99.25,.18);fx_(whoosh(.3),100.5,.18);fx_(pop(500),101.85,.14)
for k in np.arange(101.9,104.0,.35):fx_(click(),k,.13)
fx_(pop(300),104.95,.14)
for i in range(3):
    for k in range(3):fx_(bell(4200,.05),105.9+i*.3+k*.055,.022)
fx_(sweep(620,180,.8),106.6,.045);feet(106.6,10,.1,.08);fx_(pad([36,43],3.6,.013),107.8,1);fx_(thud(80,.25,14),108.6,.3);fx_(bell(2637,.9),111.55,.06)
fx_(whoosh(.3),111.95,.2);fx_(thud(50,.8,6),112.27,.9);fx_(creak(.15,500,700),112.68,.12);fx_(click(),112.84,.7);fx_(thud(160,.15,26),112.85,.55);fx_(pad([36,43],2.9,.013),113.0,1)
paper(113.7,.1);paper(114.1,.08)
# --- the score
fx_(whoosh(.35),115.9,.4);fx_(thud(50,.8,6),115.98,.55);fx_(thud(50,.8,6),116.69,.8);fx_(brass(50,.3),116.69,.06);fx_(brass(46,.7),116.95,.06);clip(117.3,.45)
for i in range(13):fx_(click(),117.53+1.05*(1-(1-i/12)**.455),.16)
fx_(thud(46,1.1,4),118.55,.6);fx_(pad([41,48,53],2.6,.014),118.55,1)
SC=[('sneak',6.3,12.5),('sneak',12.65,19.9),('sneak',21.1,24.1),('studio',24.3,31.5),('studio',32.8,43.0),('studio',43.2,52.6),('sneak',53.7,61.3),('studio',63.3,72.3),('show',77.35,86.6),('show',88.95,92.4),('sneak',94.7,96.5),('sneak',99.3,105.8),('sneak',107.8,115.9),('sneak',118.55,121.0)]
SC=[(k,at(a),at(b)) for k,a,b in SC];put=put0
tail=src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(115.5*SR)').replace('62.74',str(round(at(121.0),3)))
exec(tail)
