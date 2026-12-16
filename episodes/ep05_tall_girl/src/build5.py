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
            g+=B.shadow(cx,yy,70,0.2)+place(fig,cx,yy,GN if n=="nora" else GS)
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


# ================= EPISODE 5: TALL GIRL =================
GY=0.28; GS=0.27; GN=0.305
REEL[:]=['sofia','valentina','lily','nora','mia','zoe']
G.CFG['zoe']=dict(G.CFG['mia'],hair='#7a1f2e',hl='#b03a52',topc='#e8455a',top2='#c23246',headphones=False,lip='#c62a3d',earring=True,iris='#3a5a2a',botc='#2b2d3d')
G.CFG['nora']=dict(G.CFG['nora'],skin='#f9dcc8',sh='#eab89c',hair='#e2b36a',hl='#f6d79a',style='wavy',lip='#d45a72',iris='#3b7bc4',earring=True)
G.CFG['nora_w']=dict(G.CFG['nora'],topc='#ffffff',top2='#e6e2f0',botc='#ffffff',shoe='heel',shoec='#f4f4f4')
G.CFG['nora_j']=dict(G.CFG['nora'],topc='#2f6fd6',top2='#e8455a')
def nora(t,**kw):
    n=kw.pop('name','nora')
    return G.girl(n,t,blink=kw.pop('blink',blink(t,0.4)),**kw)
def sole(inner,h=46):
    return inner+(f'<rect x="200" y="1952" width="180" height="{h}" rx="14" fill="#ffffff" stroke="{OL}" stroke-width="9"/>'
                  f'<rect x="398" y="1952" width="182" height="{h}" rx="14" fill="#ffffff" stroke="{OL}" stroke-width="9"/>'
                  f'<path d="M214 {1975} L366 1975 M412 1975 L566 1975" stroke="#e8455a" stroke-width="8"/>')

# ---------------- HEIGHT GAP meter ----------------
def GK():
    return [(T('five',T('height gap')),5),(T('four',T('sneakers')),4),(T('minus'),-24),
            (T('three',T('one knee')),36),(T('zero'),0),(T('nine'),9)]
GKEYS=GK(); T_GAP=T('height gap'); T_STILL=T('still four')
def gap_val(t):
    if t<GKEYS[0][0]: return None
    v=GKEYS[0][1]
    for (tk,val_),(tp,pv) in zip(GKEYS[1:],GKEYS[:-1]):
        if t>=tk: v=pv+(val_-pv)*eout((t-tk)/0.6)
    return v
def meter(x,y,t,sc=0.85,suffix=''):
    if t<T_GAP: return ''
    k=popk(t,T_GAP,0.25)
    v=gap_val(t)
    pulse=1
    for tk in [a for a,_ in GKEYS]+[T_STILL]:
        if tk<=t<tk+0.6: pulse=1+0.14*math.sin((t-tk)/0.6*math.pi)
    wig=0
    tc=T('it changes')
    if tc-0.3<=t<tc+0.9: wig=6*math.sin((t-tc)*22)
    shown='?' if v is None else f'{int(round(v))}'
    unit='' if v is None else ' in'
    col='#7dff9a' if (v is not None and round(v)==0) else ('#ff7aa2' if (v is not None and v<0) else '#ffe25d')
    w=236; h=104
    s=f'<g transform="translate({x:.1f} {y:.1f}) rotate({wig:.1f}) scale({sc*k:.3f})">'
    s+=f'<rect x="{-w/2+4}" y="{-h/2+6}" width="{w}" height="{h}" rx="18" fill="{OL}" opacity=".85"/>'
    s+=f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="18" fill="#fffaf2" stroke="{OL}" stroke-width="5"/>'
    s+=f'<path d="M{-w/2+14} {-h/2+10} Q{-w/2+60} {-h/2+2} {-w/2+110} {-h/2+6}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    s+=f'<text x="0" y="{-h/2+24}" font-family="Montserrat" font-weight="900" font-size="15" fill="{OL}" text-anchor="middle" letter-spacing="1">📏 HEIGHT GAP</text>'
    # tape strip with ticks that slide with value
    off=((v or 0)*9)%18
    s+=f'<clipPath id="tp"><rect x="-100" y="-20" width="200" height="22" rx="4"/></clipPath>'
    s+=f'<rect x="-100" y="-20" width="200" height="22" rx="4" fill="#f2c230" stroke="{OL}" stroke-width="4"/><g clip-path="url(#tp)">'
    for i in range(-2,14):
        xx=-100+i*18-off
        s+=f'<path d="M{xx:.1f} -20 l0 {10 if i%2 else 14}" stroke="{OL}" stroke-width="2.5"/>'
    s+='</g>'
    s+=f'<rect x="-84" y="6" width="168" height="40" rx="10" fill="#2b2d3d" stroke="{OL}" stroke-width="4"/>'
    s+=(f'<g transform="translate(0 38) scale({pulse:.3f})"><text x="0" y="0" font-family="Montserrat" font-weight="900" font-size="30" '
        f'fill="{col}" text-anchor="middle">{shown}{unit}{suffix}</text></g>')
    return s+'</g>'

# ---------------- backgrounds / props ----------------
def lineup_bg(t):
    s=B.rect('#e9edf5')
    for i in range(9):
        y=330+i*60
        s+=f'<rect x="0" y="{y}" width="{W}" height="4" fill="#9aa3b8"/>'
        s+=f'<rect x="268" y="{y-14}" width="40" height="18" rx="4" fill="#e9edf5"/><text x="288" y="{y}" font-family="Montserrat" font-weight="800" font-size="13" fill="#7d869c" text-anchor="middle">{["6\'6","6\'3","6\'0","5\'9","5\'6","5\'3","5\'0","4\'9","4\'6"][i]}</text>'
    s+=B.floor(860,'#c9cfdb')
    return s
def date_bg(t):
    s=sky('#ffb38a','#ffe2b8')+f'<circle cx="430" cy="300" r="70" fill="#fff0c2" opacity=".9"/>'
    s+=f'<rect x="0" y="420" width="{W}" height="300" fill="#7a5a8a"/>'
    for i in range(6): s+=f'<rect x="{20+i*95}" y="460" width="60" height="80" rx="6" fill="#ffd86b" opacity=".75" stroke="{OL}" stroke-width="4"/>'
    s+=f'<path d="M60 600 L516 600 L496 640 L80 640 Z" fill="#e8455a" stroke="{OL}" stroke-width="5"/>'
    for i in range(8): s+=f'<path d="M{80+i*58} 600 L{80+i*58} 640" stroke="#fff" stroke-width="10" opacity=".6"/>'
    s+=B.string_lights(t,560)
    s+=B.floor(720,'#d8c8b8')
    return s
def concert_bg(t):
    s=B.rect('#120f24')
    s+=f'<rect x="40" y="380" width="496" height="40" fill="#2b2d3d" stroke="{OL}" stroke-width="5"/>'
    for i,c in enumerate(('#ff5d7a','#5db8ff','#ffe25d','#9a7dff')):
        a=25*math.sin(t*1.7+i*1.3); x=80+i*140
        s+=f'<g transform="rotate({a:.1f} {x} 60)"><path d="M{x} 60 L{x-90} 900 L{x+90} 900 Z" fill="{c}" opacity=".16"/></g><circle cx="{x}" cy="60" r="14" fill="{c}"/>'
    s+=f'<rect x="110" y="200" width="356" height="170" rx="10" fill="#1d1a36" stroke="{OL}" stroke-width="5"/>'
    s+=f'<text x="288" y="300" font-family="Montserrat" font-weight="900" font-size="48" fill="#ff5d7a" text-anchor="middle" opacity="{0.7+0.3*math.sin(t*6):.2f}">LIVE ♪</text>'
    s+=B.floor(700,'#1a1730')
    return s
def crowd(t,y=760,skip=None):
    s=''
    for i in range(9):
        x=i*70-10; b=6*abs(math.sin(t*5+i))
        if skip and abs(x-skip)<70: continue
        c=['#3a3560','#463f70','#2f2b52'][i%3]
        s+=f'<g transform="translate({x} {y-b:.1f})"><path d="M-40 120 L-40 30 Q-40 -10 0 -10 Q40 -10 40 30 L40 120 Z" fill="{c}" stroke="{OL}" stroke-width="4"/><circle cx="0" cy="-36" r="30" fill="{c}" stroke="{OL}" stroke-width="4"/>'
        if i%2: s+=f'<path d="M30 10 L58 -60" stroke="{c}" stroke-width="16" stroke-linecap="round"/><circle cx="58" cy="-64" r="10" fill="{c}" stroke="{OL}" stroke-width="3"/>'
        s+='</g>'
    return s
def curb(x,w=150):
    return f'<rect x="{x-w/2}" y="{FEET-34}" width="{w}" height="36" rx="4" fill="#b9b3a8" stroke="{OL}" stroke-width="5"/><path d="M{x-w/2+8} {FEET-26} L{x+w/2-8} {FEET-26}" stroke="#fff" stroke-opacity=".5" stroke-width="5"/>'
def cam_frame(t,flashes):
    s=''
    for (x,y,dx,dy) in ((40,130,1,1),(536,130,-1,1),(40,700,1,-1),(536,700,-1,-1)):
        s+=f'<path d="M{x} {y+30*dy} L{x} {y} L{x+30*dx} {y}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    on=int(t*2)%2==0
    s+=f'<circle cx="250" cy="152" r="7" fill="#ff3b3b" opacity="{1 if on else .3}"/><text x="264" y="158" font-family="Montserrat" font-weight="900" font-size="18" fill="#fff">PHOTO</text>'
    for f in flashes:
        if f<=t<f+0.22: s+=f'<rect width="{W}" height="{H}" fill="#fff" opacity="{0.85*(1-(t-f)/0.22):.2f}"/>'
    return s
def party_bg(t):
    s=B.rect('#2a1f4a')+f'<rect y="0" width="{W}" height="700" fill="#33275c"/>'
    for i in range(10):
        x=(i*97+t*30)%W; y=120+(i*53)%380; c=['#ff5d7a','#5db8ff','#ffe25d','#7dff9a'][i%4]
        s+=f'<circle cx="{x:.0f}" cy="{y}" r="{18+6*math.sin(t*4+i):.0f}" fill="{c}" opacity=".18"/>'
    s+=B.string_lights(t,140)
    s+=f'<circle cx="288" cy="250" r="46" fill="#cfd3dc" stroke="{OL}" stroke-width="5"/>'
    for i in range(6): s+=f'<path d="M{250+i*15} 214 L{250+i*15} 286" stroke="#fff" stroke-opacity=".5" stroke-width="3"/>'
    s+=f'<path d="M288 150 L288 204" stroke="{OL}" stroke-width="4"/>'
    s+=B.floor(700,'#3f3270')
    return s
def heel(x,y,sc=1,col='#e8455a'):
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})"><path d="M-40 0 Q-46 -36 -20 -40 Q10 -20 40 -8 L40 0 Z" fill="{col}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-38 0 L-34 30 L-26 30 L-28 0" fill="{col}" stroke="{OL}" stroke-width="4"/><path d="M-30 -30 Q-10 -24 14 -14" stroke="#fff" stroke-opacity=".6" stroke-width="5" fill="none" stroke-linecap="round"/></g>')
def sneaker_icon(x,y,sc=1,col='#ffffff'):
    return (f'<g transform="translate({x} {y}) scale({sc})"><path d="M-44 0 L-44 -26 Q-20 -30 0 -18 Q30 -14 44 -6 L44 0 Z" fill="{col}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
            f'<rect x="-46" y="-2" width="92" height="10" rx="4" fill="#e8455a" stroke="{OL}" stroke-width="4"/></g>')
def closet_bg(t):
    s=B.rect('#f3e6f0')+f'<rect x="60" y="150" width="456" height="560" rx="12" fill="#e7cbb0" stroke="{OL}" stroke-width="6"/>'
    s+=f'<rect x="76" y="166" width="424" height="528" fill="#f8efe4"/>'
    for r,y in enumerate((300,430,560)):
        s+=f'<rect x="76" y="{y}" width="424" height="14" fill="#c9a27c" stroke="{OL}" stroke-width="4"/>'
        for i in range(4):
            cc=['#ffffff','#2f6fd6','#e8455a','#2b2d3d'][(i+r)%4]
            s+=sneaker_icon(130+i*104,y-4,0.85,cc)
    s+=f'<path d="M76 210 L500 210" stroke="#8a7a6a" stroke-width="6"/>'
    for i in range(6): s+=f'<path d="M{110+i*66} 210 l-30 70 l60 0 Z" fill="{["#2f6fd6","#ffffff","#e8455a"][i%3]}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
    s+=B.floor(710,'#d9c3d6')
    return s
def beach_bg(t):
    s=sky('#ff8a6a','#ffd29a')
    s+=f'<circle cx="288" cy="520" r="110" fill="#fff0a8" opacity=".95"/><circle cx="288" cy="520" r="200" fill="#fff0a8" opacity=".2"/>'
    s+=f'<rect x="0" y="520" width="{W}" height="200" fill="#4e7ec4"/>'
    for i in range(6):
        y=540+i*28; ph=t*40+i*50
        s+=f'<path d="M{200-i*10} {y} L{376+i*10} {y}" stroke="#ffe7a0" stroke-width="{6-i*0.7:.1f}" opacity=".7"/>'
        s+=f'<path d="M{(ph%700)-100:.0f} {y+10} q30 -8 60 0" stroke="#fff" stroke-width="3" fill="none" opacity=".4"/>'
    s+=f'<path d="M0 700 Q288 680 576 700 L576 1024 L0 1024 Z" fill="#f2d19a"/>'
    s+=f'<path d="M0 700 Q288 680 576 700" stroke="#fff" stroke-width="8" fill="none" opacity=".7"/>'
    for x,y in ((60,820),(500,960),(140,980),(460,780)): s+=f'<ellipse cx="{x}" cy="{y}" rx="6" ry="3" fill="#d9b27a"/>'
    return s
def ring_box(x,y,t,t_open,sc=1):
    o=ease((t-t_open)/0.35) if t>=t_open else 0
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})">'
    s+=f'<rect x="-30" y="-8" width="60" height="34" rx="6" fill="#c2304a" stroke="{OL}" stroke-width="5"/>'
    if o>0:
        s+=f'<rect x="-28" y="-6" width="56" height="18" rx="4" fill="#fff0f4"/>'
        s+=f'<circle cx="-8" cy="-4" r="10" fill="none" stroke="#f2c230" stroke-width="5"/><path d="M-8 -18 l-6 -8 l6 -6 l6 6 Z" fill="#bfe9ff" stroke="{OL}" stroke-width="2.5"/>'
        s+=heel(14,4,0.32,'#ff5d7a')
        s+=f'<g transform="translate(0 -8) scale(1 {1-1.8*o:.3f})"><rect x="-30" y="-24" width="60" height="18" rx="6" fill="#d84a63" stroke="{OL}" stroke-width="5"/></g>'
        for i in range(6):
            a=i*1.047+t*2; r=44+6*math.sin(t*5+i)
            s+=sparkle(math.cos(a)*r,-10+math.sin(a)*r*0.7,0.5,0.9*o)
    else:
        s+=f'<rect x="-30" y="-26" width="60" height="20" rx="6" fill="#d84a63" stroke="{OL}" stroke-width="5"/>'
    return s+'</g>'
def wedding_bg(t):
    s=sky('#bfe6ff','#f2fbff')+B.cloud(120,180,0.5)+B.cloud(460,230,0.4)
    s+=f'<rect x="0" y="560" width="{W}" height="464" fill="#9fd67f"/>'
    s+=f'<path d="M110 860 L110 400 Q288 200 466 400 L466 860" fill="none" stroke="#ffffff" stroke-width="26"/><path d="M110 860 L110 400 Q288 200 466 400 L466 860" fill="none" stroke="{OL}" stroke-width="4" opacity=".4"/>'
    for i in range(16):
        a=math.pi*(i/15); x=288-178*math.cos(a); y=400-150*math.sin(a)
        s+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16" fill="{["#ff9ab8","#ffffff","#ffd1e0"][i%3]}" stroke="{OL}" stroke-width="3"/>'
    for i in range(10):
        p=((t*0.25+i*0.1)%1); x=(i*61+40*math.sin(t+i))%W; y=120+p*780
        s+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="6" ry="4" fill="#ffb3c8" opacity=".85" transform="rotate({(t*90+i*40)%360:.0f} {x:.0f} {y:.0f})"/>'
    s+=f'<rect x="0" y="860" width="{W}" height="164" fill="#86c46a"/>'
    return s

# ---------------- scenes ----------------
def S_hook(t):
    tl=T('a',T('dating'))-0.06
    s=split_bg(t,B.gingham('#e3f0ff','#cfe2ff'))
    k=popk(t,0.03,0.3)
    if k>0:
        y=you(t,mouth='smile' if t<tl+0.4 else 'grin',armL='pocket',look=8)
        s+=f'<g transform="translate(144 {FEET}) scale({k:.3f}) translate(-144 {-FEET})">'+B.shadow(144,FEET,80)+place(y,144,FEET,GY)+'</g>'
    s+=reel_scene(t,T('dating')+0.1,tl,'nora')
    s+=title(288,215,'WHAT IF?',t,0.12,70)
    s+=sticker(144,318,'YOU',t,0.2,'slate',26)
    s+=sticker(424,318,'TALL GIRL 📏',t,T('taller'),'yellow',26,rot=-3)
    return s

def S_profile(t):
    s=lineup_bg(t)
    tn=T('her name'); tv=T('volleyball'); ty=T('you?',T('player')); tg=T_GAP
    n=nora(t,name='nora_j',mouth_='smile',happy=tn<t<T('nora')+0.7,armR='wave' if tn-0.1<t<T('six')+0.2 else 'down',look=-6)
    s+=B.shadow(400,FEET,95)+place(n,400,FEET,GN)
    if t>=ty-0.1:
        x,wk=walk_in(t,ty-0.15,0.6,-120,175)
        y=you(t,mouth='smile',armL='down' if wk is not None else 'pocket',walk=wk,look=10)
        s+=B.shadow(x,FEET,80)+place(y,x,FEET,GY)
    s+=sticker(400,215,'NORA 🏐',t,T('nora'),'slate',30,t1=tg-0.05)
    s+=sticker(470,300,"6'1\"",t,T('six'),'yellow',24,rot=4)
    s+=sticker(400,640,'VOLLEYBALL 🏐',t,tv,'white',16,rot=-3,t1=tg-0.05)
    s+=sticker(120,350,"5'8\"",t,T('five',ty),'white',24,rot=-4)
    if t>=tg:
        p=ease((t-tg)/0.4)
        y1=FEET-1810*GN; y2=FEET-1810*GY
        s+=f'<g opacity="{p:.2f}"><path d="M260 {y1:.0f} L330 {y1:.0f} M260 {y2:.0f} L300 {y2:.0f}" stroke="#e8455a" stroke-width="5" stroke-dasharray="8 6"/>'
        s+=f'<path d="M280 {y1:.0f} L280 {y2:.0f}" stroke="#e8455a" stroke-width="6" marker-end=""/><path d="M272 {y1+10:.0f} L280 {y1:.0f} L288 {y1+10:.0f} M272 {y2-10:.0f} L280 {y2:.0f} L288 {y2-10:.0f}" fill="none" stroke="#e8455a" stroke-width="5"/></g>'
    s+=meter(288,240,t,0.85)
    s+=sticker(288,160,'📈 IT CHANGES DAILY',t,T('every',T('inches')),'pink',18,rot=-2)
    return s

def S_shoes(t):
    s=date_bg(t)
    tfl=T('flat shoes'); ts=T('thickest sneakers'); tw=T('you wear')
    rise=ease((t-ts)/0.35)*14 if t>=ts else 0
    n=nora(t,mouth_='smile',look=-10)
    y=you(t,mouth='grin' if t>=ts else 'smile',armL='pocket',look=10)
    if t>=ts: y=sole(y)
    s+=B.shadow(380,FEET,95)+place(n,380,FEET,GN)+B.shadow(190,FEET,80)+place(y,190,FEET-rise,GY)
    s+=sticker(288,165,'FIRST DATE 🍝',t,T('first date'),'yellow',24,rot=-2)
    s+=sticker(380,958,'FLATS 🥿',t,tfl,'white',14,rot=3)
    s+=sticker(190,958,'THICKEST SNEAKERS 👟',t,ts,'white',14,rot=-3)
    s+=meter(288,250,t,0.8)
    return s

def S_kiss(t):
    s=door_bg(t)
    tg=T('you go in'); tc=T('chin'); tk=T('kiss',T('and',tg))
    lean=ease((t-tg)/0.8) if t>=tg else 0
    hop=-26*math.sin(min(1,max(0,(t-tk)/0.5))*math.pi) if t>=tk else 0
    n=nora(t,mouth_='grin' if t>=tc+0.3 else 'smile',look=-12,happy=t>=tc+0.3)
    y=you(t,mouth='o' if tk<=t<tc+0.4 else ('grin' if t>=tc+0.4 else 'smile'),armL='down',look=12,blink=(tk<=t<tk+0.5) or blink(t,1.9))
    xn=380; xy=200+lean*80
    s+=B.shadow(xn,FEET,95)+place(n,xn,FEET,GN)+B.shadow(xy,FEET,80)+place(y,xy,FEET+hop,GY)
    if t>=tc:
        k=popk(t,tc,0.2); cy=FEET-(1960-640)*GN
        s+=f'<g transform="translate({xn} {cy:.0f}) scale({k:.3f})"><text x="0" y="8" font-size="26" text-anchor="middle">💋</text></g>'
    s+=sticker(288,165,'FIRST KISS 💕',t,T('first kiss'),'pink',24,rot=-2,t1=tc-0.05)
    s+=sticker(288,165,'...THE CHIN 😭',t,tc,'yellow',26,rot=2)
    s+=meter(288,255,t,0.8)
    return s

def S_concert(t):
    s=concert_bg(t)
    tl=T('lifts you'); tcs=T("can't see")
    up=ease((t-(tl+0.15))/0.6) if t>=tl+0.15 else 0
    nx=380
    s+=crowd(t,700,skip=None)
    yy=FEET-up*300
    y=you(t,mouth='grin' if up>0.5 else ('sad' if t>=tcs else 'smile'),armL='up' if up>0.8 else 'down',armR='up' if up>0.8 else 'down',look=-6 if up<0.5 else 0)
    yx=200+(nx-200)*up
    s+=place(y,yx,yy,GY)
    n=nora(t,mouth_='grin',look=-8 if up<0.5 else 0,armL='up' if up>0.9 else 'down')
    s+=B.shadow(nx,FEET,95)+place(n,nx,FEET,GN)
    s+=crowd(t,900,skip=None)
    s+=sticker(288,150,"CAN'T SEE A THING 😩",t,tcs,'white',20,rot=-2,t1=tl-0.05)
    s+=sticker(288,150,'SHOULDER RIDE 🙌',t,tl+0.3,'yellow',22,rot=2)
    s+=meter(130,330,t,0.72)
    return s

def S_curb(t):
    s=street_day(t)
    fl=[T('every',T('curb')),T('single'),T('time',T('single'))]
    tp=T('in every photo')
    k=sum(1 for f in fl if t>=f)
    pos=[(190,380),(170,400),(390,200),(210,400)][k]
    yx,nx=pos
    poses=[('down','down'),('wave','down'),('point','hip'),('up','wave')][k]
    s+=curb(yx)
    n=nora(t,mouth_=['smile','grin','smile','grin'][k],look=-10 if nx>yx else 10,armR=poses[1],happy=(k==3))
    y=you(t,mouth=['smile','grin','smile','grin'][k],armL='pocket' if poses[0]=='down' else 'down',armR=poses[0],look=10 if nx>yx else -10)
    s+=B.shadow(nx,FEET,95)+place(n,nx,FEET,GN)+place(y,yx,FEET-34,GY)
    s+=cam_frame(t,fl)
    s+=sticker(288,200,'ON THE CURB. AGAIN. 📸',t,T('curb'),'white',20,rot=-2,t1=fl[0]-0.05)
    for i,(f,txt) in enumerate(zip(fl,('EVERY.','SINGLE.','TIME.'))):
        s+=sticker(288,200+i*40,txt,t,f+0.12,'yellow',24,rot=[-3,2,-2][i])
    return s

def S_party(t):
    s=party_bg(t)
    tl=T('laughs',T('party')); tb=T('bro'); tn=T('nora',T('bro')); ty=T('yeah'); tbig=T('biggest',ty)
    laugh=tb-0.2<=t<tn+0.3
    s+=bean(90,FEET,'#5c86c8',t,laugh)
    hug=t>=tn+0.1
    y=you(t,mouth='sad' if tb<=t<tn else ('grin' if t>=ty else 'smile'),armL='down',look=-10 if t<tn else 12)
    n=nora(t,mouth_='talk' if talkamt(t,[(ty,T('room',ty,True))]) is not None else 'smile',talk=talkamt(t,[(ty,T('room',ty,True))]) or 0,
           look=-14 if t<tn else -6,armL='hug' if hug else 'down')
    xy=300; xn=420 if not hug else 400
    s+=B.shadow(xy,FEET,80)+place(y,xy,FEET,GY)+B.shadow(xn,FEET,95)+place(n,xn,FEET,GN)
    s+=bubble(110,560,"Bro, she's taller than you. 😂",t,tb,20,190,'down-left',t1=ty-0.05)
    s+=bubble(380,300,"He's still the biggest man in this room.",t,ty+0.15,20,240,'down-right')
    s+=sticker(288,165,'💪 BIGGEST MAN IN THE ROOM',t,tbig,'yellow',20,rot=-2)
    return s

def S_heels(t):
    s=closet_bg(t)
    th=T('heels',T('never worn')); to=T('not once'); tb=T('because')
    n=nora(t,mouth_='smile' if t<tb else 'flat',look=10,armR='down',tired=False)
    s+=B.shadow(150,FEET,90)+place(n,150,FEET,GN)
    s+=f'<rect x="330" y="640" width="200" height="90" rx="12" fill="#fff" stroke="{OL}" stroke-width="5"/>'
    if t>=th-0.3: s+=heel(430,690,1.1*popk(t,th-0.3,0.25))
    s+=cross(430,688,130,70,t,to)
    s+=sticker(430,600,'NEVER WORN 👠',t,th,'white',18,rot=3)
    s+=sticker(288,165,'NOT ONCE.',t,to,'red',24,rot=-2,t1=tb-0.05)
    s+=bubble(250,330,"He'd hate it...",t,tb+0.3,20,180,'down-left',think=True)
    return s

def S_beach(t):
    tk=T('one knee'); to=T('open the box'); tnote=T('the note'); tcry=T('starts crying'); tkn=T('knees'); tz=T('zero'); tw=T('she whispers'); td=T('down here')
    s=beach_bg(t)
    kneel=t>=tk-0.1
    nk=t>=tkn-0.1
    cry=t>=tcry
    n=G.girl('nora',t,blink=blink(t,0.4),sit=nk,mouth_='talk' if talkamt(t,[(td,T('height',td,True))]) is not None else ('o' if T('box')<=t<tcry else ('grin' if t>=tz else 'smile')),
             talk=talkamt(t,[(td,T('height',td,True))]) or 0,look=-12,happy=cry and t<tz+1.2,armR='hold' if to<=t<tkn else 'down')
    y=C.you(t,blink=blink(t,1.9),sit=kneel,mouth='grin' if t>=tz else 'smile',armR='down',armL='down',look=12)
    xy=200; xn=390
    s+=B.shadow(xy,FEET,80)+place(y,xy,FEET,GY)+B.shadow(xn,FEET,95)+place(n,xn,FEET,GN)
    if kneel and t<tkn+0.5:
        s+=ring_box(xy+70,FEET-230,t,to,1.0)
    if cry:
        for hx in (xn-40,xn+40):
            p=((t-tcry)*1.5)%1; hy=(FEET-(1960-500)*(GN if not nk else GN))-(0 if not nk else -150)
            s+=f'<path d="M{hx} {hy+p*30:.1f} q4 8 0 12 q-4 -4 0 -12 Z" fill="#8fd3ff" stroke="{OL}" stroke-width="2" opacity="{1-p:.2f}"/>' if t<tz+1 else ''
    if t>=tz: s+=float_hearts(t,tz,288,560,7,240)
    s+=sticker(288,150,'💍 ONE KNEE',t,tk,'white',20,rot=-2,t1=to-0.05)
    s+=card_ui(288,292,t,tnote,['Be as tall as','you want. I\'ll always','look up to you. ♥'],'note',0.75,-3) if tnote<=t<tkn-0.1 else ''
    s+=sticker(288,150,'SHE KNEELS TOO 🥹',t,tkn,'pink',20,rot=2,t1=tw-0.05)
    s+=bubble(380,420,"Down here... we're the same height.",t,td,20,230,'down-right')
    if not (tnote<=t<tkn-0.1): s+=meter(288,260,t,0.8,' 😳' if T('three',tk)<=t<tz else (' ♥' if t>=tz else ''))
    return s

def S_wedding(t):
    s=wedding_bg(t)
    tw=T('wedding'); th=T('heels',tw); tb=T('best photo')
    n=nora(t,name='nora_w',mouth_='grin',look=-10,happy=t>=tb)
    y=you(t,mouth='grin',armL='down',look=12,blink=blink(t,1.9) or (t>=tb and t<tb+0.3))
    rise=ease((t-th)/0.4)*12 if t>=th else 0
    hy=FEET-rise-1800*GN
    s+=f'<path d="M{380-70} {hy+30:.0f} Q380 {hy-30:.0f} {380+70} {hy+30:.0f} L{380+96} {hy+250:.0f} Q380 {hy+280:.0f} {380-96} {hy+250:.0f} Z" fill="#ffffff" opacity=".8" stroke="#fff" stroke-width="3"/>'
    s+=B.shadow(380,FEET,95)+place(n,380,FEET-rise,GN)+B.shadow(200,FEET,80)+place(y,200,FEET,GY)
    for i in range(7): s+=f'<circle cx="{380-54+i*18}" cy="{hy+24-10*math.sin(i/6*math.pi):.0f}" r="8" fill="{["#ff9ab8","#ffffff","#ffd1e0"][i%3]}" stroke="{OL}" stroke-width="2.5"/>'
    bx,by=380-60,FEET-rise-(1960-1150)*GN
    s+=f'<g transform="translate({bx} {by:.0f})"><path d="M-8 0 L0 40 L8 0" fill="#5fae5a" stroke="{OL}" stroke-width="3"/>'+''.join(f'<circle cx="{dx}" cy="{dy}" r="10" fill="{c}" stroke="{OL}" stroke-width="3"/>' for dx,dy,c in ((-12,-6,'#ff9ab8'),(12,-6,'#ffffff'),(0,-18,'#ffd1e0'),(0,4,'#ff5d7a')))+'</g>'
    s+=sticker(380,958,'FINALLY 👠',t,th,'white',14,rot=3)
    if t>=tb:
        f=(t-tb)
        if f<0.25: s+=f'<rect width="{W}" height="{H}" fill="#fff" opacity="{0.9*(1-f/0.25):.2f}"/>'
        s+=sticker(288,150,'BEST PHOTO EVER 📸',t,tb+0.1,'yellow',22,rot=-2)
    s+=meter(288,250,t,0.8,' ♥')
    s+=sticker(288,150,'💒 THE WEDDING',t,tw,'white',20,rot=2,t1=tb-0.05)
    return s

def S_cta(t):
    tf=T('follow for more'); tw2=T('what if you were',tf); tr=T('a',T('dating',tf))
    s=split_bg(t,B.gingham('#ffe6e6','#ffd0d0'))
    y=you(t,mouth='smile',armL='pocket',armR='point' if tf<=t<tw2 else 'down',look=8)
    s+=B.shadow(144,FEET,80)+place(y,144,FEET,GY)
    s+=reel_scene(t,T('dating',tf)+0.1,tr-0.06,'zoe')
    s+=title(288,215,'FOLLOW FOR MORE',t,tf,44,'#ffffff',-3)
    s+=sticker(424,318,'JEALOUS GIRL 😤',t,T('jealous'),'red',24,rot=-3)
    return s

SCENES=[
 (0.0,S_hook),(T('her name is')-0.2,S_profile),(T('first date')-0.2,S_shoes),(T('you go in')-0.2,S_kiss),
 (T('at a concert')-0.2,S_concert),(T('in every photo')-0.2,S_curb),(T('then a guy')-0.2,S_party),(T("but there's one")-0.2,S_heels),
 (T('so one night')-0.2,S_beach),(T('at the wedding')-0.2,S_wedding),(T('follow for more')-0.2,S_cta),
]
CUTS=[a for a,_ in SCENES]
END=WORDS[-1]['e']+1.4
FLASHLESS=()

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
    elif sys.argv[1]=='pops':
        i=0
        while i/20<END: frame(i/20); i+=1
        json.dump(sorted(POPS),open('pops.json','w')); print(len(POPS))
    elif sys.argv[1]=='cuts':
        print([round(c,2) for c in CUTS], END)
