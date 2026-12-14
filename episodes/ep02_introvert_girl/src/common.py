import json, math, re, sys
import chars as C, bgs as B, girls as G
from ui import *
W,H=576,1024
GY=0.28; GS=0.27
WORDS=json.load(open('words.json'))
ENV=json.load(open('env.json'))
def norm(w): return re.sub(r"[^a-z0-9']","",w.lower())

def T(phrase,after=0.0,end=False):
    p=[norm(x) for x in phrase.split()]
    for i in range(len(NW)-len(p)+1):
        if WORDS[i]['s']>=after-0.01 and NW[i:i+len(p)]==p:
            return WORDS[i+len(p)-1]['e'] if end else WORDS[i]['s']
    raise KeyError(phrase)

def env(t):
    x=t*30; i=int(x); fr=x-i
    if not (0<=i<len(ENV)): return 0
    j=min(i+1,len(ENV)-1); return ENV[i]*(1-fr)+ENV[j]*fr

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
        lines=wrap(txt,27,210)
        h=len(lines)*32+18; w=max(tw(l,27) for l in lines)+30
        bx=-120 if side=='in' else 120-w
        col='#e4e6ee' if side=='in' else '#2f8cff'
        tc=OL if side=='in' else '#fff'
        s+=f'<g transform="translate({bx+(0 if side=="in" else w)} {yy}) scale({kk:.3f}) translate({-(0 if side=="in" else w)} 0)"><rect x="0" y="0" width="{w:.0f}" height="{h}" rx="16" fill="{col}"/>'
        for i,l in enumerate(lines):
            s+=f'<text x="15" y="{33+i*32}" font-family="Montserrat" font-weight="700" font-size="27" fill="{tc}">{esc(l)}</text>'
        s+='</g>'
        if rest: s+=f'<text x="{bx+(4 if side=="in" else w-4)}" y="{yy+h+18}" font-family="Montserrat" font-weight="600" font-size="13" fill="#888" text-anchor="{"start" if side=="in" else "end"}">{rest[0]}</text>'
        yy+=h+(30 if rest else 14)
    s+='</g>'
    return s

def bean(x,y,col,t,laugh,flip=False):
    b=4*abs(math.sin(t*14)) if laugh else 0
    f=-1 if flip else 1
    s=f'<g transform="translate({x} {y-b:.1f}) scale({0.72*f} 0.72)">'
    s+=f'<path d="M-60 0 L-60 -170 Q-60 -260 0 -260 Q60 -260 60 -170 L60 0 Z" fill="{col}" stroke="{OL}" stroke-width="6"/>'
    s+=f'<circle cx="0" cy="-320" r="70" fill="#f3c9a4" stroke="{OL}" stroke-width="6"/><path d="M-70 -330 Q-70 -400 0 -398 Q70 -400 70 -330 Q30 -360 -70 -330 Z" fill="#4a3020" stroke="{OL}" stroke-width="5"/>'
    if laugh:
        s+=f'<path d="M-34 -330 Q-22 -342 -10 -330 M10 -330 Q22 -342 34 -330" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/><path d="M-24 -300 Q0 -300 24 -300 Q20 -270 0 -270 Q-20 -270 -24 -300 Z" fill="#7a2e35" stroke="{OL}" stroke-width="5"/>'
    else:
        s+=f'<circle cx="-22" cy="-328" r="7" fill="{OL}"/><circle cx="22" cy="-328" r="7" fill="{OL}"/><path d="M-16 -296 Q0 -286 16 -296" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
    return s+'</g>'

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

def caption(t):
    global PAGES
    for pi,p in enumerate(PAGES):
        s0=WORDS[p[0]]['s']; e=WORDS[p[-1]]['e']
        nxt=WORDS[PAGES[pi+1][0]]['s'] if pi+1<len(PAGES) else e+0.6
        e2=min(nxt,e+0.6)
        if s0-0.03<=t<e2:
            size=36
            texts=[WORDS[i]['w'].replace('"','').replace('“','').replace('”','') for i in p]
            full=' '.join(texts)
            while tw(full,size)>500 and size>24: size-=2
            k=popk(t,s0-0.03,0.14)
            spans=''
            for j,i in enumerate(p):
                act=WORDS[i]['s']-0.03<=t<(WORDS[p[j+1]]['s'] if j+1<len(p) else e2)
                col='#f2d350' if act else '#ffffff'
                spans+=f'<tspan fill="{col}">{esc(texts[j])}</tspan>'+(' ' if j<len(p)-1 else '')
            return (f'<g transform="translate(288 745) scale({0.85+0.15*k:.3f})"><text x="0" y="0" font-family="Montserrat" font-weight="900" font-size="{size}" '
                    f'stroke="#111" stroke-width="{size*0.2:.1f}" stroke-linejoin="round" paint-order="stroke" text-anchor="middle" xml:space="preserve">{spans}</text></g>')
    return ''
NW=[norm(w["w"]) for w in WORDS]
PAGES=build_pages()
