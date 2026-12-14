import math
from ui import OL
W,H=576,1024
def rect(c): return f'<rect width="{W}" height="{H}" fill="{c}"/>'
def diag(c1,c2,w=46,off=0):
    s=rect(c1)+'<g transform="rotate(-35 288 512)">'
    for i in range(-30,30):
        s+=f'<rect x="{i*w*2+off%(2*w):.1f}" y="-600" width="{w}" height="2300" fill="{c2}"/>'
    return s+'</g>'
def gingham(c0='#fbe3ea',c1='#f6c9d6',sz=48):
    s=rect(c0)
    for i in range(0,W,sz*2): s+=f'<rect x="{i}" y="0" width="{sz}" height="{H}" fill="{c1}" opacity=".55"/>'
    for j in range(0,H,sz*2): s+=f'<rect x="0" y="{j}" width="{W}" height="{sz}" fill="{c1}" opacity=".55"/>'
    return s
def polka(c0='#ffd9e4',c1='#ffc2d4',t=0,r=9,sp=56):
    s=rect(c0)
    o=(t*12)%sp
    for j in range(-1,H//sp+2):
        for i in range(-1,W//sp+2):
            x=i*sp+(sp/2 if j%2 else 0)+o; y=j*sp+o
            s+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c1}"/>'
    return s
def pinstripe(c0='#2a3654',c1='#4a5679',t=0):
    s=rect(c0)
    for x in range(24,W,64): s+=f'<rect x="{x}" y="0" width="4" height="{H}" fill="{c1}" opacity=".7"/>'
    for i,(x,y) in enumerate(((30,110),(120,70),(520,350),(550,70),(90,640),(480,600),(510,920),(25,880),(230,770),(400,520))):
        s+=f'<circle cx="{x}" cy="{(y+t*8)%H:.1f}" r="9" fill="#36436a" opacity=".6"/>'
    return s
def rays(cx,cy,col='#ffffff',op=.25,t=0,n=14):
    s=f'<g transform="translate({cx} {cy}) rotate({t*8:.1f})" opacity="{op}">'
    for i in range(n):
        a=i*360/n
        s+=f'<path d="M0 0 L-60 -1400 L60 -1400 Z" fill="{col}" transform="rotate({a})"/>'
    return s+'</g>'
def floor(y,col,op=1): return f'<rect x="0" y="{y}" width="{W}" height="{H-y}" fill="{col}" opacity="{op}"/>'
def shadow(x,y,w=120,op=.25): return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*0.13:.1f}" fill="#000" opacity="{op}"/>'

def window(x,y,w,h,sky='#24305a',moon=True,city=True,day=False):
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{sky}" stroke="{OL}" stroke-width="6"/>'
    if day:
        s+=f'<circle cx="{x+w*0.72}" cy="{y+h*0.3}" r="{w*0.12}" fill="#ffe27a"/>'
    elif moon:
        s+=f'<circle cx="{x+w*0.7}" cy="{y+h*0.3}" r="{w*0.12}" fill="#fff4c2"/>'
        for i in range(5): s+=f'<circle cx="{x+w*(0.15+0.17*i)}" cy="{y+h*(0.15+0.1*(i%2))}" r="2.5" fill="#fff"/>'
    if city:
        for i in range(5):
            bx=x+6+i*w/5; bh=h*(0.25+0.12*((i*7)%3))
            s+=f'<rect x="{bx}" y="{y+h-bh-4}" width="{w/5-6}" height="{bh}" fill="{"#3a4670" if not day else "#9fb6d8"}"/>'
            for k in range(int(bh/22)):
                s+=f'<rect x="{bx+6}" y="{y+h-bh+6+k*22}" width="8" height="10" fill="#ffd86b" opacity=".85"/>'
    s+=f'<path d="M{x+w/2} {y} L{x+w/2} {y+h} M{x} {y+h/2} L{x+w} {y+h/2}" stroke="{OL}" stroke-width="6"/>'
    return s
def clock(x,y,r,txt='12:00',col='#ffffff'):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" stroke="{OL}" stroke-width="6"/>'
            f'<text x="{x}" y="{y+r*0.18}" font-family="Montserrat" font-weight="900" font-size="{r*0.5}" text-anchor="middle" fill="{OL}">{txt}</text>')
def string_lights(t,y0=150):
    s=f'<path d="M-20 {y0} Q144 {y0+60} 288 {y0} Q432 {y0+60} 596 {y0}" fill="none" stroke="{OL}" stroke-width="3"/>'
    for i in range(13):
        x=-10+i*48; tt=x/576
        # approximate curve
        seg=(x%288)/288; y=y0+60*4*seg*(1-seg)*0.5
        on=0.7+0.3*math.sin(t*3+i)
        s+=f'<circle cx="{x}" cy="{y+10:.1f}" r="8" fill="#ffd86b" opacity="{on:.2f}"/><circle cx="{x}" cy="{y+10:.1f}" r="16" fill="#ffd86b" opacity="{0.25*on:.2f}"/>'
    return s
def cloud(x,y,sc=1):
    return (f'<g transform="translate({x:.1f} {y}) scale({sc})"><path d="M-80 20 Q-90 -20 -50 -20 Q-40 -60 0 -50 Q30 -80 60 -40 Q100 -40 90 20 Z" fill="#fff" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/></g>')
def car(x,y,sc=1,col='#e8504f',hazard=False,t=0,smoke=False,flip=False):
    f=-1 if flip else 1
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc*f} {sc})">'
    s+=f'<path d="M-150 0 L-150 -60 Q-140 -80 -100 -84 L-60 -130 Q-50 -140 -20 -140 L60 -140 Q90 -140 110 -110 L130 -84 Q160 -80 160 -50 L160 0 Z" fill="{col}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    s+=f'<path d="M-50 -84 L-20 -122 L20 -122 L20 -84 Z M36 -84 L36 -122 L64 -122 Q84 -122 100 -96 L106 -84 Z" fill="#bfe6ff" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
    for wx in (-90,100):
        s+=f'<circle cx="{wx}" cy="2" r="30" fill="#26232e" stroke="{OL}" stroke-width="6"/><circle cx="{wx}" cy="2" r="11" fill="#bbb"/>'
    on = hazard and (int(t*3)%2==0)
    s+=f'<rect x="146" y="-64" width="16" height="16" rx="4" fill="{"#ffb300" if on else "#a86b00"}" stroke="{OL}" stroke-width="3"/>'
    s+=f'<rect x="-156" y="-64" width="16" height="16" rx="4" fill="{"#ffb300" if on else "#a86b00"}" stroke="{OL}" stroke-width="3"/>'
    if on: s+=f'<circle cx="154" cy="-56" r="26" fill="#ffb300" opacity=".35"/><circle cx="-148" cy="-56" r="26" fill="#ffb300" opacity=".35"/>'
    s+='</g>'
    if smoke:
        for i in range(4):
            p=((t*0.8+i*0.25)%1)
            s+=f'<circle cx="{x+120*sc*f+math.sin(i+t)*10:.1f}" cy="{y-110*sc-p*120:.1f}" r="{(14+p*26)*sc:.1f}" fill="#9aa0ad" opacity="{0.7*(1-p):.2f}"/>'
    return s
