import math, hero
from hero import OL, SW, WHITE, PANT, BAG, MAR
hero.SKIN='#ecb07e'; hero.SKIN_SH='#d9935f'; hero.IRIS='#4a2a22'; hero.HOOD=True
SKIN=hero.SKIN; SKIN_SH=hero.SKIN_SH

def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def pulse(t,a,b,ramp=0.15):
    return ease((t-a)/ramp)*(1-ease((t-(b-ramp))/ramp))

def leg(x0,x1,ang,piv,left):
    s=f'<g transform="rotate({ang} {piv} 1290)">'
    s+=f'<path d="M{x0} 1290 L{x0} 1868 L{x1} 1868 L{x1} 1290 Z" fill="{PANT}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/>'
    if left:
        s+=f'<path d="M378 1866 L378 1950 Q378 1960 366 1960 L210 1960 Q188 1960 192 1938 Q200 1888 268 1866 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/><path d="M232 1922 L322 1922" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    else:
        s+=f'<path d="M396 1866 L396 1950 Q396 1960 408 1960 L564 1960 Q586 1960 582 1938 Q574 1888 506 1866 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/><path d="M452 1922 L542 1922" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    return s+'</g>'

def torso(breath):
    b=hero.body()
    # drop the default forearms/hands/watch (we pose them separately)
    import re
    for pat in (r'<path d="M120 1030[^>]*/>', r'<path d="M566 1030[^>]*/>', r'<ellipse cx="172"[^>]*/>', r'<ellipse cx="600"[^>]*/>', r'<rect x="114" y="1160"[^>]*/><circle[^>]*/>'):
        b=re.sub(pat,'',b,count=1)
    # remove backpack + legs + shoes (first items) -> keep from forearms on
    parts=b.split('<clipPath id="sc">')
    head_part=parts[0]
    bag=re.search(r'<path d="M150 1010[^>]*/>',head_part).group(0)
    import chars
    shirt_d=('M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L224 1270 '
             'L556 1270 L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z')
    sh=parts[1]
    k=sh.index('<path d="M230 960 L226 840')
    sh=sh[:k]+chars.shade_clip('shY',shirt_d,0.14,0.35)+sh[k:]
    return bag, '<clipPath id="sc">'+sh

def arm_left_pocket():
    # forearm angled in toward the hip; hand tucked into the front pocket
    s='<g transform="rotate(-22 166 1035)">'
    s+=f'<path d="M120 1030 L117 1232 L208 1232 L212 1030 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<rect x="114" y="1160" width="98" height="52" rx="12" fill="#2a2630" stroke="{OL}" stroke-width="7"/><circle cx="160" cy="1186" r="9" fill="#e2b552"/>'
    s+='</g>'
    return s

def pocket_cover():
    # pocket opening over the hidden hand on left thigh
    return (f'<path d="M262 1306 Q300 1318 318 1360" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>')

def arm_right(swing):
    s=f'<g transform="rotate({3+swing} 612 1035)">'
    s+=f'<path d="M566 1030 L570 1232 L656 1232 L660 1030 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<ellipse cx="612" cy="1284" rx="42" ry="40" fill="{WHITE}" stroke="{OL}" stroke-width="{SW}"/>'
    return s+'</g>'

def face_feats(look, blink, wink, brow, smirk):
    s=''
    for side in (0,1):
        dy=-brow*(1.0 if side==1 else 0.35)  # one brow raises more: cocky
        if side==0:
            s+=f'<path transform="translate(0 {dy})" d="M230 386 Q250 370 300 368 Q332 366 346 368 L344 386 Q318 382 290 382 Q256 382 238 392 Z" fill="{OL}"/>'
        else:
            s+=f'<path transform="translate(0 {dy})" d="M548 386 Q528 370 478 368 Q446 366 432 368 L434 386 Q460 382 488 382 Q522 382 540 392 Z" fill="{OL}"/>'
    s+=hero.eye(292,False,look=look,closed=blink)
    s+=hero.eye(486,True,look=look,closed=blink or wink)
    s+=f'<path d="M384 494 L380 530 Q390 534 400 530" fill="none" stroke="#b86d55" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    # smirk: right corner lifts; smirk 0..1
    ly=584; ry=572-14*smirk
    s+=f'<path d="M356 {ly} Q{392+6*smirk} {592+4*smirk} {424+4*smirk} {ry}" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    return s

def head(look,blink,wink,brow,smirk):
    s=''
    for cx in (148,632):
        s+=f'<ellipse cx="{cx}" cy="455" rx="28" ry="42" fill="{SKIN}" stroke="{OL}" stroke-width="{SW}"/>'
    face='M150 300 C146 460 160 548 226 606 Q296 664 389 664 Q482 664 552 606 C618 548 632 460 628 300 Z'
    s+=f'<path d="{face}" fill="{SKIN}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<ellipse cx="246" cy="540" rx="44" ry="20" fill="#e39a74" opacity=".35"/><ellipse cx="532" cy="540" rx="44" ry="20" fill="#e39a74" opacity=".35"/>'
    full=hero.head('neutral')
    import re
    hair=re.search(r'<path d="M140 400.*?/>',full).group(0)
    strands=''.join(re.findall(r'<path d="M(?:180 214|262 150|408 150|520 182|296 236|454 236)[^>]*/>',full))
    grad='<linearGradient id="hgY" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset=".6" stop-color="#fbeec4"/><stop offset="1" stop-color="#e9cf8a"/></linearGradient>'
    hair=hair.replace('fill="#fbeec4"','fill="url(#hgY)"',1)
    s+=grad+hair+strands
    s+=('<path d="M214 214 Q290 130 392 120" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round" opacity=".95"/>'
        '<path d="M430 118 Q492 124 532 158" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".9"/>'
        '<path d="M190 262 Q204 240 224 226" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".85"/>')
    s+=face_feats(look,blink,wink,brow,smirk)
    return s

def sparkle(x,y,sc,op):
    return (f'<g transform="translate({x} {y}) scale({sc})" opacity="{op}">'
            f'<path d="M0 -40 Q6 -6 40 0 Q6 6 0 40 Q-6 6 -40 0 Q-6 -6 0 -40 Z" fill="#ffe27a" stroke="{OL}" stroke-width="5"/></g>')

def frame(t):
    W,H=576,1024
    # timeline
    pop = t/0.45
    sc_pop = 1 if pop>=1 else (0.55+0.55*ease(pop) - 0.1*math.sin(math.pi*min(1,pop)))
    if pop<1: sc_pop=0.6+0.4*ease(pop)+0.08*math.sin(math.pi*ease(pop))
    breath=math.sin(2*math.pi*t/2.6)
    sway=1.0*math.sin(2*math.pi*t/5.0)
    blink = any(a<=t<a+0.13 for a in (1.7,4.3,8.7))
    look = -10*pulse(t,2.2,3.6,0.25)+8*pulse(t,7.2,8.2,0.25)
    wk=pulse(t,5.6,6.35,0.08)
    wink = wk>0.5
    brow = 4+14*pulse(t,5.4,6.6,0.2)
    smirk = 0.55+0.45*pulse(t,5.3,7.0,0.25)
    nod = 3*pulse(t,3.8,4.4,0.25) - 2*pulse(t,8.9,9.5,0.25)
    tilt = -3 + 2.2*math.sin(2*math.pi*t/4.2) + 2*pulse(t,5.4,6.6,0.25)
    chin = -6*pulse(t,2.6,3.4,0.3)+nod*3
    zoom = 1+0.05*ease(t/10)
    # character placement
    cs = 0.44*sc_pop*zoom
    cx = W/2 - 389*cs; cy = 990 - 1960*cs - (zoom-1)*90
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    s+=f'<rect width="{W}" height="{H}" fill="#2a3654"/>'
    for i,x in enumerate((48,168,288,408,528)):
        s+=f'<rect x="{x-2}" y="0" width="4" height="{H}" fill="#4a5679" opacity=".7"/>'
    for (x,y) in ((30,110),(120,70),(520,350),(550,70),(90,640),(480,600),(510,920),(25,880),(230,770),(400,520)):
        yy=(y+ t*6)%H
        s+=f'<circle cx="{x}" cy="{yy:.1f}" r="10" fill="#36436a" opacity=".6"/>'
    s+=f'<ellipse cx="{W/2}" cy="{990-6}" rx="{150*cs/0.44}" ry="{18*cs/0.44}" fill="#1d2640" opacity=".55"/>'
    s+=f'<g transform="translate({cx:.2f} {cy:.2f}) scale({cs:.4f})">'
    s+=f'<g transform="rotate({sway:.2f} 389 1960)">'
    bag,shirt=torso(breath)
    by=-3*breath
    s+=f'<g transform="translate(0 {by:.2f})">{bag}</g>'
    s+=leg(258,364,4,311,True)+leg(411,518,-4,465,False)
    s+=f'<g transform="translate(0 {by:.2f})">'
    s+=arm_left_pocket()+arm_right(1.2*breath)
    s+=f'<g transform="translate(389 1270) scale(1 {1+0.004*breath:.4f}) translate(-389 -1270)">{shirt}</g>'
    s+='</g>'
    s+=pocket_cover()
    s+=f'<g transform="translate(0 {by+chin*0.5:.2f}) rotate({tilt:.2f} 389 640)">'
    s+=head(look,blink,wink,brow,smirk)
    s+='</g>'
    if wk>0:
        s+=sparkle(610,330,0.6+0.6*wk,wk)
    s+='</g></g></svg>'
    return s

if __name__=='__main__':
    import sys
    t=float(sys.argv[1]); open('f.svg','w').write(frame(t))
