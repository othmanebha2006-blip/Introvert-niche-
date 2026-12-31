# mix of the Eazy-E episode. usage: audio_ez.py voice.wav spin_stem.wav out.wav [cuts.json from tighten.py]   (instruments as in audio_snoop.py, effects as in audio_em.py and audio_sb.py)
import sys,os,json
CUT=json.load(open(sys.argv[4])) if len(sys.argv)>4 else []
def at(t):
    # time in the first voice track -> time after the pauses were cut
    d=0
    for a,b,m in CUT:
        if t>=b:d+=b-a-m
        elif t>a:d+=(t-a)*(1-m/(b-a))
    return t-d
D_=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(D_,'audio_snoop.py')).read().replace('63.1*SR',f'{at(103.3)}*SR');em=open(os.path.join(D_,'audio_em.py')).read();sb=open(os.path.join(D_,'audio_sb.py')).read()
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
# --- the secret
fx_(sweep(300,90,.3),7.02,.06);fx_(thud(70,.4,9),7.1,.4);fx_(thud(44,.9,5),7.63,.7);fx_(sc(),7.65,.2);clip(8.51,.25);fx_(whoosh(.4),8.7,.25)
# --- nine in the morning
clip(10.08,.25);birds(10.2,11.6,.012)
for k in range(5):fx_(click(),10.3+k*.27,.2)
fx_(whoosh(.3),11.7,.2);fx_(whoosh(1.2,200,1600),12.75,.3)
for i in range(8):fx_(click(),12.9+i*.14,.12)
fx_(whoosh(.35),14.37,.2);fx_(whoosh(.35),15.2,.2);fx_(bell(1568,.8),16.45,.08);fx_(bell(2093,.8),16.55,.07);clip(17.4,.2)
for t in(17.75,18.35,18.95):sob(t)
# --- breakfast
clip(19.65,.25);birds(19.8,21.0,.012);fx_(pop(420),21.45,.12);fx_(whoosh(.35),21.6,.25);fx_(thud(80,.3,14),22.38,.4);fx_(sweep(500,260,.8),23.5,.03);fx_(sweep(420,240,.7),23.7,.02);clip(24.47,.2);crunch(25.2,.2);bite(25.6,3);fx_(thud(50,.6,6),26.2,.4)
# --- the sixty-four
clip(27.23,.25);fx_(pad([36,43],3.4,.012),27.25,1);fx_(pad([36,43],4.4,.010),30.7,1);fx_(pad([36,43],5,.010),35.1,1);fx_(pad([36,43],5,.010),40.1,1)
for t in np.arange(29.14,30.6,.49):boing(t)
for t in np.arange(30.7,32.6,.49):boing(t,.03)
fx_(sweep(200,700,1.2),30.95,.03);fx_(pop(300),32.35,.16);fx_(whoosh(.3),33.05,.2);fx_(bell(2093,.6),35.1,.06);fx_(creak(.35,900,1200),35.75,.2);fx_(whoosh(.35),36.95,.25);fx_(bell(2637,.6),39.1,.05)
fx_(sc(),39.92,.25);fx_(thud(48,.8,6),39.95,.5);fx_(thud(55,.5,8),42.72,.3);fx_(thud(42,1.1,4),43.97,.75);fx_(sweep(900,200,.6),44.0,.04)
# --- the studio
clip(45.6,.25)
for a,n in((48.55,7),(50.7,3),(52.12,3)):fx_(whoosh(.18),a-.03,.2);bite(a+.05,n)
for a in(47.09,49.93,51.23):fx_(whoosh(.18),a-.03,.2);fx_(click(),a+.03,.25)
for i in range(8):fx_(click(),52.78+i*.13,.22)
fx_(bell(880,.8),53.75,.06)
for i in range(4):fx_(mar(72+i*3,.35),53.9+i*.17,.09)
fx_(thud(46,.8,6),54.72,.45);fx_(sweep(180,80,.6),55.3,.06);clip(56.52,.2);sob(57.9);fx_(whoosh(.3),58.85,.2);fx_(thud(48,.8,6),60.2,.5);fanfare(60.25,.045)
# --- the show
fx_(crowd(2.3,.15),61.95);fx_(thud(45,1.0,4),61.97,.55);clip(64.14,.2);sob(64.6);fx_(crowd(2.5,.17),65.85);clip(68.31,.3);fx_(pad([45,52,57],1.6,.013),68.35,1)
for t in np.arange(68.45,69.8,.34):fx_(thud(58,.22,14),t,.3)
fx_(thud(44,1.1,4),69.88,.75);fx_(sc(),69.9,.2);fx_(crowd(1.6,.15),69.95);fanfare(69.95,.055);fx_(whoosh(.3),71.4,.2);fx_(bell(1568,.8),71.8,.06);fx_(crowd(3.0,.13),73.15)
for i in range(4):fx_(click(),74.4+i*.43,.25)
fx_(crowd(1.5,.17),76.1);fx_(F(R(.5),[2500,9000],'band')*np.exp(-T(.5)*7),76.12,.14);fx_(sweep(500,90,.8),77.7,.05)
for i in range(5):fx_(thud(62,.18,20),77.85+i*.17,.35)
fx_(thud(42,1.1,4),78.62,.6);fx_(creak(.35,900,1200),80.28,.25);fx_(pad([41,48,53],2.6,.013),81.1,1)
for t in(81.2,81.8,82.4):fx_(thud(56,.22,14),t,.3);fx_(thud(50,.22,14),t+.14,.2)
fx_(bell(2093,.6),84.7,.06);clip(85.18,.2);fx_(sweep(250,1300,1.1)*np.linspace(0,1,int(1.1*SR)),85.55,.05);fx_(thud(42,1.2,4),86.75,.8);fx_(sc(),86.77,.22);fanfare(86.8,.05);fx_(whoosh(.3),88.05,.25);clip(89.15,.25);fx_(sweep(420,260,.6),90.35,.03)
sob(91.3);fx_(pad([36,43,48],6.2,.014),91.7,1);fx_(thud(40,1.2,3),92.0,.5)
for t in(93.02,93.5,94.15,94.6):fx_(thud(38,.6,6),t,.8)
for t in np.arange(95.35,96.6,.45):fx_(thud(58,.22,14),t,.28);fx_(thud(52,.22,14),t+.14,.2)
fx_(bell(1319,1.0),96.75,.07);fx_(bell(1047,1.2),96.95,.07)
fx_(whoosh(.35),97.68,.4);fx_(thud(50,.8,6),98.5,.8);fx_(brass(50,.3),98.5,.06);fx_(brass(46,.7),98.78,.06);clip(98.98,.5)
for i in range(13):fx_(click(),99.15+1.05*(1-(1-i/12)**.455),.16)
fx_(thud(46,1.1,4),100.2,.6);fx_(pad([41,48,53],2.7,.014),100.2,1)
SC=[('sneak',6.65,12.6),('studio',12.65,17.35),('sneak',19.7,25.5),('studio',27.25,33.0),('sneak',33.05,39.88),('studio',45.65,56.5),('show',60.2,61.9),('show',61.97,68.25),('show',69.9,77.6),('sneak',78.7,85.5),('show',86.78,89.1),('sneak',91.7,97.6),('sneak',100.2,103.2)]
SC=[(k,at(a),at(b)) for k,a,b in SC];put=put0
tail=src[f:].replace("(-7.0 if st=='show' else -8.5)","(-8.0 if st=='show' else -8.8)").replace('5.7*SR):int(57*SR)','5.7*SR):int(92*SR)').replace('62.74',str(round(at(103.15),3)))
exec(tail)
