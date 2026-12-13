import json, math, re, sys
import chars as C, bgs as B
from ui import *
W,H=576,1024
WORDS=json.load(open('words.json'))
ENV=json.load(open('env.json'))
def norm(w): return re.sub(r"[^a-z0-9']","",w.lower())
NW=[norm(w['w']) for w in WORDS]
def T(phrase,after=0.0,end=False):
    p=[norm(x) for x in phrase.split()]
    for i in range(len(NW)-len(p)+1):
        if WORDS[i]['s']>=after-0.01 and NW[i:i+len(p)]==p:
            return WORDS[i+len(p)-1]['e'] if end else WORDS[i]['s']
    raise KeyError(phrase)
def env(t):
    i=int(t*30); return ENV[i] if 0<=i<len(ENV) else 0
def talkamt(t,spans):
    for a,b in spans:
        if a-0.05<=t<=b+0.05: return min(1,env(t)*1.2)
    return None
def blink(t,ph=0.0): return ((t+ph)%3.4)<0.12
def cam(inner,t,z=1.0,fx=288,fy=512):
    if abs(z-1)<1e-4: return inner
    return f'<g transform="translate({fx} {fy}) scale({z:.4f}) translate({-fx} {-fy})">{inner}</g>'
def zoomk(t,a,b,z1,z0=1.0,ramp=0.6):
    """zoom from z0 to z1 starting a (ramp), back to z0 at b"""
    if t<a: return z0
    k=eout((t-a)/ramp)
    if b is not None and t>b: k*=1-eout((t-b)/ramp)
    return z0+(z1-z0)*k
def walk_in(t,t0,dur,x0,x1):
    if t<t0: return x0,0.0
    p=min(1,(t-t0)/dur)
    return x0+(x1-x0)*eout(p), (None if p>=1 else (t-t0)*11)

# ---------------------------------------------------------------- scenes
def reel(t,t_stop,names,final,x,y,w,h,final_draw):
    """slot reel of name cards that lands on final"""
    s=f'<clipPath id="reel"><rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="20"/></clipPath>'
    s+=f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="20" fill="#ffffff" opacity=".55" stroke="{OL}" stroke-width="5"/>'
    s+='<g clip-path="url(#reel)">'
    if t<t_stop:
        speed=2600*(1-0.75*ease(t/t_stop))
        off=(t*speed)%(h*len(names))
        for i,nm in enumerate(names):
            yy=y-h/2+((i*h-off)%(h*len(names)))-h*0.0
            for dy in (0,h*len(names)):
                cy=yy+dy-h*0.5
                if -h<cy-y<h:
                    s+=f'<text x="{x}" y="{cy+h/2+18:.1f}" font-family="Montserrat" font-weight="900" font-size="48" fill="#3b4766" text-anchor="middle" opacity=".9">{nm}</text>'
                    s+=f'<text x="{x}" y="{cy+h/2-60:.1f}" font-family="Montserrat" font-weight="900" font-size="120" fill="#3b4766" text-anchor="middle" opacity=".35">?</text>'
    else:
        b=1+0.08*math.sin(min(1,(t-t_stop)/0.35)*math.pi)
        s+=f'<g transform="translate({x} {y}) scale({b:.3f}) translate({-x} {-y})">{final_draw}</g>'
    s+='</g>'
    return s

def S_hook(t):
    s=B.gingham()
    # right side reel area, left diagonal panel navy with YOU
    s+=f'<clipPath id="lp"><path d="M0 0 L300 0 L240 1024 L0 1024 Z"/></clipPath><g clip-path="url(#lp)">{B.pinstripe(t=t)}</g>'
    s+=f'<path d="M300 0 L240 1024" stroke="{OL}" stroke-width="8"/><path d="M300 0 L240 1024" stroke="#fff" stroke-width="3" stroke-dasharray="14 10"/>'
    k=popk(t,0.05,0.35)
    if k>0:
        you=C.you(t,blink=blink(t,1),mouth='smirk',armL='pocket',look=6)
        s+=f'<g transform="translate(140 930) scale({k:.3f}) translate(-140 -930)">'+B.shadow(140,930,90)+C.place(you,140,930,0.33)+'</g>'
    s+=sticker(140,975,'YOU',t,0.2,'slate',28)
    t_stop=T('older',0)
    sof=B.gingham()+B.shadow(420,900,80)+C.place(C.sofia(t,blink=blink(t),mouth='smile',armR='wave' if t<t_stop+1.0 else 'down'),420,900,0.29)
    s+=reel(t,t_stop,['MIA · 23','NORA · 24','LILY · 22','VALENTINA','SOFIA · 34'],4,420,560,270,700,sof)
    s+=sticker(420,190,'SPIN!',t,0.0,'yellow',26,rot=4,t1=t_stop)
    if t>=t_stop: s+=sticker(420,950,'SOFIA · 34',t,t_stop+0.1,'slate',28)
    for side in (-1,1):
        if t<t_stop:
            s+=f'<path d="M{420+side*150} 560 l{side*-18} -16 l0 32 Z" fill="#f2d350" stroke="{OL}" stroke-width="4"/>'
    s+=title(288,130,'WHAT IF?',t,0.25,76)
    if t>t_stop: 
        for i in range(4):
            p=min(1,(t-t_stop)/0.5); a=i*1.57+0.6
            s+=sparkle(420+math.cos(a)*170*p,500+math.sin(a)*260*p,0.9*(1-p)+0.3,1-p)
    return s

def S_profile(t):
    t0=T('her name is')
    s=B.diag('#c5ebd8','#d5f4e5',off=t*20)
    wave=T('her name')-0.1<=t<T("she's thirty-four")+0.3
    planner=t>=T('and a planner')
    talk=None
    sof=C.sofia(t,blink=blink(t,0.5),mouth='smile',armR='wave' if wave else ('hold' if planner else 'down'),itemR='planner' if planner else None,
                happy=(t>T('her name') and t<T('sofia')+0.5),look=0)
    inner=B.floor(880,'#a9dcc2')+B.shadow(288,935,120)+C.place(sofia_p:=sof,288,935,0.40)
    # lipstick push-in on face
    z=zoomk(t,T('red lipstick')-0.15,T('and a planner')-0.35,2.2,ramp=0.45)
    s+=cam(inner,t,z,288,300)
    s+=sticker(288,80,'SOFIA',t,T('sofia'),'slate',34)
    s+=sticker(150,150,'34 YEARS OLD ✓',t,T("she's thirty-four"),'white',24,rot=-4,t1=T('red lipstick')-0.2)
    s+=sticker(430,215,'SHARP BLAZER ✓',t,T('sharp blazer'),'white',24,rot=4,t1=T('red lipstick')-0.2)
    tl=T('red lipstick')
    if t>=tl and t<T('and a planner')-0.3:
        s+=sticker(288,520,'RED LIPSTICK 💋',t,tl+0.15,'red',28,rot=-3)
        s+=sparkle(400,330,1.3+0.3*math.sin(t*10),1)+sparkle(180,250,0.9,1)
    s+=sticker(430,620,'A PLANNER 📒',t,T('and a planner')+0.2,'yellow',26,rot=3)
    s+=sticker(160,700,'SHE ACTUALLY USES IT ✓',t,T('actually uses'),'white',20,rot=-3)
    return s

def S_sunday(t):
    s=B.rect('#2b3560')
    s+=B.window(330,110,200,170)
    s+=B.floor(860,'#4a3a5a')
    # calendar card
    days=['MON','TUE','WED','THU','FRI','SAT','SUN']
    items={0:'WORK',1:'GYM',2:'CALLS',3:'WORK',5:'BRUNCH',6:'PLAN'}
    ta=T('she plans the whole week')
    cx,cy=300,470
    k=popk(t,T('every sunday')+0.1,0.3)
    if k>0:
        s+=f'<g transform="translate({cx} {cy}) scale({k:.3f})">'
        s+=f'<rect x="-150" y="-190" width="300" height="380" rx="18" fill="#fff8ea" stroke="{OL}" stroke-width="6"/><rect x="-150" y="-190" width="300" height="56" rx="18" fill="#b5223a" stroke="{OL}" stroke-width="6"/>'
        s+=f'<text x="0" y="-150" font-family="Montserrat" font-weight="900" font-size="28" fill="#fff" text-anchor="middle">THIS WEEK</text>'
        for i,d in enumerate(days):
            yy=-112+i*43
            s+=f'<text x="-128" y="{yy+20}" font-family="Montserrat" font-weight="800" font-size="20" fill="{OL}">{d}</text><path d="M-60 {yy+28} L130 {yy+28}" stroke="#ddd0b8" stroke-width="3"/>'
            if i in items and t>ta+i*0.12:
                s+=f'<text x="-40" y="{yy+20}" font-family="Montserrat" font-weight="700" font-size="20" fill="#3b4766">{items[i]} ✓</text>'
        if t>=T('including your dates'):
            kk=popk(t,T('your dates'),0.3)
            s+=f'<g transform="translate(40 {-112+4*43+12}) scale({kk:.3f})"><rect x="-90" y="-20" width="180" height="38" rx="10" fill="#ff8fb1" stroke="{OL}" stroke-width="4"/><text x="0" y="9" font-family="Montserrat" font-weight="900" font-size="20" fill="#fff" text-anchor="middle">DATE WITH YOU ♥</text></g>'
        s+='</g>'
    sof=C.sofia(t,blink=blink(t,1.2),mouth='smile',armR='hold',itemR='planner',look=-8)
    s+=B.shadow(110,960,70)+C.place(sof,110,960,0.30)
    s+=sticker(288,70,'EVERY SUNDAY NIGHT 🌙',t,T('every sunday'),'yellow',26)
    if t>=T('including'): s+=float_hearts(t,T('your dates'),490,620,4,60)
    return s

def cafe_bg():
    s=B.rect('#f6ead2')
    for x in range(0,W,36): s+=f'<rect x="{x}" y="0" width="16" height="700" fill="#efdcbc"/>'
    s+=B.window(40,170,220,220,sky='#bfe3ff',moon=False,day=True)
    s+=f'<rect x="330" y="150" width="200" height="230" rx="10" fill="#2e3b36" stroke="{OL}" stroke-width="7"/>'
    s+=f'<text x="430" y="195" font-family="Montserrat" font-weight="900" font-size="26" fill="#fff" text-anchor="middle">MENU</text>'
    for i,(a,b) in enumerate((('LATTE','4'),('MOCHA','5'),('CARAMEL','5'),('TEA','3'))):
        s+=f'<text x="350" y="{240+i*36}" font-family="Montserrat" font-weight="700" font-size="20" fill="#e9f1ea">{a}</text><text x="508" y="{240+i*36}" font-family="Montserrat" font-weight="700" font-size="20" fill="#f2d350" text-anchor="end">{b}</text>'
    for x in (150,430):
        s+=f'<path d="M{x} 0 L{x} 60" stroke="{OL}" stroke-width="4"/><path d="M{x-34} 90 Q{x} 40 {x+34} 90 Z" fill="#f2d350" stroke="{OL}" stroke-width="5"/>'
    s+=B.floor(700,'#c99a6b')
    for x in range(0,W,72): s+=f'<path d="M{x} 700 L{x} 1024" stroke="#b5875a" stroke-width="4"/>'
    return s

def S_cafe(t):
    s=cafe_bg()
    tl=T('on your first date'); tt=T('ten minutes late')
    # table
    tab=(f'<rect x="150" y="690" width="160" height="22" rx="6" fill="#8d5a3a" stroke="{OL}" stroke-width="6"/><rect x="220" y="712" width="20" height="200" fill="#6b4430" stroke="{OL}" stroke-width="5"/><rect x="180" y="900" width="100" height="16" rx="6" fill="#6b4430" stroke="{OL}" stroke-width="5"/>')
    cups=''
    for i,cx in enumerate((190,272)):
        hl=(i==1 and t>=T('your drink'))
        cups+=f'<g transform="translate({cx} 662)"><path d="M-18 -30 L18 -30 L14 26 L-14 26 Z" fill="#fff" stroke="{OL}" stroke-width="5"/><rect x="-21" y="-40" width="42" height="12" rx="4" fill="#6b4a3a" stroke="{OL}" stroke-width="4"/>{"<rect x=-14 y=-6 width=28 height=14 fill=#c98a5a />" if True else ""}</g>'
    sof_mouth='smile'
    sof=C.sofia(t,blink=blink(t,0.3),mouth=sof_mouth,armR='hold' if t<T('your drink') else 'point',look=10 if t>tt else 0,happy=(T('your drink')<t<T('she remembered')))
    s+=B.shadow(120,935,70)+C.place(sof,120,935,0.31)
    s+=tab+cups
    x,wk=walk_in(t,tl+0.1,1.6,700,440)
    surprised=T('she already ordered')<=t<T('she remembered')
    yo=C.you(t,blink=blink(t,2),mouth='o' if surprised else ('smile' if t>T('she remembered') else 'grin'),armL='down' if wk is not None else 'pocket',armR='wave' if (wk is None and t<tt+0.6 and t>tl+1.7) else 'down',walk=wk,look=-10,tilt=2)
    s+=B.shadow(x,935,75)+C.place(yo,x,935,0.32,flip=False)
    s+=sticker(440,90,'FIRST DATE ☕',t,tl,'yellow',26,rot=-3)
    s+=sticker(440,150,'+10 MIN LATE 😅',t,tt,'red',22,rot=3,t1=T("she's already there")+1.2)
    s+=sticker(130,420,'ALREADY THERE ✓',t,T("she's already there"),'white',22,rot=-3,t1=T('she remembered')-0.1)
    s+=sticker(150,475,'ALREADY ORDERED ✓',t,T('she already ordered'),'white',22,rot=3,t1=T('she remembered')-0.1)
    if t>=T('your drink'):
        s+=sticker(272,580,'YOUR DRINK ♥',t,T('your drink'),'pink',22)
        s+=float_hearts(t,T('your drink'),272,620,3,60)
    tr=T('she remembered')
    if t>=tr:
        # flashback bubble: his profile
        k=popk(t,tr,0.3)
        s+=f'<g transform="translate(250 290) scale({0.85*k:.3f})">'
        s+=bubble(0,0,' ',t,tr,size=10,think=True)
        s+=f'<rect x="-150" y="-130" width="300" height="220" rx="24" fill="#ffffff" stroke="{OL}" stroke-width="6"/>'
        s+=f'<rect x="-150" y="-130" width="300" height="56" rx="24" fill="#ff8fb1" stroke="{OL}" stroke-width="6"/><text x="0" y="-92" font-family="Montserrat" font-weight="900" font-size="24" fill="#fff" text-anchor="middle">YOUR PROFILE</text>'
        s+=f'<circle cx="-95" cy="-20" r="36" fill="#ecb07e" stroke="{OL}" stroke-width="5"/><path d="M-131 -28 Q-95 -80 -59 -28 Z" fill="#fbeec4" stroke="{OL}" stroke-width="4"/>'
        s+=f'<text x="-48" y="-28" font-family="Montserrat" font-weight="800" font-size="18" fill="#777">Favorite drink:</text>'
        s+=f'<text x="-48" y="0" font-family="Montserrat" font-weight="900" font-size="20" fill="{OL}">ICED CARAMEL</text><text x="-48" y="24" font-family="Montserrat" font-weight="900" font-size="20" fill="{OL}">LATTE ☕</text>'
        if t>tr+0.6:
            s+=f'<ellipse cx="44" cy="6" rx="108" ry="36" fill="none" stroke="#e8504f" stroke-width="6" stroke-dasharray="{min(700,(t-tr-0.6)*1400):.0f} 800"/>'
        s+='</g>'
        s+=sticker(230,450,'SHE REMEMBERED! 🤯',t,T('from your profile'),'yellow',26,rot=-3)
    return s

def phone_ui(x,y,sc,t,msgs,header='Sofia 💋',time_txt=None,k=1):
    """msgs: list of (t0,text,side) side 'in'/'out'"""
    s=f'<g transform="translate({x} {y}) scale({sc*k:.3f})">'
    s+=f'<rect x="-150" y="-280" width="300" height="560" rx="40" fill="#1c1a22" stroke="{OL}" stroke-width="6"/><rect x="-136" y="-262" width="272" height="524" rx="30" fill="#f4f6fb"/>'
    s+=f'<rect x="-136" y="-262" width="272" height="80" rx="30" fill="#e9ecf4"/><rect x="-136" y="-212" width="272" height="30" fill="#e9ecf4"/>'
    s+=f'<circle cx="0" cy="-232" r="20" fill="#2b1d20"/><text x="0" y="-194" font-family="Montserrat" font-weight="800" font-size="16" fill="{OL}" text-anchor="middle">{header}</text>'
    yy=-150
    for (t0,txt,side,*rest) in msgs:
        if t<t0: continue
        kk=popk(t,t0,0.22)
        lines=wrap(txt,19,190)
        h=len(lines)*24+18; w=max(tw(l,19) for l in lines)+30
        bx=-120 if side=='in' else 120-w
        col='#e4e6ee' if side=='in' else '#2f8cff'
        tc=OL if side=='in' else '#fff'
        s+=f'<g transform="translate({bx+(0 if side=="in" else w)} {yy}) scale({kk:.3f}) translate({-(0 if side=="in" else w)} 0)"><rect x="0" y="0" width="{w:.0f}" height="{h}" rx="16" fill="{col}"/>'
        for i,l in enumerate(lines):
            s+=f'<text x="15" y="{28+i*24}" font-family="Montserrat" font-weight="700" font-size="19" fill="{tc}">{esc(l)}</text>'
        s+='</g>'
        if rest: s+=f'<text x="{bx+(4 if side=="in" else w-4)}" y="{yy+h+18}" font-family="Montserrat" font-weight="600" font-size="13" fill="#888" text-anchor="{"start" if side=="in" else "end"}">{rest[0]}</text>'
        yy+=h+(30 if rest else 14)
    s+='</g>'
    return s

def S_texts(t):
    s=B.diag('#dfe6ff','#eaefff',off=t*15)
    yo=C.you(t,blink=blink(t,0.7),mouth='grin' if t>T('had fun') else ('flat' if t<T('she texts') else 'smile'),armR='hold',itemR='phone',armL='pocket',look=12,tilt=-3)
    s+=B.floor(900,'#c9d3f2')+B.shadow(130,950,80)+C.place(yo,130,950,0.33)
    s+=sticker(150,90,'NO GAMES ✓',t,T("she doesn't play games"),'white',28,rot=-4)
    k=popk(t,T("she doesn't play games")+0.2,0.3)
    th=T("she doesn't wait")
    msgs=[(th,'hey 🙂','out','Delivered')]
    if t>=T('she texts'):
        msgs+= [(T('had fun'),'Had fun. 😊','in'),(T("let's do it"),"Let's do it again Friday.",'in')]
    s+=phone_ui(400,470,0.95,t,msgs,k=k)
    if th<=t<T('she texts'):
        s+=sticker(400,300,'⏳ 3 HOURS LATER...',t,T('three hours'),'slate',20,rot=3)
        s+=check_stamp(400,420,t,T('text back'),'NOPE')
    if t>=T('she texts'):
        s+=sticker(400,160,'SHE TEXTS FIRST ✓',t,T('she texts')+0.1,'yellow',24,rot=-3)
        s+=float_hearts(t,T('friday'),160,330,4,80)
    return s

def S_midnight(t):
    s=B.rect('#26305a')+B.window(40,120,180,160)+B.floor(880,'#3a3460')
    s+=B.clock(500,100,46,'12:00')
    yo=C.you(t,blink=blink(t,0.2),mouth='smile' if t>T('she asks if') else 'flat',armR='hold',itemR='phone',look=12)
    s+=B.shadow(140,960,80)+C.place(yo,140,960,0.33)
    tm=T("she doesn't ask"); ta=T('she asks if')
    msgs=[(tm+0.2,'wyd? 😏','in','12:00 AM')] if t<ta else [(ta+0.05,'Did you eat dinner? 🍝','in','8:00 PM')]
    s+=phone_ui(400,470,0.95,t,msgs,k=popk(t,tm-0.1,0.25))
    if t<ta: s+=check_stamp(400,420,t,T('at midnight'),'NOPE')
    s+=sticker(170,560,'SHE CARES ♥',t,T('ate dinner'),'pink',26,rot=3)
    if t>T('ate dinner'): s+=float_hearts(t,T('ate dinner'),150,320,3,80)
    return s

def bean(x,y,col,t,laugh,flip=False):
    b=4*abs(math.sin(t*14)) if laugh else 0
    f=-1 if flip else 1
    s=f'<g transform="translate({x} {y-b:.1f}) scale({f} 1)">'
    s+=f'<path d="M-60 0 L-60 -170 Q-60 -260 0 -260 Q60 -260 60 -170 L60 0 Z" fill="{col}" stroke="{OL}" stroke-width="6"/>'
    s+=f'<circle cx="0" cy="-320" r="70" fill="#f3c9a4" stroke="{OL}" stroke-width="6"/><path d="M-70 -330 Q-70 -400 0 -398 Q70 -400 70 -330 Q30 -360 -70 -330 Z" fill="#4a3020" stroke="{OL}" stroke-width="5"/>'
    if laugh:
        s+=f'<path d="M-34 -330 Q-22 -342 -10 -330 M10 -330 Q22 -342 34 -330" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/><path d="M-24 -300 Q0 -300 24 -300 Q20 -270 0 -270 Q-20 -270 -24 -300 Z" fill="#7a2e35" stroke="{OL}" stroke-width="5"/>'
    else:
        s+=f'<circle cx="-22" cy="-328" r="7" fill="{OL}"/><circle cx="22" cy="-328" r="7" fill="{OL}"/><path d="M-16 -296 Q0 -286 16 -296" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
    return s+'</g>'

def S_friends(t):
    s=B.polka('#ffe3c4','#ffd3a6',t)
    tq=T('bro is she'); tm=T('or your manager'); tok=T('and okay')
    laugh=t>=tm+0.3
    s+=bean(90,930,'#57c27a',t,laugh)+bean(486,930,'#5a8cf0',t,laugh,flip=True)
    yo=C.you(t,blink=blink(t,0.4),mouth='grin' if t>=tok else ('o' if t>tm else 'smirk'),armL='pocket',armR='hip' if t>=tok else 'down',look=0,tilt=4 if t>=tok else -2)
    s+=B.shadow(288,940,90)+C.place(yo,288,940,0.34)
    s+=sticker(288,80,'THE BOYS 😏',t,T('your friends laugh'),'yellow',26,rot=-3)
    s+=bubble(170,250,'Bro, is she your girlfriend...',t,tq,24,240,'down-left')
    s+=bubble(410,330,'...or your manager? 💼',t,tm,24,220,'down-right')
    if laugh:
        for i,(x,y,r) in enumerate(((70,470,-12),(500,470,10),(60,600,8),(520,620,-8))):
            s+=sticker(x,y,'HAHA',t,tm+0.3+i*0.12,'white',22,rot=r)
    if t>=tok:
        s+=sticker(288,580,'NOT TOTALLY WRONG 😅',t,T('not totally wrong'),'red',24,rot=-2)
    return s

def market_bg(t,night=0.0):
    s=B.rect('#bfe8ff')+B.cloud(120,120,0.8)+B.cloud(470,90,0.6)
    s+=B.floor(700,'#9bd17f')+B.floor(820,'#d9c19a')
    # stall
    s+=f'<rect x="60" y="430" width="456" height="300" fill="#e9d5b0" stroke="{OL}" stroke-width="6"/>'
    for i in range(8):
        s+=f'<path d="M{40+i*62} 330 L{102+i*62} 330 L{102+i*62} 430 Q{71+i*62} 470 {40+i*62} 430 Z" fill="{"#e8504f" if i%2 else "#ffffff"}" stroke="{OL}" stroke-width="5"/>'
    s+=f'<rect x="150" y="285" width="276" height="56" rx="10" fill="#fff8ea" stroke="{OL}" stroke-width="5"/><text x="288" y="324" font-family="Montserrat" font-weight="900" font-size="26" fill="#3b7a3a" text-anchor="middle">FARMERS MARKET</text>'
    for i,(c,cx) in enumerate((('#e8504f',120),('#f29a3a',220),('#57c27a',330),('#a54fc2',440))):
        s+=f'<rect x="{cx-48}" y="610" width="96" height="70" fill="#b07a48" stroke="{OL}" stroke-width="5"/>'
        for k in range(4): s+=f'<circle cx="{cx-30+k*20}" cy="{604-(k%2)*10}" r="15" fill="{c}" stroke="{OL}" stroke-width="3"/>'
    if night>0: s+=f'<rect width="{W}" height="{H}" fill="#151a3a" opacity="{0.75*night:.2f}"/>'
    return s

def S_weekend(t):
    tb=T('and bed by ten')
    night=ease((t-tb+0.1)/0.4)
    s=market_bg(t,night)
    sleepy=t>=tb
    sof=C.sofia(t,blink=blink(t,1.0) or sleepy,mouth='smile',armR='hold',itemR='heart' if False else 'coffee',look=-6,happy=not sleepy and t>T('farmers market'))
    yo=C.you(t,blink=blink(t,2.1) or sleepy,mouth='o' if (T('crazy weekend')<=t<T('farmers market')) else ('flat' if not sleepy else 'smile'),armL='pocket',look=6,tilt=4)
    s+=B.shadow(170,960,70)+C.place(sof,170,960,0.32)+B.shadow(410,960,75)+C.place(yo,410,960,0.33)
    if night>0:
        s+=f'<circle cx="470" cy="130" r="{50*night:.1f}" fill="#fff4c2" stroke="{OL}" stroke-width="5"/>'
        for i in range(3):
            p=((t-tb)*0.7+i*0.33)%1
            s+=f'<text x="{300+i*18+p*40:.0f}" y="{260-p*90:.0f}" font-family="Montserrat" font-weight="900" font-size="{26+i*8}" fill="#fff" stroke="{OL}" stroke-width="5" paint-order="stroke" opacity="{(1-p)*night:.2f}">Z</text>'
    s+=sticker(288,80,'CRAZY WEEKEND? 🔥',t,T('crazy weekend')-0.6,'red',28,rot=-3,t1=T('bed by ten')-0.05)
    s+=sticker(150,180,'FARMERS MARKET ✓',t,T('farmers market'),'white',22,rot=-3,t1=tb-0.05)
    s+=sticker(420,220,'⏰ 8:00 AM',t,T('at eight'),'yellow',26,rot=4,t1=tb-0.05)
    s+=sticker(288,110,'BED BY 10 PM 😴',t,T('bed by ten'),'slate',28,rot=-2)
    return s

def road_bg(t):
    s=B.rect('#ffd6a6')+f'<rect width="{W}" height="380" fill="#ffc48a"/>'
    for i,(x,w,h) in enumerate(((0,110,260),(120,90,200),(220,120,300),(350,100,230),(460,130,280))):
        s+=f'<rect x="{x}" y="{560-h}" width="{w}" height="{h}" fill="#e6a77a" stroke="{OL}" stroke-width="4"/>'
        for k in range(int(h/40)): s+=f'<rect x="{x+15}" y="{560-h+15+k*40}" width="{w-30}" height="14" fill="#fff2d8" opacity=".6"/>'
    s+=B.floor(560,'#8fc77a')+B.floor(640,'#56585f')
    for x in range(-40,W,110): s+=f'<rect x="{x+((t*-200)%110)*0}" y="790" width="60" height="12" fill="#f2d350"/>'
    s+=B.floor(950,'#c9c3b5')
    return s

def S_breakdown(t):
    s=road_bg(t)
    tb=T('but when your car'); tp=T("she doesn't panic"); tbus=T("she doesn't send you a bus"); td=T('she drives across town')
    th=T('hands you a coffee'); tbr=T('breathe'); tyg=T("you've got this")
    s+=B.car(150,820,0.75,'#5a8cf0',hazard=True,t=t,smoke=True)
    arrived=t>=td+0.9
    happy=t>=tbr
    yo=C.you(t,blink=blink(t,0.9),mouth='smile' if happy else ('sad' if t<td+0.9 else 'o'),armL='hold' if t>=th+0.4 else 'down',itemL='coffee' if t>=th+0.4 else None,
             armR='hold' if t>=T('and a tie')+0.2 else ('hold' if t<td else 'down'),itemR='tie' if t>=T('and a tie')+0.2 else ('phone' if t<td else None),look=8 if t<td else 10,tilt=0)
    s+=B.shadow(330,960,75)+C.place(yo,330,960,0.32)
    if t>=td:
        cx=-200+(140+200)*eout((t-td)/0.9)
        if not arrived: s+=B.car(cx,1000,0.6,'#e8504f',t=t)
        if arrived:
            sof=C.sofia(t,blink=blink(t,0.2),mouth='talk' if (talkamt(t,[(tbr,T('this',tyg,True))]) is not None) else 'smile',
                        talk=talkamt(t,[(tbr,T('this',tyg,True))]) or 0,armR='hold' if t<th+0.4 else 'down',itemR='coffee' if t<th+0.4 else None,look=10,tilt=3)
            kk=popk(t,td+0.9,0.3)
            s+=f'<g transform="translate(470 960) scale({kk:.3f}) translate(-470 -960)">'+B.shadow(470,960,70)+C.place(sof,470,960,0.30)+'</g>'
    s+=sticker(170,80,'BROKE DOWN 💥',t,T('breaks down'),'red',26,rot=-3)
    s+=sticker(400,130,'JOB INTERVIEW ⏰',t,T('big job interview'),'slate',22,rot=3)
    if tp<=t<td:
        s+=phone_ui(420,420,0.55,t,[(tp,'My car broke down 😩','out'),(tp+0.6,'On my way. 🚗','in')],k=popk(t,tp-0.1))
        s+=sticker(150,250,'NO PANIC ✓',t,tp+0.3,'white',24,rot=-4)
    if tbus<=t<td:
        kk=popk(t,tbus,0.25)
        s+=f'<g transform="translate(150 380) scale({kk:.3f}) rotate(-5)"><rect x="-110" y="-46" width="220" height="92" rx="14" fill="#fff" stroke="{OL}" stroke-width="5"/><text x="0" y="-8" font-family="Montserrat" font-weight="900" font-size="22" fill="{OL}" text-anchor="middle">🚌 BUS</text><text x="0" y="24" font-family="Montserrat" font-weight="800" font-size="18" fill="#666" text-anchor="middle">SCHEDULE</text></g>'
        s+=cross(150,380,190,80,t,T('bus schedule')+0.25)
    if t>=td:
        s+=sticker(288,230,'ACROSS TOWN ✓',t,T('across town'),'yellow',24,rot=-3,t1=tbr-0.1)
        s+=sticker(120,300,'COFFEE ✓',t,T('a coffee'),'white',22,rot=-4,t1=tbr-0.1)
        s+=sticker(460,300,'TIE ✓',t,T('a tie'),'white',22,rot=4,t1=tbr-0.1)
    if t>=tbr:
        s+=bubble(400,300,'Breathe.',t,tbr,30,200,'down',t1=tyg-0.05)
        s+=bubble(400,300,"You've got this. 💪",t,tyg,28,240,'down')
    return s

def roof_bg(t):
    s=f'<rect width="{W}" height="{H}" fill="#3d2f6b"/><rect width="{W}" height="500" fill="#2a2152"/>'
    s+=f'<circle cx="450" cy="160" r="54" fill="#fff4c2"/>'
    for i in range(16):
        x=(i*97)%W; y=(i*53)%420+30
        s+=f'<circle cx="{x}" cy="{y}" r="{2+i%2}" fill="#fff" opacity="{0.5+0.5*math.sin(t*3+i):.2f}"/>'
    for i,(x,w,h) in enumerate(((0,100,300),(90,80,220),(170,120,330),(300,90,250),(380,110,300),(480,96,240))):
        s+=f'<rect x="{x}" y="{720-h}" width="{w}" height="{h}" fill="#2b2550"/>'
        for k in range(int(h/34)):
            for j in range(int(w/30)):
                if (i+k+j)%3: s+=f'<rect x="{x+10+j*30}" y="{720-h+14+k*34}" width="12" height="14" fill="#ffd86b" opacity=".8"/>'
    s+=B.string_lights(t,90)
    s+=B.floor(720,'#5a4d86')
    s+=f'<rect x="0" y="700" width="{W}" height="12" fill="#fff" stroke="{OL}" stroke-width="3"/>'
    for x in range(10,W,40): s+=f'<rect x="{x}" y="712" width="8" height="70" fill="#fff" stroke="{OL}" stroke-width="2"/>'
    return s

def S_rooftop(t):
    s=roof_bg(t)
    tq=T('why are you never'); tqe=T('rush',tq,True); ts=T('she smiles'); tb=T('because i spent'); tbe=T('things',tb,True); tn=T('now i know'); tne=T('want',tn,True)
    ytalk=talkamt(t,[(tq,tqe)]); stalk=talkamt(t,[(tb,tbe),(tn,tne)])
    z=zoomk(t,tb-0.2,None,1.18,ramp=1.2)
    inner=''
    yo=C.you(t,blink=blink(t,1.6),mouth='talk' if ytalk is not None else 'smile',talk=ytalk or 0,armL='pocket',look=-10,tilt=2)
    sof=C.sofia(t,blink=blink(t,0.4),mouth='talk' if stalk is not None else 'smile',talk=stalk or 0,look=10,happy=(ts<=t<tb),tilt=3)
    inner+=B.shadow(400,950,70)+C.place(yo,400,950,0.33)+B.shadow(175,950,65)+C.place(sof,175,950,0.31)
    s+=cam(inner,t,z,288,700)
    s+=sticker(288,70,'ONE NIGHT 🌙',t,T('one night'),'yellow',26,rot=-3)
    s+=bubble(370,250,'Why are you never in a rush?',t,tq-0.05,24,230,'down-right',t1=ts+0.4)
    s+=sticker(170,300,'SHE SMILES ☺',t,ts,'pink',22,rot=-4,t1=tb-0.1)
    s+=bubble(220,250,'Because I spent my twenties chasing the wrong things.',t,tb,23,260,'down-left',t1=tn-0.05)
    s+=bubble(220,260,'Now I know what I want. ♥',t,tn,26,240,'down-left')
    if t>=tn: s+=float_hearts(t,tn+0.3,288,520,6,240)
    return s

def apt_bg(t):
    s=B.rect('#fff1df')
    for x in range(0,W,40): s+=f'<rect x="{x}" y="0" width="18" height="760" fill="#ffe6c8"/>'
    s+=B.window(330,140,200,200,sky='#9fd4ff',moon=False,day=True)
    s+=f'<rect x="60" y="170" width="140" height="110" rx="6" fill="#fff" stroke="{OL}" stroke-width="6"/>'+heart(130,225,2.0)
    s+=B.floor(760,'#c99a6b')
    for x in range(0,W,72): s+=f'<path d="M{x} 760 L{x} 1024" stroke="#b5875a" stroke-width="4"/>'
    return s

def S_offer(t):
    s=apt_bg(t)
    to=T('then you get the offer'); tdj=T('your dream job'); tac=T('in another city'); te=T('you expect her'); tsd=T("she doesn't",te)
    yo=C.you(t,blink=blink(t,1.1),mouth='grin' if t<tac else ('o' if t<tsd else 'smile'),armR='hold',itemR='phone',armL='pocket' if t<tdj else 'wave',look=-6 if t>=te else 0,tilt=0)
    x=288 if t<te else 400
    if t>=te: x=288+(400-288)*eout((t-te)/0.5)
    s+=B.shadow(x,960,80)+C.place(yo,x,960,0.33)
    if t>=te:
        sof=C.sofia(t,blink=blink(t,0.8),mouth='smile',look=10,happy=t>=tsd,tilt=3)
        kk=popk(t,te+0.1,0.3)
        s+=f'<g transform="translate(150 960) scale({kk:.3f}) translate(-150 -960)">'+B.shadow(150,960,70)+C.place(sof,150,960,0.31)+'</g>'
    # email card
    if t<te:
        k=popk(t,to+0.1,0.3)
        s+=f'<g transform="translate(288 330) scale({k:.3f}) rotate(-2)"><rect x="-210" y="-130" width="420" height="250" rx="22" fill="#fff" stroke="{OL}" stroke-width="6"/>'
        s+=f'<rect x="-210" y="-130" width="420" height="56" rx="22" fill="#3b4766" stroke="{OL}" stroke-width="6"/><text x="0" y="-92" font-family="Montserrat" font-weight="900" font-size="24" fill="#fff" text-anchor="middle">✉ NEW EMAIL</text>'
        s+=f'<text x="0" y="-20" font-family="Montserrat" font-weight="900" font-size="34" fill="#2f9e56" text-anchor="middle">YOU\'RE HIRED! 🎉</text>'
        if t>=tdj: s+=f'<text x="0" y="28" font-family="Montserrat" font-weight="800" font-size="22" fill="{OL}" text-anchor="middle">Dream job offer ⭐</text>'
        if t>=tac: s+=f'<text x="0" y="76" font-family="Montserrat" font-weight="900" font-size="24" fill="#e8504f" text-anchor="middle">📍 ANOTHER CITY</text>'
        s+='</g>'
        s+=sticker(150,560,'DREAM JOB ✓',t,tdj,'yellow',24,rot=-4)
        s+=sticker(430,600,'ANOTHER CITY 😬',t,tac+0.2,'red',22,rot=4)
    if t>=te:
        s+=bubble(380,330,'Will she ask me to stay? 🥺',t,te+0.2,22,230,'down-right',think=True,t1=tsd-0.05)
        s+=sticker(170,330,"SHE DOESN'T.",t,tsd,'yellow',30,rot=-4)
    return s

def S_pack(t):
    s=apt_bg(t)
    tp=T('she helps you pack'); tg=T('she just says'); tgo=T('go',tg); tst=T("i'll still be here"); tse=T('here',tst,True)
    for i,(x,y,lab) in enumerate(((240,860,'BOOKS'),(330,880,'CLOTHES'),(285,790,'STUFF'))):
        kk=popk(t,tp+0.1+i*0.15,0.25)
        s+=f'<g transform="translate({x} {y}) scale({kk:.3f})"><rect x="-70" y="-50" width="140" height="100" rx="6" fill="#c89a62" stroke="{OL}" stroke-width="6"/><path d="M-70 -20 L70 -20" stroke="#8d6638" stroke-width="6"/><text x="0" y="22" font-family="Montserrat" font-weight="900" font-size="20" fill="#5a3d1e" text-anchor="middle">{lab}</text></g>'
    stalk=talkamt(t,[(tgo,tgo+0.4),(tst,tse)])
    sof=C.sofia(t,blink=blink(t,0.8),mouth='talk' if stalk is not None else 'smile',talk=stalk or 0,armR='hold' if t<tg else 'down',itemR='box' if t<tg else None,look=10,tilt=3)
    yo=C.you(t,blink=blink(t,0.3),mouth='sad' if t<tst else 'smile',armL='pocket',look=-10,tilt=-3)
    s+=B.shadow(110,970,70)+C.place(sof,110,970,0.31)+B.shadow(470,970,75)+C.place(yo,470,970,0.33)
    s+=sticker(288,80,'HELPS YOU PACK 📦',t,tp,'yellow',28,rot=-3)
    s+=bubble(170,300,'Go. 🙂',t,tgo,34,200,'down-left',t1=tst-0.05)
    s+=bubble(200,300,"I'll still be here. ♥",t,tst,28,240,'down-left')
    if t>=tst: s+=float_hearts(t,tst+0.2,288,520,6,260)
    return s

def S_months(t):
    t0=T('months later')
    s=f'<rect width="{W}" height="{H}" fill="#9cd5fe"/><rect y="500" width="{W}" height="524" fill="#e2f4ff"/>'
    s+=B.cloud(100+(t-t0)*20,260,0.9)+B.cloud(450-(t-t0)*15,420,1.1)+B.cloud(260,700,0.8)+B.cloud(520,820,0.7)
    p=(t-t0+0.3)/2.2
    px=-120+p*820; py=600-p*300
    s+=(f'<g transform="translate({px:.1f} {py:.1f}) rotate(-20) scale(1.1)"><path d="M-90 0 Q-80 -22 0 -22 L80 -22 Q110 -20 110 0 Q110 20 80 20 L0 20 Q-80 20 -90 0 Z" fill="#fff" stroke="{OL}" stroke-width="6"/>'
        f'<path d="M-10 -20 L-50 -80 L-20 -80 L40 -20 Z M-10 20 L-50 80 L-20 80 L40 20 Z M-80 -10 L-100 -50 L-80 -50 L-60 -16 Z" fill="#e8504f" stroke="{OL}" stroke-width="5"/>'
        f'<circle cx="20" cy="-4" r="6" fill="#5a8cf0"/><circle cx="44" cy="-4" r="6" fill="#5a8cf0"/><circle cx="68" cy="-4" r="6" fill="#5a8cf0"/></g>')
    s+=sticker(288,180,'MONTHS LATER...',t,t0,'slate',36,rot=-3)
    return s

def S_package(t):
    tpa=T('arrives'); ti=T('inside'); tpl=T('a planner',ti); tef=T('every friday'); tdn=T('date night'); tsd=T('same drink'); tyo=T('your order',tsd)
    zoom_t=tef-0.25
    if t<zoom_t:
        s=B.rect('#ffcf9e')
        for y in range(0,700,46): s+=f'<rect x="0" y="{y}" width="{W}" height="6" fill="#f0b47a"/>'
        s+=f'<rect x="170" y="180" width="236" height="520" rx="8" fill="#8d5a3a" stroke="{OL}" stroke-width="7"/><circle cx="370" cy="450" r="10" fill="#f2d350" stroke="{OL}" stroke-width="3"/>'
        s+=B.floor(700,'#b7b2a8')+f'<rect x="120" y="700" width="336" height="40" fill="#cfc9bd" stroke="{OL}" stroke-width="5"/><rect x="80" y="740" width="416" height="40" fill="#cfc9bd" stroke="{OL}" stroke-width="5"/>'
        s+=B.floor(780,'#8fc77a')
        for x in (70,506):
            s+=f'<path d="M{x-40} 700 L{x-30} 640 L{x+30} 640 L{x+40} 700 Z" fill="#e8704f" stroke="{OL}" stroke-width="5"/><circle cx="{x}" cy="610" r="40" fill="#57c27a" stroke="{OL}" stroke-width="5"/>'
        # box
        k=popk(t,tpa,0.3)
        opened=t>=ti
        s+=f'<g transform="translate(288 860) scale({k*1.3:.3f})">'
        if opened:
            pp=eout((t-ti)/0.4)
            s+=f'<path d="M-110 -100 L-150 {-100-60*pp:.0f} L-60 {-100-80*pp:.0f} L0 -100 Z" fill="#d9ae76" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/><path d="M110 -100 L150 {-100-60*pp:.0f} L60 {-100-80*pp:.0f} L0 -100 Z" fill="#d9ae76" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
            if t>=tpl:
                up=eout((t-tpl)/0.4)
                s+=f'<g transform="translate(0 {-100-130*up:.0f}) rotate({-6*up:.1f})"><rect x="-70" y="-90" width="140" height="180" rx="10" fill="#b5223a" stroke="{OL}" stroke-width="7"/><rect x="40" y="-90" width="14" height="180" fill="#8c1a2c"/><text x="-8" y="-10" font-family="Montserrat" font-weight="900" font-size="20" fill="#f2d350" text-anchor="middle">PLANNER</text><path d="M-20 30 C-40 14 -30 -2 -8 12 C14 -2 24 14 4 30 L-8 40 Z" fill="#ff8fb1" stroke="{OL}" stroke-width="3"/></g>'
                for i in range(5):
                    a=i*1.25; r=110+60*up
                    s+=sparkle(math.cos(a)*r,-240+math.sin(a)*r*0.6,0.9,up*(0.6+0.4*math.sin(t*8+i)))
        s+=f'<rect x="-110" y="-100" width="220" height="150" rx="6" fill="#c89a62" stroke="{OL}" stroke-width="6"/><path d="M-110 -60 L110 -60" stroke="#8d6638" stroke-width="6"/>'
        s+=f'<rect x="-50" y="-30" width="100" height="40" rx="4" fill="#fff" stroke="{OL}" stroke-width="3"/><text x="0" y="-4" font-family="Montserrat" font-weight="800" font-size="14" fill="{OL}" text-anchor="middle">FOR: YOU ♥</text></g>'
        s+=sticker(288,100,'A PACKAGE 📦',t,tpa+0.2,'yellow',30,rot=-3)
        s+=sticker(288,170,'A PLANNER ✓',t,tpl+0.1,'white',26,rot=3)
        return s
    # planner page close-up
    s=B.rect('#3b2a3a')
    k=eout((t-zoom_t)/0.35)
    sc=0.6+0.4*k
    s+=f'<g transform="translate(288 500) scale({sc:.3f}) rotate({-3*(1-k):.2f})">'
    s+=f'<rect x="-250" y="-400" width="500" height="800" rx="22" fill="#b5223a" stroke="{OL}" stroke-width="8"/><rect x="-230" y="-380" width="460" height="760" rx="12" fill="#fffaf0" stroke="{OL}" stroke-width="5"/>'
    s+=f'<text x="0" y="-320" font-family="Montserrat" font-weight="900" font-size="34" fill="#b5223a" text-anchor="middle">EVERY FRIDAY</text>'
    for i in range(5):
        y=-270+i*130
        s+=f'<rect x="-200" y="{y}" width="400" height="110" rx="12" fill="{"#fff0f4" if True else "#fff"}" stroke="#e7c9d2" stroke-width="3"/>'
        s+=f'<text x="-184" y="{y+30}" font-family="Montserrat" font-weight="800" font-size="18" fill="#b5223a">FRI · WEEK {i+1}</text>'
        lines=[(tdn,'Date night.'),(tsd,'Same drink. ☕'),(tyo,'Your order. ♥')]
        for j,(tt0,txt) in enumerate(lines):
            if t>=tt0:
                n=int(min(len(txt),(t-tt0)*len(txt)/0.45)) if i==0 else (len(txt) if t>tt0+0.15*i else 0)
                s+=f'<text x="-184" y="{y+58+j*22}" font-family="Montserrat" font-weight="700" font-style="italic" font-size="19" fill="#3b2a3a">{esc(txt[:n])}</text>'
        if t>=tef: s+=f'<g opacity="{min(1,(t-tef-i*0.08)/0.15) if t>tef+i*0.08 else 0:.2f}">{heart(170,y+30,0.8)}</g>'
    s+='</g>'
    s+=sticker(288,960,'EVERY FRIDAY. FILLED IN. ♥',t,tef,'pink',24)
    return s

def S_thesis(t):
    td=T('dating an older woman',80); ti=T("it's about someone")
    s=B.polka('#ffd9e4','#ffc2d4',t)+B.rays(288,520,'#ffffff',.3,t)
    sof=C.sofia(t,blink=blink(t,0.6),mouth='smile',happy=t>ti,look=10,armR='down',tilt=4)
    yo=C.you(t,blink=blink(t,2.0),mouth='smile',armL='down',armR='pocket',look=-10,tilt=-3)
    z=zoomk(t,td,None,1.08,ramp=4)
    inner=B.shadow(200,930,70)+C.place(sof,200,930,0.32)+B.shadow(380,930,75)+C.place(yo,380,930,0.33)
    # holding hands heart
    inner+=heart(290,690,1.3+0.1*math.sin(t*6))
    s+=cam(inner,t,z,288,700)
    s+=float_hearts(t,td,288,400,6,300)
    s+=sticker(288,110,'NOT ABOUT AGE ✓',t,T('about age'),'white',30,rot=-3)
    s+=sticker(288,180,'KNOWS WHO SHE IS ♥',t,T('knows who she is'),'pink',28,rot=3)
    return s

def S_cta(t):
    tf=T('follow for more'); tw2=T('what if you were',tf); tin=T('introvert girl')
    s=B.gingham('#ece3ff','#d9ccff')
    s+=f'<clipPath id="lp2"><path d="M0 0 L300 0 L240 1024 L0 1024 Z"/></clipPath><g clip-path="url(#lp2)">{B.pinstripe(t=t)}</g>'
    s+=f'<path d="M300 0 L240 1024" stroke="{OL}" stroke-width="8"/><path d="M300 0 L240 1024" stroke="#fff" stroke-width="3" stroke-dasharray="14 10"/>'
    yo=C.you(t,blink=blink(t,1),mouth='smirk',armL='pocket',armR='point' if t<tw2 else 'down',look=8,wink=(tin<=t<tin+0.5))
    s+=B.shadow(140,930,90)+C.place(yo,140,930,0.33)
    s+=sticker(140,975,'YOU',t,tf-0.4,'slate',28)
    def mia():
        g=B.gingham('#ece3ff','#d9ccff')
        g+=f'<text x="420" y="540" font-family="Montserrat" font-weight="900" font-size="220" fill="#3b4766" text-anchor="middle" opacity=".85">?</text>'
        g+=f'<text x="420" y="660" font-family="Montserrat" font-weight="900" font-size="44" fill="#3b4766" text-anchor="middle">MIA · 23</text>'
        g+=f'<text x="420" y="710" font-family="Montserrat" font-weight="800" font-size="26" fill="#7a5ad1" text-anchor="middle">THE INTROVERT 🎧</text>'
        return g
    if t>=tw2-0.2:
        s+=reel(t-(tw2-0.2),tin-(tw2-0.2)+0.1,['NORA · 24','LILY · 22','VALENTINA','MIA · 23'],3,420,560,270,700,mia())
    s+=title(288,130,'FOLLOW FOR MORE',t,tf,48,'#ffffff',-3)
    s+=title(288,210,'WHAT IF?',t,tw2,64)
    if t>=tin+0.1:
        s+=sticker(420,950,'NEXT EPISODE ➜',t,tin+0.15,'yellow',24)
    return s

# ---------------------------------------------------------------- timeline
SCENES=[
 (0.0,S_hook),(T('her name is')-0.2,S_profile),(T('every sunday')-0.25,S_sunday),(T('on your first date')-0.25,S_cafe),
 (T("she doesn't play games")-0.25,S_texts),(T("she doesn't ask what")-0.25,S_midnight),(T('your friends laugh')-0.15,S_friends),
 (T('her idea of a crazy')-0.2,S_weekend),(T('but when your car')-0.2,S_breakdown),(T('one night you ask')-0.25,S_rooftop),
 (T('then you get the offer')-0.25,S_offer),(T('she helps you pack')-0.2,S_pack),(T('months later')-0.25,S_months),
 (T('arrives')-0.35,S_package),(T('dating an older woman',80)-0.25,S_thesis),(T('follow for more')-0.2,S_cta),
]
CUTS=[a for a,_ in SCENES]
END=99.0

# ---------------------------------------------------------------- captions
def build_pages():
    pages=[];cur=[]
    for i,w in enumerate(WORDS):
        cur.append(i)
        txt=w['w']
        brk = txt.endswith(('.', '?', '!', ',', '"', '...')) or len(cur)>=4
        nxt=WORDS[i+1] if i+1<len(WORDS) else None
        if nxt and nxt['s']-w['e']>0.35: brk=True
        if brk: pages.append(cur);cur=[]
    if cur: pages.append(cur)
    return pages
PAGES=build_pages()
def caption(t):
    for pi,p in enumerate(PAGES):
        s0=WORDS[p[0]]['s']; e=WORDS[p[-1]]['e']
        nxt=WORDS[PAGES[pi+1][0]]['s'] if pi+1<len(PAGES) else e+0.6
        e2=min(nxt,e+0.6)
        if s0-0.03<=t<e2:
            size=44
            texts=[WORDS[i]['w'].replace('"','').replace('“','').replace('”','') for i in p]
            full=' '.join(texts)
            while tw(full,size)>520 and size>26: size-=2
            k=popk(t,s0-0.03,0.14)
            spans=''
            for j,i in enumerate(p):
                act=WORDS[i]['s']-0.03<=t<(WORDS[p[j+1]]['s'] if j+1<len(p) else e2)
                col='#f2d350' if act else '#ffffff'
                spans+=f'<tspan fill="{col}">{esc(texts[j])}</tspan>'+(' ' if j<len(p)-1 else '')
            return (f'<g transform="translate(288 790) scale({0.85+0.15*k:.3f})"><text x="0" y="0" font-family="Montserrat" font-weight="900" font-size="{size}" '
                    f'stroke="#111" stroke-width="{size*0.2:.1f}" stroke-linejoin="round" paint-order="stroke" text-anchor="middle" xml:space="preserve">{spans}</text></g>')
    return ''

def frame(t):
    idx=max(i for i,c in enumerate(CUTS) if c<=t+1e-6)
    body=SCENES[idx][1](t)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}'
    s+=caption(t)
    dc=t-CUTS[idx]
    if idx>0 and dc<5/30:
        s+=f'<rect width="{W}" height="{H}" fill="#fff" opacity="{1-dc/(5/30):.2f}"/>'
    if t>END-0.5: s+=f'<rect width="{W}" height="{H}" fill="#000" opacity="{min(1,(t-(END-0.5))/0.5):.2f}"/>'
    return s+'</svg>'

if __name__=='__main__':
    import os
    mode=sys.argv[1]
    if mode=='preview':
        os.makedirs('pv',exist_ok=True)
        for f in os.listdir('pv'): os.remove('pv/'+f)
        ts=[float(x) for x in sys.argv[2:]]
        for i,t in enumerate(ts): open(f'pv/p{i:03d}.svg','w').write(frame(t))
    else:
        os.makedirs('fr',exist_ok=True)
        a,b=int(sys.argv[2]),int(sys.argv[3])
        for i in range(a,b): open(f'fr/f{i:05d}.svg','w').write(frame(i/30))
