from common import *
import common
FEET=900
POPS=set()
_st=sticker; _bb=bubble
def sticker(x,y,text,t,t0,*a,**k):
    POPS.add(round(t0,3)); return _st(x,y,text,t,t0,*a,**k)
def bubble(x,y,text,t,t0,*a,**k):
    POPS.add(round(t0,3)); return _bb(x,y,text,t,t0,*a,**k)

def place(svg,x,y,sc): return C.place(svg,x,y,sc)
def val(t,**kw): return G.girl('valentina',t,blink=kw.pop('blink',blink(t,0.7)),**kw)
def you(t,**kw): return C.you(t,blink=kw.pop('blink',blink(t,1.9)),**kw)
def gz(t,keys,tr=0.14):
    """gaze timeline: keys=[(t0,(lx,ly)),...] sorted; quick eased eye moves"""
    cur=keys[0][1]
    for i in range(1,len(keys)):
        t0,g=keys[i]
        if t>=t0:
            p=ease((t-t0)/tr); prev=cur
            cur=(prev[0]+(g[0]-prev[0])*p, prev[1]+(g[1]-prev[1])*p)
    return cur
VIEW=(0,0); TO_R=(13,0); TO_L=(-13,0)

def talking_mouth(t,spans):
    a=talkamt(t,spans)
    return ('talk',a) if a is not None else (None,0)

# ---------------- reel (from ep2, smooth 60fps version) ----------------
REEL=['sofia','valentina','lily','nora','mia']
def reel_scene(t,t0,t_land,final):
    cx=432; top=200; bot=FEET+30; card=780
    order=[n for n in REEL if n!=final]
    seq=[order[i%len(order)] for i in range(14)]+[final]
    D=card*(len(seq)-1)
    f=lambda u:1-(1-u)**3.2
    if t<t0: pos=0; speed=0
    elif t<t_land:
        u=(t-t0)/(t_land-t0); pos=D*f(u); speed=D*(f(min(1,u+1/60/(t_land-t0)))-f(u))
    else: pos=D; speed=0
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
                       armR='wave' if landed and t<t_land+1.4 else 'down',happy=landed and t<t_land+0.7,look=gz(t,[(0,VIEW),(t_land+1.0,TO_L),(t_land+2.2,VIEW)]) if landed else 0)
            g+=B.shadow(cx,yy,70,0.2)+(act(place(fig,cx,yy,GS),cx,yy,t,[('hop',t_land+0.05,0.35)]) if landed else place(fig,cx,yy,GS))
        return g
    if speed>2:
        for k,op in ((0.66,0.22),(0.33,0.38)):
            s+=f'<g opacity="{op}" filter="url(#mb)">{figs(-speed*k)}</g>'
        s+=f'<g filter="url(#mb)">{figs(0)}</g>' if blur>0.6 else figs(0)
    else: s+=figs(0)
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

# ---------------- RECEIPT device ----------------
def money(v,cents=False):
    return f'${v:,.2f}' if cents else f'${v:,.0f}'
def receipt(x,y,t,tp,items,total,t_total,cents=False,t_out=None,stamp=None,t_stamp=None,header='VALENTINA ♦ DATE',w=176):
    """paper prints downward from a slot at (x,y). items: [(name,price)]"""
    if t<tp-0.05: return ''
    k=popk(t,tp-0.05,0.2)
    out=0
    if t_out is not None and t>t_out: out=ease((t-t_out)/0.35)
    if out>=1: return ''
    rows=len(items)
    full=58+rows*24+(64 if total is not None else 26)
    pr=ease((t-tp)/(0.35+0.12*rows))
    hh=max(8,full*pr)
    s=f'<g transform="translate({x:.1f} {y-out*520:.1f}) scale({k:.3f})">'
    # printer slot
    s+=f'<rect x="{-w/2-14}" y="-16" width="{w+28}" height="26" rx="10" fill="#2b2d3d" stroke="{OL}" stroke-width="4"/><rect x="{-w/2-4}" y="-4" width="{w+8}" height="6" rx="3" fill="#111"/>'
    s+=f'<clipPath id="rcp{int(x)}"><rect x="{-w/2-4}" y="0" width="{w+8}" height="{hh+14:.1f}"/></clipPath><g clip-path="url(#rcp{int(x)})">'
    # paper (zigzag bottom) with soft shadow
    zz=''.join(f' L{-w/2+i*w/12+w/24:.1f} {full+8} L{-w/2+(i+1)*w/12:.1f} {full}' for i in range(12))
    paper=f'M{-w/2} 0 L{w/2} 0 L{w/2} {full}'+''.join(f' L{w/2-i*w/12-w/24:.1f} {full+8} L{w/2-(i+1)*w/12:.1f} {full}' for i in range(12))+' Z'
    s+=f'<path d="{paper}" transform="translate(4 5)" fill="{OL}" opacity=".35"/>'
    s+=f'<path d="{paper}" fill="#fffdf6" stroke="{OL}" stroke-width="3"/>'
    s+=f'<path d="M{w/2-14} 8 L{w/2-14} {full-6}" stroke="#ece5d2" stroke-width="6"/>'
    s+=f'<text x="0" y="28" font-family="Montserrat" font-weight="900" font-size="14" fill="{OL}" text-anchor="middle" letter-spacing="1">{esc(header)}</text>'
    s+=f'<path d="M{-w/2+12} 42 L{w/2-12} 42" stroke="{OL}" stroke-width="2" stroke-dasharray="5 4"/>'
    for i,(nm,pv) in enumerate(items):
        yy=64+i*24
        s+=f'<text x="{-w/2+12}" y="{yy}" font-family="Montserrat" font-weight="700" font-size="12.5" fill="#3a3640">{esc(nm)}</text>'
        s+=f'<text x="{w/2-12}" y="{yy}" font-family="Montserrat" font-weight="800" font-size="12.5" fill="{OL}" text-anchor="end">{esc(pv)}</text>'
    yb=50+rows*24
    s+=f'<path d="M{-w/2+12} {yb} L{w/2-12} {yb}" stroke="{OL}" stroke-width="2" stroke-dasharray="5 4"/>'
    if total is not None:
        if t<t_total-0.6: shown='$ ...'
        else:
            p=min(1,(t-(t_total-0.6))/0.6); p=1-(1-p)**3
            shown=money(total*p,cents)
        big=t>=t_total
        kk=1+0.25*math.sin(min(1,(t-t_total)/0.25)*math.pi) if big and t<t_total+0.25 else 1
        s+=f'<text x="{-w/2+12}" y="{yb+36}" font-family="Montserrat" font-weight="900" font-size="13" fill="{OL}">TOTAL</text>'
        s+=(f'<g transform="translate({w/2-12} {yb+40}) scale({kk:.3f})"><text x="0" y="0" font-family="Montserrat" font-weight="900" font-size="25" '
            f'fill="{"#1f9d55" if big else OL}" text-anchor="end">{esc(shown)}</text></g>')
    else:
        s+=f'<text x="0" y="{yb+20}" font-family="Montserrat" font-weight="800" font-size="12" fill="#8a8590" text-anchor="middle">TOTAL: ???</text>'
    s+='</g>'
    if stamp and t>=t_stamp:
        x0=(t-t_stamp)/0.18; kk=1 if x0>=1 else 1.8-0.8*eout(x0)
        s+=(f'<g transform="translate(6 {full*0.55:.1f}) rotate(-12) scale({0.55*kk:.3f})" opacity="{min(1,x0*2):.2f}">'
            f'<rect x="-150" y="-44" width="300" height="88" rx="14" fill="#ffffff" fill-opacity=".55" stroke="#e8455a" stroke-width="9"/>'
            f'<text x="0" y="20" font-family="Montserrat" font-weight="900" font-size="46" fill="#e8455a" text-anchor="middle">{esc(stamp)}</text></g>')
    if total is not None and t_total<=t<t_total+0.6:
        p=(t-t_total)/0.6
        for i in range(6):
            a=-0.3+i*0.75; r=30+80*eout(p)
            s+=sparkle(w/2-40+math.cos(a)*r,yb+30+math.sin(a)*r,0.9*(1-p)+0.2,1-p)
    return s+'</g>'

# ---------------- backgrounds ----------------
def sky(c0,c1):
    return (f'<linearGradient id="sk{c0[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>'
            f'<rect width="{W}" height="{H}" fill="url(#sk{c0[1:]})"/>')
def palm(x,y,sc=1,t=0):
    sw=3*math.sin(t*1.5+x)
    s=f'<g transform="translate({x} {y}) scale({sc})"><path d="M-8 0 Q-4 -160 10 -300 L22 -300 Q10 -160 12 0 Z" fill="#a8743f" stroke="{OL}" stroke-width="5"/>'
    s+=f'<g transform="rotate({sw:.1f} 16 -300)">'
    for a in (-150,-110,-60,-20,20):
        s+=f'<path d="M16 -300 Q{16+90*math.cos(math.radians(a)):.0f} {-300+90*math.sin(math.radians(a))-30:.0f} {16+150*math.cos(math.radians(a)):.0f} {-300+150*math.sin(math.radians(a))+40:.0f}" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round"/>'
        s+=f'<path d="M16 -300 Q{16+90*math.cos(math.radians(a)):.0f} {-300+90*math.sin(math.radians(a))-30:.0f} {16+150*math.cos(math.radians(a)):.0f} {-300+150*math.sin(math.radians(a))+40:.0f}" fill="none" stroke="#4fae5c" stroke-width="20" stroke-linecap="round"/>'
    return s+'</g></g>'
def street_day(t):
    s=sky('#8fd3ff','#d9f2ff')
    s+=B.cloud(120+10*math.sin(t*0.3),180,0.6)+B.cloud(430-8*t%40,240,0.45)
    for i,(x,h,c) in enumerate(((20,300,'#f3c6a5'),(140,380,'#f7dcc2'),(260,260,'#efb796'),(380,340,'#f6d3b6'),(500,290,'#f1c3a0'))):
        s+=f'<rect x="{x}" y="{700-h}" width="118" height="{h}" fill="{c}" stroke="{OL}" stroke-width="4"/>'
        for r in range(int(h/70)):
            s+=f'<rect x="{x+20}" y="{700-h+24+r*70}" width="30" height="36" rx="4" fill="#bfe6ff" stroke="{OL}" stroke-width="3"/><rect x="{x+68}" y="{700-h+24+r*70}" width="30" height="36" rx="4" fill="#bfe6ff" stroke="{OL}" stroke-width="3"/>'
    s+=palm(60,720,1.0,t)+palm(520,720,0.9,t+1)
    s+=f'<rect x="0" y="700" width="{W}" height="60" fill="#d8d2c8"/><rect x="0" y="756" width="{W}" height="268" fill="#5c5f70"/>'
    for x in range(0,W,110): s+=f'<rect x="{x+20}" y="880" width="60" height="10" rx="4" fill="#f2f2f2"/>'
    return s
def convertible(x,y,sc=1):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})">'
    s+=f'<path d="M-200 -20 Q-206 -84 -150 -92 L-60 -96 L-20 -100 L120 -100 Q150 -100 176 -84 L206 -70 Q222 -60 220 -20 Q220 6 196 8 L-178 8 Q-200 6 -200 -20 Z" fill="#fbfaf8" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    s+=f'<path d="M-180 -60 L190 -64" stroke="#e5e2dc" stroke-width="10"/><path d="M-170 -80 Q-30 -94 150 -88" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".9"/>'
    s+=f'<path d="M30 -100 L60 -160 L76 -160 L58 -100" fill="#bfe6ff" fill-opacity=".7" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
    s+=f'<rect x="196" y="-56" width="22" height="16" rx="5" fill="#ffe08a" stroke="{OL}" stroke-width="4"/><rect x="-204" y="-54" width="16" height="14" rx="4" fill="#ff5d5d" stroke="{OL}" stroke-width="4"/>'
    for wx in (-120,130):
        s+=f'<circle cx="{wx}" cy="6" r="38" fill="#26232e" stroke="{OL}" stroke-width="7"/><circle cx="{wx}" cy="6" r="16" fill="#cfd3dc" stroke="{OL}" stroke-width="4"/>'
    s+=f'<path d="M-40 -40 L80 -40" stroke="{OL}" stroke-width="5" stroke-linecap="round"/><rect x="-30" y="-52" width="18" height="8" rx="3" fill="#cfd3dc"/>'
    return s+'</g>'
def rooftop_bg(t):
    s=sky('#1c1f4a','#5b3f7a')
    for i in range(22):
        x=(i*83)%W; y=(i*47)%260+40
        s+=f'<circle cx="{x}" cy="{y}" r="{1.5+(i%3)*0.6}" fill="#fff" opacity="{0.5+0.4*math.sin(t*2+i):.2f}"/>'
    s+=f'<circle cx="470" cy="150" r="34" fill="#fff4c2"/><circle cx="470" cy="150" r="70" fill="#fff4c2" opacity=".12"/>'
    for i,(x,h) in enumerate(((0,260),(70,340),(150,220),(230,380),(320,280),(400,330),(480,250))):
        s+=f'<rect x="{x}" y="{640-h}" width="80" height="{h}" fill="#2a2c5e"/>'
        for r in range(int(h/34)):
            for cc in range(3):
                if (i*7+r*3+cc)%4: s+=f'<rect x="{x+10+cc*22}" y="{640-h+14+r*34}" width="10" height="14" fill="#ffd86b" opacity="{0.45+0.3*((i+r+cc)%2):.2f}"/>'
    s+=B.string_lights(t,150)
    s+=f'<rect x="0" y="640" width="{W}" height="40" fill="#8b6a52" stroke="{OL}" stroke-width="4"/>'
    for x in range(0,W,48): s+=f'<rect x="{x+6}" y="600" width="8" height="40" fill="#e9e2d6" stroke="{OL}" stroke-width="2"/>'
    s+=f'<rect x="0" y="600" width="{W}" height="8" fill="#e9e2d6" stroke="{OL}" stroke-width="2"/>'
    s+=B.floor(680,'#6e5446')
    for x in range(0,W,64): s+=f'<path d="M{x} 680 L{x-40} 1024" stroke="#5e463a" stroke-width="3"/>'
    return s
def dinner_table(x,y,t):
    fl=1+0.15*math.sin(t*13)+0.1*math.sin(t*7)
    s=f'<ellipse cx="{x}" cy="{y}" rx="110" ry="24" fill="#fbfaf8" stroke="{OL}" stroke-width="5"/>'
    s+=f'<path d="M{x-104} {y} L{x-96} {y+50} Q{x} {y+66} {x+96} {y+50} L{x+104} {y} Z" fill="#fbfaf8" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
    s+=f'<rect x="{x-8}" y="{y+56}" width="16" height="{FEET-y-56}" fill="#3a3640" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="{x-7}" y="{y-56}" width="14" height="48" rx="3" fill="#fff4d6" stroke="{OL}" stroke-width="4"/>'
    s+=f'<ellipse cx="{x}" cy="{y-66}" rx="{7*fl:.1f}" ry="{13*fl:.1f}" fill="#ffb347"/><ellipse cx="{x}" cy="{y-62}" rx="4" ry="7" fill="#fff6c2"/><circle cx="{x}" cy="{y-60}" r="44" fill="#ffd27a" opacity="{0.18*fl:.2f}"/>'
    for gx in (x-62,x+62):
        s+=f'<path d="M{gx-10} {y-44} L{gx+10} {y-44} L{gx+6} {y-22} L{gx-6} {y-22} Z" fill="#f7e7a8" fill-opacity=".8" stroke="{OL}" stroke-width="3"/><path d="M{gx} {y-22} L{gx} {y-8}" stroke="{OL}" stroke-width="3"/>'
    return s
def jet(x,y,sc=1):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})">'
    s+=f'<path d="M-40 -20 L-90 -86 L-60 -86 L30 -20 Z" fill="#dfe6ef" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
    s+=f'<path d="M-200 -14 Q-210 -40 -170 -44 L140 -44 Q210 -40 230 -10 Q210 14 150 16 L-170 16 Q-206 14 -200 -14 Z" fill="#fbfaf8" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    s+=f'<path d="M-180 -44 L-220 -110 L-190 -110 L-130 -44 Z" fill="#e7b94a" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
    s+=f'<path d="M-190 0 L200 0" stroke="#e7b94a" stroke-width="6"/>'
    for i in range(7): s+=f'<ellipse cx="{-110+i*34}" cy="-22" rx="9" ry="11" fill="#7fc4ff" stroke="{OL}" stroke-width="3"/>'
    s+=f'<path d="M168 -30 Q196 -30 212 -14 L178 -14 Z" fill="#3b4766"/>'
    s+=f'<path d="M-20 4 L40 70 L76 70 L50 4 Z" fill="#dfe6ef" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
    s+=f'<path d="M-150 -36 Q0 -44 150 -38" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    return s+'</g>'
def eiffel(x,y,sc=1,col='#6b5a8e'):
    s=f'<g transform="translate({x} {y}) scale({sc})" fill="none" stroke="{col}" stroke-linejoin="round">'
    s+=f'<path d="M-120 0 Q-60 -120 -26 -300 L-8 -520 L8 -520 L26 -300 Q60 -120 120 0 L70 0 Q30 -80 0 -90 Q-30 -80 -70 0 Z" fill="{col}" stroke="{OL}" stroke-width="6"/>'
    s+=f'<rect x="-64" y="-180" width="128" height="16" fill="{col}" stroke="{OL}" stroke-width="5"/><rect x="-36" y="-330" width="72" height="12" fill="{col}" stroke="{OL}" stroke-width="5"/>'
    s+=f'<path d="M0 -520 L0 -570" stroke="{OL}" stroke-width="6"/>'
    s+=f'<path d="M-40 -170 L40 -170 M-20 -300 L20 -230 M20 -300 L-20 -230" stroke="#ffffff" stroke-opacity=".25" stroke-width="4"/>'
    return s+'</g>'
def paris_bg(t):
    s=sky('#ffd6e6','#fff1d6')
    s+=B.cloud(100,170,0.5)+B.cloud(300+6*math.sin(t*0.4),130,0.4)
    s+=eiffel(470,690,0.95)
    for i,(x,h,c) in enumerate(((0,230,'#f4e3c7'),(120,190,'#efd7b6'),(230,250,'#f6e7cf'))):
        s+=f'<rect x="{x}" y="{700-h}" width="112" height="{h}" fill="{c}" stroke="{OL}" stroke-width="4"/><path d="M{x-6} {700-h} L{x+56} {650-h} L{x+118} {700-h} Z" fill="#7a86a8" stroke="{OL}" stroke-width="4"/>'
        for r in range(int(h/70)):
            s+=f'<rect x="{x+18}" y="{700-h+20+r*70}" width="26" height="40" rx="12" fill="#a9c9e8" stroke="{OL}" stroke-width="3"/><rect x="{x+66}" y="{700-h+20+r*70}" width="26" height="40" rx="12" fill="#a9c9e8" stroke="{OL}" stroke-width="3"/>'
    # cafe awning
    for i in range(6):
        s+=f'<path d="M{i*58} 470 L{i*58+58} 470 L{i*58+58} 520 Q{i*58+29} 540 {i*58} 520 Z" fill="{"#e8455a" if i%2==0 else "#fff"}" stroke="{OL}" stroke-width="4"/>'
    s+=B.floor(700,'#e3d3bd')
    for x in range(-40,W,50):
        for y in range(720,1024,40): s+=f'<rect x="{x+(20 if (y//40)%2 else 0)}" y="{y}" width="48" height="38" rx="4" fill="#d8c6ad"/>'
    return s
def cabin_bg(t):
    s=B.rect('#f3ead9')
    s+=f'<path d="M0 0 L{W} 0 L{W} 140 Q288 200 0 140 Z" fill="#e6dac4"/>'
    for i,x in enumerate((70,200,330,460)):
        s+=f'<rect x="{x-42}" y="230" width="84" height="120" rx="42" fill="#cfc3ab" stroke="{OL}" stroke-width="5"/>'
        s+=f'<clipPath id="win{i}"><rect x="{x-32}" y="240" width="64" height="100" rx="32"/></clipPath><g clip-path="url(#win{i})"><rect x="{x-32}" y="240" width="64" height="100" fill="#8fd3ff"/>'
        for k in range(3):
            cx=(x-60+((t*120+k*70+i*30)%140))
            s+=f'<ellipse cx="{cx:.0f}" cy="{270+k*25}" rx="26" ry="10" fill="#fff"/>'
        s+='</g>'
    s+=f'<rect x="0" y="400" width="{W}" height="12" fill="#c8a96a"/>'
    s+=B.floor(700,'#4b3f5e')+f'<rect x="0" y="700" width="{W}" height="12" fill="#c8a96a"/>'
    return s
def seat(x,y):
    return (f'<rect x="{x-110}" y="{y-330}" width="220" height="300" rx="60" fill="#efe3c8" stroke="{OL}" stroke-width="6"/>'
            f'<rect x="{x-86}" y="{y-306}" width="172" height="120" rx="40" fill="#f7eedb"/>'
            f'<rect x="{x-130}" y="{y-120}" width="40" height="120" rx="16" fill="#d9c7a0" stroke="{OL}" stroke-width="5"/><rect x="{x+90}" y="{y-120}" width="40" height="120" rx="16" fill="#d9c7a0" stroke="{OL}" stroke-width="5"/>')
def mansion_bg(t):
    s=B.rect('#1f4d45')
    for x in range(0,W,64): s+=f'<rect x="{x+28}" y="0" width="8" height="700" fill="#245a51"/>'
    s+=f'<rect x="0" y="560" width="{W}" height="12" fill="#c9a24a"/>'
    for x,y,w,h in ((40,250,120,150),(416,250,120,150)):
        s+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#c9a24a" stroke="{OL}" stroke-width="5"/><rect x="{x+12}" y="{y+12}" width="{w-24}" height="{h-24}" fill="#e8d7b0"/><circle cx="{x+w/2}" cy="{y+h/2}" r="22" fill="#d98a8a"/>'
    # chandelier
    s+=f'<path d="M288 0 L288 110" stroke="#c9a24a" stroke-width="5"/>'
    s+=f'<path d="M200 130 Q288 190 376 130" fill="none" stroke="#c9a24a" stroke-width="8"/>'
    for i,x in enumerate((210,250,288,326,366)):
        fl=0.8+0.2*math.sin(t*9+i)
        s+=f'<rect x="{x-5}" y="{108-(i%2)*10}" width="10" height="26" fill="#fff4d6" stroke="{OL}" stroke-width="3"/><ellipse cx="{x}" cy="{100-(i%2)*10}" rx="5" ry="9" fill="#ffd27a"/><circle cx="{x}" cy="{100-(i%2)*10}" r="22" fill="#ffd27a" opacity="{0.2*fl:.2f}"/>'
    for i in range(6): s+=f'<path d="M{230+i*12} 150 L{226+i*12} 176" stroke="#dfe9ff" stroke-width="4"/>'
    s+=B.floor(700,'#efeae2')
    for x in range(-60,W,120): s+=f'<path d="M{x} 700 L{x-80} 1024" stroke="#d6cfc2" stroke-width="3"/><path d="M{x+40} 760 Q{x+70} 800 {x+50} 860" fill="none" stroke="#ddd6ca" stroke-width="3"/>'
    s+=f'<rect x="0" y="700" width="{W}" height="10" fill="#c9a24a"/>'
    return s
def icon_badge(x,y,t,t0,emoji,gone=None):
    k=popk(t,t0,0.22)
    if k<=0: return ''
    if gone is not None and t>=gone:
        p=(t-gone)/0.3
        if p>=1: return ''
        return f'<g transform="translate({x} {y-60*p:.1f}) scale({k*(1-p)+0.001:.3f}) rotate({200*p:.0f})" opacity="{1-p:.2f}">'+_badge(emoji)+'</g>'
    bob=5*math.sin(t*4+x)
    return f'<g transform="translate({x} {y+bob:.1f}) scale({k:.3f})">'+_badge(emoji)+'</g>'
def _badge(e):
    return (f'<circle r="40" fill="#fff" stroke="{OL}" stroke-width="5"/><circle r="40" fill="url(#gold)" opacity=".0"/>'
            f'<path d="M-24 -22 Q-10 -34 8 -34" fill="none" stroke="#e9eef7" stroke-width="7" stroke-linecap="round"/>'
            f'<text y="15" font-size="42" text-anchor="middle">{e}</text>')
def bus_bg(t):
    sh=2.5*math.sin(t*11)+1.5*math.sin(t*5.3)
    s=f'<g transform="translate(0 {sh:.1f})">'
    s+=B.rect('#f4e6b8')
    s+=f'<rect x="0" y="0" width="{W}" height="120" fill="#e3d29b"/>'
    s+=f'<rect x="0" y="200" width="{W}" height="300" fill="#cdbb83"/>'
    sc=(t*260)%240
    for i in range(4):
        x0=i*150+10
        s+=f'<clipPath id="bw{i}"><rect x="{x0}" y="215" width="130" height="200" rx="16"/></clipPath><g clip-path="url(#bw{i})"><rect x="{x0}" y="215" width="130" height="200" fill="#9ed8ff"/>'
        for k in range(4):
            bx=x0-120+((k*90-sc*1.0)%360)
            s+=f'<rect x="{bx:.0f}" y="{300-(k%3)*30}" width="70" height="{140+(k%3)*30}" fill="{["#f3c6a5","#e8b4c8","#bfd7a9"][k%3]}" stroke="{OL}" stroke-width="3"/>'
        s+=f'<path d="M{x0+10} 240 L{x0+40} 225" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".7"/></g>'
        s+=f'<rect x="{x0}" y="215" width="130" height="200" rx="16" fill="none" stroke="{OL}" stroke-width="5"/>'
    for x in (150,430):
        s+=f'<path d="M{x} 120 L{x} 200" stroke="#ccc" stroke-width="6"/><path d="M{x-14} 200 L{x+14} 200 L{x} 236 Z" fill="none" stroke="#e8455a" stroke-width="7"/>'
    s+=B.floor(700,'#59606f')
    for x in range(0,W,30): s+=f'<rect x="{x}" y="700" width="14" height="324" fill="#535a68"/>'
    s+='</g>'
    return s
def pole(x):
    return (f'<rect x="{x-9}" y="0" width="18" height="{FEET+10}" fill="#f2c230" stroke="{OL}" stroke-width="5"/>'
            f'<path d="M{x-3} 10 L{x-3} {FEET}" stroke="#fff" stroke-opacity=".6" stroke-width="4"/>')
def taco_bg(t):
    s=sky('#7cc8ff','#d8f0ff')+B.cloud(420,150,0.5)
    s+=f'<rect x="0" y="560" width="{W}" height="140" fill="#9bd28f"/>'
    # truck
    s+=f'<rect x="10" y="330" width="320" height="330" rx="26" fill="#ff8a3d" stroke="{OL}" stroke-width="7"/>'
    s+=f'<rect x="40" y="410" width="200" height="120" rx="10" fill="#3b2a24" stroke="{OL}" stroke-width="5"/>'
    for i in range(6): s+=f'<path d="M{40+i*34} 400 L{74+i*34} 400 L{74+i*34} 430 Q{57+i*34} 444 {40+i*34} 430 Z" fill="{"#fff" if i%2 else "#2fb37a"}" stroke="{OL}" stroke-width="3"/>'
    s+=f'<rect x="30" y="350" width="230" height="44" rx="10" fill="#ffe25d" stroke="{OL}" stroke-width="5"/><text x="145" y="382" font-family="Montserrat" font-weight="900" font-size="26" fill="{OL}" text-anchor="middle">TACOS 🌮</text>'
    s+=f'<rect x="40" y="530" width="200" height="16" fill="#c9c9c9" stroke="{OL}" stroke-width="4"/>'
    for wx in (80,260): s+=f'<circle cx="{wx}" cy="665" r="34" fill="#26232e" stroke="{OL}" stroke-width="6"/><circle cx="{wx}" cy="665" r="12" fill="#bbb"/>'
    s+=f'<path d="M30 360 Q120 340 200 344" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="8" stroke-linecap="round"/>'
    s+=B.floor(700,'#d6cbb8')
    return s
def park_bg(t,sun=0.0):
    s=sky('#9ad8ff','#e9f8ff') if sun<=0 else sky('#ff9e7a','#ffe0a3')
    if sun>0: s+=f'<circle cx="420" cy="330" r="60" fill="#fff0b8"/><circle cx="420" cy="330" r="120" fill="#fff0b8" opacity=".25"/>'
    else: s+=B.cloud(130,170,0.55)+B.cloud(440,210,0.4)
    for x,r in ((40,90),(180,110),(520,100)):
        s+=f'<rect x="{x-10}" y="{560-r}" width="20" height="{r+40}" fill="#8a5a3a" stroke="{OL}" stroke-width="4"/><circle cx="{x}" cy="{520-r}" r="{r*0.7:.0f}" fill="#5fae5a" stroke="{OL}" stroke-width="5"/><circle cx="{x-r*0.2:.0f}" cy="{500-r}" r="{r*0.3:.0f}" fill="#79c46e"/>'
    s+=f'<rect x="0" y="560" width="{W}" height="464" fill="#8fcf7a"/>'
    s+=f'<ellipse cx="288" cy="680" rx="300" ry="70" fill="#7cc4e8" stroke="{OL}" stroke-width="5"/>'
    for i in range(5): s+=f'<path d="M{150+i*60+20*math.sin(t+i):.0f} {660+(i%2)*24} l30 0" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".7"/>'
    if sun>0: s+=f'<rect width="{W}" height="{H}" fill="#ff8a5a" opacity="{0.12*sun:.2f}"/>'
    return s
def duck(x,y,sc=1,t=0,crown=False,flip=False):
    bob=3*math.sin(t*3+x)
    f=-1 if flip else 1
    s=f'<g transform="translate({x:.1f} {y+bob:.1f}) scale({sc*f} {sc})">'
    s+=f'<path d="M-40 0 Q-46 -30 -10 -30 L20 -30 Q44 -30 40 0 Q36 18 0 18 Q-36 18 -40 0 Z" fill="#fff6d6" stroke="{OL}" stroke-width="4"/>'
    s+=f'<path d="M-44 -20 L-56 -30 L-40 -10 Z" fill="#fff6d6" stroke="{OL}" stroke-width="4"/>'
    s+=f'<circle cx="22" cy="-44" r="18" fill="#fff6d6" stroke="{OL}" stroke-width="4"/><path d="M36 -46 L54 -42 L36 -36 Z" fill="#ff9a2e" stroke="{OL}" stroke-width="3"/><circle cx="26" cy="-48" r="3.5" fill="{OL}"/><circle cx="27" cy="-49" r="1.2" fill="#fff"/>'
    s+=f'<path d="M-14 -16 Q4 -8 18 -18" fill="none" stroke="#e8dca8" stroke-width="5" stroke-linecap="round"/>'
    if crown: s+=f'<path d="M10 -62 L10 -80 L18 -70 L24 -84 L30 -70 L38 -80 L38 -62 Z" fill="#f2c230" stroke="{OL}" stroke-width="3"/>'
    return s+'</g>'
def bench(x,y):
    return (f'<rect x="{x-170}" y="{y-150}" width="340" height="22" rx="8" fill="#a46a3a" stroke="{OL}" stroke-width="5"/><rect x="{x-170}" y="{y-110}" width="340" height="22" rx="8" fill="#a46a3a" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x-176}" y="{y-40}" width="352" height="26" rx="8" fill="#b9793f" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x-150}" y="{y-16}" width="14" height="40" fill="#3a3640"/><rect x="{x+136}" y="{y-16}" width="14" height="40" fill="#3a3640"/>')
def night_bg(t):
    s=sky('#141a3c','#2d2a5e')
    for i in range(26):
        x=(i*71)%W; y=(i*37)%420+30
        s+=f'<circle cx="{x}" cy="{y}" r="{1.4+(i%3)*0.7}" fill="#fff" opacity="{0.4+0.5*abs(math.sin(t*1.5+i)):.2f}"/>'
    s+=f'<circle cx="120" cy="170" r="40" fill="#fff4c2"/><circle cx="104" cy="160" r="40" fill="#141a3c" opacity=".0"/>'
    s+=f'<rect x="0" y="560" width="{W}" height="464" fill="#25304f"/>'
    s+=f'<ellipse cx="288" cy="680" rx="300" ry="70" fill="#1d3a5c"/>'
    s+=f'<path d="M180 640 l40 0 M300 690 l50 0 M400 660 l30 0" stroke="#fff4c2" stroke-width="3" opacity=".5"/>'
    s+=f'<rect x="466" y="300" width="12" height="430" fill="#22243a"/><circle cx="472" cy="296" r="22" fill="#ffe08a"/><circle cx="472" cy="296" r="120" fill="#ffe08a" opacity=".12"/>'
    s+=f'<path d="M472 310 L330 900 L600 900 Z" fill="#ffe08a" opacity=".06"/>'
    return s
def door_bg(t):
    s=B.rect('#f1dcc0')
    for x in range(0,W,40): s+=f'<rect x="{x}" y="0" width="18" height="720" fill="#ead2b2"/>'
    s+=f'<rect x="60" y="200" width="250" height="520" fill="#f8f2e8" stroke="{OL}" stroke-width="7"/>'
    s+=f'<rect x="80" y="220" width="210" height="500" fill="#3c6e8f" stroke="{OL}" stroke-width="6"/>'
    s+=f'<rect x="104" y="250" width="162" height="180" rx="8" fill="none" stroke="#2c5470" stroke-width="6"/><rect x="104" y="470" width="162" height="210" rx="8" fill="none" stroke="#2c5470" stroke-width="6"/>'
    s+=f'<circle cx="266" cy="470" r="11" fill="#f2c230" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="150" y="160" width="70" height="30" rx="6" fill="#fff" stroke="{OL}" stroke-width="4"/><text x="185" y="183" font-family="Montserrat" font-weight="900" font-size="18" fill="{OL}" text-anchor="middle">12</text>'
    s+=f'<path d="M440 360 Q470 300 500 360 Z" fill="#5fae5a" stroke="{OL}" stroke-width="4"/><rect x="450" y="360" width="40" height="60" fill="#e8704f" stroke="{OL}" stroke-width="4"/>'
    s+=B.floor(720,'#b9b3a8')
    s+=f'<rect x="80" y="704" width="210" height="34" rx="8" fill="#8b6a52" stroke="{OL}" stroke-width="5"/><text x="185" y="728" font-family="Montserrat" font-weight="900" font-size="18" fill="#e9d7b8" text-anchor="middle">WELCOME</text>'
    return s
def gift(x,y,t,t_open,sc=1):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})">'
    s+=f'<rect x="-40" y="-60" width="80" height="60" rx="6" fill="#ff8fb1" stroke="{OL}" stroke-width="5"/><rect x="-8" y="-60" width="16" height="60" fill="#f2c230" stroke="{OL}" stroke-width="3"/>'
    s+=f'<path d="M-30 -52 L-30 -10" stroke="#fff" stroke-opacity=".5" stroke-width="6" stroke-linecap="round"/>'
    if t<t_open:
        sh=2*math.sin(t*30) if t_open-0.6<t else 0
        s+=f'<g transform="translate({sh:.1f} 0)"><rect x="-48" y="-80" width="96" height="24" rx="6" fill="#ff7aa2" stroke="{OL}" stroke-width="5"/><rect x="-8" y="-80" width="16" height="24" fill="#f2c230" stroke="{OL}" stroke-width="3"/>'
        s+=f'<path d="M0 -80 Q-30 -110 -36 -88 Q-30 -76 0 -80 Q30 -110 36 -88 Q30 -76 0 -80 Z" fill="#f2c230" stroke="{OL}" stroke-width="4"/></g>'
    else:
        p=min(1,(t-t_open)/0.4)
        s+=f'<g transform="translate({-60*p:.1f} {-120*p+80*p*p:.1f}) rotate({-60*p:.1f})" opacity="{1-p*0.9:.2f}"><rect x="-48" y="-80" width="96" height="24" rx="6" fill="#ff7aa2" stroke="{OL}" stroke-width="5"/></g>'
        for i in range(6):
            a=-math.pi/2+(i-2.5)*0.35; r=30+70*eout(min(1,(t-t_open)/0.6))
            if t<t_open+0.8: s+=sparkle(math.cos(a)*r,-60+math.sin(a)*r,0.9,1-(t-t_open)/0.8)
    return s+'</g>'
def card_ui(x,y,t,t0,lines,style='pass',sc=1.0,rot=-3):
    k=popk(t,t0,0.3)
    if k<=0: return ''
    rise=(1-eout((t-t0)/0.5))*80
    s=f'<g transform="translate({x:.1f} {y+rise:.1f}) rotate({rot}) scale({k*sc:.3f})">'
    if style=='pass':
        s+=f'<rect x="-128" y="-74" width="256" height="148" rx="16" fill="{OL}" opacity=".85" transform="translate(4 6)"/><rect x="-128" y="-74" width="256" height="148" rx="16" fill="#2f8cff" stroke="{OL}" stroke-width="5"/>'
        s+=f'<rect x="-128" y="-74" width="256" height="40" rx="16" fill="#1f6fd6"/><rect x="-128" y="-46" width="256" height="12" fill="#1f6fd6"/>'
        s+=f'<text x="0" y="-46" font-family="Montserrat" font-weight="900" font-size="19" fill="#fff" text-anchor="middle">🚌 CITY BUS PASS</text>'
        s+=f'<text x="-110" y="4" font-family="Montserrat" font-weight="800" font-size="16" fill="#fff">VALID:</text><text x="-110" y="32" font-family="Montserrat" font-weight="900" font-size="20" fill="#ffe25d">EVERY SATURDAY</text>'
        s+=f'<text x="-110" y="58" font-family="Montserrat" font-weight="700" font-size="13" fill="#cfe3ff">x2 riders ♥</text>'
        s+=f'<path d="M-118 -70 Q-40 -86 60 -74" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="7" stroke-linecap="round"/>'
    else:
        s+=f'<rect x="-132" y="-84" width="264" height="168" rx="6" fill="{OL}" opacity=".3" transform="translate(5 7)"/><rect x="-132" y="-84" width="264" height="168" rx="6" fill="#fff7c8" stroke="{OL}" stroke-width="4"/>'
        for i in range(4): s+=f'<path d="M-116 {-34+i*32} L116 {-34+i*32}" stroke="#e6d98f" stroke-width="2"/>'
        s+=f'<rect x="-30" y="-96" width="60" height="22" fill="#ffd2e0" opacity=".85" transform="rotate(4)"/>'
        for i,l in enumerate(lines):
            s+=f'<text x="-112" y="{-44+i*32}" font-family="Montserrat" font-style="italic" font-weight="700" font-size="19" fill="#3a2a50">{esc(l)}</text>'
    return s+'</g>'


# ---------------- acting: body moves, head tilts, emotes ----------------
def kf(t,keys,tr=0.25):
    cur=keys[0][1]
    for t0,v in keys[1:]:
        if t>=t0: p=ease((t-t0)/tr); cur=cur+(v-cur)*p
    return cur
def act(svg,x,y,t,moves=(),idle=0.7):
    dy=0; rot=idle*math.sin(t*1.4+x*0.05); sx=sy=1.0
    for mv in moves:
        kind,t0,dur=mv[0],mv[1],mv[2]; a=mv[3] if len(mv)>3 else 1
        p=(t-t0)/dur
        if kind=='lean':
            if p>=0: rot+=a*ease(p)
            continue
        if kind=='slump':
            if p>=0: e=ease(p); dy+=7*e*a; sy*=1-0.03*e*a; rot+=2*e*a
            continue
        if p<0: continue
        if kind=='hop':
            if p<1: dy-=30*a*math.sin(math.pi*p); sy*=1+0.04*math.sin(math.pi*p)
            elif p<1.3: q=(p-1)/0.3; sy*=1-0.06*math.sin(math.pi*q); sx*=1+0.04*math.sin(math.pi*q)
        elif kind=='laugh' and p<1:
            fade=1-ease((p-0.75)/0.25); rot+=2.2*a*math.sin(t*26)*fade; dy-=4*abs(math.sin(t*13))*fade
        elif kind=='flinch' and p<1:
            e=eout(p/0.18) if p<0.18 else 1-ease((p-0.18)/0.82)
            rot+=-6*a*e; sy*=1-0.05*e; dy+=4*e
        elif kind=='nod' and p<1:
            dy+=6*math.sin(p*math.pi*4)*(1-p)
        elif kind=='bounce' and p<1:
            dy-=9*abs(math.sin(p*math.pi*4))*(1-p*0.5)
        elif kind=='shiver' and p<1:
            rot+=1.5*math.sin(t*60)*(1-p)
    return f'<g transform="translate({x:.1f} {y+dy:.1f}) rotate({rot:.2f}) scale({sx:.3f} {sy:.3f}) translate({-x:.1f} {-y:.1f})">{svg}</g>'
def headtop(x,feet,sc): return (x, feet-(1960-120)*sc)
def emote(kind,x,y,t,t0,dur=1.3,side=1):
    if t<t0 or t>t0+dur: return ''
    p=(t-t0)/dur; k=popk(t,t0,0.18); fade=1-ease((p-0.8)/0.2)
    s=f'<g transform="translate({x:.1f} {y:.1f})" opacity="{fade:.2f}">'
    if kind in ('!','!!'):
        n=2 if kind=='!!' else 1
        sh=2*math.sin(t*40) if p<0.3 else 0
        s+=f'<g transform="translate({sh:.1f} 0) scale({k:.3f})">'
        for i in range(n):
            xx=(i-(n-1)/2)*22
            s+=f'<text x="{xx}" y="0" font-family="Montserrat" font-weight="900" font-size="46" fill="#ff4b5c" stroke="{OL}" stroke-width="7" paint-order="stroke" text-anchor="middle">!</text>'
        for a in (-60,-20,20,60):
            r0=34; r1=46+6*math.sin(t*20)
            ca,sa=math.cos(math.radians(a-90)),math.sin(math.radians(a-90))
            s+=f'<path d="M{ca*r0:.1f} {-16+sa*r0:.1f} L{ca*r1:.1f} {-16+sa*r1:.1f}" stroke="{OL}" stroke-width="4" stroke-linecap="round"/>'
        s+='</g>'
    elif kind=='?':
        wob=8*math.sin(t*6)
        s+=f'<g transform="rotate({wob:.1f}) scale({k:.3f})"><text x="0" y="0" font-family="Montserrat" font-weight="900" font-size="44" fill="#4f8dff" stroke="{OL}" stroke-width="7" paint-order="stroke" text-anchor="middle">?</text></g>'
    elif kind=='sweat':
        yy=18*ease(p/0.7)
        s+=f'<g transform="translate({side*4} {yy:.1f}) scale({k:.3f})"><path d="M0 -22 Q14 -2 10 8 Q6 18 0 18 Q-6 18 -10 8 Q-14 -2 0 -22 Z" fill="#8fd3ff" stroke="{OL}" stroke-width="3.5"/><path d="M-4 0 Q-5 8 -1 12" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>'
    elif kind=='hearts':
        for i in range(3):
            q=(p*1.4-i*0.18)
            if 0<q<1: s+=heart(side*(i*14-10)+8*math.sin(q*6+i),-q*60,0.8+0.2*i,op=1-q)
    elif kind=='sparkle':
        for i,(dx,dy) in enumerate(((-26,0),(10,-24),(30,6))):
            tw_=0.5+0.5*math.sin(t*12+i*2)
            s+=sparkle(dx*side,dy,(0.5+0.5*tw_)*k,1)
    elif kind=='dots':
        for i in range(3):
            if p*3.2>i+0.2: s+=f'<circle cx="{i*16-16}" cy="0" r="6" fill="#ffffff" stroke="{OL}" stroke-width="3"/>'
    elif kind=='lines':
        for i,a in enumerate((-40,0,40)):
            ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a))
            r0=6+4*math.sin(t*20); 
            s+=f'<path d="M{side*(r0)*ca:.1f} {r0*sa:.1f} L{side*(r0+18)*ca:.1f} {(r0+18)*sa:.1f}" stroke="{OL}" stroke-width="4" stroke-linecap="round" transform="scale({k:.3f})"/>'
    elif kind=='blush':
        s+=f'<g opacity="{0.7*k:.2f}"><ellipse cx="-37" cy="0" rx="15" ry="7" fill="#ff7a93"/><ellipse cx="37" cy="0" rx="15" ry="7" fill="#ff7a93"/></g>'
    return s+'</g>'
EMO=set()
def EM(kind,x,feet,sc,t,t0,dur=1.3,side=1):
    EMO.add((kind,round(t0,3)))
    hx,hy=headtop(x,feet,sc)
    if kind=='sweat': return emote(kind,x+side*52,hy+120,t,t0,dur,side)
    if kind=='blush': return emote(kind,x,feet-(1960-540)*sc,t,t0,dur,side)
    if kind=='lines': return emote(kind,x+side*62,hy+50,t,t0,dur,side)
    return emote(kind,x+side*48,hy-6,t,t0,dur,side)

# ---------------- scenes ----------------
GY=0.28; GS=0.27
def S_hook(t):
    tl=T('a rich girl')-0.06; tz=T("let's find out")
    s=split_bg(t,B.gingham('#fff2d6','#ffe3a8'))
    k=popk(t,0.03,0.3)
    inner=''
    if k>0:
        y=you(t,mouth='smile' if t<tl+0.4 else 'grin',armL='pocket',look=gz(t,[(0,VIEW),(T('dating')+0.2,TO_R),(tz,VIEW)]))
        y=you(t,mouth='smile' if t<tl+0.4 else 'grin',armL='pocket',look=gz(t,[(0,VIEW),(T('dating')+0.2,TO_R),(tz,VIEW)]),tilt=kf(t,[(0,0),(T('dating')+0.2,4),(tl,0),(tz,-5),(tz+0.8,0)]),brow=kf(t,[(0,14),(tl,22),(tl+0.8,14)]))
        inner+=f'<g transform="translate(144 {FEET}) scale({k:.3f}) translate(-144 {-FEET})">'+B.shadow(144,FEET,80)+act(place(y,144,FEET,GY),144,FEET,t,[('hop',tl,0.35),('nod',tz,0.6)])+'</g>'
        inner+=EM('!',144,FEET,GY,t,tl,1.0)
    inner+=reel_scene(t,T('dating')+0.1,tl,'valentina')
    s+=inner
    s+=title(288,215,'WHAT IF?',t,0.12,70)
    s+=sticker(144,318,'YOU',t,0.2,'slate',26,t1=tz-0.05)
    s+=sticker(424,318,'RICH GIRL 💎',t,T('rich'),'yellow',26,rot=-3)
    return s

def S_profile(t):
    s=B.diag('#fff0d1','#ffe6b8',off=t*18)+B.floor(840,'#f2d49b')
    tn=T('her name'); te=T('and every date'); tr=T('receipt')
    x=288 if t<te else 288-118*ease((t-te)/0.5)
    v=val(t,mouth_='smile',happy=(tn<t<T('valentina')+0.6),armR='wave' if tn-0.1<t<T('twenty-four')+0.3 else 'down',armL='hip' if t>=tr else 'down',look=gz(t,[(0,VIEW),(tr-0.1,(13,-9))]),tilt=kf(t,[(0,0),(T('twenty-four'),7),(te,0),(tr,-4)]))
    s+=B.shadow(x,FEET,100)+act(place(v,x,FEET,GS),x,FEET,t,[('hop',T('valentina'),0.35),('bounce',tr,0.8)])+EM('sparkle',x,FEET,GS,t,T('valentina'),1.2)+EM('sparkle',x,FEET,GS,t,tr+0.1,1.4)
    s+=B.rays(x,560,'#ffffff',0.18,t) if t<te else ''
    s+=sticker(x,190,'VALENTINA 💎',t,T('valentina'),'slate',32,t1=te-0.05)
    s+=sticker(x,240,'24 YEARS OLD ✓',t,T('twenty-four'),'white',24,rot=-2,t1=te-0.05)
    s+=sticker(170,190,'EVERY DATE =',t,T('every date'),'yellow',24,rot=-3)
    s+=receipt(400,190,t,tr,[('Date #1','$ ?'),('Date #2','$ ?'),('Date #3','$ ?')],None,0,header="VALENTINA'S DATES")
    return s

def S_car(t):
    s=street_day(t)
    tp=T('picks you up'); tc=T('convertible')
    arrive=tc+0.25
    if t<tp: cx=-320
    else: cx=-320+(220+320)*eout(min(1,(t-tp)/(arrive-tp)))
    bounce=2*math.sin(t*20) if t<arrive else 0
    v=val(t,mouth_='smile' if t<tc else 'grin',armR='wave' if t>=arrive else 'down',look=gz(t,[(0,(13,-2)),(arrive,(13,0)),(tc+0.9,VIEW)]),armL='down',tilt=kf(t,[(0,0),(arrive,6)]))
    CS=1.12; ctop=FEET-34-96*CS
    s+=f'<clipPath id="carclip"><rect x="-400" y="0" width="1400" height="{ctop+30:.0f}"/></clipPath>'
    s+=f'<g clip-path="url(#carclip)"><g transform="translate(0 {bounce:.1f})">'+act(place(v,cx-40,ctop+30+178,GS),cx-40,ctop+208,t,[('laugh',arrive,0.7,0.6)])+'</g></g>'
    s+=B.shadow(cx,FEET+10,200,0.3)+convertible(cx,FEET-34,CS)
    if t<arrive and t>tp:
        for i in range(4): s+=f'<path d="M{cx-230-i*30} {FEET-60+i*12} l-40 0" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>'
    y=you(t,mouth='o' if arrive<=t<arrive+0.8 else 'smile',armL='pocket',look=gz(t,[(0,VIEW),(tp+0.2,(-13,2)),(arrive,TO_L)]))
    s+=B.shadow(450,FEET,75)+act(place(y,450,FEET,GY),450,FEET,t,[('flinch',arrive,0.8,-1)])+EM('!',450,FEET,GY,t,arrive,1.0,-1)+EM('hearts',cx-40,ctop+208,GS,t,arrive+0.4,1.4)
    s+=sticker(288,175,'FIRST DATE 💋',t,T('first date'),'yellow',24,rot=-2)
    s+=sticker(max(140,cx-40),330,'WHITE CONVERTIBLE 🤍',t,tc,'white',18,rot=3)
    return s

def S_rooftop(t):
    s=rooftop_bg(t)
    tr=T('receipt',T('rooftop')); tn=T('nine hundred'); tw=T('you reach'); twl=T('wallet'); ts=T('she smiles'); tq=T("that's cute")
    v=val(t,mouth_='talk' if tq-0.05<=t<=T('cute',tq,True)+0.05 else ('smile' if t>=ts else 'smile'),talk=min(1,env(t)*1.2),happy=ts<=t<tq,look=gz(t,[(0,TO_R),(tr,(11,-10)),(tw,(12,4)),(ts,TO_R)]),
          armR='hold' if t<tw else 'down',armL='hip' if t>=tq else 'down',itemR='coffee' if False else None,tilt=kf(t,[(0,0),(ts,5),(tq,8)]))
    s+=B.shadow(140,FEET,80)+act(place(v,140,FEET,GS),140,FEET,t,[('laugh',ts,0.7,0.7),('lean',tq,0.3,2)])+EM('blush',140,FEET,GS,t,ts,2.4)
    reach=t>=tw
    y=you(t,mouth='o' if tn<=t<tn+0.9 else ('flat' if reach and t<ts else 'smile'),armL='pocket',armR='hold' if reach else 'down',itemR='wallet' if reach else None,brow=kf(t,[(0,14),(tn,24),(tn+1.0,14)]),tilt=kf(t,[(0,0),(tn,-4),(tw,3),(tq,-4)]),look=gz(t,[(0,TO_L),(tr,(-11,-10)),(tw,(9,9)),(twl+0.25,(-8,-10)),(twl+1.0,(-12,-8)),(ts,TO_L)]))
    s+=B.shadow(436,FEET,80)+act(place(y,436,FEET,GY),436,FEET,t,[('flinch',tn,0.9,-1),('shiver',twl+0.2,0.8)])+EM('!!',436,FEET,GY,t,tn,1.1,-1)+EM('sweat',436,FEET,GY,t,tw+0.2,1.6,1)+EM('sweat',436,FEET,GY,t,twl+0.5,1.4,-1)
    s+=dinner_table(288,700,t)
    # moth from wallet
    if t>=twl:
        p=(t-twl)
        if p<2.5:
            mx=440+40*math.sin(p*5)-30*p; my=560-90*p
            wf=abs(math.sin(p*30))
            s+=f'<g transform="translate({mx:.1f} {my:.1f})" opacity="{min(1,(2.5-p)):.2f}"><ellipse rx="{12*wf+3:.1f}" ry="9" cx="-9" fill="#c9b9a3" stroke="{OL}" stroke-width="2.5"/><ellipse rx="{12*wf+3:.1f}" ry="9" cx="9" fill="#c9b9a3" stroke="{OL}" stroke-width="2.5"/><ellipse rx="4" ry="8" fill="#6b5a4a"/></g>'
    s+=sticker(288,175,'ROOFTOP DINNER 🌃',t,T('rooftop'),'white',22,rot=-2,t1=tr-0.05)
    s+=receipt(288,190,t,tr,[('Rooftop table','$520'),('Champagne x2','$310'),('Dessert','$70')],900,tn,t_out=tw-0.1)
    s+=sticker(300,590,'💸 EMPTY',t,twl+0.2,'white',16,rot=4,t1=tq-0.05)
    s+=bubble(150,300,"That's cute. 😏",t,tq,26,220,'down-left')
    return s

def S_jet(t):
    s=sky('#6fc0ff','#cfeeff')
    for i in range(6):
        x=(i*140-t*220)%(W+300)-150; y=200+(i*97)%420
        s+=B.cloud(x,y,0.5+0.2*(i%3))
    tj=T('private jet'); tp=T('paris')
    jx=-300+(t-tj+0.6)*300
    s+=jet(jx,470,1.0+0.05*math.sin(t))
    for i in range(5):
        s+=f'<path d="M{jx-240-i*40:.0f} {466+(i%2)*10} l-50 0" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".6"/>'
    if t>=tp:
        p=eout((t-tp)/0.6)
        s+=f'<g transform="translate(0 {(1-p)*400:.1f})">'+eiffel(400,1024,0.9,'#7a6aa3')+'</g>'
    s+=sticker(288,175,'SECOND DATE ✈️',t,T('second date'),'yellow',24,rot=-2,t1=tj-0.05)
    s+=sticker(288,175,'PRIVATE JET ✈️',t,tj,'slate',24,rot=2,t1=tp-0.05)
    s+=sticker(288,175,'PARIS 🇫🇷',t,tp,'white',26,rot=-2)
    return s

def S_paris(t):
    s=paris_bg(t)
    tl=T('just for lunch'); tr=T('receipt',T('just for lunch')); tf=T('fourteen thousand')
    v=val(t,mouth_='smile',look=gz(t,[(0,TO_R),(tl,VIEW),(tr,(11,-10)),(tf+0.5,TO_R)]),armR='hold',itemR='coffee',happy=t<tl+0.6,tilt=kf(t,[(0,0),(tl,6),(tr,0),(tf+0.4,5)]))
    y=you(t,mouth='o' if tf<=t<tf+1.0 else 'smile',armL='pocket',brow=kf(t,[(0,14),(tf,26),(tf+1.1,14)]),look=gz(t,[(0,TO_L),(tr,(-11,-10)),(tf,VIEW),(tf+1.2,TO_L)]))
    s+=B.shadow(140,FEET,80)+act(place(v,140,FEET,GS),140,FEET,t,[('bounce',tl,0.9)])+B.shadow(436,FEET,80)+act(place(y,436,FEET,GY),436,FEET,t,[('flinch',tf,1.0,-1.3)])
    s+=EM('!!',436,FEET,GY,t,tf,1.2,-1)+EM('sweat',436,FEET,GY,t,tf+0.3,1.4,1)+EM('sparkle',140,FEET,GS,t,tl,1.2)
    s+=sticker(288,175,'JUST FOR LUNCH 🥐',t,tl,'white',22,rot=2,t1=tr-0.05)
    s+=receipt(288,190,t,tr,[('Private jet ✈','$12,450'),('Paris lunch 🥐','$1,380'),('Tip','$170'),('Jet fuel','incl.')],14000,tf)
    return s

def S_flight(t):
    s=cabin_bg(t)
    tb=T('bored'); tc=T('checks her phone')
    bored=t>=tb
    inner_v=G.girl('valentina',t,blink=blink(t,0.7),sit=True,mouth_='flat' if bored else 'smile',tired=bored,look=gz(t,[(0,(8,12))]),tilt=kf(t,[(0,2),(tb,-6)]),armR='hold',itemR='phone')
    inner_y=C.you(t,blink=blink(t,1.9),sit=True,mouth='smile' if t<tb else 'flat',armL='down',look=gz(t,[(0,TO_L),(tc+0.3,(-10,8)),(tb,VIEW)]),tilt=kf(t,[(0,0),(tc+0.3,-5),(tb,4)]))
    s+=seat(170,FEET)+act(place(inner_v,170,FEET,GS),170,FEET,t,[('slump',tb,0.5)],idle=0.3)
    s+=seat(420,FEET)+act(place(inner_y,420,FEET,GY),420,FEET,t,[],idle=0.4)
    s+=EM('dots',170,FEET+140,GS,t,tb,2.0,1)+EM('?',420,FEET+140,GY,t,tb+0.2,1.4,-1)
    # phone glow + notifications
    if t>=tc:
        s+=f'<ellipse cx="170" cy="660" rx="60" ry="42" fill="#8fd3ff" opacity="{0.15+0.05*math.sin(t*6):.2f}"/>'
        for i in range(4):
            t0=tc+0.3+i*0.45
            if t>=t0:
                p=((t-t0)%1.8)/1.8
                s+=f'<g transform="translate({200+i*8} {520-p*110:.1f})" opacity="{1-p:.2f}"><rect x="-26" y="-14" width="52" height="28" rx="10" fill="#fff" stroke="{OL}" stroke-width="3"/><text y="7" font-size="16" text-anchor="middle">{["💬","❤️","🔔","📸"][i]}</text></g>'
    s+=sticker(288,175,'ON THE FLIGHT BACK...',t,T('on the flight back'),'white',22,rot=-2,t1=tb-0.05)
    s+=sticker(288,175,'BORED 😐',t,tb,'slate',28,rot=2)
    return s

def S_ask(t):
    s=mansion_bg(t)
    tq=T('what do you want'); tw=T('watch'); tc=T('car',tw); tn=T('name it'); ty=T('your saturday'); tnc=T('no card'); tnd=T('no driver')
    vt=talkamt(t,[(tq,T('it',tn,True))])
    v=val(t,mouth_='talk' if vt is not None else 'smile',talk=vt or 0,look=gz(t,[(0,TO_R),(tw,(10,-9)),(tc,(13,-11)),(tn,TO_R)]),armR='hold' if tw-0.2<t<tc else ('wave' if tc<=t<ty else 'down'),armL='hip' if tw<=t<ty else 'down',itemR=None,brow=kf(t,[(0,4),(tw,10),(ty,16),(tnc,8)]),tilt=kf(t,[(0,0),(tq,5),(tw,-4),(tc,5),(tn,-3),(ty,6)]))
    yt=talkamt(t,[(ty,T('driver',tnd,True))])
    y=you(t,mouth='talk' if yt is not None else 'smile',talk=yt or 0,armL='pocket',look=gz(t,[(0,TO_L),(tw,(-13,-9)),(tc,(-10,-12)),(tn,(-5,-10)),(ty-0.2,TO_L)]),armR='point' if ty<=t<tnc else 'down',tilt=(5*math.sin((t-tnc)*12) if tnc<=t<T('driver',tnd,True)+0.2 else kf(t,[(0,0),(tw,-4),(ty,3)])))
    s+=B.shadow(150,FEET,80)+act(place(v,150,FEET,GS),150,FEET,t,[('bounce',tw,0.5),('bounce',tc,0.5),('bounce',tn,0.6),('flinch',ty+0.1,0.8,1)])+B.shadow(430,FEET,80)+act(place(y,430,FEET,GY),430,FEET,t,[('lean',ty-0.1,0.3,-2.5)])
    s+=EM('?',150,FEET,GS,t,ty+0.2,1.4,1)+EM('lines',430,FEET,GY,t,ty,0.8,1)
    s+=sticker(288,175,'THIRD DATE 💍',t,T('third date'),'yellow',24,rot=-2,t1=ty-0.05)
    s+=icon_badge(220,300,t,tw,'⌚',gone=ty)
    s+=icon_badge(300,260,t,tc,'🚗',gone=ty+0.08)
    s+=icon_badge(380,300,t,tn,'💎',gone=ty+0.16)
    s+=bubble(170,300,'What do you want? ✨',t,tq,22,220,'down-left',t1=tw-0.05)
    s+=bubble(400,290,'Your Saturday. ☀️',t,ty,24,220,'down-right')
    if t>=tnc:
        s+=sticker(292,400,'💳 CARD',t,tnc,'white',20,rot=-4)+cross(292,400,90,40,t,tnc+0.1)
    if t>=tnd:
        s+=sticker(292,470,'🚘 DRIVER',t,tnd,'white',20,rot=3)+cross(292,470,110,40,t,tnd+0.1)
    return s

def S_stare(t):
    s=mansion_bg(t)
    ts=T('she stares'); tn=T('nobody has ever')
    z=zoomk(t,ts-0.1,None,1.5,ramp=0.8)
    v=val(t,mouth_='o' if t<tn+0.8 else 'smile',look=gz(t,[(0,TO_R),(tn,(-6,8)),(T('that',tn)-0.2,TO_R)]),brow=12 if t<tn+0.8 else 4,happy=t>=T('that',tn)+0.2,tilt=kf(t,[(0,0),(tn,-6),(T('that',tn),7)]))
    y=you(t,mouth='smile',armL='pocket',look=TO_L)
    inner=B.shadow(150,FEET,80)+act(place(v,150,FEET,GS),150,FEET,t,[('flinch',ts,0.7,1),('hop',T('that',tn)+0.1,0.35)])+EM('!',150,FEET,GS,t,ts,1.0,1)+EM('blush',150,FEET,GS,t,tn,3.0)+EM('hearts',150,FEET,GS,t,T('that',tn),1.5,1)
    inner+=B.shadow(430,FEET,80)+act(place(y,430,FEET,GY),430,FEET,t,[('nod',tn+0.3,0.6)])
    s+=cam(inner,t,z,170,520)
    if t>=tn:
        p=(t-tn)
        for i in range(6):
            a=i*1.05+p; r=150+10*math.sin(p*3+i)
            s+=sparkle(220+math.cos(a)*r*0.9,420+math.sin(a)*r*0.7,0.8,0.9)
    s+=sticker(330,190,'NOBODY EVER ASKED 😳',t,tn,'pink',22,rot=-2)
    return s

def S_bus(t):
    tsat=T('saturday',T('nobody has ever')); tb=T('bus'); tnv=T("she's never been"); th=T('she holds the pole'); trc=T('roller coaster')
    s=bus_bg(t)
    sway=1.2*math.sin(t*2.2)
    hx,hy=C._rot(612,1284,612,1035,-166)
    px=170+(hx-389)*GS
    inner=pole(px)
    v=val(t,mouth_='grin' if t>=th else 'smile',happy=t>=trc,look=gz(t,[(0,VIEW),(tnv,(0,-11)),(tnv+0.5,(-13,-5)),(tnv+1.0,(13,-5)),(th,(8,-12)),(trc-0.1,TO_R)]),armR='up' if t>=th-0.3 else 'down',armL='wave' if trc<=t<trc+1.2 else 'down',tilt=kf(t,[(0,0),(tnv,-5),(tnv+0.5,5),(th,0),(trc,7)]))
    y=you(t,mouth='grin' if t>=trc else 'smile',armL='pocket',look=gz(t,[(0,TO_L),(th,(-12,-6)),(trc,TO_L)]),tilt=kf(t,[(0,0),(tnv,-4),(trc,-6)]))
    inner+=act(place(v,170,FEET,GS),170,FEET,t,[('hop',tb,0.35),('bounce',tnv,1.2),('laugh',trc,1.6)])+act(place(y,420,FEET,GY),420,FEET,t,[('laugh',trc+0.2,1.3,0.7)])
    inner+=EM('sparkle',170,FEET,GS,t,tb,1.3)+EM('lines',170,FEET,GS,t,tnv,1.2,-1)+EM('hearts',170,FEET,GS,t,trc+0.3,1.5)
    s+=f'<g transform="rotate({sway:.2f} 288 {FEET})">{inner}</g>'
    if t>=trc:
        for i in range(3):
            p=((t-trc)*1.5+i/3)%1
            s+=f'<path d="M{90-20*p:.0f} {420+i*30} q-20 -10 -40 0" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="{1-p:.2f}"/>'
    s+=sticker(288,175,'SATURDAY ☀️',t,tsat,'yellow',26,rot=-2,t1=tnv-0.05)
    s+=sticker(288,175,'FIRST BUS RIDE EVER 🚌',t,tnv,'white',22,rot=2,t1=trc-0.05)
    s+=sticker(288,175,'🎢 ROLLER COASTER MODE',t,trc,'pink',22,rot=-2)
    return s

def splat():
    return (f'<path d="M440 880 Q452 860 466 878 Q486 870 480 892 Q500 904 478 912 Q482 934 462 922 Q448 940 440 918 Q418 922 426 902 Q410 888 440 880 Z" fill="#d6452f" stroke="{OL}" stroke-width="5"/>'
            f'<circle cx="452" cy="890" r="5" fill="#fff" opacity=".6"/>')
def S_tacos(t):
    s=taco_bg(t)
    td=T('two-dollar'); tsd=T('sauce drips'); tdc=T("she doesn't even care")
    stained=t>=tsd+0.45
    v=val(t,mouth_='grin' if t>=tdc else ('o' if stained else 'smile'),happy=t>=tdc+0.3,look=gz(t,[(0,(10,6)),(tsd,(9,4)),(tsd+0.25,(3,13)),(tdc,TO_R)]),armR='hold',itemR='taco',tilt=kf(t,[(0,0),(td,5),(tsd,0),(tdc,8)]),brow=kf(t,[(0,4),(tsd+0.45,14),(tdc,6)]),
          extra_front=splat() if stained else '')
    y=you(t,mouth='grin' if t>=tdc else 'smile',armL='pocket',armR='hold',itemR='taco',look=gz(t,[(0,VIEW),(td+0.3,(10,6)),(tsd+0.2,(-12,6)),(tdc,TO_L)]))
    s+=B.shadow(200,FEET,80)+act(place(v,200,FEET,GS),200,FEET,t,[('bounce',td,0.8),('flinch',tsd+0.45,0.7,1),('laugh',tdc,1.4)])+B.shadow(436,FEET,80)+act(place(y,436,FEET,GY),436,FEET,t,[('flinch',tsd+0.45,0.6,-0.6),('laugh',tdc+0.15,1.2,0.8)])
    s+=EM('!',200,FEET,GS,t,tsd+0.45,0.9,1)+EM('sweat',436,FEET,GY,t,tsd+0.5,1.0,-1)+EM('lines',200,FEET,GS,t,tdc,1.2,-1)
    if tsd<=t<tsd+0.45:
        p=(t-tsd)/0.45
        hx,hy=C._rot(612,1284,612,1035,150)
        sx=200+(hx-389)*GS; sy=FEET+(hy-60-1960)*GS
        ex=200+(452-389)*GS; ey=FEET+(900-1960)*GS
        x=sx+(ex-sx)*p; y_=sy+(ey-sy)*p*p
        s+=f'<path d="M{x:.1f} {y_-10:.1f} Q{x+7:.1f} {y_+2:.1f} {x:.1f} {y_+6:.1f} Q{x-7:.1f} {y_+2:.1f} {x:.1f} {y_-10:.1f} Z" fill="#d6452f" stroke="{OL}" stroke-width="2.5"/>'
    s+=sticker(390,300,'$2 TACOS 🌮',t,td,'yellow',24,rot=4)
    s+=sticker(318,560,'DESIGNER 😱',t,T('designer jacket'),'white',14,rot=-4,t1=tdc-0.05)
    s+=sticker(288,175,"SHE DOESN'T CARE 😂",t,tdc,'pink',22,rot=2)
    return s

def S_ducks(t):
    s=park_bg(t)
    tf=T('you feed'); tn=T('a name'); tg=T('gerald'); tfav=T('her favorite')
    for (dx,dy,cr,fl) in ((250,690,False,False),(300,710,tg<=t,True),(340,680,False,False)):
        s+=duck(dx,dy,0.8,t,crown=cr and t>=tg,flip=fl)
    v=val(t,mouth_='grin' if t>=tn else 'smile',happy=t>=tfav,look=gz(t,[(0,(13,8)),(tfav,TO_R)]),armR='point' if T('she gives')<=t<tfav else 'down',armL='wave' if T('ducks')<=t<T('ducks')+1.2 else 'down',tilt=kf(t,[(0,0),(tn,6),(tg,-5),(tfav,7)]))
    y=you(t,mouth='grin' if t>=tg else 'smile',armL='pocket',armR='hold' if tf<=t<tf+1.4 else 'down',look=gz(t,[(0,TO_L),(tf,(-13,9)),(tfav,TO_L)]),tilt=kf(t,[(0,0),(tg,-6)]))
    s+=B.shadow(130,FEET,80)+act(place(v,130,FEET,GS),130,FEET,t,[('hop',T('ducks'),0.35),('bounce',tn,1.0),('hop',tg,0.35)])+B.shadow(446,FEET,80)+act(place(y,446,FEET,GY),446,FEET,t,[('laugh',tg+0.2,1.0,0.6)])
    s+=EM('hearts',130,FEET,GS,t,tg,1.6,1)+EM('sparkle',130,FEET,GS,t,T('ducks'),1.0)
    if t>=tf+0.2:
        for i in range(6):
            p=((t-tf-0.2)*0.9+i/6)%1
            bx=420-120*p+(i%3)*8; by=600-90*math.sin(math.pi*p)+(i%2)*6+70*p
            s+=f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5" fill="#e0b070" stroke="{OL}" stroke-width="2"/>'
    s+=sticker(250,600,'BOB',t,tn,'white',16,rot=-6)
    s+=sticker(345,595,'LUNA',t,tn+0.25,'white',16,rot=5)
    s+=sticker(300,550,'GERALD 👑',t,tg,'yellow',20,rot=-2)
    if t>=tfav: s+=float_hearts(t,tfav,300,620,4,60)
    s+=sticker(288,175,'🦆 DUCK NAMING DAY',t,tf,'white',22,rot=-2)
    return s

def S_total(t):
    s=park_bg(t,1.0)
    tr=T('receipt',T('her favorite')); te=T('eleven dollars'); tc=T('cents'); tnv=T('never touched'); tph=T('her phone',tnv)
    v=val(t,mouth_='grin' if t>=tc else 'smile',happy=tc<=t<tnv,armR='wave' if tc<=t<tc+1.0 else 'down',tilt=kf(t,[(0,0),(tc,7),(tnv,0),(tph,6)]),look=gz(t,[(0,(11,-10)),(tc+0.4,TO_R),(tnv,(13,-7)),(tph+0.6,TO_R)]))
    y=you(t,mouth='grin' if te<=t<tnv else 'smile',armL='pocket',armR='hip' if te<=t<tnv else 'down',tilt=kf(t,[(0,0),(te,-4),(tnv,0)]),look=gz(t,[(0,(-11,-10)),(tc+0.4,TO_L),(tnv,(-13,-7)),(tph+0.6,TO_L)]))
    s+=B.shadow(140,FEET,80)+act(place(v,140,FEET,GS),140,FEET,t,[('hop',tc,0.35),('hop',tc+0.45,0.3,0.6)])+B.shadow(436,FEET,80)+act(place(y,436,FEET,GY),436,FEET,t,[('nod',te,0.7)])
    s+=EM('hearts',140,FEET,GS,t,tc+0.1,1.6,1)+EM('sparkle',436,FEET,GY,t,te+0.2,1.2,-1)+EM('blush',140,FEET,GS,t,tph,2.5)
    s+=receipt(288,180,t,tr,[('Bus x2 🚌','$5.50'),('Tacos x2 🌮','$4.00'),('Bread 🦆','$2.00')],11.50,te,cents=True,stamp='BEST DATE ♥',t_stamp=tc,t_out=tnv-0.1,header='DATE #3 ♦ SAT ☀')
    if t>=tnv:
        k=popk(t,tnv,0.25)
        s+=f'<g transform="translate(288 360) scale({k:.3f})">'
        s+=f'<rect x="-46" y="-80" width="92" height="160" rx="16" fill="#26232e" stroke="{OL}" stroke-width="6"/><rect x="-36" y="-66" width="72" height="128" rx="6" fill="#3b4766"/>'
        s+=f'<text y="8" font-family="Montserrat" font-weight="900" font-size="20" fill="#fff" text-anchor="middle">99+</text></g>'
        s+=sticker(288,470,'📵 0 MIN SCREEN TIME',t,tph,'green',20,rot=-2)
    return s

def S_night(t):
    s=night_bg(t)
    tq=T('goes quiet'); te=T('everyone wants'); ty=T('you just wanted')
    te_end=T('me',te,True); ty_end=T('saturday',ty,True)
    vt=talkamt(t,[(te,te_end),(ty,ty_end)])
    z=zoomk(t,te-0.3,None,1.35,ramp=1.2)
    bv=G.girl('valentina',t,blink=blink(t,0.7),sit=True,lean=8 if t>=ty else 0,mouth_='talk' if vt is not None else 'smile',talk=vt or 0,look=gz(t,[(0,TO_R),(tq,(5,11)),(te-0.3,TO_R)]),happy=t>ty_end,tilt=kf(t,[(0,2),(tq,-7),(te-0.3,2),(ty,8)]))
    by=C.you(t,blink=blink(t,1.9) or (t>=ty_end+0.2 and t<ty_end+0.8),sit=True,mouth='smile',armL='down',look=-12,tilt=-3)
    inner=bench(290,FEET)+act(place(bv,210,FEET,GS),210,FEET,t,[('slump',tq,0.6,0.8),('slump',te-0.3,0.5,-0.8)],idle=0.3)+act(place(by,380,FEET,GY),380,FEET,t,[('lean',ty_end,0.6,-2)],idle=0.3)
    inner+=EM('dots',210,FEET+140,GS,t,tq+0.2,1.0,1)+EM('blush',380,FEET+140,GY,t,ty_end,3.0)+EM('blush',210,FEET+140,GS,t,ty,3.0)
    s+=cam(inner,t,z,290,640)
    s+=sticker(288,175,'🌙 THAT NIGHT',t,T('that night'),'slate',22,rot=-2,t1=te-0.35)
    s+=bubble(250,300,'Everyone wants something from me.',t,te,24,260,'down-left',t1=ty-0.05)
    s+=bubble(250,300,'You just wanted my Saturday. ♥',t,ty,26,250,'down-left')
    if t>=ty_end: s+=float_hearts(t,ty_end,300,560,6,240)
    return s

def S_dad(t):
    s=B.diag('#e7e9ff','#f2f3ff',off=t*15)+B.floor(840,'#cfd3f2')
    td=T('her dad texts'); tw=T('who is this boy'); tst=T('she types'); to=T('the only one')
    v=val(t,mouth_='o' if tw<=t<tst else ('talk' if False else 'smile'),look=gz(t,[(0,VIEW),(td,(11,6)),(T('anything')+0.3,VIEW)]),armR='hold',itemR='phone',happy=t>=T('anything')+0.2,brow=kf(t,[(0,4),(tw,16),(tst,4)]),tilt=kf(t,[(0,0),(tw,-5),(tst,4),(T('anything'),7)]))
    s+=B.shadow(150,FEET,80)+act(place(v,150,FEET,GS),150,FEET,t,[('flinch',tw,0.7,1),('nod',to,0.6),('hop',T('anything')+0.15,0.35)])
    s+=EM('!',150,FEET,GS,t,tw,0.9,1)+EM('sweat',150,FEET,GS,t,tw+0.3,1.3,-1)+EM('hearts',150,FEET,GS,t,T('anything')+0.15,1.5,1)
    msgs=[(tw,'Who is this boy? 🤨','in')]
    if t>=to: msgs.append((to,'The only one who never asked for anything. ♥','out','Read ✓✓'))
    s+=phone_ui(385,460,0.56,t,msgs,header='Dad 👔',k=popk(t,td,0.2))
    if tst<=t<to:
        for i in range(3):
            on=int((t-tst)*6)%3==i
            s+=f'<circle cx="{445+i*16}" cy="560" r="6" fill="{"#2f8cff" if on else "#9ab3d8"}"/>'
    return s

def S_box(t):
    s=door_bg(t)
    tw=T('a week later'); tb=T('tiny box'); th=T('heart stops'); ti=T('inside'); tp=T('bus pass'); tnt=T('note'); tg=T('gerald',tnt)
    y=you(t,mouth='o' if th<=t<ti else ('grin' if t>=tp else 'smile'),armL='pocket',look=gz(t,[(0,VIEW),(tb,(-13,11)),(th,VIEW),(ti,(-13,10)),(tp,(-13,-6)),(tnt,(-13,2)),(tg,VIEW)]),brow=20 if th<=t<ti+0.6 else 14,tilt=kf(t,[(0,0),(tb,-5),(th,0),(tnt,-6),(tg,4)]))
    s+=B.shadow(436,FEET,80)+act(place(y,436,FEET,GY),436,FEET,t,[('lean',tb,0.3,-3),('lean',th,0.3,3),('flinch',th,0.8,-1),('lean',ti,0.3,-3),('hop',tp,0.35),('lean',tp,0.3,3),('laugh',tg,1.2,0.7)])
    s+=EM('?',436,FEET,GY,t,tb+0.1,1.2,-1)+EM('sparkle',436,FEET,GY,t,tp,1.3,-1)+EM('blush',436,FEET,GY,t,tnt,4.0)+EM('hearts',436,FEET,GY,t,tg,1.6,-1)
    if t>=tb:
        k=popk(t,tb,0.3)
        s+=f'<g transform="translate(185 712) scale({k:.3f})">'+gift(0,0,t,ti)+'</g>'
    if th<=t<ti+0.3:
        p=(t-th)
        beat=1+0.25*max(0,math.sin(p*14))*math.exp(-p*1.5)
        s+=heart(436,330,2.2*beat)
    s+=card_ui(230,340,t,tp,[],'pass',0.9,-4)
    s+=card_ui(230,520,t,tnt,['Same time Saturday? ☀️','Bring bread for','Gerald 🦆  — V ♥'],'note',0.92,3)
    s+=sticker(288,175,'⏱ A WEEK LATER',t,tw,'yellow',24,rot=-2)
    if t>=tg: s+=duck(380,560,0.8,t,crown=True)
    return s

def S_cta(t):
    tf=T('follow for more'); tw2=T('what if you were',tf); tr=T('your best friend')
    s=split_bg(t,B.gingham('#e9f6ee','#d3efde'))
    y=you(t,mouth='smile',armL='pocket',armR='point' if tf<=t<tw2 else 'down',look=gz(t,[(0,VIEW),(T('dating',tf)+0.2,TO_R),(tr,VIEW)]),wink=(tr+0.3<=t<tr+0.7))
    s+=B.shadow(144,FEET,80)+act(place(y,144,FEET,GY),144,FEET,t,[('bounce',tf,0.7),('hop',tr-0.06,0.35)])+EM('!',144,FEET,GY,t,tr-0.06,1.0)
    s+=reel_scene(t,T('dating',tf)+0.1,tr-0.06,'lily')
    s+=title(288,215,'FOLLOW FOR MORE',t,tf,44,'#ffffff',-3)
    s+=sticker(424,318,'BEST FRIEND 🤝',t,T('best',tr),'yellow',26,rot=-3)
    return s

SCENES=[
 (0.0,S_hook),(T('her name is')-0.2,S_profile),(T('first date')-0.2,S_car),(T('rooftop dinner')-0.15,S_rooftop),
 (T('second date')-0.2,S_jet),(T('just for lunch')-0.15,S_paris),(T('on the flight back')-0.2,S_flight),(T('third date')-0.2,S_ask),
 (T('she stares')-0.2,S_stare),(T('saturday',T('nobody has ever'))-0.2,S_bus),(T('two-dollar')-0.2,S_tacos),(T('you feed')-0.2,S_ducks),
 (T('receipt',T('her favorite'))-0.2,S_total),(T('that night')-0.2,S_night),(T('her dad texts')-0.2,S_dad),(T('a week later')-0.2,S_box),
 (T('follow for more')-0.2,S_cta),
]
CUTS=[a for a,_ in SCENES]
END=WORDS[-1]['e']+1.4

def frame(t):
    idx=max(i for i,c in enumerate(CUTS) if c<=t+1e-6)
    defs='<defs><radialGradient id="gold"><stop offset="0" stop-color="#fff"/></radialGradient></defs>'
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{defs}{SCENES[idx][1](t)}'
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
    elif sys.argv[1]=='pops':
        i=0
        while i/20<END: frame(i/20); i+=1
        json.dump(sorted(POPS),open('pops.json','w')); json.dump(sorted(EMO),open('emotes.json','w'))
        print(len(POPS))
    elif sys.argv[1]=='cuts':
        print([round(c,2) for c in CUTS], END)
