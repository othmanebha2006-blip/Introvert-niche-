# Vector rebuild of the user-approved main character (778x2022 canvas).
import sys
OL='#17121c'; SW=11
SKIN='#f9d4b5'; SKIN_SH='#efbf9d'; HAIR='#fbeec4'; HAIR_SH='#efd99c'
MAR='#742b3e'; WHITE='#fbfaf8'; PANT='#3a4263'; BAG='#2c2e40'; IRIS='#3f5f8f'

def bg():
    s=f'<rect width="778" height="2022" fill="#2a3654"/>'
    for x in (68,228,383,545,705):
        s+=f'<rect x="{x-3}" y="0" width="6" height="2022" fill="#4a5679" opacity=".75"/>'
    for (x,y) in ((40,140),(160,90),(710,470),(745,95),(120,1500),(640,1440),(700,1900),(30,1870),(300,1660),(470,1150),(620,1720)):
        s+=f'<circle cx="{x}" cy="{y}" r="16" fill="#36436a" opacity=".55"/>'
    return s

def body():
    s=''
    # backpack behind shoulders
    s+=f'<path d="M150 1010 L138 770 Q150 676 240 668 L540 668 Q628 676 640 770 L628 1010 Z" fill="{BAG}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    # legs
    for x0,x1 in ((258,364),(411,518)):
        s+=f'<path d="M{x0} 1290 L{x0} 1868 L{x1} 1868 L{x1} 1290 Z" fill="{PANT}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/>'
    # shoes
    s+=f'<path d="M378 1866 L378 1950 Q378 1960 366 1960 L210 1960 Q188 1960 192 1938 Q200 1888 268 1866 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/>'
    s+=f'<path d="M396 1866 L396 1950 Q396 1960 408 1960 L564 1960 Q586 1960 582 1938 Q574 1888 506 1866 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/>'
    s+=f'<path d="M232 1922 L322 1922 M452 1922 L542 1922" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    # forearms (white undersleeves) + mitten hands
    for side in (0,1):
        if side==0: arm='M120 1030 L117 1232 L208 1232 L212 1030 Z'; hx,hy=172,1286
        else: arm='M566 1030 L570 1232 L656 1232 L660 1030 Z'; hx,hy=600,1286
        s+=f'<path d="{arm}" fill="{WHITE}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        s+=f'<ellipse cx="{hx}" cy="{hy}" rx="42" ry="40" fill="{WHITE}" stroke="{OL}" stroke-width="{SW}"/>'
    # watch on left wrist
    s+=f'<rect x="114" y="1160" width="98" height="52" rx="12" fill="#2a2630" stroke="{OL}" stroke-width="7"/><circle cx="160" cy="1186" r="9" fill="#e2b552"/>'
    # shirt (clip for stripes)
    shirt=('M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L224 1270 '
           'L556 1270 L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z')
    s+=f'<clipPath id="sc"><path d="{shirt}"/></clipPath>'
    s+=f'<path d="{shirt}" fill="{WHITE}"/>'
    s+='<g clip-path="url(#sc)">'
    for y0,y1 in ((640,836),(948,1041),(1142,1233)):
        s+=f'<rect x="90" y="{y0}" width="600" height="{y1-y0}" fill="{MAR}"/>'
    # sleeve stripe bands (slightly offset from body, like the image)
    for y0,y1 in ((640,832),(940,1040)):
        s+=f'<rect x="90" y="{y0}" width="140" height="{y1-y0}" fill="{MAR}"/><rect x="548" y="{y0}" width="140" height="{y1-y0}" fill="{MAR}"/>'
    s+=f'<rect x="90" y="832" width="140" height="108" fill="{WHITE}"/><rect x="548" y="832" width="140" height="108" fill="{WHITE}"/>'
    s+='</g>'
    s+=f'<path d="{shirt}" fill="none" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    # sleeve/body seams
    s+=f'<path d="M230 960 L226 840 M548 960 L552 840" stroke="{OL}" stroke-width="{SW-2}" stroke-linecap="round"/>'
    # belt + buckle
    s+=f'<rect x="222" y="1268" width="336" height="36" fill="#2b2731" stroke="{OL}" stroke-width="{SW}"/>'
    s+=f'<rect x="352" y="1276" width="74" height="22" rx="3" fill="#e9bd60" stroke="#5a4520" stroke-width="3"/>'
    # backpack straps over shoulders
    s+=f'<path d="M262 690 Q214 720 208 800 L204 1000" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round"/>'
    s+=f'<path d="M262 690 Q214 720 208 800 L204 1000" fill="none" stroke="{BAG}" stroke-width="14" stroke-linecap="round"/>'
    s+=f'<path d="M516 690 Q564 720 570 800 L574 1000" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round"/>'
    s+=f'<path d="M516 690 Q564 720 570 800 L574 1000" fill="none" stroke="{BAG}" stroke-width="14" stroke-linecap="round"/>'
    # neck + V opening
    s+=f'<path d="M340 600 L340 690 L389 780 L438 690 L438 600 Z" fill="{SKIN}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<path d="M340 655 Q389 690 438 655 L438 690 L389 760 L340 690 Z" fill="{SKIN_SH}"/>'
    # placket line
    s+=f'<path d="M389 784 L389 948" stroke="{OL}" stroke-width="5"/>'
    # collar flaps
    s+=f'<path d="M336 662 L292 690 L318 748 L389 784 L352 700 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW-1}" stroke-linejoin="round"/>'
    s+=f'<path d="M442 662 L486 690 L460 748 L389 784 L426 700 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW-1}" stroke-linejoin="round"/>'
    # crest
    s+=crest(470,882)
    return s

def crest(cx,cy):
    return (f'<g transform="translate({cx},{cy})">'
            f'<path d="M-46 -6 Q-56 38 -10 52 L10 52 Q56 38 46 -6" fill="none" stroke="#e39a3a" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M-24 -30 L24 -30 L24 10 Q24 36 0 46 Q-24 36 -24 10 Z" fill="#c8302f" stroke="#8a5a1a" stroke-width="4"/>'
            f'<path d="M-18 -26 L18 26 M18 -26 L-18 26 M0 -26 L0 40" stroke="#f0c24a" stroke-width="4"/>'
            f'<path d="M-18 -34 L-18 -52 L-8 -42 L0 -56 L8 -42 L18 -52 L18 -34 Z" fill="#f0c24a" stroke="#8a5a1a" stroke-width="3"/>'
            '</g>')

def head(expr='neutral'):
    s=''
    # ears
    for cx in (148,632):
        s+=f'<ellipse cx="{cx}" cy="455" rx="28" ry="42" fill="{SKIN}" stroke="{OL}" stroke-width="{SW}"/>'
        s+=f'<path d="M{cx+(-8 if cx<400 else 8)} 432 Q{cx+(6 if cx<400 else -6)} 455 {cx+(-6 if cx<400 else 6)} 480" fill="none" stroke="{SKIN_SH}" stroke-width="7" stroke-linecap="round"/>'
    # face
    face='M150 300 C146 460 160 548 226 606 Q296 664 389 664 Q482 664 552 606 C618 548 632 460 628 300 Z'
    s+=f'<path d="{face}" fill="{SKIN}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    # cheeks (very soft)
    s+=f'<ellipse cx="246" cy="540" rx="44" ry="20" fill="#f2b9a0" opacity=".35"/><ellipse cx="532" cy="540" rx="44" ry="20" fill="#f2b9a0" opacity=".35"/>'
    # hair: spiky crop with jagged fringe
    hair=('M140 400 L128 330 L104 300 L124 262 L110 228 L138 196 L136 160 L178 140 L190 108 L232 112 L252 80 '
          'L300 84 L330 66 L376 80 L414 64 L452 82 L494 76 L522 104 L560 108 L578 142 L614 160 L612 196 L642 232 '
          'L630 266 L650 304 L628 330 L624 400 L604 370 L598 322 L568 300 L540 318 L512 286 L478 304 L446 280 '
          'L410 300 L380 276 L346 298 L312 278 L282 302 L246 286 L214 312 L186 300 L168 330 L162 372 Z')
    s+=f'<path d="{hair}" fill="{HAIR}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    # hair strand marks
    for d in ('M180 214 L206 200 L196 220 L224 206','M262 150 L290 138','M408 150 L436 136 L428 156 L452 146','M520 182 L548 170 L540 192','M296 236 L320 226','M454 236 L486 228'):
        s+=f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    s+=features(expr)
    return s

HOOD=False
def eye(cx,flip,look=0,closed=False):
    k=-1 if flip else 1
    if closed:
        return f'<path d="M{cx-52} 456 Q{cx} 486 {cx+52} 456" fill="none" stroke="{OL}" stroke-width="10" stroke-linecap="round"/>'
    s=''
    almond=f'M{cx-54} 446 Q{cx-10} 420 {cx+54} 440 Q{cx+40} 486 {cx} 488 Q{cx-40} 486 {cx-54} 446 Z'
    if flip: almond=f'M{cx+54} 446 Q{cx+10} 420 {cx-54} 440 Q{cx-40} 486 {cx} 488 Q{cx+40} 486 {cx+54} 446 Z'
    cid=f'e{cx}'
    s+=f'<clipPath id="{cid}"><path d="{almond}"/></clipPath><path d="{almond}" fill="#fff"/>'
    ix=cx+look
    s+=(f'<g clip-path="url(#{cid})"><circle cx="{ix}" cy="454" r="26" fill="{IRIS}"/>'
        f'<circle cx="{ix}" cy="462" r="18" fill="#6f8fbd" opacity=".55"/>'
        f'<circle cx="{ix}" cy="451" r="12" fill="#141320"/>'
        f'<circle cx="{ix+9*k}" cy="441" r="9" fill="#fff"/><circle cx="{ix-11*k}" cy="466" r="4.5" fill="#fff"/>'
        +(f'<rect x="{cx-70}" y="380" width="140" height="50" fill="{SKIN}"/>' if HOOD else '')+'</g>')
    # heavy hooded upper lid
    lid=f'M{cx-56} 448 Q{cx-12} 414 {cx+56} 436' if not flip else f'M{cx+56} 448 Q{cx+12} 414 {cx-56} 436'
    if HOOD:
        lid=f'M{cx-56} 446 Q{cx-6} 416 {cx+56} 436' if not flip else f'M{cx+56} 446 Q{cx+6} 416 {cx-56} 436'
    s+=f'<path d="{lid}" fill="none" stroke="{OL}" stroke-width="15" stroke-linecap="round"/>'
    if not HOOD: s+=f'<path d="M{cx-48} 428 Q{cx} 408 {cx+48} 422" fill="none" stroke="#d9a888" stroke-width="5" stroke-linecap="round" transform="{"" if not flip else f"translate({2*cx},0) scale(-1,1)"}"/>'
    # outer lash flicks
    ox=cx-56 if not flip else cx+56
    s+=f'<path d="M{ox} 446 L{ox-22*k} 436 M{ox+2*k} 452 L{ox-20*k} 456" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
    # lower lid hints
    s+=f'<path d="M{cx-18} 488 L{cx-6} 490 M{cx+20} 486 L{cx+30} 482" stroke="#b98a77" stroke-width="4" stroke-linecap="round"/>'
    return s

def features(expr):
    s=''
    # thick dark brows, slightly arched, inner ends heavier
    s+=f'<path d="M230 386 Q250 364 300 364 Q332 364 346 370 L344 388 Q318 380 290 380 Q256 380 238 392 Z" fill="{OL}"/>'
    s+=f'<path d="M548 386 Q528 364 478 364 Q446 364 432 370 L434 388 Q460 380 488 380 Q522 380 540 392 Z" fill="{OL}"/>'
    closed = expr=='blink'
    s+=eye(292,False,closed=closed)+eye(486,True,closed=closed)
    # nose
    s+=f'<path d="M384 494 L380 530 Q390 534 400 530" fill="none" stroke="#b86d55" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    # mouth
    if expr=='smile':
        s+=f'<path d="M354 572 Q389 600 424 572" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    elif expr=='smirk':
        s+=f'<path d="M360 584 Q396 588 420 570" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    elif expr=='talk':
        s+=f'<path d="M362 574 Q389 572 416 574 Q410 606 389 606 Q368 606 362 574 Z" fill="#7a2e35" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    else:
        s+=f'<path d="M362 580 L416 580" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    return s

def svg(expr='neutral',with_bg=True):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 778 2022" width="778" height="2022">'
            +(bg() if with_bg else '')+body()+head(expr)+'</svg>')

if __name__=='__main__':
    expr=sys.argv[1] if len(sys.argv)>1 else 'neutral'
    open(f'hero_{expr}.svg','w').write(svg(expr))
