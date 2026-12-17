import math, json
OL='#17121c'
FONT="Montserrat"
def ease(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def eout(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def popk(t,t0,dur=0.18):
    """scale for pop-in with overshoot; 0 before t0"""
    t0-=0.04
    if t<t0: return 0
    x=(t-t0)/dur
    if x>=1: return 1
    return eout(x)*(1+0.25*math.sin(math.pi*x))
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

def tw(text,size,w=0.64):
    # approx width for Montserrat heavy
    n=0
    for ch in text:
        if ch in 'il.,!\' :;|': n+=0.32
        elif ch in 'MW': n+=0.95
        elif ch.isupper() or ch.isdigit(): n+=0.74
        elif ord(ch)>1000: n+=1.15
        else: n+=0.6
    return n*size

STY={'white':('#ffffff',OL),'yellow':('#f2d350',OL),'red':('#e8504f','#ffffff'),'slate':('#3b4766','#ffffff'),
     'pink':('#ff8fb1','#ffffff'),'green':('#57c27a','#ffffff'),'mint':('#bdf0d6',OL)}
def sticker(x,y,text,t,t0,style='white',size=26,rot=0,anchor='c',t1=None):
    size=size*0.7
    k=popk(t,t0)
    if k<=0: return ''
    if t1 is not None and t>t1:
        k*=max(0,1-(t-t1)/0.15)
        if k<=0: return ''
    bg,fg=STY[style]
    w=tw(text,size)+size*1.1; h=size*1.75
    ox={'c':-w/2,'l':0,'r':-w}[anchor]
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({k:.3f})">'
            f'<rect x="{ox+3:.1f}" y="{-h/2+5:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h*0.28:.1f}" fill="{OL}" opacity=".9"/>'
            f'<rect x="{ox:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h*0.28:.1f}" fill="{bg}" stroke="{OL}" stroke-width="4"/>'
            f'<text x="{ox+w/2:.1f}" y="{size*0.36:.1f}" font-family="{FONT}" font-weight="800" font-size="{size}" fill="{fg}" text-anchor="middle">{esc(text)}</text></g>')

def title(x,y,text,t,t0,size=64,fill='#f2d350',rot=-4):
    k=popk(t,t0,0.3)
    if k<=0: return ''
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({k:.3f})"><text x="0" y="0" font-family="{FONT}" font-weight="900" font-size="{size}" '
            f'fill="{fill}" stroke="{OL}" stroke-width="{size*0.16:.1f}" paint-order="stroke" stroke-linejoin="round" text-anchor="middle">{esc(text)}</text></g>')

def wrap(text,size,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        c=(cur+' '+w).strip()
        if tw(c,size)>maxw and cur: lines.append(cur); cur=w
        else: cur=c
    lines.append(cur); return lines

def bubble(x,y,text,t,t0,size=26,maxw=300,tail='down-left',t1=None,think=False,fill='#ffffff'):
    size=size*0.78; maxw=maxw*0.85
    k=popk(t,t0,0.2)
    if k<=0: return ''
    if t1 is not None and t>t1:
        k*=max(0,1-(t-t1)/0.15)
        if k<=0: return ''
    lines=wrap(text,size,maxw)
    w=max(tw(l,size) for l in lines)+size*1.4; lh=size*1.25; h=lh*len(lines)+size*0.9
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})">'
    tx={'down-left':-w*0.25,'down-right':w*0.25,'down':0}[tail]
    if think:
        s+=f'<circle cx="{tx:.1f}" cy="{h/2+18:.1f}" r="12" fill="{fill}" stroke="{OL}" stroke-width="4"/><circle cx="{tx*1.3:.1f}" cy="{h/2+42:.1f}" r="7" fill="{fill}" stroke="{OL}" stroke-width="4"/>'
        # scalloped
        n=int(w/38)+2
        for i in range(n+1):
            cx=-w/2+i*w/n
            s+=f'<circle cx="{cx:.1f}" cy="{-h/2:.1f}" r="22" fill="{fill}" stroke="{OL}" stroke-width="4"/><circle cx="{cx:.1f}" cy="{h/2:.1f}" r="22" fill="{fill}" stroke="{OL}" stroke-width="4"/>'
        s+=f'<rect x="{-w/2-20:.1f}" y="{-h/2:.1f}" width="{w+40:.1f}" height="{h:.1f}" rx="22" fill="{fill}" stroke="{OL}" stroke-width="4"/>'
        s+=f'<rect x="{-w/2-14:.1f}" y="{-h/2+4:.1f}" width="{w+28:.1f}" height="{h-8:.1f}" fill="{fill}"/>'
    else:
        s+=f'<path d="M{tx-16:.1f} {h/2-2:.1f} L{tx+ (-26 if tail=="down-left" else 26 if tail=="down-right" else 0):.1f} {h/2+30:.1f} L{tx+16:.1f} {h/2-2:.1f} Z" fill="{fill}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
        s+=f'<rect x="{-w/2:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(h/2,30):.1f}" fill="{fill}" stroke="{OL}" stroke-width="4"/>'
        s+=f'<rect x="{tx-12:.1f}" y="{h/2-8:.1f}" width="24" height="8" fill="{fill}"/>'
    for i,l in enumerate(lines):
        yy=-h/2+size*0.45+lh*(i+0.5)+size*0.3
        s+=f'<text x="0" y="{yy:.1f}" font-family="{FONT}" font-weight="800" font-size="{size}" fill="{OL}" text-anchor="middle">{esc(l)}</text>'
    return s+'</g>'

def heart(x,y,sc,col='#ff5d7a',op=1):
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.3f})" opacity="{op:.2f}"><path d="M0 14 C-26 -4 -18 -26 0 -12 C18 -26 26 -4 0 14 Z" fill="{col}" stroke="{OL}" stroke-width="3"/></g>'

def float_hearts(t,t0,x,y,n=5,spread=120,dur=2.2,col='#ff5d7a'):
    s=''
    if t<t0: return s
    for i in range(n):
        lt=(t-t0-i*0.35)
        if lt<0: continue
        lt=lt%dur
        p=lt/dur
        xx=x+math.sin(i*2.1)*spread*0.5+math.sin(lt*3+i)*10
        yy=y-p*160
        s+=heart(xx,yy,0.8+0.5*math.sin(i),col,op=1-p)
    return s

def sparkle(x,y,sc,op=1,col='#ffe27a'):
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.3f})" opacity="{op:.2f}">'
            f'<path d="M0 -20 Q3 -3 20 0 Q3 3 0 20 Q-3 3 -20 0 Q-3 -3 0 -20 Z" fill="{col}" stroke="{OL}" stroke-width="3"/></g>')

def check_stamp(x,y,t,t0,text='NOPE',col='#e8504f'):
    if t<t0: return ''
    x0=(t-t0)/0.18
    k=1 if x0>=1 else 1.8-0.8*eout(x0)
    return (f'<g transform="translate({x} {y}) rotate(-14) scale({0.6*k:.3f})" opacity="{min(1,x0*2):.2f}"><rect x="-110" y="-42" width="220" height="84" rx="12" fill="none" stroke="{col}" stroke-width="9"/>'
            f'<text x="0" y="20" font-family="{FONT}" font-weight="900" font-size="56" fill="{col}" text-anchor="middle">{text}</text></g>')

def cross(x,y,w,h,t,t0,col='#e8504f'):
    if t<t0: return ''
    p=min(1,(t-t0)/0.2)
    return (f'<path d="M{x-w/2} {y-h/2} L{x-w/2+w*p:.1f} {y-h/2+h*p:.1f}" stroke="{col}" stroke-width="12" stroke-linecap="round"/>'
            + (f'<path d="M{x+w/2} {y-h/2} L{x+w/2-w*p:.1f} {y-h/2+h*p:.1f}" stroke="{col}" stroke-width="12" stroke-linecap="round"/>' if p>0 else ''))
