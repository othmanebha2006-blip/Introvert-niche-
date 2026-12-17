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


# ================= EPISODE 6: JEALOUS GIRL =================
GY=0.28; GS=0.27
REEL[:]=['sofia','valentina','lily','nora','mia','zoe','kira']
G.CFG['nora']=dict(G.CFG['nora'],skin='#f9dcc8',sh='#eab89c',hair='#e2b36a',hl='#f6d79a',style='wavy',lip='#d45a72',iris='#3b7bc4',earring=True)
G.CFG['zoe']=dict(G.CFG['mia'],hair='#c8323c',hl='#f06a5a',topc='#e8455a',top2='#c23246',headphones=False,lip='#c62a3d',earring=True,iris='#3a7a4a',botc='#2b2d3d')
G.CFG['kira']=dict(G.CFG['mia'],hair='#9b6cff',hl='#cdb2ff',topc='#2b2d3d',top2='#1f2030',headphones=True,iris='#6a4ab0',botc='#3a3d52',lip='#d9707e')
G.CFG['barista']=dict(G.CFG['lily'],hair='#4a2c1c',hl='#7a5038',topc='#3f6e5a',top2='#2f5444',freckles=False,bottom='trousers',botc='#2b2d3d',iris='#5a3a22')
G.CFG['labp']=dict(G.CFG['sofia'],hair='#6b3f26',hl='#93603d',topc='#ffffff',top2='#e2e6f0',inner='#9fc6f0',earring=False,lip='#d9707e',iris='#4a6a3a')
G.CFG['mom']=dict(G.CFG['sofia'],hair='#5a4a4e',hl='#9a8a8e',topc='#d98aa0',top2='#c4728a',inner='#ffffff',lip='#c45a6a')
G.CFG['manq']=dict(G.CFG['nora'],skin='#eef0f4',sh='#d5d8e0',hair='#eef0f4',hl='#ffffff',topc='#ff8fb1',top2='#f06a96',botc='#ff8fb1',lip='#e8a0b0',iris='#c9ccd6',earring=False,shoec='#ff8fb1')
def zoe(t,**kw): return G.girl('zoe',t,blink=kw.pop('blink',blink(t,0.6)),**kw)
SUN=('<g><rect x="222" y="420" width="140" height="78" rx="30" fill="#1c1a22" stroke="#17121c" stroke-width="9"/>'
     '<rect x="416" y="420" width="140" height="78" rx="30" fill="#1c1a22" stroke="#17121c" stroke-width="9"/>'
     '<path d="M362 446 Q389 430 416 446" stroke="#17121c" stroke-width="10" fill="none"/>'
     '<path d="M240 440 L290 432 M434 440 L484 432" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".6"/></g>')
GOG=('<g><rect x="214" y="408" width="350" height="104" rx="44" fill="#bfe9ff" fill-opacity=".45" stroke="#2f8cff" stroke-width="12"/>'
     '<path d="M389 410 L389 510" stroke="#2f8cff" stroke-width="8"/><path d="M240 432 L300 424" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".8"/></g>')

# ---------------- SUSPECTS notebook ----------------
def ENT():
    return [(T('one',T('suspect number')),'#1','BARISTA ☕'),(T('four'),'#4','LAB PARTNER 🧪'),(T('nine'),'#9','"QUEEN" 👑'),
            (T('twelve'),'#12','MANNEQUIN 🧍‍♀️'),(T('thirteen'),'#13','HIM. NEVER LEAVING ♥')]
ENTRIES=ENT(); T_LIST=T('list',T('red hoodie')); T_SUS=T('suspects',T('called')); T_MOM=T('mom'); T_FAM=T('family'); T_CROSS=T('crosses out')
def write_text(x,y,txt,t,t0,size,col,dur=0.5,anchor='start',ital=True,cid='w'):
    if t<t0: return ''
    p=min(1,(t-t0)/dur)
    w=tw(txt,size)+20
    x0=x if anchor=='start' else x-w/2
    k=f'{cid}{int(t0*100)}'
    return (f'<clipPath id="{k}"><rect x="{x0-4}" y="{y-size-6}" width="{(w+8)*p:.1f}" height="{size*1.6}"/></clipPath>'
            f'<text clip-path="url(#{k})" x="{x}" y="{y}" font-family="Montserrat" font-weight="800" {"font-style=\"italic\"" if ital else ""} font-size="{size}" fill="{col}" text-anchor="{anchor}">{esc(txt)}</text>')
def notebook(x,y,t,sc=0.85,big=False):
    if t<T_LIST: return ''
    k=popk(t,T_LIST,0.28)
    w,h=(300,330) if big else (250,150)
    s=f'<g transform="translate({x:.1f} {y:.1f}) rotate(-2) scale({sc*k:.3f})">'
    s+=f'<rect x="{-w/2+5}" y="{-h/2+8}" width="{w}" height="{h}" rx="14" fill="#17121c" opacity=".35"/>'
    s+=f'<rect x="{-w/2-8}" y="{-h/2-6}" width="{w+16}" height="{h+12}" rx="16" fill="#c2304a" stroke="#17121c" stroke-width="4"/>'
    s+=f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="8" fill="#fffdf6"/>'
    for i in range(1,12 if big else 5):
        yy=-h/2+36+i*26
        if yy<h/2-6: s+=f'<path d="M{-w/2+8} {yy} L{w/2-8} {yy}" stroke="#cfe0f2" stroke-width="2"/>'
    s+=f'<path d="M{-w/2+30} {-h/2+4} L{-w/2+30} {h/2-4}" stroke="#ff9aa8" stroke-width="2"/>'
    for i in range(6 if big else 4):
        s+=f'<circle cx="{-w/2+12+i*(w-24)/((6 if big else 4)-1):.0f}" cy="{-h/2-6}" r="6" fill="#e9e6ee" stroke="#17121c" stroke-width="3"/>'
    # title
    ty=-h/2+30
    fam=t>=T_FAM
    if t>=T_SUS or big:
        tt=T_SUS if not big else -9
        s+=f'<g transform="translate(0 {ty}) scale({popk(t,tt,0.22) if not big else 1:.3f})"><text x="0" y="0" font-family="Montserrat" font-weight="900" font-size="{26 if big else 21}" fill="#c2304a" text-anchor="middle" letter-spacing="1">SUSPECTS 🔍</text></g>'
    else:
        s+=f'<text x="0" y="{ty}" font-family="Montserrat" font-weight="900" font-size="18" fill="#9aa0ad" text-anchor="middle">MY LIST ✏️</text>'
    if t>=T_CROSS+0.2:
        p=min(1,(t-T_CROSS-0.2)/0.4); ww=(110 if big else 88)
        s+=f'<path d="M{-ww} {ty-8} L{-ww+2*ww*p:.1f} {ty-8}" stroke="#17121c" stroke-width="5" stroke-linecap="round"/><path d="M{-ww} {ty-2} L{-ww+2*ww*p:.1f} {ty-14}" stroke="#17121c" stroke-width="4" stroke-linecap="round"/>'
    if fam:
        s+=f'<g transform="rotate(-6)">'+write_text(0,ty+30 if not big else ty+40,'FAMILY ♥',t,T_FAM,30 if big else 26,'#e8455a',0.6,'middle',True,'fm')+'</g>'
    # entries
    shown=[e for e in ENTRIES if t>=e[0]]
    rows=shown if big else shown[-3:]
    for i,(t0,num,txt) in enumerate(rows):
        yy=-h/2+(70 if big else 64)+i*(36 if big else 28)
        if fam and not big: continue
        if txt.startswith('"QUEEN"') and t>=T_MOM: txt='"QUEEN" = MOM ✓'
        col='#2f5ac8' if num=='#13' else '#2b2d3d'
        s+=f'<text x="{-w/2+38}" y="{yy}" font-family="Montserrat" font-weight="900" font-size="{18 if big else 15}" fill="#c2304a">{num}</text>'
        s+=write_text(-w/2+(86 if big else 76),yy,txt,t,t0,15 if big else 13,col,0.9 if num=='#13' else 0.45,cid='e')
        if num=='#9' and t>=T_MOM:
            s+=f'<path d="M{-w/2+80} {yy-5} L{-w/2+80+min(1,(t-T_MOM)/0.3)*70:.0f} {yy-5}" stroke="#e8455a" stroke-width="3"/>'
    # stamp number
    if shown and not fam:
        n=shown[-1][1]; t0=shown[-1][0]
        x0=(t-t0)/0.2; kk=1 if x0>=1 else 1.7-0.7*eout(x0)
        s+=f'<g transform="translate({w/2+4} {-h/2+8}) rotate(-12) scale({kk:.3f})"><circle r="24" fill="none" stroke="#e8455a" stroke-width="4"/><text y="7" font-family="Montserrat" font-weight="900" font-size="18" fill="#e8455a" text-anchor="middle">{n}</text></g>'
    if fam:
        for i in range(5):
            a=t*1.5+i*1.26; s+=heart(math.cos(a)*(w/2-10),math.sin(a)*(h/2-10),0.5,'#ff5d7a',0.8)
    return s+'</g>'

def mugshot(x,y,t,t0,num,label,sc=1,guilty=None):
    k=popk(t,t0,0.25)
    if k<=0: return ''
    s=f'<g transform="translate({x:.1f} {y:.1f}) rotate(4) scale({sc*k:.3f})">'
    s+=f'<rect x="-62" y="-22" width="124" height="44" rx="8" fill="#17121c"/><text x="0" y="-2" font-family="Montserrat" font-weight="900" font-size="13" fill="#ffe25d" text-anchor="middle">SUSPECT {num}</text>'
    s+=f'<text x="0" y="15" font-family="Montserrat" font-weight="800" font-size="11" fill="#fff" text-anchor="middle">{esc(label)}</text>'
    if guilty is not None and t>=guilty:
        x0=(t-guilty)/0.18; kk=1 if x0>=1 else 1.8-0.8*eout(x0)
        s+=f'<g transform="translate(0 40) rotate(-10) scale({kk:.3f})"><rect x="-56" y="-16" width="112" height="32" rx="6" fill="#fff" fill-opacity=".85" stroke="#e8455a" stroke-width="4"/><text y="8" font-family="Montserrat" font-weight="900" font-size="20" fill="#e8455a" text-anchor="middle">GUILTY</text></g>'
    return s+'</g>'

def cup(x,y,sc=1,heart_=True):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})"><path d="M-26 -34 L26 -34 L20 30 L-20 30 Z" fill="#fffaf2" stroke="#17121c" stroke-width="4" stroke-linejoin="round"/>'
    s+=f'<rect x="-30" y="-44" width="60" height="14" rx="5" fill="#6b4a3a" stroke="#17121c" stroke-width="4"/><rect x="-22" y="-14" width="44" height="22" fill="#d9a273"/>'
    if heart_: s+=heart(0,0,0.55,'#e8455a')
    s+=f'<path d="M-14 -26 L-12 20" stroke="#fff" stroke-width="5" opacity=".6"/>'
    for i in range(2): s+=f'<path d="M{-8+i*14} -50 q-6 -10 0 -20 q6 -10 0 -20" stroke="#fff" stroke-width="4" fill="none" opacity=".6"/>'
    return s+'</g>'
def phone_call(x,y,t,name,sub,col='#2f8cff',sc=1,avatar='?'):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.3f})">'
    s+=f'<rect x="-92" y="-170" width="184" height="340" rx="30" fill="#1c1a22" stroke="#17121c" stroke-width="5"/>'
    s+=lgd('ph',[(0,'#2a2f5a'),(1,'#5a3a7a')])+f'<rect x="-82" y="-158" width="164" height="316" rx="22" fill="url(#ph)"/>'
    s+=f'<circle cx="0" cy="-70" r="40" fill="#ffffff" opacity=".18"/><text x="0" y="-56" font-size="40" text-anchor="middle">{avatar}</text>'
    s+=f'<text x="0" y="10" font-family="Montserrat" font-weight="900" font-size="22" fill="#fff" text-anchor="middle">{esc(name)}</text>'
    s+=f'<text x="0" y="36" font-family="Montserrat" font-weight="700" font-size="13" fill="#cfd3e6" text-anchor="middle">{esc(sub)}</text>'
    pul=1+0.08*math.sin(t*10)
    s+=f'<g transform="translate(-40 110) scale({pul:.3f})"><circle r="22" fill="#e8455a"/><path d="M-10 4 Q0 -6 10 4" stroke="#fff" stroke-width="5" fill="none"/></g>'
    s+=f'<g transform="translate(40 110) scale({pul:.3f})"><circle r="22" fill="#3cc46a"/><path d="M-10 -2 Q0 8 10 -2" stroke="#fff" stroke-width="5" fill="none"/></g>'
    s+=f'<path d="M-70 -150 Q-20 -160 30 -152" stroke="#fff" stroke-width="5" opacity=".25" stroke-linecap="round"/>'
    return s+'</g>'
def lgd(id_,stops):
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in stops)+'</linearGradient>'
def baby(x,y,t,sc=1):
    b=1.5*math.sin(t*2.2)
    s=f'<g transform="translate({x:.1f} {y+b:.1f}) scale({sc})">'
    s+=f'<path d="M-70 10 Q-74 -40 -30 -46 L40 -46 Q80 -40 76 6 Q70 46 0 50 Q-66 46 -70 10 Z" fill="#fff1f6" stroke="#17121c" stroke-width="4"/>'
    s+=f'<path d="M-60 0 Q0 30 66 -4" stroke="#ffc2d6" stroke-width="6" fill="none"/>'
    s+=f'<circle cx="-34" cy="-40" r="28" fill="#f9dcc8" stroke="#17121c" stroke-width="4"/>'
    s+=f'<path d="M-58 -52 Q-50 -76 -30 -70 Q-26 -82 -12 -66 Q-18 -60 -30 -62 Q-46 -62 -58 -52 Z" fill="#c8323c" stroke="#17121c" stroke-width="3"/>'
    s+=f'<path d="M-44 -40 q4 -4 8 0 M-28 -40 q4 -4 8 0" stroke="#17121c" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M-38 -28 q4 3 8 0" stroke="#17121c" stroke-width="3" fill="none" stroke-linecap="round"/>'
    s+=f'<ellipse cx="-50" cy="-30" rx="6" ry="4" fill="#f19aa0" opacity=".7"/><ellipse cx="-16" cy="-30" rx="6" ry="4" fill="#f19aa0" opacity=".7"/>'
    return s+'</g>'
def soup(x,y,sc=1):
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})"><path d="M-36 -6 L36 -6 Q34 26 0 28 Q-34 26 -36 -6 Z" fill="#f6efe6" stroke="#17121c" stroke-width="4"/>'
            f'<ellipse cx="0" cy="-6" rx="36" ry="9" fill="#ffcf6a" stroke="#17121c" stroke-width="3"/><path d="M14 -10 L40 -40" stroke="#c9ccd6" stroke-width="6" stroke-linecap="round"/>'
            + ''.join(f'<path d="M{-14+i*14} -18 q-6 -10 0 -20 q6 -10 0 -20" stroke="#fff" stroke-width="3.5" fill="none" opacity=".7"/>' for i in range(3)) + '</g>')
def tear(x,y,t,t0,ph=0):
    p=((t-t0)*1.4+ph)%1
    return f'<path d="M{x} {y+p*34:.1f} q5 9 0 14 q-5 -5 0 -14 Z" fill="#8fd3ff" stroke="#17121c" stroke-width="2" opacity="{1-p:.2f}"/>'

# ---------------- scenes ----------------
def S_hook(t):
    tl=T('a',T('dating'))-0.06
    s=split_bg(t,hook_right(t))
    k=popk(t,0.03,0.3)
    if k>0:
        y=you(t,mouth='smile' if t<tl+0.4 else 'grin',armL='pocket',look=8)
        s+=f'<g transform="translate(144 {FEET}) scale({k:.3f}) translate(-144 {-FEET})">'+B.shadow(144,FEET,80)+place(y,144,FEET,GY)+'</g>'
    s+=reel_scene(t,T('dating')+0.1,tl,'zoe')
    s+=title(288,215,'WHAT IF?',t,0.12,70)
    s+=sticker(144,318,'YOU',t,0.2,'slate',26)
    s+=sticker(424,318,'JEALOUS GIRL 😤',t,T('jealous'),'red',24,rot=-3)
    return s

def S_profile(t):
    s=zoe_room(t)
    tn=T('her name'); th=T('red hair'); tho=T('red hoodie'); tl=T_LIST
    z=zoe(t,mouth_='smile' if t<tl else 'grin',happy=tn<t<T('zoe')+0.7,armR='wave' if tn-0.1<t<T('twenty-three')+0.4 else ('hold' if t>=tl else 'down'),
          itemR='planner' if t>=tl else None,look=0,brow=-3 if t>=T_SUS else 0)
    x=288 if t<tl-0.3 else 288-110*ease((t-(tl-0.3))/0.5)
    s+=B.shadow(x,FEET,95)+place(z,x,FEET,GS)
    if t<tl-0.3: s+=B.rays(x,560,'#ffffff',0.14,t)
    s+=sticker(x,190,'ZOE 🍒',t,T('zoe'),'slate',32,t1=th-0.05)
    s+=sticker(x,240,'23 YEARS OLD ✓',t,T('twenty-three'),'white',22,rot=-2,t1=th-0.05)
    s+=sticker(x+120,470,'RED HAIR 🔥',t,th,'red',18,rot=4,t1=tl-0.05)
    s+=sticker(x+120,660,'RED HOODIE ❤️',t,tho,'white',16,rot=-3,t1=tl-0.05)
    s+=notebook(400,300,t,0.9)
    if t>=T_SUS: s+=sticker(400,410,'🚨 DANGER',t,T_SUS+0.25,'yellow',16,rot=3)
    return s

def S_barista(t):
    s=cafe_bg2(t)
    t1=T('one',T('suspect number')); tb=T('barista'); th=T('heart',tb); tz=T('now zoe'); ts=T('same time')
    bar=G.girl('barista',t,blink=blink(t,0.8),mouth_='grin' if t>=th else 'smile',look=12,armR='hold' if tb<=t<tz else 'down')
    s+=place(bar,150,FEET-40,GS)
    s+=cafe_counter(t)
    y=you(t,mouth='smile' if t<th else 'grin',armL='down',armR='down',look=-12)
    yx=320 if t<ts else 300
    s+=B.shadow(yx,FEET,80)+place(y,yx,FEET,GY)
    if t>=th: s+=cup(yx-30,FEET-240,0.85)
    elif tb<=t: s+=cup(205,FEET-290,0.7,False)
    # zoe at table / in line
    if t<tz:
        z=zoe(t,sit=True,mouth_='flat',look=-12,brow=-5,armR='hold',itemR='coffee',over=SUN)
        s+=table_small(470,FEET)+place(z,470,FEET-14,GS)
    else:
        x,wk=walk_in(t,tz,0.7,620,440) if t<ts else (440,None)
        if t>=ts: x=440
        z=zoe(t,mouth_='smile',look=-12,walk=wk,over=SUN,armR='hold',itemR='coffee')
        s+=B.shadow(x,FEET,90)+place(z,x,FEET,GS)
    s+=notebook(288,250,t,0.8)
    s+=mugshot(150,560,t,t1+0.1,'#1','BARISTA ☕',0.9)
    s+=sticker(320,170,'❤️ ON YOUR COFFEE',t,th,'white',18,rot=-2,t1=tz-0.05)
    s+=sticker(288,170,'📅 EVERY. DAY.',t,T('every day'),'yellow',22,rot=2,t1=ts-0.05)
    s+=sticker(288,170,'⏰ SAME TIME AS YOU',t,ts,'red',20,rot=-2)
    return s

def S_lab(t):
    s=class_bg(t)
    t4=T('four'); tlp=T('lab partner'); tz=T('zoe joins'); ts=T('school')
    lp=G.girl('labp',t,blink=blink(t,1.1),mouth_='smile',look=10)
    y=you(t,mouth='smile' if t<tz else 'o' if t<ts else 'smile',armL='down',look=-10 if t<tz else 10)
    if t<tz:
        s+=place(lp,180,FEET-40,GS)+place(y,380,FEET-40,GY)
    else:
        p=ease((t-tz)/0.4)
        s+=place(lp,180-50*p,FEET-40,GS)+place(y,380+50*p,FEET-40,GY)
        z=zoe(t,mouth_='grin',look=10,over=GOG,armR='wave' if t<tz+1.0 else 'down')
        yy=FEET-40+(1-eout((t-tz)/0.35))*400
        s+=place(z,280,yy,GS)
    s+=lab_table(t)
    s+=notebook(288,250,t,0.8)
    s+=mugshot(130,590,t,t4+0.1,'#4','LAB PARTNER 🧪',0.85)
    s+=sticker(288,170,'🥽 SHE JOINED YOUR CLASS',t,tz,'yellow',20,rot=-2,t1=ts-0.05)
    s+=sticker(288,170,'🏫❌ NOT EVEN HER SCHOOL',t,ts,'red',20,rot=2)
    return s

def S_queen(t):
    t9=T('nine'); tq=T('queen'); tc=T('zoe calls'); tf=T('fight'); tm=T_MOM; tn=T('now they')
    s=living_bg(t)
    if t<tn:
        z=zoe(t,mouth_='flat' if t<tm else 'o',brow=-6 if tc<=t<tm else 10 if t>=tm else 0,look=12,armR='hold' if t>=tc else 'down',itemR='phone' if t>=tc else None)
        y=you(t,mouth='smile' if t<tc else ('o' if t<tm else 'grin'),armL='pocket',look=-12)
        s+=B.shadow(150,FEET,90)+place(z,150,FEET,GS)+B.shadow(450,FEET,80)+place(y,450,FEET,GY)
        if t>=tq:
            k=popk(t,tq,0.25)
            nm,sub,av=('Queen 👑','calling...' if t>=tc else 'mobile','?') if t<tm else ('Mom ❤️','calling...','👩')
            shake=4*math.sin(t*40) if tc<=t<tm else 0
            s+=f'<g transform="translate({shake:.1f} 0) translate(300 470) scale({k:.3f}) translate(-300 -470)">'+phone_call(300,470,t,nm,sub,sc=0.85,avatar=av)+'</g>'
        s+=sticker(150,330,'READY TO FIGHT 🥊',t,tf-0.2,'red',16,rot=-4,t1=tm-0.05)
        s+=sticker(300,300,"IT'S HIS MOM 😭",t,tm,'yellow',20,rot=3)
    else:
        z=zoe(t,sit=True,mouth_='talk' if talkamt(t,[(tn,T('sunday',tn,True)+0.6)]) is not None else 'grin',talk=env(t)*0.6,look=12,armR='hold',itemR='phone')
        m=G.girl('mom',t,blink=blink(t,1.3),sit=True,mouth_='grin',look=-12,armL='hold',itemL='phone')
        s+=couch(288,FEET)+place(z,180,FEET,GS)+place(m,400,FEET,GS)
        s+=sticker(288,300,'☕ EVERY SUNDAY',t,T('every sunday'),'pink',22,rot=-2)
        s+=sticker(288,350,'BESTIES NOW 💕',t,T('sunday')+0.3,'white',16,rot=2)
    s+=notebook(288,170 if t<tn else 190,t,0.72)
    return s

def S_manq(t):
    s=mall_bg(t)
    t12=T('twelve'); tm=T('mannequin'); ti=T('it was'); tsm=T('smiling')
    mq=G.girl('manq',t,blink=False,mouth_='smile',look=8,armR='hip',armL='down',tilt=0)
    s+=place(mq,400,FEET-60,GS)+mall_glass(t)
    y=you(t,mouth='smile',armL='pocket',look=12,walk=None)
    z=zoe(t,mouth_='talk' if talkamt(t,[(ti,T('you',ti,True))]) is not None else 'flat',talk=talkamt(t,[(ti,T('you',ti,True))]) or 0,brow=-7,look=14,armR='point' if t>=ti else 'hip',armL='hip')
    s+=B.shadow(110,FEET+40,80)+place(y,110,FEET+40,GY)+B.shadow(230,FEET+40,90)+place(z,230,FEET+40,GS)
    s+=notebook(288,170,t,0.72)
    s+=mugshot(410,292,t,t12+0.1,'#12','MANNEQUIN 🧍‍♀️',0.95,guilty=tsm)
    s+=bubble(250,350,'"It was smiling at you." 😤',t,ti,18,190,'down-left')
    return s

def S_friends(t):
    s=hang_bg(t)
    tl=T('your friends laugh'); tb=T('bro'); to=T('and okay'); tw=T('totally wrong')
    laugh=tl<=t<to+0.6
    s+=bean(90,FEET,'#6f8fd8',t,laugh)+bean(490,FEET,'#e8866a',t,laugh,flip=True)
    y=you(t,mouth='grin' if t<to else 'smile',armL='down',armR='down' if t<to else 'down',look=0)
    s+=B.shadow(288,FEET,80)+place(y,288,FEET,GY)
    if t>=to:
        p=eout((t-to)/0.5)
        z=zoe(t,mouth_='flat',brow=-6,look=-14,over=SUN,armR='hold',itemR='planner')
        s+=f'<clipPath id="wd"><rect x="400" y="150" width="140" height="440"/></clipPath><g clip-path="url(#wd)">'+place(z,600-110*p,FEET-110,GS)+'</g>'
    s+=bubble(110,520,"Bro, she's crazy. 😂",t,tb,20,180,'down-left')
    s+=sticker(288,170,'NOT TOTALLY WRONG 👀',t,tw,'yellow',20,rot=-2)
    return s

def S_sick(t):
    tsk=T('sick'); tt=T('text'); tsh=T('shows up'); tso=T('soup'); tb=T('three blankets'); ta=T('four a.m.'); tf=T('fever')
    s=bed_night(t,clock='4:00' if t>=ta else '11:48')
    y=C.you(t,blink=blink(t,1.9) or t>=ta+0.5,sit=True,mouth='flat' if t<tso else 'smile',armL='down',look=8)
    s+=place(y,380,FEET-60,GY)
    nb=1+(1 if t>=tb else 0)+(1 if t>=tb+0.35 else 0)
    s+=blankets(380,FEET-60,nb,t,tb)
    s+=f'<g transform="translate(386 {FEET-60-(1960-1110)*GY:.0f}) rotate(-14)"><rect x="0" y="-5" width="54" height="10" rx="5" fill="#fff" stroke="#17121c" stroke-width="3"/><circle cx="54" cy="0" r="6" fill="#e8455a" stroke="#17121c" stroke-width="2"/></g>'
    if t>=tsh:
        z=zoe(t,sit=True,mouth_='smile',look=10,armR='hold' if t>=tso else 'down',blink=blink(t,0.6))
        x=150
        s+=chair(x,FEET)+place(z,x,FEET,GS)
        if t>=tso: s+=soup(x+60,FEET-260,0.9)
    if tt<=t<tsh:
        k=popk(t,tt,0.2)
        s+=f'<g transform="translate(160 440) scale({k:.3f})"><rect x="-90" y="-28" width="180" height="56" rx="20" fill="#2f8cff"/><text x="0" y="8" font-family="Montserrat" font-weight="800" font-size="20" fill="#fff" text-anchor="middle">feel better 🙂</text></g>'
        s+=cross(160,440,190,60,t,T('better',tt)+0.1)
    s+=sticker(288,170,'🤒 SICK DAY',t,tsk,'white',20,rot=-2,t1=tb-0.05)
    s+=sticker(288,170,'🍲 + 3 BLANKETS',t,tb,'yellow',20,rot=2,t1=ta-0.05)
    s+=sticker(288,170,'⏰ 4 A.M. STILL AWAKE',t,ta,'pink',20,rot=-2)
    s+=sticker(450,560,'🌡️ 101°F',t,tf,'white',15,rot=4)
    return s

def S_why(t):
    tq=T('why are you'); td=T('she looks down'); te=T('everyone'); tj=T('i just')
    s=quiet_bg(t)
    yt=talkamt(t,[(tq,T('jealous',tq,True))]); zt=talkamt(t,[(te,T('left',te,True)),(tj,T('too',tj,True))])
    z=zoe(t,sit=True,mouth_='talk' if zt is not None else ('sad' if t>=td else 'smile'),talk=zt or 0,tired=t>=td,look=4 if t>=td else 12)
    y=C.you(t,blink=blink(t,1.9),sit=True,mouth='talk' if yt is not None else ('sad' if t>=te else 'smile'),talk=yt or 0,armL='down',look=-12)
    s+=couch(288,FEET)+place(z,190,FEET,GS)+place(y,390,FEET,GY)
    if t>=te: s+=tear(164,FEET-330,t,te)+tear(216,FEET-330,t,te,0.5)
    s+=bubble(400,400,'Why are you so jealous?',t,tq,20,200,'down-right',t1=te-0.05)
    s+=bubble(190,400,'Everyone I loved... left.',t,te,20,200,'down-left',t1=tj-0.05)
    s+=bubble(190,400,"I just don't want to lose you too.",t,tj,20,210,'down-left')
    s+=notebook(288,190,t,0.68)
    return s

def S_write(t):
    tt=T('so you take'); tw=T('you write'); ty=T('yours'); t13=T('thirteen'); tl=T('she laughs')
    s=quiet_bg(t,dim=0.25)
    if t<tl:
        s+=f'<rect width="{W}" height="{H}" fill="#120a20" opacity=".35"/>'
        s+=notebook(288,440,t,1.15,big=True)
        if t>=tw:
            px=150+min(1,(t-max(tw,t13))/0.9)*190 if t>=t13 else 150
            s+=f'<g transform="translate({px:.0f} {560+3*math.sin(t*20):.0f}) rotate(30)"><rect x="-6" y="-80" width="12" height="80" rx="3" fill="#2f5ac8" stroke="#17121c" stroke-width="3"/><path d="M-6 0 L0 14 L6 0 Z" fill="#f2d19a" stroke="#17121c" stroke-width="2"/></g>'
        s+=sticker(288,170,'✍️ ONE MORE NAME',t,tw,'white',20,rot=-2,t1=ty-0.05)
        s+=sticker(288,170,'🫵 YOURS',t,ty,'yellow',24,rot=2)
    else:
        z=zoe(t,sit=True,mouth_='grin',happy=True,look=12)
        y=C.you(t,blink=blink(t,1.9),sit=True,mouth='grin',armL='down',look=-12)
        s+=couch(288,FEET)+place(z,190,FEET,GS)+place(y,390,FEET,GY)
        s+=tear(164,FEET-330,t,tl)+tear(216,FEET-330,t,tl,0.5)
        s+=float_hearts(t,tl,200,560,5,140)
        s+=notebook(288,200,t,0.72)
        s+=sticker(288,330,'😂😭 LAUGHING + CRYING',t,tl+0.2,'pink',18,rot=-2)
    return s

def S_baby(t):
    tt=T('two years later'); tn=T('new suspect'); tsx=T('six pounds'); tr=T('red hair',tsx); tw=T('whole world'); tc=T_CROSS; tf=T_FAM
    s=hospital_bg(t)
    z=zoe(t,sit=True,mouth_='grin' if t>=tf else 'smile',happy=t>=tw,look=6,armR='hug',armL='hug')
    y=you(t,mouth='grin',armL='down',look=-10,blink=blink(t,1.9))
    s+=hosp_bed(250,FEET)+place(z,230,FEET-30,GS)
    s+=baby(250,FEET-85,t,1.0)
    s+=B.shadow(440,FEET,80)+place(y,440,FEET,GY)
    s+=sticker(288,170,'👶 TWO YEARS LATER',t,tt,'white',20,rot=-2,t1=tn-0.05)
    s+=mugshot(220,430,t,tn,'#14?','NEW SUSPECT 🍼',0.85)
    s+=sticker(84,500,'6 LBS',t,tsx,'yellow',16,rot=-4)
    s+=sticker(84,550,'RED HAIR 🔥',t,tr,'red',14,rot=3)
    if t>=tw: s+=float_hearts(t,tw,240,600,6,160)
    s+=notebook(288,250 if t<tc else 260,t,0.78 if t<tc else 0.92)
    if t>=tf:
        for i in range(10):
            a=i*0.628+t; r=150+20*math.sin(t*3+i)
            s+=sparkle(288+math.cos(a)*r,260+math.sin(a)*r*0.5,0.8,0.9)
    return s

def S_cta(t):
    tf=T('follow for more'); tw2=T('what if you were',tf); tr=T('a',T('dating',tf))
    s=split_bg(t,hook_right(t,'cta'))
    y=you(t,mouth='smile',armL='pocket',armR='point' if tf<=t<tw2 else 'down',look=8)
    s+=B.shadow(144,FEET,80)+place(y,144,FEET,GY)
    s+=reel_scene(t,T('dating',tf)+0.1,tr-0.06,'kira')
    s+=title(288,215,'FOLLOW FOR MORE',t,tf,44,'#ffffff',-3)
    s+=sticker(424,318,'GAMER GIRL 🎮',t,T('gamer'),'slate',24,rot=-3)
    return s

SCENES=[
 (0.0,S_hook),(T('her name is')-0.2,S_profile),(T('suspect number one')-0.2,S_barista),(T('suspect number four')-0.2,S_lab),
 (T('suspect number nine')-0.2,S_queen),(T('suspect number twelve')-0.2,S_manq),(T('your friends laugh')-0.2,S_friends),(T('but when you get')-0.2,S_sick),
 (T('one night you ask')-0.2,S_why),(T('so you take')-0.2,S_write),(T('two years later')-0.2,S_baby),(T('follow for more')-0.2,S_cta),
]
CUTS=[a for a,_ in SCENES]
END=WORDS[-1]['e']+1.4
