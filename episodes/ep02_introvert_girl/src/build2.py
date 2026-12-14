from common import *
import common
FEET=900   # feet line (keeps characters above TikTok bottom UI)

# ---------------- battery ----------------
def BK():
    K=[(T('battery'),100),(T('eighty'),80),(T('sixty'),60),(T('thirty-five'),35),(T('twenty',T('her mom')),20),
       (T('two percent'),2),(T('ten percent'),10),(T('thirty',T('ten percent')),30),(T('sixty',T('ten percent')),60),
       (T('one hundred'),100)]
    return K
KEYS=BK()
TDR0=T('forty minutes in'); TDR1=T('five percent')
def battery_val(t):
    if t<KEYS[0][0]: return None
    v=KEYS[0][1]
    for (tk,val) in KEYS[1:]:
        if t>=tk: 
            prev=v; p=ease((t-tk)/0.35); v=prev+(val-prev)*p
    if t>=TDR0:
        p=min(1,(t-TDR0)/(TDR1-TDR0)); v=100+(5-100)*p
    if t>=T('full'):
        v=5+95*ease((t-T('full'))/0.5)
    return v
def battery(x,y,t,sc=1.0,label=True):
    v=battery_val(t)
    if v is None: return ''
    k=popk(t,T('battery'),0.25)
    col='#4cd16b' if v>50 else ('#f2c230' if v>20 else '#ff4b4b')
    blinkon = v<8 and (int(t*4)%2==0)
    w=110; h=44; fw=max(4,(w-12)*v/100)
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc*k:.3f})">'
    if v>=99: s+=f'<rect x="{-w/2-10}" y="{-h/2-10}" width="{w+28}" height="{h+20}" rx="16" fill="#7dff9a" opacity="{0.25+0.15*math.sin(t*8):.2f}"/>'
    s+=f'<rect x="{-w/2+3}" y="{-h/2+4}" width="{w}" height="{h}" rx="10" fill="{OL}" opacity=".85"/>'
    s+=f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="{OL}" stroke-width="5"/>'
    s+=f'<rect x="{w/2}" y="-9" width="9" height="18" rx="3" fill="{OL}"/>'
    s+=f'<rect x="{-w/2+6}" y="{-h/2+6}" width="{fw:.1f}" height="{h-12}" rx="5" fill="{col}" opacity="{0.35 if blinkon else 1}"/>'
    s+=f'<text x="0" y="8" font-family="Montserrat" font-weight="900" font-size="21" fill="#fff" stroke="{OL}" stroke-width="5" paint-order="stroke" text-anchor="middle">{int(round(v))}%</text>'
    if label: s+=f'<text x="0" y="{-h/2-9}" font-family="Montserrat" font-weight="800" font-size="12" fill="#fff" stroke="{OL}" stroke-width="4" paint-order="stroke" text-anchor="middle">SOCIAL BATTERY</text>'
    # delta popups
    for (tk,val),(tp,pv) in zip(KEYS[1:],KEYS[:-1]):
        d=val-pv
        if tk<=t<tk+0.9:
            p=(t-tk)/0.9
            s+=f'<text x="{w/2+22}" y="{-6-30*p:.1f}" font-family="Montserrat" font-weight="900" font-size="20" fill="{"#ff4b4b" if d<0 else "#4cd16b"}" stroke="{OL}" stroke-width="5" paint-order="stroke" opacity="{1-p:.2f}">{"+" if d>0 else ""}{d}%</text>'
    return s+'</g>'

def place(svg,x,y,sc): return C.place(svg,x,y,sc)
def mia(t,**kw): return G.girl('mia',t,blink=kw.pop('blink',blink(t,0.7)),**kw)
def you(t,**kw): return C.you(t,blink=kw.pop('blink',blink(t,1.9)),**kw)

# ---------------- reel ----------------
REEL=['sofia','valentina','lily','nora','mia']
def reel_scene(t,t0,t_land,final,panel_bg):
    """vertical slot reel of full characters in the right half"""
    cx=432; top=200; bot=FEET+30; card=780
    order=[n for n in REEL if n!=final]
    seq=[]
    for i in range(14): seq.append(order[i%len(order)])
    seq.append(final)
    D=card*(len(seq)-1)
    f=lambda u:1-(1-u)**3.2
    if t<t0: pos=0; speed=0
    elif t<t_land:
        u=(t-t0)/(t_land-t0)
        pos=D*f(u); speed=D*(f(min(1,u+1/60/(t_land-t0)))-f(u))
    else:
        pos=D; speed=0
    over=0
    if t>=t_land:
        dt=t-t_land; over=-38*math.sin(dt*16)*math.exp(-dt*7)
    s=f'<clipPath id="rc"><path d="M{SPL_T+4} {top} L576 {top} L576 {bot} L{SPL_B+4} {bot} Z"/></clipPath>'
    blur=min(7,speed*0.045)
    s+=f'<filter id="mb" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="0 {blur:.1f}"/></filter>'
    s+='<g clip-path="url(#rc)">'
    def figs(off):
        g=''
        for i,n in enumerate(seq):
            yy=FEET+i*(-card)+pos+over+off
            if yy<top-60 or yy-card*0.95>bot+600: continue
            landed = t>=t_land and n==final and i==len(seq)-1
            fig=G.girl(n,t,blink=blink(t,0.3),mouth_='smile' if not landed else ('grin' if t<t_land+0.8 else 'smile'),
                       armR='wave' if landed and t<t_land+1.4 else 'down',happy=landed and t<t_land+0.7)
            g+=B.shadow(cx,yy,70,0.2)+place(fig,cx,yy,GS)
        return g
    if speed>2:
        # shutter-style motion trail: faded ghosts behind the motion + light vertical blur
        for k,op in ((0.66,0.22),(0.33,0.38)):
            s+=f'<g opacity="{op}" filter="url(#mb)">{figs(-speed*k)}</g>'
        s+=f'<g filter="url(#mb)">{figs(0)}</g>' if blur>0.6 else figs(0)
    else:
        s+=figs(0)
    s+='</g>'
    if t_land<=t<t_land+0.45:
        p=(t-t_land)/0.45
        s+=f'<circle cx="{cx}" cy="560" r="{60+260*p:.0f}" fill="none" stroke="#fff" stroke-width="{18*(1-p):.1f}" opacity="{1-p:.2f}"/>'
        s+=f'<path d="M{SPL_T+4} {top} L576 {top} L576 {bot} L{SPL_B+4} {bot} Z" fill="#fff" opacity="{0.55*(1-p):.2f}"/>'
        for i in range(8):
            a=i*math.pi/4; r=70+150*eout(p)
            s+=sparkle(cx+math.cos(a)*r,560+math.sin(a)*r*1.3,1.1*(1-p)+0.3,1-p)
    return s

SPL_T=300; SPL_B=276
def split_bg(t,right):
    s=right
    s+=f'<clipPath id="lp"><path d="M0 0 L{SPL_T} 0 L{SPL_B} 1024 L0 1024 Z"/></clipPath><g clip-path="url(#lp)">{B.pinstripe(t=t)}</g>'
    s+=f'<path d="M{SPL_T} 0 L{SPL_B} 1024" stroke="{OL}" stroke-width="8"/><path d="M{SPL_T} 0 L{SPL_B} 1024" stroke="#fff" stroke-width="3" stroke-dasharray="14 10"/>'
    return s

def S_hook(t):
    s=split_bg(t,B.gingham('#efe6ff','#ddd0ff'))
    k=popk(t,0.03,0.3)
    if k>0:
        y=you(t,mouth='smirk',armL='pocket',look=8)
        s+=f'<g transform="translate(144 {FEET}) scale({k:.3f}) translate(-144 {-FEET})">'+B.shadow(144,FEET,80)+place(y,144,FEET,GY)+'</g>'
    s+=reel_scene(t,T('dating')+0.1,T('an',2)-0.06,'mia',None)
    s+=title(288,215,'WHAT IF?',t,0.12,70)
    s+=sticker(144,318,'YOU',t,0.2,'slate',26)
    s+=sticker(424,318,'INTROVERT 🎧',t,T('introvert'),'yellow',26,rot=-3)
    return s

def S_profile(t):
    s=B.diag('#e7dcff','#f1eaff',off=t*18)+B.floor(840,'#d3c4f5')
    m=mia(t,mouth_='smile',happy=(T('her name')<t<T('mia')+0.6),armR='wave' if T('her name')-0.1<t<T("she's twenty-three")+0.2 else 'down',look=0)
    s+=B.shadow(288,FEET,110)+place(m,288,FEET,GS)
    s+=sticker(288,190,'MIA',t,T('mia'),'slate',32,t1=T('battery')-0.05)
    s+=sticker(288,240,'23 YEARS OLD ✓',t,T("she's twenty-three"),'white',24,rot=-2,t1=T('battery')-0.05)
    s+=sticker(150,400,'HEADPHONES 🎧',t,T("she's twenty-three")+0.6,'white',18,rot=-4)
    s+=battery(288,300,t,1.15)
    if t>=T('battery'):
        p=(t-T('battery'))/0.6
        if p<1:
            for i in range(6):
                a=i*1.05; r=40+90*p
                s+=sparkle(288+math.cos(a)*r*1.4,300+math.sin(a)*r,0.8*(1-p)+0.2,1-p)
    return s

def office_bg(t):
    s=B.rect('#eaf1f7')
    for x in range(0,W,44): s+=f'<rect x="{x}" y="0" width="22" height="700" fill="#e1eaf2"/>'
    s+=B.window(330,150,170,180,sky='#bfe3ff',moon=False,day=True)
    s+=B.clock(130,190,38,'9:00')
    s+=B.floor(700,'#b9c3cf')
    # desk + monitor
    s+=f'<rect x="20" y="640" width="250" height="20" rx="6" fill="#a87a52" stroke="{OL}" stroke-width="5"/><rect x="40" y="660" width="16" height="200" fill="#8a6040" stroke="{OL}" stroke-width="4"/><rect x="236" y="660" width="16" height="200" fill="#8a6040" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="60" y="540" width="130" height="90" rx="8" fill="#2b2d3d" stroke="{OL}" stroke-width="5"/><rect x="70" y="550" width="110" height="68" rx="4" fill="#8fd3ff"/><rect x="115" y="630" width="20" height="12" fill="#2b2d3d"/>'
    s+=f'<path d="M480 700 L470 610 L520 610 L510 700 Z" fill="#e8704f" stroke="{OL}" stroke-width="5"/><circle cx="480" cy="580" r="34" fill="#57c27a" stroke="{OL}" stroke-width="5"/><circle cx="512" cy="560" r="28" fill="#4bb06c" stroke="{OL}" stroke-width="5"/>'
    return s

def S_work(t):
    s=office_bg(t)
    tc=T('a coworker'); tq=T('quick call'); tg=T('the group chat'); t35=T('thirty-five')
    tired=t>=T('sixty')
    m=mia(t,mouth_='tired' if tired else 'closed',tired=tired,look=12 if tc<=t<tg else (8 if t>=tg else 0),armR='hold' if t>=tg else 'down',itemR='phone' if t>=tg else None)
    s+=B.shadow(190,FEET,80)+place(m,190,FEET,GS)
    if tc<=t<tg+0.1:
        k=popk(t,tc,0.25)*(1 if t<tg else max(0,1-(t-tg)/0.1))
        s+=f'<g transform="translate(400 {FEET}) scale({k:.3f}) translate(-400 {-FEET})">'+bean(400,FEET,'#5a8cf0',t,False)+'</g>'
        s+=bubble(395,520,'Quick call? 📞',t,tq,24,200,'down-right',t1=tg-0.05)
    if t>=tg:
        n=min(47,int(max(0,t-tg)*40))
        msgs=[]
        names=['Sam','Leo','Ava','Kai','Zoe','Max']
        for i in range(min(5,n)):
            msgs.append((tg+i*0.12,f'{names[i%6]}: {["guys!!","who is coming?","LOL 😂","vote now 🗳️","@Mia ???"][i]}','in'))
        s+=phone_ui(380,500,0.5,t,msgs,header='Group Chat 👥 (6)',k=popk(t,tg,0.2))
        if n>0:
            kk=popk(t,tg+0.1,0.2)
            s+=f'<g transform="translate(440 370) scale({kk:.3f})"><circle r="26" fill="#ff3b30" stroke="{OL}" stroke-width="4"/><text y="8" font-family="Montserrat" font-weight="900" font-size="22" fill="#fff" text-anchor="middle">{n}</text></g>'
    s+=sticker(288,175,'MONDAY 9:00 AM',t,T('monday morning'),'yellow',24,rot=-2)
    s+=battery(190,300,t)
    return s

def home_bg(t,dark=0.0):
    s=B.rect('#ffe9d6')
    for x in range(0,W,40): s+=f'<rect x="{x}" y="0" width="18" height="720" fill="#ffdfc4"/>'
    s+=B.window(340,150,170,170,sky='#ffb37a',moon=False,day=True)
    s+=f'<rect x="60" y="180" width="120" height="90" rx="6" fill="#fff" stroke="{OL}" stroke-width="5"/>'+B.cloud(120,235,0.35)
    s+=B.floor(720,'#c99a6b')
    for x in range(0,W,72): s+=f'<path d="M{x} 720 L{x} 1024" stroke="#b5875a" stroke-width="4"/>'
    if dark>0: s+=f'<rect width="{W}" height="{H}" fill="#1b1838" opacity="{dark:.2f}"/>'
    return s

def call_ui(x,y,sc,t,ring,k=1):
    sh=3*math.sin(t*60) if ring else 0
    s=f'<g transform="translate({x+sh:.1f} {y}) scale({sc*k:.3f})">'
    s+=f'<rect x="-150" y="-280" width="300" height="560" rx="40" fill="#1c1a22" stroke="{OL}" stroke-width="6"/><rect x="-136" y="-262" width="272" height="524" rx="30" fill="#3b4766"/>'
    s+=f'<circle cx="0" cy="-130" r="56" fill="#f6c9a8" stroke="#fff" stroke-width="5"/><path d="M-56 -150 Q0 -230 56 -150 Q30 -175 -56 -150 Z" fill="#7a4a2a"/>'
    s+=f'<text x="0" y="-40" font-family="Montserrat" font-weight="900" font-size="38" fill="#fff" text-anchor="middle">Mom ❤️</text>'
    s+=f'<text x="0" y="0" font-family="Montserrat" font-weight="700" font-size="22" fill="#cfd6ea" text-anchor="middle">incoming call...</text>'
    s+=f'<circle cx="-70" cy="180" r="40" fill="#ff3b30"/><circle cx="70" cy="180" r="40" fill="#34c759"/>'
    s+=f'<text x="-70" y="192" font-size="34" text-anchor="middle">📵</text><text x="70" y="192" font-size="34" text-anchor="middle">📞</text>'
    if ring:
        for i in range(3):
            p=((t*1.5)+i/3)%1
            s+=f'<circle cx="0" cy="-130" r="{60+60*p:.0f}" fill="none" stroke="#fff" stroke-width="4" opacity="{1-p:.2f}"/>'
    return s+'</g>'

def S_mom(t):
    s=home_bg(t)
    tm=T('her mom calls'); tl=T('she lets it ring'); tt=T('then texts')
    m=mia(t,mouth_='tired',tired=True,look=-12 if tl<=t<tt else 10,armR='hold' if t>=tt else 'down',itemR='phone' if t>=tt else None)
    s+=B.shadow(180,FEET,80)+place(m,180,FEET,GS)
    if t<tt:
        s+=call_ui(390,480,0.5,t,True,k=popk(t,tm,0.2))
    else:
        s+=phone_ui(390,480,0.5,t,[(T("can't talk"),"Can't talk. What's up?",'out','Delivered')],header='Mom ❤️',k=1)
    s+=sticker(390,190,'LET IT RING 🔕',t,tl,'slate',22,rot=3,t1=tt-0.05)
    s+=battery(180,300,t)
    return s

def bedroom_bg(t,light=1.0):
    s=B.rect('#2e2a52')+B.window(330,140,170,170)
    s+=B.floor(720,'#3d3566')
    # bed
    s+=f'<rect x="300" y="640" width="250" height="120" rx="16" fill="#f0b8d0" stroke="{OL}" stroke-width="6"/><rect x="310" y="620" width="80" height="40" rx="14" fill="#fff" stroke="{OL}" stroke-width="5"/><rect x="300" y="740" width="250" height="40" rx="8" fill="#a77ad1" stroke="{OL}" stroke-width="6"/>'
    # lamp
    s+=f'<rect x="60" y="600" width="80" height="120" fill="#8a6a50" stroke="{OL}" stroke-width="5"/><rect x="95" y="520" width="10" height="80" fill="{OL}"/><path d="M60 520 L140 520 L120 470 L80 470 Z" fill="#ffe08a" stroke="{OL}" stroke-width="5"/>'
    if light>0: s+=f'<path d="M80 520 L120 520 L200 760 L0 760 Z" fill="#ffe08a" opacity="{0.25*light:.2f}"/><circle cx="100" cy="500" r="{90:.0f}" fill="#ffe08a" opacity="{0.25*light:.2f}"/>'
    return s

def S_friday(t):
    tlo=T('lights off'); th=T('hoodie on'); td=T('do not disturb')
    light=1-ease((t-tlo)/0.12) if t>=tlo else 1
    s=bedroom_bg(t,light)
    if t>=tlo: s+=f'<rect width="{W}" height="{H}" fill="#0b0a1c" opacity="{0.45*(1-light):.2f}"/>'
    hood=t>=th
    m=mia(t,mouth_='tired',tired=True,hood=hood,look=0)
    k=1
    if th<=t<th+0.25: k=1+0.06*math.sin((t-th)/0.25*math.pi)
    s+=B.shadow(230,FEET,80)+f'<g transform="translate(230 {FEET}) scale(1 {k:.3f}) translate(-230 {-FEET})">'+place(m,230,FEET,GS)+'</g>'
    s+=sticker(288,175,'FRIDAY NIGHT 🌙',t,T('by friday'),'yellow',24,rot=-2)
    s+=sticker(380,560,'LIGHTS OFF 💡',t,tlo,'white',18,rot=4,t1=th-0.05)
    s+=sticker(380,560,'HOODIE ON ✓',t,th,'white',18,rot=4,t1=td-0.05)
    s+=sticker(370,560,'🌙 DO NOT DISTURB',t,td,'slate',20,rot=3)
    s+=battery(230,300,t)
    return s

def S_text(t):
    s=B.diag('#dfe6ff','#eaefff',off=t*15)+B.floor(840,'#c9d3f2')
    tp=T('pizza'); tn=T('no talking'); tr=T('no reply')
    y=you(t,mouth='smirk' if t<tr else 'flat',armR='hold',itemR='phone',armL='pocket',look=12,tilt=-2)
    s+=B.shadow(150,FEET,80)+place(y,150,FEET,GY)
    msgs=[(tp,'Pizza? 🍕','out'),(tn,'No talking required.','out','Seen 👀' if t>=tr else 'Delivered')]
    s+=phone_ui(375,470,0.55,t,msgs,header='Mia 🎧',k=popk(t,T('then you text'),0.2))
    s+=sticker(375,190,'NO REPLY...',t,tr,'slate',22,rot=-3)
    if t>=tr:
        for i in range(3):
            on=int((t-tr)*3)%3==i
            s+=f'<circle cx="{150+i*18}" cy="330" r="6" fill="{"#fff" if on else "#9aa3c2"}" stroke="{OL}" stroke-width="2"/>'
    return s

def S_door(t):
    s=B.rect('#f3e3c8')
    for x in range(0,W,40): s+=f'<rect x="{x}" y="0" width="18" height="720" fill="#ecd7b6"/>'
    s+=B.floor(720,'#a9774f')
    ta=T("she's at your door"); tb=T('holding a blanket')
    # door frame
    s+=f'<rect x="80" y="280" width="250" height="450" fill="#1b2240" stroke="{OL}" stroke-width="8"/>'
    op=ease((t-ta)/0.35) if t>=ta else 0
    if op>0:
        m=mia(t,mouth_='tired',tired=True,hood=True,armL='hold',armR='hold',itemR=None,look=10)
        m+=C.blanket_prop(389,1180,1.0)
        s+=f'<g>{place(m,205,FEET-150,GS)}</g>'
    dw=250*(1-0.85*op)
    s+=f'<rect x="80" y="280" width="{dw:.1f}" height="450" fill="#8d5a3a" stroke="{OL}" stroke-width="7"/>'
    if dw>60: s+=f'<circle cx="{80+dw-28:.1f}" cy="510" r="11" fill="#f2d350" stroke="{OL}" stroke-width="3"/>'
    y=you(t,mouth='o' if ta<=t<tb else ('smile' if t>=tb else 'flat'),armL='pocket',look=-12,tilt=2)
    s+=B.shadow(420,FEET,80)+place(y,420,FEET,GY)
    s+=sticker(288,175,'⏱ 10 MIN LATER',t,T('ten minutes later'),'yellow',24,rot=-2)
    s+=sticker(205,250,'+ BLANKET 🛏️',t,tb,'pink',20,rot=-4)
    if op>0: s+=battery(205,230 if t<tb else 300,t,0.9,label=False)
    return s

def living_bg(t,night=0.0):
    s=B.rect('#3a3160')
    s+=f'<rect y="0" width="{W}" height="660" fill="#463c74"/>'
    s+=B.window(360,140,150,150,sky='#1e2450')
    s+=f'<rect x="40" y="430" width="150" height="230" rx="12" fill="#e98a73" stroke="{OL}" stroke-width="6"/><rect x="40" y="430" width="150" height="70" rx="12" fill="#f19f8a" stroke="{OL}" stroke-width="6"/>'
    s+=B.floor(660,'#5a4a7a')
    s+=f'<ellipse cx="288" cy="900" rx="250" ry="60" fill="#7a6aa3"/>'
    # TV glow flicker (TV is off-screen in front)
    fl=0.12+0.06*math.sin(t*9)+0.04*math.sin(t*23)
    s+=f'<rect width="{W}" height="{H}" fill="#7fb2ff" opacity="{fl:.2f}"/>'
    if night>0: s+=f'<rect width="{W}" height="{H}" fill="#0d0b25" opacity="{night:.2f}"/>'
    return s

def pizza(x,y):
    return (f'<g transform="translate({x} {y})"><path d="M-90 0 L90 0 L110 30 L-110 30 Z" fill="#d9b48a" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M-70 4 Q0 -30 70 4 Z" fill="#f2c14e" stroke="{OL}" stroke-width="4"/><circle cx="-30" cy="-4" r="8" fill="#d6452f"/><circle cx="20" cy="-8" r="8" fill="#d6452f"/><circle cx="45" cy="0" r="7" fill="#d6452f"/></g>')

def floor_pair(t,mia_kw,you_kw,lean=0):
    m=mia(t,sit=True,lean=lean,**mia_kw)
    y=you(t,sit=True,**you_kw)
    s=B.shadow(390,FEET,100,0.3)+place(y,390,FEET,GY)
    s+=B.shadow(200,FEET,90,0.3)+place(m,200,FEET,GS)
    return s

def S_floor(t):
    s=living_bg(t)
    th=T('halfway through'); tl=T('she leans')
    lean=12*ease((t-tl)/0.6) if t>=tl else 0
    charged=t>=T('ten percent')
    s+=floor_pair(t,dict(mouth_='smile' if charged else 'tired',tired=not charged,hood=t<tl,over=C.blanket_prop(389,1200,1.3),look=10),
                  dict(mouth='smile' if t>=tl else 'smirk',armL='down',look=-8 if t<tl else -12,tilt=-2),lean=lean)
    s+=pizza(300,FEET+20)
    s+=sticker(288,175,'🍕 ON THE FLOOR',t,T('you eat on the floor'),'white',22,rot=-2,t1=T('nobody says')-0.05)
    s+=sticker(288,175,'🤫 40 MIN. NO WORDS.',t,T('nobody says'),'yellow',22,rot=2,t1=th-0.05)
    s+=sticker(288,175,'🎬 HALFWAY THROUGH',t,th,'slate',22,rot=-2)
    bx=200+lean*4
    s+=battery(bx,470+lean*2,t,0.95)
    if t>=T('ten percent'): s+=float_hearts(t,T('sixty',T('ten percent')),300,560,4,60)
    return s

def think(x,y,t,t0,icon):
    k=popk(t,t0,0.22)
    if k<=0: return ''
    s=f'<g transform="translate({x} {y}) scale({k:.3f})">'
    for i,(cx,cy,r) in enumerate(((-40,-34,36),(0,-48,40),(40,-34,36),(-48,0,34),(48,0,34),(0,14,40))):
        s+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{OL}" stroke-width="4"/>'
    for i,(cx,cy,r) in enumerate(((-40,-34,32),(0,-48,36),(40,-34,32),(-48,0,30),(48,0,30),(0,14,36),(0,-10,50))):
        s+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff"/>'
    s+=f'<circle cx="-10" cy="66" r="10" fill="#fff" stroke="{OL}" stroke-width="4"/><circle cx="-24" cy="88" r="6" fill="#fff" stroke="{OL}" stroke-width="4"/>'
    s+=f'<text x="0" y="8" font-size="56" text-anchor="middle">{icon}</text>'
    return s+'</g>'

def S_midnight(t):
    s=living_bg(t,0.35)
    s+=B.clock(450,180,36,'12:00') if False else ''
    tt=T('she finally talks'); tend=T('lighthouse',tt,True)
    talking=talkamt(t,[(tt,tend)])
    s+=floor_pair(t,dict(mouth_='talk' if talking is not None else 'smile',talk=talking or 0,happy=False,over=C.blanket_prop(389,1200,1.3),look=12),
                  dict(mouth='smile',armL='down',look=-12,tilt=-3),lean=8)
    s+=sticker(288,175,'🕛 MIDNIGHT',t,T('at midnight'),'slate',22,rot=-2,t1=T('two hours')-0.05)
    s+=sticker(288,175,'🗣️ 2 HOURS STRAIGHT',t,T('two hours'),'yellow',22,rot=2)
    s+=think(140,330,t,T('sharks'),'🦈')
    s+=think(288,300,t,T('childhood dog'),'🐶')
    s+=think(420,330,t,T('lighthouse'),'🗼' if False else '💡')
    s+=battery(240,470,t,0.95)
    return s

def S_quote(t):
    te=T('everyone else'); ty=T('you give it back'); te_end=T('energy',te,True); ty_end=T('back',ty,True); t100=T('one hundred')
    s=living_bg(t,0.2)
    talking=talkamt(t,[(te,te_end),(ty,ty_end)])
    z=zoomk(t,te-0.2,None,1.45,ramp=1.0)
    inner=floor_pair(t,dict(mouth_='talk' if talking is not None else 'smile',talk=talking or 0,happy=(t>=t100),over=C.blanket_prop(389,1200,1.3),look=12),
                     dict(mouth='smile',armL='down',look=-12,tilt=-3,blink=blink(t,1.9) or t>=t100+0.2 and t<t100+1.0),lean=8)
    s+=cam(inner,t,z,280,690)
    s+=bubble(250,300,'Everyone else costs me energy.',t,te,26,260,'down-left',t1=ty-0.05)
    s+=bubble(250,300,'You give it back. ♥',t,ty,28,240,'down-left')
    s+=battery(288,200,t,1.25)
    if t>=t100:
        p=(t-t100)/0.8
        if p<1:
            for i in range(10):
                a=i*0.628; r=40+170*eout(p)
                s+=sparkle(288+math.cos(a)*r,200+math.sin(a)*r*0.7,1.0*(1-p)+0.3,1-p)
        s+=float_hearts(t,t100,288,560,7,280)
    return s

def party_bg(t):
    s=B.rect('#2a1747')
    for i in range(6):
        a=t*1.2+i
        s+=f'<path d="M288 -40 L{288+700*math.cos(a):.0f} {700*abs(math.sin(a))+200:.0f} L{288+700*math.cos(a+0.12):.0f} {700*abs(math.sin(a+0.12))+200:.0f} Z" fill="{["#ff5d9e","#5de0ff","#ffe25d"][i%3]}" opacity=".16"/>'
    s+=f'<path d="M60 170 L516 170" stroke="#fff" stroke-width="3"/>'
    for i in range(9):
        x=70+i*55
        s+=f'<path d="M{x-22} 172 L{x+22} 172 L{x} 212 Z" fill="{["#ff5d9e","#5de0ff","#ffe25d"][i%3]}" stroke="{OL}" stroke-width="3"/>'
    s+=f'<text x="288" y="262" font-family="Montserrat" font-weight="900" font-size="30" fill="#ffe25d" stroke="{OL}" stroke-width="6" paint-order="stroke" text-anchor="middle">HAPPY BIRTHDAY!</text>'
    for i,(x,c) in enumerate(((70,'#ff5d9e'),(510,'#5de0ff'),(470,'#ffe25d'))):
        bob=8*math.sin(t*2+i)
        s+=f'<path d="M{x} {420+bob:.0f} L{x} 560" stroke="#fff" stroke-width="2"/><ellipse cx="{x}" cy="{380+bob:.0f}" rx="34" ry="42" fill="{c}" stroke="{OL}" stroke-width="4"/>'
    s+=B.floor(700,'#3b2563')
    # crowd silhouettes bobbing
    for i in range(7):
        x=-20+i*100; b=10*abs(math.sin(t*5.2+i*1.3))
        s+=f'<g transform="translate({x} {640-b:.1f})" opacity=".55"><circle cx="0" cy="-120" r="44" fill="#1a0f30"/><path d="M-60 0 L-60 -60 Q-60 -80 0 -80 Q60 -80 60 -60 L60 0 Z" fill="#1a0f30"/></g>'
    # confetti
    for i in range(30):
        x=(i*53+ t*30*(1+i%3))%W; y=((i*97)+t*160*(1+(i%4)*0.3))%H
        s+=f'<rect x="{x:.0f}" y="{y:.0f}" width="8" height="14" fill="{["#ff5d9e","#5de0ff","#ffe25d","#7dff9a"][i%4]}" transform="rotate({(t*200+i*40)%360:.0f} {x:.0f} {y:.0f})"/>'
    return s

def S_party(t):
    s=party_bg(t)
    tc=T('she comes for you'); tf=T('forty minutes in')
    x,wk=walk_in(t,tc-0.1,1.0,-120,190)
    draining=t>=tf
    m=mia(t,mouth_='smile' if not draining else 'tired',tired=draining,walk=wk,look=10,armL='down')
    y=you(t,mouth='grin' if t>=tc else 'smirk',armL='pocket',armR='wave' if tc+0.5<t<tc+1.6 else 'down',look=-10)
    s+=B.shadow(390,FEET,80)+place(y,390,FEET,GY)
    if t>=tc-0.1: s+=B.shadow(x,FEET,75)+place(m,x,FEET,GS)
    s+=sticker(288,320,'🎉 BIRTHDAY PARTY',t,T('birthday party'),'yellow',22,rot=-2,t1=tc-0.05)
    s+=sticker(288,320,'SHE CAME FOR YOU ♥',t,tc,'pink',22,rot=2,t1=tf-0.05)
    s+=sticker(288,320,'⏱ 40 MIN IN...',t,tf,'slate',22,rot=-2)
    if t>=tc: s+=battery(x,390,t,0.95)
    return s

def kitchen_bg(t):
    s=B.rect('#e6f2ee')
    s+=f'<rect x="0" y="420" width="{W}" height="300" fill="#cfe6de"/>'
    for x in range(0,W,40): s+=f'<path d="M{x} 420 L{x} 720" stroke="#bcd8ce" stroke-width="3"/>'
    s+=f'<rect x="20" y="160" width="250" height="150" rx="8" fill="#9fd1c0" stroke="{OL}" stroke-width="6"/><path d="M145 160 L145 310" stroke="{OL}" stroke-width="5"/>'
    s+=f'<rect x="400" y="180" width="140" height="540" rx="12" fill="#f4f6f8" stroke="{OL}" stroke-width="6"/><path d="M400 380 L540 380" stroke="{OL}" stroke-width="5"/>'
    s+=f'<rect x="0" y="640" width="380" height="40" fill="#d9d2c4" stroke="{OL}" stroke-width="5"/>'
    s+=B.floor(720,'#c7b9a3')
    # party lights through the door, muffled
    s+=f'<rect width="{W}" height="{H}" fill="#7a4ac7" opacity="{0.05+0.04*math.sin(t*10):.2f}"/>'
    return s

def S_kitchen(t):
    s=kitchen_bg(t)
    tf=T('five percent'); tj=T('you grab your jacket'); tq=T('no questions')
    talking=talkamt(t,[(tf,T('percent',tf,True))])
    has_jacket=t>=tq
    over=''
    m=mia(t,mouth_='talk' if talking is not None else ('smile' if has_jacket else 'tired'),talk=talking or 0,tired=not has_jacket,look=10,
          extra_front=C.jacket_over() if has_jacket else '')
    y=you(t,mouth='flat' if t<tj else 'smile',armL='pocket' if t<tj else 'down',armR='hold' if tj<=t<tq else 'down',itemR='jacket' if tj<=t<tq else None,look=-10)
    s+=B.shadow(210,FEET,80)+place(m,210,FEET,GS)+B.shadow(380,FEET,80)+place(y,380,FEET,GY)
    s+=bubble(210,300,'*whispers* ...five percent.',t,tf-0.35,22,230,'down-left',t1=tj-0.05)
    s+=sticker(288,175,'🧥 NO QUESTIONS ✓',t,tq,'yellow',22,rot=-2)
    s+=battery(210,300 if t<tf-0.35 or t>=tj else 220,t,0.9)
    return s

def street_bg(t,scroll):
    s=f'<rect width="{W}" height="{H}" fill="#1d2350"/>'
    s+=f'<circle cx="430" cy="170" r="44" fill="#fff4c2"/>'
    for i in range(14):
        x=(i*97-scroll*0.2)%(W+100)-50; y=(i*53)%300+60
        s+=f'<circle cx="{x:.0f}" cy="{y}" r="2" fill="#fff" opacity=".8"/>'
    for i in range(10):
        x=(i*120-scroll*0.5)%(W+240)-120; h=200+(i*37)%160
        s+=f'<rect x="{x:.0f}" y="{700-h}" width="110" height="{h}" fill="#2b2f63"/>'
        for k in range(int(h/40)):
            s+=f'<rect x="{x+18:.0f}" y="{700-h+16+k*40}" width="16" height="16" fill="#ffd86b" opacity=".75"/><rect x="{x+66:.0f}" y="{700-h+16+k*40}" width="16" height="16" fill="#ffd86b" opacity="{0.3+0.4*((i+k)%2):.2f}"/>'
    s+=B.floor(700,'#3c3f5c')+f'<rect x="0" y="700" width="{W}" height="20" fill="#55597a"/>'
    for i in range(4):
        x=(i*260-scroll)%(W+260)-130
        s+=f'<rect x="{x:.0f}" y="380" width="10" height="330" fill="#22243a"/><circle cx="{x+5:.0f}" cy="376" r="20" fill="#ffe08a"/><circle cx="{x+5:.0f}" cy="376" r="70" fill="#ffe08a" opacity=".15"/>'
    return s

def S_walk(t):
    t0=T('on the way home'); tsq=T('squeezes your hand'); tfull=T('full')
    scroll=(t-t0)*160
    s=street_bg(t,scroll)
    ph=(t-t0)*9
    m=mia(t,mouth_='smile',happy=t>=tfull,walk=ph,armR='down',look=10,extra_front=C.jacket_over())
    y=you(t,mouth='smile',walk=ph+math.pi,armL='down',look=-10)
    s+=B.shadow(210,FEET,75)+place(m,210,FEET,GS)+B.shadow(370,FEET,80)+place(y,370,FEET,GY)
    if t>=tsq:
        k=popk(t,tsq,0.25)
        s+=heart(292,700,1.6*k+0.15*math.sin(t*8)*k)
    s+=battery(210,300,t,1.0)
    if t>=tfull:
        s+=sticker(210,240,'FULL ♥',t,tfull,'green',22,rot=-3)
        s+=float_hearts(t,tfull,290,560,5,200)
    return s

def S_cta(t):
    tf=T('follow for more'); tw2=T('what if you were',tf); tr=T('a rich girl')
    s=split_bg(t,B.gingham('#fff2d6','#ffe3a8'))
    y=you(t,mouth='smirk',armL='pocket',armR='point' if tf<=t<tw2 else 'down',look=8,wink=(tr+0.3<=t<tr+0.7))
    s+=B.shadow(144,FEET,80)+place(y,144,FEET,GY)
    s+=reel_scene(t,T('dating',tf)+0.1,tr-0.06,'valentina',None)
    s+=title(288,215,'FOLLOW FOR MORE',t,tf,44,'#ffffff',-3)
    s+=sticker(424,318,'RICH GIRL 💎',t,T('rich girl'),'yellow',26,rot=-3)
    return s

SCENES=[
 (0.0,S_hook),(T('her name is')-0.2,S_profile),(T('monday morning')-0.2,S_work),(T('her mom calls')-0.2,S_mom),
 (T('by friday')-0.2,S_friday),(T('then you text')-0.2,S_text),(T('no reply')+0.9,S_door),(T('you eat on the floor')-0.2,S_floor),
 (T('at midnight')-0.2,S_midnight),(T('then she says')-0.2,S_quote),(T('next weekend')-0.2,S_party),(T('she finds you')-0.1,S_kitchen),
 (T('on the way home')-0.2,S_walk),(T('follow for more')-0.2,S_cta),
]
CUTS=[a for a,_ in SCENES]
END=WORDS[-1]['e']+1.4

def frame(t):
    idx=max(i for i,c in enumerate(CUTS) if c<=t+1e-6)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{SCENES[idx][1](t)}'
    s+=caption(t)
    dc=t-CUTS[idx]
    if idx>0 and dc<0.16: s+=f'<rect width="{W}" height="{H}" fill="#fff" opacity="{1-dc/0.16:.2f}"/>'
    if t>END-0.5: s+=f'<rect width="{W}" height="{H}" fill="#000" opacity="{min(1,(t-(END-0.5))/0.5):.2f}"/>'
    return s+'</svg>'

if __name__=='__main__':
    import os
    if sys.argv[1]=='preview':
        os.makedirs('pv',exist_ok=True)
        for f in os.listdir('pv'): os.remove('pv/'+f)
        for i,t in enumerate(float(x) for x in sys.argv[2:]): open(f'pv/p{i:03d}.svg','w').write(frame(t))
