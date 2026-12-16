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
                       armR='wave' if landed and t<t_land+1.4 else 'down',happy=landed and t<t_land+0.7)
            g+=B.shadow(cx,yy,70,0.2)+place(fig,cx,yy,GS)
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


# ================= EPISODE 4: BEST FRIEND =================
GY=0.28; GS=0.27; GYK=0.205; GSK=0.195   # kid scale
G.CFG['lily_h']=dict(G.CFG['lily'],topc='#742b3e',top2='#5a2030')
def lily(t,**kw):
    n=kw.pop('name','lily')
    return G.girl(n,t,blink=kw.pop('blink',blink(t,0.5)),**kw)

# ---------------- COUNTER device ----------------
def CK():
    return [(T('zero'),0),(T('one',T('she almost says')),1),(T('twelve',T('age sixteen')),12),(T('forty-seven'),47),
            (T('ninety-nine'),99),(T('one hundred and fifty'),150),(T('two hundred and forty-nine'),249)]
KEYS=CK()
T_CNT=T('secret counter'); T_RESET=T('reset')
def counter_val(t):
    if t<KEYS[0][0]: return None
    v=0.0
    for (tk,val_),(tp,pv) in zip(KEYS[1:],KEYS[:-1]):
        if t>=tk: v=pv+(val_-pv)*eout((t-tk)/0.6)
    return v
def counter(x,y,t,sc=1.0,label='TIMES SHE ALMOST TOLD YOU',value=None,t0=None,crown=False,col='#ff7aa2'):
    t0=T_CNT if t0 is None else t0
    if t<t0: return ''
    k=popk(t,t0,0.25)
    v=value if value is not None else counter_val(t)
    shown='?' if v is None else f'{int(round(v))}'
    # pulse on each new key
    pulse=1
    if value is None:
        for tk,_ in KEYS[1:]:
            if tk<=t<tk+0.6: pulse=1+0.12*math.sin((t-tk)/0.6*math.pi)
    w=246; h=96
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc*k:.3f})">'
    s+=f'<rect x="{-w/2+4}" y="{-h/2+6}" width="{w}" height="{h}" rx="18" fill="{OL}" opacity=".85"/>'
    s+=f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="18" fill="#fffaf2" stroke="{OL}" stroke-width="5"/>'
    s+=f'<path d="M{-w/2+14} {-h/2+10} Q{-w/2+60} {-h/2+2} {-w/2+110} {-h/2+6}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    s+=f'<text x="0" y="{-h/2+24}" font-family="Montserrat" font-weight="900" font-size="12" fill="{OL}" text-anchor="middle" letter-spacing=".5">{esc(label)}</text>'
    s+=f'<rect x="-78" y="-12" width="156" height="50" rx="10" fill="#2b2d3d" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="-72" y="-6" width="144" height="14" rx="5" fill="#fff" opacity=".08"/>'
    s+=(f'<g transform="translate(0 26) scale({pulse:.3f})"><text x="0" y="0" font-family="Montserrat" font-weight="900" font-size="36" '
        f'fill="{col}" text-anchor="middle" letter-spacing="2">{shown}</text></g>')
    s+=f'<g transform="translate({w/2-14} {-h/2+12})">{heart(0,0,0.9,"#ff5d7a")}</g>'
    if crown: s+=f'<path d="M-24 {-h/2-6} L-24 {-h/2-30} L-12 {-h/2-18} L0 {-h/2-36} L12 {-h/2-18} L24 {-h/2-30} L24 {-h/2-6} Z" fill="#f2c230" stroke="{OL}" stroke-width="4"/>'
    if value is None:
        for (tk,val_),(tp,pv) in zip(KEYS[1:],KEYS[:-1]):
            if tk<=t<tk+0.9:
                p=(t-tk)/0.9
                s+=f'<text x="{w/2+8}" y="{-4-30*p:.1f}" font-family="Montserrat" font-weight="900" font-size="20" fill="#ff5d7a" stroke="{OL}" stroke-width="5" paint-order="stroke" opacity="{1-p:.2f}">+{val_-pv}</text>'
    return s+'</g>'

# ---------------- props / backgrounds ----------------
def fries(x,y,sc=1):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})">'
    s+=f'<path d="M-70 10 L70 10 L60 22 L-60 22 Z" fill="#fff" stroke="{OL}" stroke-width="4"/>'
    for i in range(7): s+=f'<rect x="{-30+i*9}" y="{-46+(i%3)*6}" width="8" height="46" rx="3" fill="#ffd35a" stroke="{OL}" stroke-width="3" transform="rotate({(i-3)*5} {-26+i*9} 0)"/>'
    s+=f'<path d="M-36 -10 L36 -10 L28 14 L-28 14 Z" fill="#e8455a" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/><path d="M-12 -2 L12 -2" stroke="#fff" stroke-width="4"/>'
    return s+'</g>'
def icecream(x,y,sc=1):
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})"><path d="M-34 -30 L34 -30 L28 30 L-28 30 Z" fill="#ffffff" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
            f'<rect x="-38" y="-42" width="76" height="16" rx="6" fill="#ff8fb1" stroke="{OL}" stroke-width="4"/><path d="M-20 -2 Q0 8 20 -2" fill="none" stroke="#ff8fb1" stroke-width="6"/>'
            f'<path d="M-22 -22 L-20 20" stroke="#fff" stroke-opacity=".6" stroke-width="5"/></g>')
def candle(x,y,t,sc=1,lit=True):
    fl=1+0.15*math.sin(t*13)+0.1*math.sin(t*7.3)
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})">'
    s+=f'<ellipse cx="0" cy="4" rx="34" ry="9" fill="#c9b9a3" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="-14" y="-62" width="28" height="64" rx="5" fill="#fff4d6" stroke="{OL}" stroke-width="4"/><path d="M-6 -56 L-6 -6" stroke="#fff" stroke-width="4"/>'
    if lit:
        s+=f'<ellipse cx="0" cy="-76" rx="{8*fl:.1f}" ry="{15*fl:.1f}" fill="#ffb347"/><ellipse cx="0" cy="-72" rx="4" ry="8" fill="#fff6c2"/>'
    return s+'</g>'
def mailbox(x,y,t,hit=None):
    ang=0; dx=0
    if hit is not None and t>=hit: ang=-28*eout(min(1,(t-hit)/0.25));
    s=f'<g transform="translate({x:.1f} {y}) rotate({ang:.1f} 0 0)">'
    s+=f'<rect x="-6" y="-120" width="12" height="120" fill="#7a4a2a" stroke="{OL}" stroke-width="4"/>'
    s+=f'<path d="M-40 -120 L-40 -160 Q-40 -186 0 -186 Q40 -186 40 -160 L40 -120 Z" fill="#3f6fd6" stroke="{OL}" stroke-width="5"/><rect x="34" y="-180" width="8" height="30" fill="#e8455a" stroke="{OL}" stroke-width="3"/>'
    s+='</g>'
    if hit is not None and hit<=t<hit+1.3:
        p=(t-hit)/1.3
        for i in range(4):
            lx=x+(i-1.5)*40*p*2; ly=y-170-160*p+260*p*p
            s+=f'<g transform="translate({lx:.1f} {ly:.1f}) rotate({(i*90+p*400)%360:.0f})" opacity="{1-p:.2f}"><rect x="-14" y="-9" width="28" height="18" fill="#fff" stroke="{OL}" stroke-width="3"/><path d="M-14 -9 L0 2 L14 -9" fill="none" stroke="{OL}" stroke-width="2"/></g>'
    return s
def small_car(x,y,sc=1,col='#e8504f'):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})">'
    s+=f'<path d="M-180 -10 Q-186 -70 -130 -76 L150 -80 Q190 -76 200 -40 Q206 -10 196 4 L-170 4 Q-182 2 -180 -10 Z" fill="{col}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    s+=f'<path d="M-160 -60 Q0 -76 170 -64" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="8" stroke-linecap="round"/>'
    s+=f'<rect x="186" y="-50" width="18" height="14" rx="5" fill="#ffe08a" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="-30" y="-120" width="20" height="44" rx="4" fill="#bfe6ff" fill-opacity=".6" stroke="{OL}" stroke-width="5" transform="rotate(22 -20 -76)"/>'
    for wx in (-110,120):
        s+=f'<circle cx="{wx}" cy="6" r="34" fill="#26232e" stroke="{OL}" stroke-width="7"/><circle cx="{wx}" cy="6" r="13" fill="#cfd3dc" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="-60" y="-28" width="24" height="8" rx="3" fill="{OL}" opacity=".6"/><rect x="60" y="-28" width="24" height="8" rx="3" fill="{OL}" opacity=".6"/>'
    s+=f'<rect x="-196" y="-36" width="14" height="14" rx="4" fill="#ff5d5d" stroke="{OL}" stroke-width="3"/>'
    s+=f'<text x="0" y="-36" font-family="Montserrat" font-weight="900" font-size="20" fill="#fff" stroke="{OL}" stroke-width="4" paint-order="stroke" text-anchor="middle">L</text>'
    return s+'</g>'
def suburb_bg(t,scroll):
    s=sky('#9ad8ff','#e9f8ff')+B.cloud(140,170,0.5)+B.cloud(430,220,0.4)
    for i in range(7):
        x=(i*190-scroll*0.6)%(W+300)-150
        c=['#f7c9a8','#cfe3b5','#f4e0a8','#c8d8f0'][i%4]
        s+=f'<rect x="{x:.0f}" y="480" width="150" height="190" fill="{c}" stroke="{OL}" stroke-width="5"/><path d="M{x-14:.0f} 482 L{x+75:.0f} 400 L{x+164:.0f} 482 Z" fill="#b5523f" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
        s+=f'<rect x="{x+20:.0f}" y="520" width="40" height="40" fill="#bfe6ff" stroke="{OL}" stroke-width="4"/><rect x="{x+90:.0f}" y="590" width="36" height="80" fill="#8a5a3a" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="0" y="670" width="{W}" height="40" fill="#8fcf7a"/><rect x="0" y="706" width="{W}" height="318" fill="#5c5f70"/>'
    for i in range(7):
        x=(i*120-scroll)%(W+120)-60
        s+=f'<rect x="{x:.0f}" y="880" width="60" height="10" rx="4" fill="#f2f2f2"/>'
    return s
def bedroom_night(t,lamp=1.0):
    s=B.rect('#3a2f63')+f'<rect y="0" width="{W}" height="700" fill="#43376f"/>'
    s+=B.window(380,150,150,160)
    s+=f'<rect x="40" y="170" width="150" height="70" rx="10" fill="#26232e" stroke="{OL}" stroke-width="5"/><text x="115" y="220" font-family="Montserrat" font-weight="900" font-size="38" fill="#ff5d5d" text-anchor="middle">2:00</text>'
    s+=f'<text x="190" y="190" font-family="Montserrat" font-weight="800" font-size="14" fill="#ff5d5d">AM</text>'
    s+=B.floor(700,'#4e4280')
    s+=f'<rect x="20" y="620" width="300" height="110" rx="18" fill="#9fc6f0" stroke="{OL}" stroke-width="6"/><rect x="30" y="600" width="90" height="40" rx="14" fill="#fff" stroke="{OL}" stroke-width="5"/><rect x="20" y="712" width="300" height="40" rx="8" fill="#7a6aa3" stroke="{OL}" stroke-width="6"/>'
    if lamp>0: s+=f'<circle cx="460" cy="220" r="160" fill="#ffe08a" opacity="{0.06*lamp:.2f}"/>'
    return s
def tissues(x,y):
    return (f'<g transform="translate({x} {y})"><rect x="-30" y="-24" width="60" height="30" rx="6" fill="#bfe6ff" stroke="{OL}" stroke-width="4"/>'
            f'<path d="M-10 -24 Q0 -50 12 -24" fill="#fff" stroke="{OL}" stroke-width="3"/></g>')
def laptop(x,y,t):
    fl=0.7+0.3*math.sin(t*5)
    return (f'<g transform="translate({x} {y})"><rect x="-56" y="-76" width="112" height="72" rx="8" fill="#2b2d3d" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="-48" y="-68" width="96" height="56" rx="4" fill="#7fb2ff" opacity="{fl:.2f}"/><text x="0" y="-32" font-size="24" text-anchor="middle">🎬</text>'
            f'<path d="M-70 -4 L70 -4 L60 8 L-60 8 Z" fill="#cfd3dc" stroke="{OL}" stroke-width="4"/></g>')
def lockers_bg(t):
    s=B.rect('#e9eef5')
    s+=f'<rect y="200" width="{W}" height="500" fill="#d9e2ee"/>'
    for i in range(8):
        x=i*74-10
        s+=f'<rect x="{x}" y="260" width="68" height="440" rx="4" fill="#5c86c8" stroke="{OL}" stroke-width="5"/>'
        for k in range(3): s+=f'<rect x="{x+16}" y="{290+k*12}" width="36" height="5" rx="2" fill="#3f6aa8"/>'
        s+=f'<rect x="{x+52}" y="440" width="8" height="26" rx="3" fill="#cfd3dc" stroke="{OL}" stroke-width="2"/>'
        s+=f'<path d="M{x+8} 270 L{x+8} 690" stroke="#fff" stroke-opacity=".25" stroke-width="6"/>'
    s+=f'<rect x="150" y="120" width="276" height="56" rx="10" fill="#fff" stroke="{OL}" stroke-width="5"/><text x="288" y="158" font-family="Montserrat" font-weight="900" font-size="24" fill="#e8455a" text-anchor="middle">WESTFIELD HIGH 🏫</text>'
    s+=B.floor(700,'#c9bfae')
    for x in range(0,W,96): s+=f'<path d="M{x} 700 L{x-60} 1024" stroke="#b9ae9b" stroke-width="3"/>'
    return s
def cafe_bg(t):
    s=B.rect('#f3e1cf')
    for r in range(12):
        for c in range(9):
            s+=f'<rect x="{c*68-(34 if r%2 else 0)}" y="{r*36}" width="64" height="32" rx="3" fill="#e9cdb3"/>'
    s+=f'<rect x="150" y="110" width="276" height="150" rx="12" fill="#2f3a35" stroke="{OL}" stroke-width="6"/>'
    s+=f'<text x="288" y="150" font-family="Montserrat" font-weight="900" font-size="22" fill="#fff" text-anchor="middle">☕ CAMPUS CAFE</text>'
    for i,l in enumerate(('LATTE ....... 4','MOCHA ....... 5','TEA ......... 3')): s+=f'<text x="288" y="{185+i*24}" font-family="Montserrat" font-weight="700" font-size="16" fill="#e8e2d0" text-anchor="middle">{l}</text>'
    for x in (40,520):
        s+=f'<rect x="{x-24}" y="600" width="48" height="60" fill="#e8704f" stroke="{OL}" stroke-width="4"/><circle cx="{x}" cy="570" r="40" fill="#5fae5a" stroke="{OL}" stroke-width="5"/><circle cx="{x+20}" cy="548" r="26" fill="#79c46e" stroke="{OL}" stroke-width="4"/>'
    s+=f'<rect x="0" y="660" width="{W}" height="40" fill="#a46a3a" stroke="{OL}" stroke-width="4"/>'
    s+=B.floor(700,'#d1b591')
    return s
def rain_room(t,dark=0.0,candle_on=0.0):
    s=B.rect('#4b5578')+f'<rect y="0" width="{W}" height="700" fill="#56618a"/>'
    # window with rain
    s+=f'<rect x="170" y="140" width="236" height="250" rx="10" fill="#1f2740" stroke="{OL}" stroke-width="7"/>'
    s+=f'<clipPath id="rw"><rect x="176" y="146" width="224" height="238"/></clipPath><g clip-path="url(#rw)">'
    for i in range(26):
        x=176+(i*37)%224; y=146+((i*61)+t*520)%280-40
        s+=f'<path d="M{x} {y:.0f} l-6 22" stroke="#9fc6f0" stroke-width="3" stroke-linecap="round" opacity=".8"/>'
    s+='</g><path d="M288 140 L288 390 M170 265 L406 265" stroke="#2b2d3d" stroke-width="7"/>'
    s+=f'<rect x="30" y="520" width="220" height="150" rx="20" fill="#d77a6a" stroke="{OL}" stroke-width="6"/><rect x="30" y="500" width="220" height="60" rx="20" fill="#e89384" stroke="{OL}" stroke-width="6"/>'
    s+=f'<rect x="400" y="430" width="110" height="10" fill="#3a3640"/><path d="M455 440 L430 520 L480 520 Z" fill="#ffe08a" stroke="{OL}" stroke-width="4"/>'
    s+=B.floor(700,'#6b5a8e')+f'<ellipse cx="288" cy="900" rx="250" ry="60" fill="#7a6aa3"/>'
    if dark>0: s+=f'<rect width="{W}" height="{H}" fill="#0a0a1c" opacity="{0.72*dark:.2f}"/>'
    if candle_on>0:
        s+=f'<radialGradient id="cg"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".55"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>'
        fl=1+0.04*math.sin(t*11)
        s+=f'<circle cx="288" cy="780" r="{330*fl*candle_on:.0f}" fill="url(#cg)"/>'
    return s
def napkin_card(x,y,t,t0,t250):
    k=popk(t,t0,0.3)
    if k<=0: return ''
    rise=(1-eout((t-t0)/0.5))*90
    s=f'<g transform="translate({x:.1f} {y+rise:.1f}) rotate(-4) scale({k:.3f})">'
    s+=f'<path d="M-140 -96 L136 -100 L144 -6 L138 96 L-136 100 L-144 4 Z" fill="{OL}" opacity=".3" transform="translate(5 8)"/>'
    s+=f'<path d="M-140 -96 L136 -100 L144 -6 L138 96 L-136 100 L-144 4 Z" fill="#fffef8" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
    s+=f'<path d="M-130 -40 L-40 -30 M20 50 L120 40 M-120 60 L-60 80" stroke="#e6e0cf" stroke-width="3"/>'
    s+=f'<rect x="80" y="-90" width="40" height="30" rx="4" fill="#ffd35a" opacity=".35"/><text x="100" y="-68" font-size="20" text-anchor="middle">🍟</text>'
    s+=f'<text x="-122" y="-56" font-family="Montserrat" font-style="italic" font-weight="700" font-size="19" fill="#2f3a6b">Times I almost</text>'
    s+=f'<text x="-122" y="-30" font-family="Montserrat" font-style="italic" font-weight="700" font-size="19" fill="#2f3a6b">told her:</text>'
    # tally marks
    for g in range(6):
        gx=-120+g*40
        for m in range(4): s+=f'<path d="M{gx+m*7} 0 L{gx+m*7+2} 30" stroke="#2f3a6b" stroke-width="3" stroke-linecap="round"/>'
        s+=f'<path d="M{gx-4} 22 L{gx+28} 6" stroke="#2f3a6b" stroke-width="3" stroke-linecap="round"/>'
    s+=f'<text x="122" y="28" font-family="Montserrat" font-style="italic" font-weight="700" font-size="16" fill="#2f3a6b" text-anchor="end">...</text>'
    if t>=t250:
        x0=(t-t250)/0.2; kk=1 if x0>=1 else 1.9-0.9*eout(x0)
        s+=(f'<g transform="translate(20 72) rotate(-8) scale({0.62*kk:.3f})" opacity="{min(1,x0*2):.2f}">'
            f'<rect x="-120" y="-50" width="240" height="96" rx="14" fill="#fff" fill-opacity=".6" stroke="#e8455a" stroke-width="9"/>'
            f'<text x="0" y="28" font-family="Montserrat" font-weight="900" font-size="74" fill="#e8455a" text-anchor="middle">250</text></g>')
    return s+'</g>'

# ---------------- scenes ----------------
def S_hook(t):
    tl=T('your best friend')-0.06
    s=split_bg(t,B.gingham('#ffe9e0','#ffd6c8'))
    k=popk(t,0.03,0.3)
    if k>0:
        y=you(t,mouth='smile' if t<tl+0.4 else 'grin',armL='pocket',look=8)
        s+=f'<g transform="translate(144 {FEET}) scale({k:.3f}) translate(-144 {-FEET})">'+B.shadow(144,FEET,80)+place(y,144,FEET,GY)+'</g>'
    s+=reel_scene(t,T('dating')+0.1,tl,'lily')
    s+=title(288,215,'WHAT IF?',t,0.12,70)
    s+=sticker(144,318,'YOU',t,0.2,'slate',26)
    s+=sticker(424,318,'BEST FRIEND 🤝',t,T('best'),'yellow',26,rot=-3)
    return s

def S_profile(t):
    s=B.diag('#ffe6d9','#fff0e8',off=t*18)+B.floor(840,'#f6cdb8')
    tn=T('her name'); tb=T("you've been best friends"); tc=T('and she keeps')
    x=288 if t<tc else 288-118*ease((t-tc)/0.5)
    l=lily(t,mouth_='smile',happy=(tn<t<T('lily')+0.6),armR='wave' if tn-0.1<t<T('twenty-two')+0.3 else 'down',look=0 if t<T_CNT else 10)
    s+=B.shadow(x,FEET,100)+place(l,x,FEET,GS)
    if t<tc: s+=B.rays(x,560,'#ffffff',0.18,t)
    s+=sticker(x,190,'LILY 🧡',t,T('lily'),'slate',32,t1=tb-0.05)
    s+=sticker(x,240,'22 YEARS OLD ✓',t,T('twenty-two'),'white',24,rot=-2,t1=tb-0.05)
    s+=sticker(x,215,'BESTIES SINCE AGE 7 👫',t,tb,'pink',24,rot=2,t1=tc-0.05)
    s+=sticker(170,190,'🤫 SECRET COUNTER',t,tc,'yellow',22,rot=-3)
    s+=counter(405,300,t,0.95)
    return s

def S_fries(t):
    s=park_bg(t,0.6)
    ta=T('age twelve'); tf=T('fries'); ts=T('she almost says'); t1=T('one',ts)
    almost = ts<=t<t1
    l=G.girl('lily',t,blink=blink(t,0.5),sit=True,mouth_='o' if ts+0.1<=t<ts+0.7 else 'smile',look=12,happy=t>=t1+0.2)
    y=C.you(t,blink=blink(t,1.9),sit=True,mouth='smile',armL='down',look=-12)
    s+=bench(288,FEET)+place(l,215,FEET,GSK*1.05)+place(y,365,FEET,GYK*1.05)
    s+=fries(290,FEET-118,0.6)
    if almost:
        k=popk(t,ts,0.2)
        s+=f'<g transform="translate(205 560) scale({k:.3f})"><rect x="-58" y="-24" width="116" height="48" rx="22" fill="#fff" stroke="{OL}" stroke-width="4"/><text x="0" y="9" font-family="Montserrat" font-weight="900" font-size="22" fill="{OL}" text-anchor="middle">I li...</text><path d="M-6 24 L-14 44 L8 24 Z" fill="#fff" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/></g>'
    s+=sticker(288,175,'AGE 12 🍟',t,ta,'yellow',26,rot=-2)
    s+=sticker(290,FEET-180,'+ NAPKIN 🧻',t,T('napkin'),'white',14,rot=4,t1=ts-0.05)
    s+=counter(288,300,t,0.85)
    return s

def S_drive(t):
    ta=T('age sixteen'); tt=T('you teach'); th=T('she hits'); tm=T('mailbox'); tl=T('you laugh'); hit=tm+0.15
    moving=t<hit
    scroll=(min(t,hit)-ta)*220
    s=suburb_bg(t,scroll)
    cx=250; cy=FEET-24
    shake=0
    if hit<=t<hit+0.4: shake=8*math.sin((t-hit)*60)*(1-(t-hit)/0.4)
    bob=1.5*math.sin(t*22) if moving else 0
    laughing=t>=tl
    lily_=G.girl('lily',t,blink=blink(t,0.5),mouth_='o' if hit<=t<tl else ('grin' if laughing else 'smile'),happy=laughing,look=12 if t<hit else -10,armR='down',tilt=2)
    you_=C.you(t,blink=blink(t,1.9),mouth='o' if hit<=t<tl else ('grin' if laughing else 'smile'),look=12,armL='down')
    ctop=cy-80*1.05
    s+=f'<clipPath id="cc4"><rect x="-400" y="0" width="1400" height="{ctop+18:.0f}"/></clipPath>'
    s+=f'<g transform="translate({shake:.1f} {bob:.1f})"><g clip-path="url(#cc4)">'+place(you_,cx-90,ctop+20+178,GYK*1.25)+place(lily_,cx+30,ctop+20+178,GSK*1.25)+'</g>'
    s+=B.shadow(cx,FEET+8,190,0.3)+small_car(cx,cy,1.05,'#e8504f')+'</g>'
    mx=cx+300-(min(t,hit)-th)*220 if t>=th else W+120
    if t>=th-0.6: s+=mailbox(max(cx+215,mx),FEET-10,t,hit)
    if laughing:
        for side,(hx,hy) in ((-1,(cx-90,ctop-30)),(1,(cx+30,ctop-30))):
            p=((t-tl)*1.6)%1
            s+=f'<path d="M{hx+side*34} {hy+p*30:.1f} q4 8 0 12 q-4 -4 0 -12 Z" fill="#8fd3ff" stroke="{OL}" stroke-width="2" opacity="{1-p:.2f}"/>'
    s+=sticker(288,175,'AGE 16 🚗',t,ta,'yellow',26,rot=-2,t1=th-0.05)
    s+=sticker(288,175,'💥 MAILBOX DOWN',t,hit,'white',24,rot=2,t1=tl-0.05)
    s+=sticker(288,175,'😂 CRYING LAUGHING',t,tl,'pink',22,rot=-2)
    s+=counter(288,300,t,0.85)
    return s

def S_2am(t):
    ta=T('age nineteen'); tb=T('her heart gets broken'); ts=T('you show up'); ti=T('ice cream'); tm=T('her favorite movie'); t47=T('forty-seven')
    s=bedroom_night(t)
    happy=t>=t47
    l=G.girl('lily',t,blink=blink(t,0.5),sit=True,mouth_='smile' if t>=ti else 'sad',tired=tb<=t<ti,look=12 if t>=ts else 2,happy=happy and t<t47+1.0)
    s+=place(l,160,FEET-140,GS)+tissues(80,FEET-210)
    if t>=tb:
        k=popk(t,tb,0.25)
        s+=f'<g transform="translate(160 330) scale({k:.3f})"><text font-size="44" text-anchor="middle">💔</text></g>' if t<ti else ''
    if t>=ts:
        x,wk=walk_in(t,ts-0.1,0.9,W+120,420)
        y=you(t,mouth='smile',armL='down',armR='down',walk=wk,look=-12)
        s+=B.shadow(x,FEET,80)+place(y,x,FEET,GY)
        if t>=ti: s+=icecream(x+40,FEET-250,0.8)
    if t>=tm: s+=laptop(300,FEET-160,t)
    s+=sticker(288,175,'AGE 19 🌙',t,ta,'yellow',26,rot=-2,t1=ts-0.05)
    s+=sticker(288,175,'2:00 AM. HE SHOWED UP.',t,ts,'white',22,rot=2)
    s+=counter(288,300,t,0.85)
    return s

def S_hoodie(t):
    s=lockers_bg(t)
    ts=T("she's been stealing"); tg=T('since ninth grade'); tn=T('you never asked')
    l=lily(t,name='lily_h',mouth_='grin' if t>=tn else 'smile',happy=tg<=t<tg+0.8,look=12,armR='hip' if t>=tn else 'down')
    y=you(t,mouth='smile',armL='pocket',look=-12,armR='down')
    s+=B.shadow(170,FEET,80)+place(l,170,FEET,GS)+B.shadow(430,FEET,80)+place(y,430,FEET,GY)
    s+=sticker(170,655,'YOUR HOODIE 👕',t,T('hoodie'),'white',15,rot=-4)
    s+=sticker(288,175,'SINCE 9TH GRADE 🎒',t,tg,'yellow',24,rot=-2)
    s+=sticker(430,655,'NEVER ASKED ✓',t,tn,'green',15,rot=3)
    s+=counter(288,300,t,0.85)
    return s

def S_girl(t):
    s=cafe_bg(t)
    tl=T('last month'); ta=T('another girl'); tf=T('she says'); tn=T("she's not fine"); t150=T('one hundred and fifty')
    talk=talkamt(t,[(T('sees you')-0.2,tf)])
    m=G.girl('mia',t,blink=blink(t,0.9),mouth_='grin' if talk else 'smile',look=12)
    y=you(t,mouth='talk' if talk is not None else 'smile',talk=talk or 0,armL='pocket',look=-12)
    s+=B.shadow(330,FEET,70)+place(m,330,FEET,GS*0.95)+B.shadow(470,FEET,75)+place(y,470,FEET,GY*0.95)
    notfine=t>=tn
    l=lily(t,mouth_='flat' if notfine else 'smile',look=13,armL='hip' if t>=tf else 'down',armR='hip' if t>=tf else 'down',brow=-4 if notfine else 0)
    s+=B.shadow(130,FEET,85)+place(l,130,FEET,GS)
    if notfine: s+=f'<rect width="{W}" height="{H}" fill="#ff4b4b" opacity="{0.08+0.03*math.sin(t*8):.2f}"/>'
    s+=sticker(288,175,'📅 LAST MONTH',t,tl,'slate',22,rot=-2,t1=tf-0.05)
    s+=sticker(130,330,"I'M FINE 🙂",t,tf+0.2,'white',20,rot=-3,t1=tn-0.05)
    s+=sticker(130,330,'NOT FINE 😤',t,tn,'red',22,rot=3)
    s+=counter(288,318,t,0.8)
    return s

def S_rain(t):
    tr=T('rainy night'); tp=T('power goes out'); tc=T('one candle'); to=T('she opens her mouth'); tn=T('never mind'); t249=T('two hundred and forty-nine')
    tl=T('you laugh'); tk=T('lily',tl); tf=T('she freezes'); tw=T('know what')
    dark=ease((t-(tp+0.5))/0.12) if t>=tp+0.5 else 0
    con=ease((t-tc)/0.4) if t>=tc else 0
    s=rain_room(t,dark,con)
    lt=talkamt(t,[(tn,T('mind',tn,True)),(tw,T('what',tw,True))])
    yt=talkamt(t,[(tk,T('know',tk,True))])
    l=G.girl('lily',t,blink=blink(t,0.5),sit=True,mouth_='talk' if lt is not None else ('o' if to<=t<tn or tf<=t<tw else 'smile'),talk=lt or 0,look=12,brow=12 if tf<=t<tw+0.8 else 0)
    y=C.you(t,blink=blink(t,1.9),sit=True,mouth='talk' if yt is not None else ('grin' if tl<=t<tk else 'smile'),talk=yt or 0,armL='down',look=-12)
    inner=place(l,190,FEET,GS)+place(y,390,FEET,GY)
    if t>=tc: inner+=candle(290,FEET-30,t,0.9)
    s+=inner
    if dark>0 and con<1: s+=f'<rect width="{W}" height="{H}" fill="#000" opacity="{0.25*dark*(1-con):.2f}"/>'
    s+=sticker(288,175,'🌧️ RAINY NIGHT',t,tr,'slate',22,rot=-2,t1=tp+0.45)
    s+=sticker(288,175,'⚡ POWER OUT',t,tp+0.5,'white',22,rot=2,t1=tc-0.05)
    s+=sticker(288,175,'🕯️ ONE CANDLE',t,tc,'yellow',22,rot=-2,t1=tn-0.05)
    s+=bubble(200,420,'Never mind.',t,tn,24,200,'down-left',t1=tl-0.05)
    s+=bubble(380,410,'Lily. I know.',t,tk,24,200,'down-right',t1=tf-0.05)
    s+=bubble(200,420,'Know what? 😳',t,tw,24,200,'down-left')
    s+=counter(288,280,t,0.8)
    return s

def S_napkin(t):
    tp=T('you pull'); tf=T('the one from the fries'); tb=T('on the back'); t250=T('two hundred and fifty')
    s=rain_room(t,1.0,1.0)
    l=G.girl('lily',t,blink=blink(t,0.5),sit=True,mouth_='o' if t>=t250 else 'smile',look=(10 if t<tb else 6),brow=12 if t>=t250 else 0)
    y=C.you(t,blink=blink(t,1.9),sit=True,mouth='smile',armL='down',look=-12)
    s+=place(l,190,FEET,GS)+place(y,390,FEET,GY)+candle(290,FEET-30,t,0.9)
    s+=napkin_card(288,330,t,tp+0.3,t250)
    s+=sticker(288,175,'🍟 THE NAPKIN FROM AGE 12',t,tf,'white',20,rot=-2)
    return s

def S_win(t):
    tc=T('she covers'); tb=T('you beat me'); ts=T('you smile'); tw=T('i always win'); tfin=T('she finally says it'); tr=T_RESET
    s=rain_room(t,1.0,1.0)
    lt=talkamt(t,[(tb,T('one',tb,True))])
    y_t=talkamt(t,[(tw,T('win',tw,True))])
    l=G.girl('lily',t,blink=blink(t,0.5),sit=True,lean=10 if t>=tfin else 0,mouth_='talk' if lt is not None else ('grin' if t>=tfin else 'smile'),talk=lt or 0,happy=tc<=t<tb or t>=tr,look=12)
    y=C.you(t,blink=blink(t,1.9) or t>=tr+0.3,sit=True,mouth='talk' if y_t is not None else 'grin',talk=y_t or 0,armL='down',look=-12)
    s+=place(l,200,FEET,GS)+place(y,385,FEET,GY)+candle(292,FEET-30,t,0.9)
    if tc<=t<tb:
        k=popk(t,tc,0.2)
        s+=f'<g transform="translate(200 {FEET-385}) scale({k:.3f})"><ellipse cx="-36" cy="0" rx="16" ry="8" fill="#ff7a93" opacity=".7"/><ellipse cx="36" cy="0" rx="16" ry="8" fill="#ff7a93" opacity=".7"/></g>'
    if t<tr:
        s+=counter(170,270,t,0.66,label='HER',value=249,t0=tb-0.1)
        s+=counter(405,270,t,0.66,label='YOU',value=250,t0=tb+0.15,crown=t>=tw,col='#7dff9a')
    else:
        p=min(1,(t-tr)/0.7)
        v=249*(1-eout(p))
        rot=360*eout(p)
        s+=f'<g transform="rotate({rot:.1f} 288 270)">'+counter(288,270,t,0.85,label='TIMES SHE ALMOST TOLD YOU',value=v,t0=tr-0.2)+'</g>'
        s+=float_hearts(t,tr,288,560,8,300)
        if p<1:
            for i in range(10):
                a=i*0.628; r=40+170*eout(p)
                s+=sparkle(288+math.cos(a)*r,270+math.sin(a)*r*0.7,1.0*(1-p)+0.3,1-p)
    s+=sticker(288,175,'I ALWAYS WIN 👑',t,tw,'yellow',22,rot=2,t1=tfin-0.05)
    s+=bubble(205,420,'I love you. ♥',t,tfin+0.05,26,200,'down-left')
    s+=sticker(288,175,'COUNTER: RESET ♥',t,tr,'pink',24,rot=-2)
    return s

def S_cta(t):
    tf=T('follow for more'); tw2=T('what if you were',tf); tr=T("a girl who's way taller")
    s=split_bg(t,B.gingham('#e6ecff','#d3dcff'))
    y=you(t,mouth='smile',armL='pocket',armR='point' if tf<=t<tw2 else 'down',look=8,wink=(tr+0.3<=t<tr+0.7))
    s+=B.shadow(144,FEET,80)+place(y,144,FEET,GY)
    s+=reel_scene(t,T('dating',tf)+0.1,tr-0.06,'nora')
    s+=title(288,215,'FOLLOW FOR MORE',t,tf,44,'#ffffff',-3)
    s+=sticker(424,318,'TALL GIRL 📏',t,T('taller',tr),'yellow',26,rot=-3)
    return s

SCENES=[
 (0.0,S_hook),(T('her name is')-0.2,S_profile),(T('age twelve')-0.2,S_fries),(T('age sixteen')-0.2,S_drive),
 (T('age nineteen')-0.2,S_2am),(T("she's been stealing")-0.2,S_hoodie),(T('last month')-0.2,S_girl),(T('then one rainy')-0.2,S_rain),
 (T('you pull')-0.2,S_napkin),(T('she covers')-0.2,S_win),(T('follow for more')-0.2,S_cta),
]
CUTS=[a for a,_ in SCENES]
END=WORDS[-1]['e']+1.4

def frame(t):
    idx=max(i for i,c in enumerate(CUTS) if c<=t+1e-6)
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{SCENES[idx][1](t)}'
    s+=caption(t)
    dc=t-CUTS[idx]
    if idx>0 and dc<0.16 and SCENES[idx][1] not in (S_napkin,S_win): s+=f'<rect width="{W}" height="{H}" fill="#fff" opacity="{1-dc/0.16:.2f}"/>'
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
        json.dump(sorted(POPS),open('pops.json','w')); print(len(POPS))
    elif sys.argv[1]=='cuts':
        print([round(c,2) for c in CUTS], END)
