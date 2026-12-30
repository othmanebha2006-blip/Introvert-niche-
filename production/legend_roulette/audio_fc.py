# mix of the 50 Cent episode. usage: audio_fc.py voice.wav spin_stem.wav out.wav [cuts.json from tighten.py]   (instruments as in audio_snoop.py, effects as in audio_em.py and audio_sb.py)
import sys,os,json
CUT=json.load(open(sys.argv[4])) if len(sys.argv)>4 else []
def at(t):
    # time in the first voice track -> time after the pauses were cut
    d=0
    for a,b,m in CUT:
        if t>=b:d+=b-a-m
        elif t>a:d+=(t-a)*(1-m/(b-a))
    return t-d
D_=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(D_,'audio_snoop.py')).read().replace('63.1*SR',f'{at(96.9)}*SR');em=open(os.path.join(D_,'audio_em.py')).read();sb=open(os.path.join(D_,'audio_sb.py')).read()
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
# --- the secret
fx_(thud(50,.8,6),5.64,.5);clip(6.72,.2);fx_(bell(1568,.6),6.85,.05);fx_(bell(2093,.6),6.95,.05);clip(8.18,.4);fx_(thud(62,.45,8),8.62,.5);fx_(sweep(300,900,.3),9.35,.03);fx_(whoosh(.35),9.3,.2)
# --- the cake
clip(10.32,.25);birds(10.5,11.9,.012);fx_(sweep(300,1400,1.1),10.5,.022)
for k in range(9):fx_(thud(95+8*(k%2),.1,28),13.08+k*.14,.22+.012*k)
fx_(sweep(120,520,.9)*np.linspace(0,1,int(.9*SR)),13.55,.06);fx_(pop(260),14.55,.22);fx_(thud(48,.8,6),14.56,.6);fanfare(14.6,.05);fx_(F(R(.5),[2500,9000],'band')*np.exp(-T(.5)*7),14.56,.14);fx_(whoosh(.5),14.8,.2)
# --- the car
clip(17.2,.25);fx_(pad([36,43],4.4,.012),17.2,1);fx_(pad([36,43],4.4,.012),21.8,1);fx_(pad([36,43],5.2,.012),26.4,1)
fx_(creak(.35,900,1200),19.0,.25);fx_(bell(2093,.7),23.12,.08);fx_(bell(2637,.7),23.2,.07);fx_(thud(55,.5,8),24.72,.35);fx_(whoosh(.7,200,1800),25.7,.35);fx_(sweep(900,500,.25),26.05,.03);fx_(sc(),27.62,.2);clip(27.68,.35);fx_(bell(880,.7),28.0,.07);fx_(thud(46,.9,5),31.02,.45)
# --- the shop
clip(31.72,.3);fx_(bell(1319,.8),31.8,.07);fx_(bell(1047,.8),32.0,.07);fx_(mar(76,.5),34.5,.10);fx_(mar(83,.5),34.62,.10);fx_(pop(500),38.2,.12)
fx_(thud(48,.8,6),39.21,.6);fx_(neigh(),39.28,.13);fanfare(39.25,.05);hoof(39.6,7);fx_(sc(),40.52,.2);printer(40.72,1.75,.075);register(42.1)
# --- the party
clip(42.5,.2);fx_(crowd(1.5,.15),43.66);fx_(pop(300),43.68,.2);fx_(pop(380),43.8,.2);fanfare(43.7,.06);fx_(F(R(.5),[2500,9000],'band')*np.exp(-T(.5)*7),43.69,.12);fx_(sweep(130,500,.9)*np.linspace(0,1,int(.9*SR)),45.72,.05);fx_(thud(44,1.1,4),46.64,.75);fx_(sc(),46.66,.22);clip(47.79,.2);fx_(thud(60,.5,8),48.9,.4)
fx_(whoosh(.3),52.3,.2);fx_(sweep(500,350,.5),53.1,.025);fx_(neigh(.5),54.12,.06);fx_(pop(700),54.45,.06)
for i,m in enumerate((72,76,79,84)):fx_(bell(note(m),1.0),55.62+i*.07,.055)
clip(57.4,.35);fx_(neigh(),57.5,.10);hoof(57.6,14,.14,.2);register(59.3)
# --- New York
fx_(crowd(3.2,.13),59.88);fx_(thud(45,1.0,4),59.9,.5);fx_(crowd(1.0,.10),63.9);fx_(sc(),64.82,.2);fx_(thud(48,.8,5),66.31,.6);fx_(crowd(2.0,.15),66.31);fanfare(66.32,.05);fx_(crowd(2.3,.13),68.06)
fx_(sweep(700,420,.7),70.35,.02);clip(71.28,.25);fx_(crowd(1.6,.06),71.3);fx_(pad([45,52,57],2.4,.012),73.1,1);fx_(sweep(300,900,.25),76.35,.04);fx_(bell(2093,.6),77.0,.06);clip(77.55,.35);fx_(thud(50,.7,6),77.6,.5)
for t in(79.55,79.95,80.45,80.8,81.15):fx_(click(),t,.16)
fx_(sweep(420,90,.9),81.7,.05);fx_(thud(44,1.2,3.5),82.62,.55);fx_(crowd(.9,.05),82.7)
for t in np.arange(83.8,85.9,.5):fx_(thud(58,.22,14),t,.28);fx_(thud(52,.22,14),t+.14,.2)
fx_(thud(40,1.2,3),85.0,.5)
printer(86.1,1.05,.11);fx_(whoosh(.8,300,2600),86.2,.3);register(87.15);fx_(thud(58,.4,9),88.55,.4);fx_(thud(44,1.1,4),90.05,.7);fx_(sc(),90.06,.2)
fx_(whoosh(.35),91.12,.4);fx_(thud(50,.8,6),91.8,.8);fx_(brass(50,.35),91.8,.06);fx_(brass(46,.9),92.1,.06);clip(92.8,.5)
for i in range(13):fx_(click(),92.95+1.05*(1-(1-i/12)**.455),.16)
fx_(thud(46,1.1,4),94.0,.6);fx_(pad([41,48,53],2.7,.014),94.0,1)
SC=[('sneak',6.72,10.3),('studio',10.34,13.04),('studio',17.25,25.6),('studio',31.76,39.2),('show',39.24,40.56),('show',43.7,46.6),('sneak',47.8,54.85),('show',55.6,59.85),('show',59.92,64.8),('show',66.33,70.2),('sneak',73.05,81.7),('show',86.1,89.5),('sneak',94.05,96.8)]
SC=[(k,at(a),at(b)) for k,a,b in SC];put=put0
tail=src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(84*SR)').replace('62.74',str(round(at(96.75),3)))
exec(tail)
