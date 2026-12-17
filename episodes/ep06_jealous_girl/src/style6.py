# Premium lit art direction for ep5: backgrounds, lighting, grading. Characters untouched.
import build6 as b, math
from ui import ease, eout, popk
from common import W,H
import bgs as B
LN='#5b3f4f'   # soft warm line colour for backgrounds
def lw(x=3): return f'stroke="{LN}" stroke-width="{x}"'
FEET=b.FEET

DEFS=('<defs>'
 '<radialGradient id="vg" cx="50%" cy="46%" r="76%"><stop offset=".58" stop-color="#1a0d22" stop-opacity="0"/><stop offset="1" stop-color="#1a0d22" stop-opacity=".34"/></radialGradient>'
 '<radialGradient id="toplt" cx="50%" cy="22%" r="60%"><stop offset="0" stop-color="#fff8e6" stop-opacity=".22"/><stop offset="1" stop-color="#fff8e6" stop-opacity="0"/></radialGradient>'
 '<radialGradient id="cshd"><stop offset="0" stop-color="#1a0d22" stop-opacity=".38"/><stop offset="1" stop-color="#1a0d22" stop-opacity="0"/></radialGradient>'
 '<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4c8" stop-opacity=".42"/><stop offset="1" stop-color="#fff4c8" stop-opacity="0"/></linearGradient>'
 '<radialGradient id="glow"><stop offset="0" stop-color="#fff2c0" stop-opacity=".9"/><stop offset=".35" stop-color="#ffd98a" stop-opacity=".35"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>'
 '<filter id="cs" x="-25%" y="-10%" width="150%" height="125%"><feDropShadow dx="0" dy="7" stdDeviation="8" flood-color="#1a0d22" flood-opacity=".26"/></filter>'
 '<filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>'
 '</defs>')
def lg(id_,stops,x2=0,y2=1):
    st=''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{st}</linearGradient>'
def rg(id_,c,op=.6,cx=.5,cy=.5,r=.5):
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
def glow(x,y,r,op=1): return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="url(#glow)" opacity="{op:.2f}"/>'
def stripes(c0,c1,y1=700,sw=30,op=1):
    s=f'<rect width="{W}" height="{y1}" fill="{c0}"/>'
    for x in range(0,W+sw,sw*2): s+=f'<rect x="{x}" y="0" width="{sw}" height="{y1}" fill="{c1}" opacity="{op}"/>'
    return s
def wood_floor(y0,c0,c1,line):
    s=lg('wf',[(0,c0),(1,c1)])+f'<rect x="0" y="{y0}" width="{W}" height="{H-y0}" fill="url(#wf)"/>'
    for i in range(-7,9): s+=f'<path d="M{288+i*38} {y0} L{288+i*150} {H}" stroke="{line}" stroke-width="2" opacity=".5"/>'
    for k,yy in enumerate((y0+40,y0+100,y0+190,y0+300)): s+=f'<path d="M0 {yy} L{W} {yy}" stroke="{line}" stroke-width="1.6" opacity=".35"/>'
    s+=f'<rect x="0" y="{y0-4}" width="{W}" height="12" fill="#2a1520" opacity=".18"/>'
    return s
def wainscot(y=600,h=100,c='#f3d3b3',edge='#e8bf98',pan='#e2b48c'):
    s=f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="{c}"/><rect x="0" y="{y-4}" width="{W}" height="9" fill="{edge}"/>'
    for x in range(18,W,92): s+=f'<rect x="{x}" y="{y+16}" width="70" height="{h-34}" rx="4" fill="none" stroke="{pan}" stroke-width="2.5"/>'
    return s
def lamp(x,y=150,col='#ff8f6a',cone=True,L=900,wide=190):
    s=f'<path d="M{x} 0 L{x} {y-30}" {lw(2.5)}/><path d="M{x-34} {y} Q{x} {y-46} {x+34} {y} Z" fill="{col}" {lw(3)}/><ellipse cx="{x}" cy="{y+2}" rx="12" ry="6" fill="#fff6c8"/>'
    if cone: s+=f'<path d="M{x-28} {y+2} L{x-wide} {L} L{x+wide} {L} L{x+28} {y+2} Z" fill="url(#cone)"/>'
    return s+glow(x,y+4,60,.8)
def frame_pic(x,y,w=110,h=84):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff8ee" {lw(3)}/><path d="M{x+10} {y+h-10} L{x+w*0.3} {y+h*0.45} L{x+w*0.55} {y+h*0.75} L{x+w*0.7} {y+h*0.6} L{x+w-10} {y+h-10} Z" fill="#9fc9a8"/><circle cx="{x+w*0.78}" cy="{y+h*0.3}" r="8" fill="#ffd28a"/>')
def plant(x,y,sc=1):
    return (f'<g transform="translate({x} {y}) scale({sc})"><path d="M-22 0 L22 0 L16 50 L-16 50 Z" fill="#e8866a" {lw(2.5)}/>'
            f'<path d="M0 0 Q-34 -40 -30 -76 Q-6 -50 0 0 M0 0 Q30 -46 24 -84 Q4 -56 0 0 M0 0 Q4 -60 -4 -96 Q-14 -60 0 0" fill="#6fb77a" {lw(2.5)}/></g>')
def floor_pool(x=288,y=900,rx=250,ry=60,c='#fff3d9',op=.3): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{op}" filter="url(#soft)"/>'

# ---------- soft contact shadow ----------
def shadow(x,y,w=120,op=.25): return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*0.15:.1f}" fill="url(#cshd)" opacity="{min(1,op*3.2):.2f}"/>'
B.shadow=shadow
_place=b.place
def place(svg,x,y,sc): return f'<g filter="url(#cs)">{_place(svg,x,y,sc)}</g>'
b.place=place

# ---------- split (hook / cta) ----------
def split_bg(t,right):
    s=right
    s+=lg('lpg',[(0,'#1f2a52'),(1,'#141a36')])
    s+=f'<clipPath id="lp"><path d="M0 0 L{b.SPL_T} 0 L{b.SPL_B} 1024 L0 1024 Z"/></clipPath><g clip-path="url(#lp)">'
    s+=f'<rect width="{W}" height="{H}" fill="url(#lpg)"/>'
    for x in range(-40,320,36): s+=f'<rect x="{x}" y="0" width="14" height="{H}" fill="#ffffff" opacity=".035"/>'
    s+=rg('spot','#8fb4ff',.38,.5,.4,.55)+f'<ellipse cx="144" cy="560" rx="230" ry="420" fill="url(#spot)"/>'
    s+=f'<path d="M144 -20 L20 {FEET+30} L268 {FEET+30} Z" fill="#cfe0ff" opacity=".07"/>'
    s+=f'<rect x="0" y="{FEET-40}" width="{W}" height="{H}" fill="#0e1228" opacity=".55"/>'+floor_pool(144,FEET,150,30,'#9fbfff',.25)
    s+='</g>'
    s+=f'<path d="M{b.SPL_T} 0 L{b.SPL_B} 1024" stroke="#0e0a18" stroke-width="7"/><path d="M{b.SPL_T} 0 L{b.SPL_B} 1024" stroke="#fff" stroke-width="2.5" stroke-dasharray="14 10" opacity=".9"/>'
    return s
def right_room(t,c0,c1,fl0,fl1,line):
    s=stripes(c0,c1,700,26)+wainscot(610,90,c0,c1,line)
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=lamp(432,140,'#ffffff',True,FEET+40,150)
    s+=wood_floor(700,fl0,fl1,line)+floor_pool(432,FEET,150,34,'#ffffff',.35)
    return s

# ---------- backgrounds ----------
def lineup_bg(t):
    s=lg('lu',[(0,'#dfe6f3'),(1,'#c8d2e6')])+f'<rect width="{W}" height="{H}" fill="url(#lu)"/>'
    for i in range(9):
        y=330+i*60
        s+=f'<rect x="0" y="{y}" width="{W}" height="2.5" fill="#ffffff" opacity=".85"/><rect x="0" y="{y+2.5}" width="{W}" height="1.5" fill="#9aa6c2" opacity=".6"/>'
        s+=f'<rect x="266" y="{y-15}" width="44" height="18" rx="9" fill="#ffffff" opacity=".9"/><text x="288" y="{y-1}" font-family="Montserrat" font-weight="800" font-size="12" fill="#6d7894" text-anchor="middle">{["6\'6","6\'3","6\'0","5\'9","5\'6","5\'3","5\'0","4\'9","4\'6"][i]}</text>'
    s+=lamp(190,120,'#3a4466',True,FEET+40,170)+lamp(400,120,'#3a4466',True,FEET+40,170)
    s+=lg('luf',[(0,'#aeb8cf'),(1,'#8f9ab4')])+f'<rect x="0" y="860" width="{W}" height="{H-860}" fill="url(#luf)"/><rect x="0" y="856" width="{W}" height="8" fill="#2a1520" opacity=".15"/>'
    s+=floor_pool(300,FEET,260,40,'#ffffff',.35)
    return s
def date_bg(t):
    s=stripes('#fbe7d2','#f6dbbf',700,32)+wainscot(600,100)
    s+=lg('sun',[(0,'#ff9a8a'),(1,'#ffd59a')])
    s+=f'<rect x="60" y="180" width="170" height="230" rx="6" fill="url(#sun)" {lw(3)}/><circle cx="170" cy="330" r="34" fill="#fff3c4"/>'+glow(170,330,90,.6)
    s+=f'<path d="M145 180 L145 410 M60 295 L230 295" {lw(3)}/><rect x="50" y="410" width="190" height="12" rx="3" fill="#e8bf98" {lw(2.5)}/>'
    s+=frame_pic(372,230,120,90)
    s+=lamp(160)+lamp(420)
    s+=wood_floor(700,'#d9a273','#b57c4f','#b17a4c')+floor_pool(288,FEET,260,60,'#fff3d9',.3)
    s+=plant(520,700,0.9)
    return s
def door_bg(t):
    s=lg('ev',[(0,'#3b3a6e'),(1,'#7b5a8e')])+f'<rect width="{W}" height="{H}" fill="url(#ev)"/>'
    # siding
    s+=f'<rect x="0" y="120" width="{W}" height="600" fill="#e9d2bd"/>'
    for y in range(140,720,34): s+=f'<path d="M0 {y} L{W} {y}" stroke="#d6b99f" stroke-width="3"/>'
    s+=f'<rect x="0" y="120" width="{W}" height="600" fill="#2a1a40" opacity=".18"/>'
    s+=f'<rect x="70" y="250" width="230" height="470" fill="#f7efe6" {lw(3)}/><rect x="88" y="268" width="194" height="452" fill="#36628a" {lw(3)}/>'
    s+=f'<rect x="110" y="292" width="150" height="160" rx="6" fill="none" stroke="#2a4f70" stroke-width="4"/><rect x="110" y="482" width="150" height="200" rx="6" fill="none" stroke="#2a4f70" stroke-width="4"/>'
    s+=f'<circle cx="262" cy="490" r="9" fill="#f2c230" {lw(2.5)}/>'
    s+=f'<rect x="330" y="300" width="34" height="46" rx="8" fill="#fff4c8" {lw(3)}/>'+glow(347,323,130,.95)
    s+=f'<path d="M347 346 L200 900 L560 900 Z" fill="url(#cone)" opacity=".8"/>'
    s+=f'<rect x="150" y="200" width="70" height="30" rx="6" fill="#fff" {lw(2.5)}/><text x="185" y="222" font-family="Montserrat" font-weight="900" font-size="17" fill="{LN}" text-anchor="middle">12</text>'
    s+=plant(470,720,1.1)
    s+=lg('pf',[(0,'#b9a596'),(1,'#8d7b72')])+f'<rect x="0" y="720" width="{W}" height="{H-720}" fill="url(#pf)"/><rect x="0" y="716" width="{W}" height="9" fill="#2a1520" opacity=".2"/>'
    for i in range(-6,8): s+=f'<path d="M{288+i*44} 720 L{288+i*150} {H}" stroke="#7d6a62" stroke-width="2" opacity=".45"/>'
    s+=f'<rect x="96" y="732" width="180" height="26" rx="6" fill="#8b6a52" {lw(2.5)}/>'
    s+=floor_pool(330,FEET,250,50,'#fff0c0',.35)
    return s
def concert_bg(t):
    s=lg('cb',[(0,'#1b1440'),(1,'#0d0a20')])+f'<rect width="{W}" height="{H}" fill="url(#cb)"/>'
    s+=rg('scr','#ff5d9a',.5)+f'<ellipse cx="288" cy="290" rx="300" ry="200" fill="url(#scr)"/>'
    s+=f'<rect x="110" y="200" width="356" height="170" rx="10" fill="#241a4a" stroke="#0a0716" stroke-width="4"/>'
    s+=lg('scg',[(0,'#ff6fa8'),(1,'#7a5cff')])+f'<rect x="122" y="212" width="332" height="146" rx="6" fill="url(#scg)" opacity="{0.75+0.25*math.sin(t*5):.2f}"/>'
    s+=f'<text x="288" y="300" font-family="Montserrat" font-weight="900" font-size="50" fill="#ffffff" text-anchor="middle" opacity=".95">LIVE ♪</text>'
    for i,c in enumerate(('#ff5d7a','#5db8ff','#ffe25d','#9a7dff')):
        a=22*math.sin(t*1.6+i*1.3); x=80+i*140
        s+=f'<g transform="rotate({a:.1f} {x} 40)"><path d="M{x-10} 40 L{x-110} 980 L{x+110} 980 L{x+10} 40 Z" fill="{c}" opacity=".13"/><path d="M{x-4} 40 L{x-40} 980 L{x+40} 980 L{x+4} 40 Z" fill="{c}" opacity=".12"/></g>'
        s+=glow(x,40,70,.9)
    s+=f'<rect x="40" y="380" width="496" height="36" rx="4" fill="#130e2a" stroke="#0a0716" stroke-width="3"/>'
    for i in range(30):
        x=(i*53)%W; y=440+(i*71)%360
        s+=f'<circle cx="{x}" cy="{y}" r="{1.5+i%3}" fill="#fff" opacity="{0.2+0.3*abs(math.sin(t*2+i)):.2f}"/>'
    s+=f'<rect x="0" y="700" width="{W}" height="{H-700}" fill="#0b0818" opacity=".7"/>'
    s+=rg('hz','#9a7dff',.25)+f'<ellipse cx="288" cy="700" rx="420" ry="160" fill="url(#hz)"/>'
    return s
def crowd(t,y=760,skip=None):
    s=''
    for i in range(9):
        x=i*70-10; bb=6*abs(math.sin(t*5+i))
        c=['#2a2350','#322a5e','#251f46'][i%3]
        s+=f'<g transform="translate({x} {y-bb:.1f})"><path d="M-40 140 L-40 30 Q-40 -10 0 -10 Q40 -10 40 30 L40 140 Z" fill="{c}"/><circle cx="0" cy="-36" r="30" fill="{c}"/>'
        s+=f'<path d="M-26 -58 Q0 -72 26 -58" stroke="#ff9ad0" stroke-width="3" fill="none" opacity=".55"/><path d="M-38 20 Q-38 -6 -14 -10" stroke="#9ad0ff" stroke-width="3" fill="none" opacity=".45"/>'
        if i%2: s+=f'<path d="M30 10 L58 -60" stroke="{c}" stroke-width="16" stroke-linecap="round"/><circle cx="58" cy="-64" r="10" fill="{c}"/>'
        s+='</g>'
    return s
def street_day(t):
    s=lg('sk',[(0,'#7fc4ff'),(.7,'#cfeaff'),(1,'#fff1dc')])+f'<rect width="{W}" height="{H}" fill="url(#sk)"/>'
    s+=glow(460,180,180,.7)+f'<circle cx="460" cy="180" r="40" fill="#fff6d8"/>'
    s+=B.cloud(120+10*math.sin(t*0.3),200,0.55).replace(b.OL,LN).replace('stroke-width="4"','stroke-width="2.5"')
    for i,(x,h,c) in enumerate(((10,320,'#f6c9b0'),(132,400,'#fde2c8'),(254,280,'#f3bfa2'),(376,360,'#fbd9c0'),(498,300,'#f5cdb2'))):
        s+=f'<rect x="{x}" y="{700-h}" width="120" height="{h}" fill="{c}" {lw(2.5)}/><rect x="{x+92}" y="{700-h}" width="28" height="{h}" fill="#2a1520" opacity=".08"/>'
        s+=f'<rect x="{x-4}" y="{700-h-10}" width="128" height="12" fill="#e8b597" {lw(2.5)}/>'
        for r in range(int(h/70)):
            yy=700-h+28+r*70
            for wx in (x+18,x+68):
                s+=f'<rect x="{wx}" y="{yy}" width="32" height="38" rx="3" fill="#cfe9ff" {lw(2)}/><path d="M{wx+4} {yy+30} L{wx+20} {yy+6}" stroke="#fff" stroke-width="4" opacity=".7"/>'
    s+=b.palm(60,720,1.0,t).replace(b.OL,LN)+b.palm(520,720,0.9,t+1).replace(b.OL,LN)
    s+=lg('sw',[(0,'#e8e2d8'),(1,'#cfc7ba')])+f'<rect x="0" y="700" width="{W}" height="70" fill="url(#sw)"/><rect x="0" y="700" width="{W}" height="6" fill="#2a1520" opacity=".12"/>'
    s+=lg('rd',[(0,'#6a6d80'),(1,'#4a4c5e')])+f'<rect x="0" y="766" width="{W}" height="{H-766}" fill="url(#rd)"/>'
    for x in range(0,W,110): s+=f'<rect x="{x+20}" y="960" width="60" height="8" rx="4" fill="#f2f2f2" opacity=".85"/>'
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    return s
def party_bg(t):
    s=stripes('#3a2b68','#34265f',700,30)
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)" opacity=".5"/>'
    for i in range(14):
        x=(i*97+t*20)%W; y=110+(i*53)%470; c=['#ff5d9a','#5db8ff','#ffe25d','#7dff9a'][i%4]
        s+=f'<circle cx="{x:.0f}" cy="{y}" r="{22+8*math.sin(t*3+i):.0f}" fill="{c}" opacity=".16" filter="url(#soft)"/>'
    s+=f'<path d="M-20 140 Q144 200 288 140 Q432 200 596 140" fill="none" stroke="#1a1030" stroke-width="2.5"/>'
    for i in range(13):
        x=-10+i*48; seg=(x%288)/288; y=140+30*4*seg*(1-seg)+10
        on=0.75+0.25*math.sin(t*3+i)
        s+=glow(x,y,26,on)+f'<circle cx="{x}" cy="{y:.0f}" r="6" fill="#fff1b8"/>'
    s+=f'<path d="M288 150 L288 204" stroke="#1a1030" stroke-width="3"/><circle cx="288" cy="250" r="46" fill="#cfd3e6" stroke="#1a1030" stroke-width="3"/>'
    for i in range(6): s+=f'<path d="M{250+i*15} 214 L{250+i*15} 286" stroke="#fff" stroke-opacity=".55" stroke-width="3"/>'
    s+=glow(288,250,120,.5)
    s+=wainscot(610,90,'#2e2256','#271c4a','#3f3170')
    s+=wood_floor(700,'#4a3a7a','#2e2456','#3c2f68')
    for i in range(7):
        x=(i*83+t*40)%W; s+=f'<ellipse cx="{x:.0f}" cy="{780+(i*37)%180}" rx="26" ry="8" fill="{["#ff5d9a","#5db8ff","#ffe25d"][i%3]}" opacity=".22" filter="url(#soft)"/>'
    return s
def closet_bg(t):
    s=stripes('#f6e4ee','#f0d8e6',710,28)
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=lg('wd',[(0,'#e9c9a6'),(1,'#d6ad86')])+f'<rect x="60" y="150" width="456" height="560" rx="10" fill="url(#wd)" {lw(3)}/>'
    s+=f'<rect x="76" y="166" width="424" height="528" fill="#fbf3ea"/><rect x="76" y="166" width="424" height="528" fill="#2a1520" opacity=".05"/>'
    s+=glow(288,170,180,.5)
    for r,y in enumerate((300,430,560)):
        s+=f'<rect x="76" y="{y}" width="424" height="12" fill="#c9a27c" {lw(2.5)}/><rect x="76" y="{y+12}" width="424" height="14" fill="#2a1520" opacity=".08"/>'
        for i in range(4):
            cc=['#ffffff','#5b8fe0','#f07a8a','#3a3d52'][(i+r)%4]
            s+=b.sneaker_icon(130+i*104,y-4,0.85,cc).replace(b.OL,LN).replace('stroke-width="5"','stroke-width="3"').replace('stroke-width="4"','stroke-width="2.5"')
    s+=f'<path d="M76 210 L500 210" stroke="#a08a78" stroke-width="5"/>'
    for i in range(6): s+=f'<path d="M{110+i*66} 210 l-30 70 l60 0 Z" fill="{["#5b8fe0","#ffffff","#f07a8a"][i%3]}" {lw(2.5)} stroke-linejoin="round"/>'
    s+=wood_floor(710,'#e3c2b0','#c9a08e','#bf9583')
    s+=f'<ellipse cx="288" cy="930" rx="250" ry="56" fill="#f4b8c8" opacity=".7"/><ellipse cx="288" cy="930" rx="220" ry="44" fill="none" stroke="#fff" stroke-width="3" opacity=".6"/>'
    return s
def beach_bg(t):
    s=lg('bs',[(0,'#5a4aa0'),(.35,'#e86a8a'),(.7,'#ffa36a'),(1,'#ffd59a')])+f'<rect width="{W}" height="560" fill="url(#bs)"/>'
    for i in range(18):
        x=(i*67)%W; y=(i*41)%200+30
        s+=f'<circle cx="{x}" cy="{y}" r="{1.2+(i%3)*0.6}" fill="#fff" opacity="{0.3+0.4*abs(math.sin(t+i)):.2f}"/>'
    s+=glow(288,520,300,.9)+f'<circle cx="288" cy="520" r="92" fill="#fff2b8"/>'
    s+=lg('sea',[(0,'#e88aa0'),(.2,'#8a7ac0'),(1,'#3d4f8a')])+f'<rect x="0" y="520" width="{W}" height="200" fill="url(#sea)"/>'
    for i in range(8):
        y=530+i*22; w=60+i*22
        s+=f'<path d="M{288-w+8*math.sin(t*2+i):.0f} {y} L{288+w+8*math.sin(t*2+i):.0f} {y}" stroke="#fff2b8" stroke-width="{5-i*0.4:.1f}" opacity="{0.85-i*0.08:.2f}" stroke-linecap="round"/>'
    s+=lg('sd',[(0,'#f5cf9e'),(1,'#d9a873')])+f'<path d="M0 700 Q288 676 576 700 L576 1024 L0 1024 Z" fill="url(#sd)"/>'
    ph=(t*0.4)%1
    s+=f'<path d="M0 {700+6*ph:.0f} Q288 {680+6*ph:.0f} 576 {700+6*ph:.0f}" stroke="#fff" stroke-width="7" fill="none" opacity="{0.7-0.4*ph:.2f}"/>'
    s+=f'<path d="M520 720 Q500 520 470 380" stroke="#2a1838" stroke-width="12" fill="none"/>'
    for a in (-60,-20,20,60,100):
        s+=f'<path d="M470 380 q{70*math.cos(math.radians(a)):.0f} {-30+40*math.sin(math.radians(a)):.0f} {130*math.cos(math.radians(a)):.0f} {40+50*math.sin(math.radians(a)):.0f}" stroke="#2a1838" stroke-width="16" fill="none" stroke-linecap="round"/>'
    for (x,y) in ((60,800),(110,880),(470,820),(520,900),(40,960),(540,990)):
        fl=0.85+0.15*math.sin(t*9+x)
        s+=glow(x,y-22,46,fl)+f'<rect x="{x-9}" y="{y-24}" width="18" height="26" rx="4" fill="#fff4d6" {lw(2)}/><ellipse cx="{x}" cy="{y-30}" rx="4" ry="7" fill="#ffb347"/>'
    for i in range(14):
        x=150+i*20+6*math.sin(i); y=990-i*8
        s+=f'<ellipse cx="{x:.0f}" cy="{y}" rx="7" ry="4" fill="#e8455a" opacity=".85" transform="rotate({i*37%90} {x:.0f} {y})"/>'
    s+=floor_pool(288,FEET,260,50,'#ffe8b0',.35)
    return s
def wedding_bg(t):
    s=lg('ws',[(0,'#9fd2ff'),(.75,'#e8f6ff'),(1,'#fff4e8')])+f'<rect width="{W}" height="{H}" fill="url(#ws)"/>'
    s+=glow(430,170,220,.7)
    for i in range(10):
        x=(i*71+20)%W; y=420+(i*29)%160
        s+=f'<circle cx="{x}" cy="{y}" r="{40+i%3*14}" fill="#7fc46e" opacity=".55"/>'
    s+=lg('gr',[(0,'#a8dc8a'),(1,'#7fbf64')])+f'<rect x="0" y="560" width="{W}" height="{H-560}" fill="url(#gr)"/>'
    s+=f'<path d="M240 560 L336 560 L470 1024 L106 1024 Z" fill="#ffffff" opacity=".9"/><path d="M240 560 L106 1024 M336 560 L470 1024" stroke="#e8c8d6" stroke-width="3"/>'
    for i in range(5):
        for side in (-1,1):
            y=600+i*80; x=288+side*(70+i*40)
            s+=f'<rect x="{x-24}" y="{y}" width="48" height="{14+i*3}" rx="5" fill="#ffffff" {lw(2)}/><rect x="{x-24}" y="{y-24-i*4}" width="48" height="{24+i*4}" rx="6" fill="#fff" {lw(2)}/>'
    s+=f'<path d="M110 860 L110 400 Q288 200 466 400 L466 860" fill="none" stroke="#ffffff" stroke-width="22"/><path d="M110 860 L110 400 Q288 200 466 400 L466 860" fill="none" stroke="{LN}" stroke-width="2" opacity=".35"/>'
    for i in range(18):
        a=math.pi*(i/17); x=288-178*math.cos(a); y=400-150*math.sin(a)
        s+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="15" fill="{["#ff9ab8","#ffffff","#ffd1e0"][i%3]}" {lw(2)}/><circle cx="{x+7:.0f}" cy="{y+6:.0f}" r="7" fill="#8fcf7a"/>'
    for x in (110,466):
        for j in range(6): s+=f'<circle cx="{x}" cy="{460+j*70}" r="12" fill="{["#ff9ab8","#ffffff"][j%2]}" {lw(2)}/>'
    for i in range(14):
        p=((t*0.22+i*0.071)%1); x=(i*61+40*math.sin(t+i))%W; y=100+p*820
        s+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="6" ry="4" fill="#ffb3c8" opacity=".9" transform="rotate({(t*90+i*40)%360:.0f} {x:.0f} {y:.0f})"/>'
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=floor_pool(288,FEET,240,46,'#ffffff',.4)
    return s

b.split_bg=split_bg
def hook_right(t,kind='hook'):
    if kind=='hook': return right_room(t,'#ffe9ec','#fbdde2','#efc9cf','#d9a9b0','#c99aa2')
    return right_room(t,'#ece6ff','#e1d9fb','#d2c8ee','#ada0d6','#9d90c8')
def zoe_room(t):
    s=stripes('#fde6ea','#f8d9df',700,30)+wainscot(610,90,'#fbd3da','#f1b9c3','#e7a3b0')
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=f'<rect x="360" y="170" width="170" height="210" rx="6" fill="#bfe1ff" {lw(3)}/><path d="M445 170 L445 380 M360 275 L530 275" {lw(3)}/>'+glow(445,260,120,.5)
    s+=f'<path d="M350 160 Q445 200 540 160 L540 390 Q520 300 500 390 L390 390 Q370 300 350 390 Z" fill="#ff9ab0" opacity=".55"/>'
    s+=frame_pic(60,230,110,84)+f'<path d="M60 340 L170 340" {lw(2)}/>'
    for i in range(5): s+=f'<circle cx="{50+i*30}" cy="{360+8*math.sin(i)}" r="6" fill="#fff1b8"/>'+glow(50+i*30,360,22,.8)
    s+=lamp(288,120,'#ff8f9a',True,FEET+40,170)
    s+=wood_floor(700,'#e8c4b8','#cfa294','#c49486')+floor_pool(288,FEET,230,50,'#fff0f0',.35)
    s+=f'<ellipse cx="288" cy="935" rx="230" ry="50" fill="#ff9ab0" opacity=".45"/>'
    s+=plant(520,700,0.9)
    return s
def cafe_bg2(t):
    s=stripes('#f6e7d6','#efdcc6',700,30)
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=f'<rect x="300" y="160" width="240" height="140" rx="10" fill="#33413a" {lw(3)}/><text x="420" y="196" font-family="Montserrat" font-weight="900" font-size="20" fill="#fff" text-anchor="middle">☕ BEAN & BLOOM</text>'
    for i,l in enumerate(('LATTE ......... 4','MOCHA ......... 5','CHAI .......... 4')): s+=f'<text x="420" y="{228+i*22}" font-family="Montserrat" font-weight="700" font-size="14" fill="#e9e2d0" text-anchor="middle">{l}</text>'
    s+=f'<rect x="20" y="300" width="230" height="10" rx="3" fill="#c9a27c" {lw(2.5)}/>'
    for i in range(5): s+=cup_small(44+i*44,296)
    s+=lamp(150,120,'#3f6e5a',True,FEET+40,150)+lamp(430,110,'#3f6e5a',True,FEET+40,150)
    s+=wood_floor(700,'#cf9a6e','#a9744a','#a06c44')+floor_pool(300,FEET,260,55,'#fff3d9',.3)
    return s
def cup_small(x,y): return f'<path d="M{x-12} {y-26} L{x+12} {y-26} L{x+9} {y} L{x-9} {y} Z" fill="#fffaf2" {lw(2)}/>'
def cafe_counter(t):
    s=lg('ctr',[(0,'#8a5a3a'),(1,'#6a4228')])+f'<rect x="-10" y="{FEET-250}" width="290" height="260" fill="url(#ctr)" {lw(3)}/>'
    s+=f'<rect x="-14" y="{FEET-262}" width="298" height="18" rx="5" fill="#e9d6bd" {lw(3)}/>'
    s+=f'<rect x="150" y="{FEET-330}" width="60" height="70" rx="8" fill="#cfd3dc" {lw(2.5)}/><rect x="160" y="{FEET-320}" width="40" height="20" rx="4" fill="#2b2d3d"/>'
    for i in range(3): s+=f'<path d="M{20+i*80} {FEET-220} L{20+i*80} {FEET-10}" stroke="#5a3820" stroke-width="3" opacity=".6"/>'
    return s
def table_small(x,y):
    return (f'<ellipse cx="{x}" cy="{y-150}" rx="90" ry="16" fill="#e9d6bd" {lw(3)}/><rect x="{x-6}" y="{y-150}" width="12" height="150" fill="#6a4228"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="44" ry="8" fill="#6a4228"/>')
def class_bg(t):
    s=stripes('#e7f0ea','#dde9e1',700,30)+wainscot(610,90,'#cfe1d5','#b8d0c0','#a6c2b0')
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=f'<rect x="70" y="140" width="436" height="240" rx="8" fill="#355c4a" stroke="#6a4a3a" stroke-width="10"/>'
    s+=f'<text x="110" y="200" font-family="Montserrat" font-weight="700" font-style="italic" font-size="24" fill="#e9f3ec" opacity=".9">H₂O + ♥ = ?</text><path d="M110 240 Q200 220 300 250 T460 240" stroke="#e9f3ec" stroke-width="3" fill="none" opacity=".6"/>'
    s+=f'<text x="330" y="330" font-family="Montserrat" font-weight="800" font-size="18" fill="#ffe25d" opacity=".9">LAB DAY 🧪</text>'
    s+=lamp(160,90,'#3a4466',False)+lamp(420,90,'#3a4466',False)
    s+=wood_floor(700,'#cdb69a','#a98f72','#9d846a')
    return s
def lab_table(t):
    s=lg('lt',[(0,'#3a3d52'),(1,'#25283a')])+f'<rect x="20" y="{FEET-260}" width="536" height="270" rx="6" fill="url(#lt)" {lw(3)}/><rect x="14" y="{FEET-272}" width="548" height="20" rx="6" fill="#4a4e68" {lw(3)}/>'
    for i,(x,c) in enumerate(((90,'#7dff9a'),(470,'#ff7ac0'),(520,'#5db8ff'))):
        bub=(t*1.5+i)%1
        s+=f'<path d="M{x-14} {FEET-340} L{x-14} {FEET-310} L{x-34} {FEET-272} L{x+34} {FEET-272} L{x+14} {FEET-310} L{x+14} {FEET-340} Z" fill="#ffffff" fill-opacity=".5" {lw(2.5)}/>'
        s+=f'<path d="M{x-28} {FEET-284} L{x+28} {FEET-284} L{x+34} {FEET-272} L{x-34} {FEET-272} Z" fill="{c}" opacity=".85"/>'+glow(x,FEET-285,40,.6)
        s+=f'<circle cx="{x}" cy="{FEET-300-bub*60:.0f}" r="5" fill="{c}" opacity="{1-bub:.2f}"/>'
    return s
def living_bg(t):
    s=stripes('#e9e4f6','#dfd9f0',700,30)+wainscot(610,90,'#d9d1ee','#c4b9e2','#b4a8d6')
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=frame_pic(80,230)+frame_pic(400,210,100,120)
    s+=lamp(288,110,'#9a7dff',True,FEET+40,180)
    s+=wood_floor(700,'#c9b0a0','#a88e80','#9d8476')+floor_pool(288,FEET,250,55,'#ffffff',.3)
    s+=plant(40,700,0.9)
    return s
def couch(x,y):
    s=lg('cu',[(0,'#ef8a8a'),(1,'#d46a6e')])
    s+=f'<rect x="{x-250}" y="{y-280}" width="500" height="200" rx="40" fill="url(#cu)" {lw(3)}/>'
    s+=f'<rect x="{x-270}" y="{y-150}" width="60" height="150" rx="26" fill="#d46a6e" {lw(3)}/><rect x="{x+210}" y="{y-150}" width="60" height="150" rx="26" fill="#d46a6e" {lw(3)}/>'
    s+=f'<rect x="{x-220}" y="{y-120}" width="440" height="80" rx="20" fill="#e57a7e" {lw(3)}/>'
    s+=f'<path d="M{x-230} {y-260} Q{x} {y-276} {x+230} {y-260}" stroke="#fff" stroke-width="6" opacity=".35" fill="none"/>'
    s+=f'<rect x="{x-230}" y="{y-42}" width="14" height="44" fill="#6a4228"/><rect x="{x+216}" y="{y-42}" width="14" height="44" fill="#6a4228"/>'
    return s
def mall_bg(t):
    s=lg('mb',[(0,'#f2eef8'),(1,'#e3dcef')])+f'<rect width="{W}" height="{H}" fill="url(#mb)"/>'
    s+=f'<rect x="250" y="160" width="310" height="560" rx="8" fill="#fff6fa" {lw(3)}/><rect x="250" y="160" width="310" height="60" rx="8" fill="#ff8fb1" {lw(3)}/>'
    s+=f'<text x="405" y="200" font-family="Montserrat" font-weight="900" font-size="24" fill="#fff" text-anchor="middle">✨ BELLA</text>'
    s+=lamp(405,232,'#ffffff',True,FEET-60,110)
    s+=f'<ellipse cx="400" cy="{FEET-60}" rx="80" ry="14" fill="#e8d6e2"/>'
    for x in (40,150): s+=f'<rect x="{x}" y="200" width="80" height="460" rx="6" fill="#ece6f4" {lw(2.5)}/>'
    s+=wood_floor(720,'#e3dbe9','#c9bfd4','#bdb2ca')+floor_pool(200,FEET+40,200,40,'#ffffff',.4)
    return s
def mall_glass(t):
    s=f'<rect x="262" y="226" width="286" height="486" fill="#cfe9ff" opacity=".18"/>'
    s+=f'<path d="M300 240 L360 240 L280 700 L262 700 Z" fill="#fff" opacity=".22"/><path d="M400 240 L420 240 L340 700 L320 700 Z" fill="#fff" opacity=".18"/>'
    s+=f'<rect x="250" y="700" width="310" height="22" fill="#d9cfe4" {lw(3)}/>'
    return s
def hang_bg(t):
    s=stripes('#e6eefc','#dbe5f8',700,30)+wainscot(610,90,'#cfdbf2','#b7c7e8','#a6b8de')
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    s+=f'<rect x="400" y="150" width="140" height="440" rx="6" fill="#ffffff" {lw(3)}/><rect x="410" y="160" width="120" height="420" fill="#2a3050"/>'
    s+=f'<rect x="60" y="210" width="230" height="140" rx="8" fill="#22243a" {lw(3)}/><rect x="70" y="220" width="210" height="120" rx="4" fill="#5db8ff" opacity="{0.7+0.2*math.sin(t*4):.2f}"/><text x="175" y="292" font-size="40" text-anchor="middle">⚽</text>'
    s+=glow(175,280,120,.5)
    s+=wood_floor(700,'#cdb8a6','#a9927f','#9e8776')+floor_pool(288,FEET,250,55,'#ffffff',.3)
    return s
def bed_night(t,clock='4:00'):
    s=lg('bn',[(0,'#2c2a5a'),(1,'#3d3570')])+f'<rect width="{W}" height="700" fill="url(#bn)"/>'
    for x in range(0,W+30,60): s+=f'<rect x="{x}" y="0" width="30" height="700" fill="#ffffff" opacity=".03"/>'
    s+=f'<rect x="60" y="150" width="160" height="200" rx="6" fill="#141a3c" {lw(3)}/><circle cx="170" cy="210" r="26" fill="#fff4c2"/>'+glow(170,210,90,.5)+f'<path d="M140 150 L140 350 M60 250 L220 250" {lw(3)}/>'
    s+=f'<rect x="380" y="200" width="150" height="66" rx="10" fill="#17121c" {lw(3)}/><text x="455" y="248" font-family="Montserrat" font-weight="900" font-size="36" fill="#ff5d5d" text-anchor="middle">{clock}</text>'+glow(455,233,90,.35)
    s+=f'<rect x="230" y="560" width="70" height="120" rx="6" fill="#6a4a3a" {lw(2.5)}/>'
    s+=f'<rect x="250" y="520" width="30" height="40" rx="6" fill="#ffe08a" {lw(2.5)}/>'+glow(265,530,130,.9)+f'<path d="M265 540 L80 900 L460 900 Z" fill="url(#cone)" opacity=".6"/>'
    s+=wood_floor(700,'#4a3f78','#2f2856','#3d3468')
    s+=f'<rect x="290" y="{FEET-200}" width="300" height="210" rx="16" fill="#6a5aa0" {lw(3)}/><rect x="300" y="{FEET-330}" width="120" height="60" rx="20" fill="#fff" {lw(3)}/>'
    return s
def blankets(x,y,n,t,tb):
    cols=['#9fc6f0','#f4a6b8','#ffd86b']; s=''
    for i in range(n):
        t0=tb+(i-1)*0.35 if i>0 else -9
        drop=(1-eout((t-t0)/0.35))*-120 if t0>0 and t<t0+0.35 else 0
        yy=y-105-i*16+drop
        s+=f'<path d="M{x-200} {yy:.0f} Q{x} {yy-30:.0f} {x+200} {yy:.0f} L{x+210} {y+10} L{x-210} {y+10} Z" fill="{cols[i]}" {lw(3)}/>'
        s+=f'<path d="M{x-180} {yy+16:.0f} Q{x} {yy-10:.0f} {x+180} {yy+16:.0f}" stroke="#fff" stroke-width="5" opacity=".4" fill="none"/>'
    return s
def chair(x,y):
    return (f'<rect x="{x-80}" y="{y-260}" width="160" height="150" rx="20" fill="#8a6a9a" {lw(3)}/><rect x="{x-90}" y="{y-120}" width="180" height="40" rx="12" fill="#9a7aaa" {lw(3)}/>'
            f'<rect x="{x-76}" y="{y-82}" width="12" height="82" fill="#3a2a40"/><rect x="{x+64}" y="{y-82}" width="12" height="82" fill="#3a2a40"/>')
def quiet_bg(t,dim=0.0):
    s=lg('qb',[(0,'#3a3260'),(1,'#4a3f72')])+f'<rect width="{W}" height="700" fill="url(#qb)"/>'
    for x in range(0,W+30,60): s+=f'<rect x="{x}" y="0" width="30" height="700" fill="#ffffff" opacity=".035"/>'
    s+=wainscot(610,90,'#3f3668','#352d5c','#4a4078')
    s+=f'<rect x="200" y="150" width="176" height="210" rx="6" fill="#1c2244" {lw(3)}/><circle cx="330" cy="200" r="20" fill="#fff4c2"/>'+glow(330,200,80,.5)+f'<path d="M288 150 L288 360 M200 255 L376 255" {lw(3)}/>'
    for i in range(14):
        x=200+(i*37)%176; y=150+((i*53)+t*240)%210
        s+=f'<path d="M{x} {y:.0f} l-4 14" stroke="#9fc6f0" stroke-width="2" opacity=".6"/>'
    s+=f'<rect x="500" y="420" width="10" height="290" fill="#3a2a40"/><path d="M470 420 L540 420 L520 370 L490 370 Z" fill="#ffd28a" {lw(2.5)}/>'+glow(505,420,170,.9)
    s+=wood_floor(700,'#5a4a80','#3a3060','#4a3f70')+floor_pool(380,FEET,240,50,'#ffd28a',.25)
    if dim: s+=f'<rect width="{W}" height="{H}" fill="#120a20" opacity="{dim}"/>'
    return s
def hospital_bg(t):
    s=stripes('#eaf4f6','#e0eef1',700,30)+wainscot(610,90,'#d4e8ec','#bcdbe1','#a9ced6')
    s+=f'<rect x="300" y="140" width="230" height="250" rx="8" fill="#bfe6ff" {lw(3)}/><path d="M415 140 L415 390 M300 265 L530 265" {lw(3)}/>'+glow(415,250,200,.7)
    s+=f'<path d="M415 390 L240 900 L600 900 Z" fill="url(#cone)" opacity=".7"/>'
    s+=f'<rect x="70" y="200" width="110" height="80" rx="8" fill="#fff" {lw(2.5)}/><text x="125" y="236" font-size="22" text-anchor="middle">🎈</text><text x="125" y="264" font-family="Montserrat" font-weight="900" font-size="13" fill="#e8455a" text-anchor="middle">IT\'S A GIRL</text>'
    for i,c in enumerate(('#ff9ab8','#ffd86b','#9fc6f0')):
        x=70+i*36; s+=f'<path d="M{x} 300 Q{x-10} 360 {x+4} 420" stroke="{LN}" stroke-width="2" fill="none"/><ellipse cx="{x}" cy="290" rx="20" ry="26" fill="{c}" {lw(2.5)}/>'
    s+=wood_floor(700,'#d7e3e6','#b9c9cd','#aebec2')+floor_pool(300,FEET,260,55,'#ffffff',.4)
    s+=f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#toplt)"/>'
    return s
def hosp_bed(x,y):
    return (f'<rect x="{x-220}" y="{y-200}" width="440" height="150" rx="18" fill="#ffffff" {lw(3)}/><rect x="{x-220}" y="{y-120}" width="440" height="70" rx="12" fill="#9fc6f0" {lw(3)}/>'
            f'<rect x="{x-240}" y="{y-330}" width="22" height="330" rx="8" fill="#cfd8e0" {lw(3)}/><rect x="{x-200}" y="{y-50}" width="14" height="50" fill="#9aa6b2"/><rect x="{x+186}" y="{y-50}" width="14" height="50" fill="#9aa6b2"/>')
for n in ('hook_right','zoe_room','cafe_bg2','cafe_counter','table_small','class_bg','lab_table','living_bg','couch','mall_bg','mall_glass','hang_bg','bed_night','blankets','chair','quiet_bg','hospital_bg','hosp_bed'):
    setattr(b,n,globals()[n])
_bean=b.bean
def bean(x,y,col,t,laugh,flip=False): return f'<g filter="url(#cs)">{_bean(x,y,col,t,laugh,flip)}</g>'
b.bean=bean

def frame(t):
    idx=max(i for i,c in enumerate(b.CUTS) if c<=t+1e-6)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}{b.SCENES[idx][1](t)}'
    s+=f'<rect width="{W}" height="{H}" fill="url(#vg)"/>'
    s+=b.caption(t)
    dc=t-b.CUTS[idx]
    if idx>0 and dc<0.16: s+=f'<rect width="{W}" height="{H}" fill="#fff" opacity="{1-dc/0.16:.2f}"/>'
    if t>b.END-0.5: s+=f'<rect width="{W}" height="{H}" fill="#000" opacity="{min(1,(t-(b.END-0.5))/0.5):.2f}"/>'
    return s+'</svg>'
if __name__=='__main__':
    import sys,os,json
    if sys.argv[1]=='pops':
        i=0
        while i/20<b.END: frame(i/20); i+=1
        json.dump(sorted(b.POPS),open('pops.json','w')); print(len(b.POPS))
    else:
        os.makedirs('pv',exist_ok=True)
        for f in os.listdir('pv'): os.remove('pv/'+f)
        for i,t in enumerate(float(x) for x in sys.argv[1:]): open(f'pv/p{i:03d}.svg','w').write(frame(t))
