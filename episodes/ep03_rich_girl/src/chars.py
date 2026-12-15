import math, re
import anim, hero
OL='#17121c'; SW=11; WHITE='#fbfaf8'

def _rot(px,py,cx,cy,deg):
    a=math.radians(deg); dx,dy=px-cx,py-cy
    return cx+dx*math.cos(a)-dy*math.sin(a), cy+dx*math.sin(a)+dy*math.cos(a)


# ---------------- gloss / cel shading (reference-style shine) ----------------
def shade_clip(cid, d, dark=0.13, light=0.30):
    """cel shading for a clothing shape: darker right side + soft light rim on the left"""
    return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">'
            f'<path d="M478 560 Q540 900 520 1520 L760 1520 L760 560 Z" fill="#1a1030" opacity="{dark}"/>'
            f'<path d="M196 760 Q170 880 176 1010" fill="none" stroke="#fff" stroke-opacity="{light}" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M262 712 Q310 694 352 690" fill="none" stroke="#fff" stroke-opacity="{light}" stroke-width="12" stroke-linecap="round"/>'
            '</g>')

def hair_gloss(arcs, op=0.55, w=15):
    return ''.join(f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="{w if i==0 else w*0.7:.0f}" stroke-linecap="round"/>' for i,d in enumerate(arcs))

def hand_gloss(cx,cy):
    return f'<path d="M{cx-20} {cy-18} Q{cx-6} {cy-28} {cx+10} {cy-24}" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="7" stroke-linecap="round"/>'

# ---------------- props (drawn centred at hand, char-space units) ----------------
def prop(name,x,y):
    g=f'<g transform="translate({x:.1f} {y:.1f})">'
    if name=='phone':
        g+=f'<rect x="-46" y="-92" width="92" height="160" rx="16" fill="#26232e" stroke="{OL}" stroke-width="9"/><rect x="-34" y="-76" width="68" height="120" rx="6" fill="#8fd3ff"/>'
    elif name=='coffee':
        g+=f'<path d="M-40 -70 L40 -70 L30 40 L-30 40 Z" fill="#f4efe6" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/><rect x="-46" y="-92" width="92" height="24" rx="8" fill="#6b4a3a" stroke="{OL}" stroke-width="8"/><rect x="-36" y="-30" width="72" height="34" fill="#c98a5a"/>'
    elif name=='planner':
        g+=f'<rect x="-70" y="-96" width="140" height="180" rx="12" fill="#b5223a" stroke="{OL}" stroke-width="9"/><rect x="40" y="-96" width="14" height="180" fill="#8c1a2c"/><rect x="-44" y="-58" width="70" height="26" rx="5" fill="#f2d35a"/>'
    elif name=='tie':
        g+=f'<path d="M-14 -90 L14 -90 L22 -66 L10 -56 L34 60 L0 96 L-34 60 L-10 -56 L-22 -66 Z" fill="#2f4f8f" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    elif name=='box':
        g+=f'<rect x="-110" y="-100" width="220" height="170" rx="8" fill="#c89a62" stroke="{OL}" stroke-width="9"/><path d="M-110 -50 L110 -50" stroke="#8d6638" stroke-width="8"/>'
    elif name=='blanket':
        return blanket_prop(x,y-10,0.8)
    elif name=='jacket':
        g+=f'<path d="M-80 -100 L80 -100 L100 90 L-100 90 Z" fill="#3c5a8f" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/><path d="M-30 -100 L0 -40 L30 -100" fill="none" stroke="{OL}" stroke-width="7"/>'
    elif name=='wallet':
        g+=f'<rect x="-62" y="-44" width="124" height="88" rx="12" fill="#7a4a2a" stroke="{OL}" stroke-width="9"/><path d="M-62 -10 L62 -10" stroke="#5a3418" stroke-width="7"/><circle cx="40" cy="-10" r="9" fill="#e7b94a" stroke="{OL}" stroke-width="4"/>'
    elif name=='taco':
        g+=f'<path d="M-80 30 Q-80 -70 0 -70 Q80 -70 80 30 Z" fill="#f2c14e" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/><path d="M-62 -6 Q-40 -50 0 -54 Q40 -50 62 -6" fill="none" stroke="#5fbf4a" stroke-width="16" stroke-linecap="round"/><circle cx="-20" cy="-30" r="9" fill="#e8504f"/><circle cx="24" cy="-34" r="9" fill="#e8504f"/><path d="M-52 -40 Q-30 -64 -6 -62" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="7" stroke-linecap="round"/>'
    elif name=='heart':
        g+=f'<path d="M0 50 C-90 -10 -60 -90 0 -46 C60 -90 90 -10 0 50 Z" fill="#e8455a" stroke="{OL}" stroke-width="9"/>'
    return g+'</g>'

# ---------------- arms ----------------
ARM_ANG={'up':-166,'down':0,'pocket':22,'hold':150,'wave':-160,'hip':-40,'point':-95,'hug':140}
def arm(side, pose, sleeve, hand, wave_t=0, item=None, hide_hand=False):
    ex=166 if side=='L' else 612
    a=ARM_ANG.get(pose,0)
    if side=='L': a=-a
    if pose=='wave': a+= (12*math.sin(wave_t*14)) 
    if side=='R' and pose=='down': a=3
    if side=='L' and pose=='down': a=-3
    x0,x1=(ex-46,ex+46)
    s=f'<g transform="rotate({a:.2f} {ex} 1035)">'
    s+=f'<path d="M{x0} 1030 L{x0-2} 1232 L{x1+2} 1232 L{x1} 1030 Z" fill="{sleeve}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<path d="M{x1-20} 1036 L{x1-20} 1226 L{x1-4} 1226 L{x1-4} 1036 Z" fill="#1a1030" opacity=".12"/>'
    s+=f'<path d="M{x0+14} 1050 L{x0+13} 1200" stroke="#fff" stroke-opacity=".3" stroke-width="9" stroke-linecap="round"/>'
    if not hide_hand:
        s+=f'<ellipse cx="{ex}" cy="1284" rx="42" ry="40" fill="{hand}" stroke="{OL}" stroke-width="{SW}"/>'+hand_gloss(ex,1284)
    s+='</g>'
    if item:
        hx,hy=_rot(ex,1284,ex,1035,a)
        s+=prop(item,hx,hy-60)
        hs=f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="40" ry="38" fill="{hand}" stroke="{OL}" stroke-width="{SW}"/>'+hand_gloss(hx,hy)
        s+=hs
    front = abs(a)>45
    return s, front

def legs(walk, colA, x=((258,364),(411,518)), spread=4, shoeA=None, shoeB=None, shoe_fn=None):
    if walk is None: aL,aR=spread,-spread
    else: aL,aR=14*math.sin(walk), -14*math.sin(walk)
    s=''
    for (x0,x1),ang,left in ((x[0],aL,True),(x[1],aR,False)):
        piv=(x0+x1)/2
        s+=f'<g transform="rotate({ang:.2f} {piv} 1290)">'
        s+=f'<path d="M{x0} 1290 L{x0} 1868 L{x1} 1868 L{x1} 1290 Z" fill="{colA}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/>'
        s+=f'<rect x="{x1-24}" y="1296" width="18" height="566" fill="#1a1030" opacity=".14"/><path d="M{x0+16} 1310 L{x0+16} 1840" stroke="#fff" stroke-opacity=".22" stroke-width="8" stroke-linecap="round"/>'
        s+=shoe_fn(left)+shoe_gloss(left)
        s+='</g>'
    return s

def shoe_gloss(left):
    if left: return f'<path d="M226 1896 Q250 1880 282 1876" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="8" stroke-linecap="round"/>'
    return f'<path d="M552 1896 Q528 1880 496 1876" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="8" stroke-linecap="round"/>'

def you_shoe(left):
    if left: return f'<path d="M378 1866 L378 1950 Q378 1960 366 1960 L210 1960 Q188 1960 192 1938 Q200 1888 268 1866 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/><path d="M232 1922 L322 1922" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    return f'<path d="M396 1866 L396 1950 Q396 1960 408 1960 L564 1960 Q586 1960 582 1938 Q574 1888 506 1866 Z" fill="{WHITE}" stroke="{OL}" stroke-width="{SW+2}" stroke-linejoin="round"/><path d="M452 1922 L542 1922" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'

def mouth_you(m, open_amt=0):
    if m=='smile':
        return f'<path d="M350 572 Q389 612 428 568" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    if m=='grin':
        return f'<path d="M346 566 Q389 572 432 562 Q424 616 389 618 Q354 616 346 566 Z" fill="#fff" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    if m=='o':
        return f'<ellipse cx="389" cy="590" rx="16" ry="20" fill="#7a2e35" stroke="{OL}" stroke-width="8"/>'
    if m=='flat':
        return f'<path d="M364 584 L414 584" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    if m=='sad':
        return f'<path d="M360 594 Q389 574 418 594" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
    if m=='talk':
        h=8+30*open_amt
        return f'<path d="M360 576 Q389 572 418 576 Q412 {576+h:.1f} 389 {578+h:.1f} Q366 {576+h:.1f} 360 576 Z" fill="#7a2e35" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    return ''  # smirk drawn by anim

def you(t=0, blink=False, mouth='smirk', talk=0, look=0, armL='pocket', armR='down', itemL=None, itemR=None,
        walk=None, brow=14, wink=False, tilt=0, sad=False, sit=False, lean=0):
    breath=math.sin(2*math.pi*t/2.6)
    by=-3*breath + (-10*abs(math.sin(walk)) if walk is not None else 0)
    bag,shirt=anim.torso(0)
    if walk is not None and armL=='pocket': armL='down'
    sw=0 if walk is None else 10*math.sin(walk)
    aL,fL=arm('L',armL,WHITE,WHITE,t,itemL,hide_hand=(armL=='pocket'))
    aR,fR=arm('R',armR,WHITE,WHITE,t,itemR)
    if walk is not None:
        aL=f'<g transform="rotate({-sw:.2f} 166 1035)">{aL}</g>'; aR=f'<g transform="rotate({sw:.2f} 612 1035)">{aR}</g>'
    s=f'<g transform="translate(0 {by:.2f})">{bag}</g>'
    if not sit: s+=legs(walk,hero.PANT,shoe_fn=you_shoe)
    s+=f'<g transform="translate(0 {by:.2f})">'
    s+=(aL if not fL else '')+(aR if not fR else '')
    s+=shirt
    s+=(aL if fL else '')+(aR if fR else '')
    s+='</g>'
    if armL=='pocket' and walk is None and not sit: s+=anim.pocket_cover()
    h=anim.head(look,blink,wink,brow,0.55 if mouth=='smirk' else 0.5)
    if mouth!='smirk':
        h=re.sub(r'<path d="M356 [^>]*/>$','',h)+mouth_you(mouth,talk)
    if sad:
        h=h.replace('<path transform="translate(0','<path transform="rotate(0) translate(0')
    s+=f'<g transform="translate(0 {by:.2f}) rotate({tilt:.2f} 389 640)">{h}</g>'
    if sit: s=sitting(f'<g transform="rotate({lean:.2f} 389 1300)">{s}</g>',hero.PANT,WHITE)
    return s

# ---------------- SOFIA ----------------
S_SKIN='#f6d0b4'; S_SH='#e7b08f'; S_HAIR='#2b1d20'; S_HL='#4d3438'; BLZ='#efe2c9'; BLZ_SH='#d9c6a3'; TROU='#2a2630'; LIP='#c62a3d'

def s_shoe(left):
    if left: return f'<path d="M368 1862 L370 1940 Q370 1956 352 1956 L236 1956 Q214 1956 222 1930 Q236 1896 290 1880 L290 1862 Z" fill="#1c1a22" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    return f'<path d="M410 1862 L408 1940 Q408 1956 426 1956 L542 1956 Q564 1956 556 1930 Q542 1896 488 1880 L488 1862 Z" fill="#1c1a22" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'

def s_mouth(m,open_amt=0):
    if m=='smile':
        return f'<path d="M356 574 Q389 606 422 572 Q389 590 356 574 Z" fill="{LIP}" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
    if m=='talk':
        h=6+26*open_amt
        return f'<path d="M362 576 Q389 570 416 576 Q410 {578+h:.1f} 389 {580+h:.1f} Q368 {578+h:.1f} 362 576 Z" fill="#7a1f2c" stroke="{LIP}" stroke-width="9" stroke-linejoin="round"/>'
    if m=='o':
        return f'<ellipse cx="389" cy="588" rx="15" ry="18" fill="#7a1f2c" stroke="{LIP}" stroke-width="8"/>'
    # default soft closed smile, red lips
    return f'<path d="M364 576 Q389 568 414 576 Q404 594 389 594 Q374 594 364 576 Z" fill="{LIP}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'

def s_eye(cx,flip,look=0,closed=False,happy=False):
    k=-1 if flip else 1
    if closed or happy:
        d=f'M{cx-46} 466 Q{cx} {426 if happy else 490} {cx+46} 466'
        lash=f'M{cx+42*(-k)} 462 L{cx+60*(-k)} 450'
        return f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="10" stroke-linecap="round"/><path d="{lash}" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
    oval=f'M{cx-46} 462 Q{cx-44} 414 {cx} 412 Q{cx+44} 414 {cx+46} 462 Q{cx+42} 506 {cx} 508 Q{cx-42} 506 {cx-46} 462 Z'
    cid=f's{cx}'
    lx,ly=look if isinstance(look,tuple) else (look,0)
    ix=cx+lx*1.15; iy=ly*1.1
    s=f'<clipPath id="{cid}"><path d="{oval}"/></clipPath><path d="{oval}" fill="#fff"/>'
    s+=(f'<g clip-path="url(#{cid})"><g transform="translate(0 {iy:.1f})"><circle cx="{ix}" cy="464" r="33" fill="#6a3b26"/><circle cx="{ix}" cy="476" r="22" fill="#9a6040" opacity=".55"/>'
        f'<circle cx="{ix}" cy="462" r="15" fill="#1a1012"/><circle cx="{ix+10*k}" cy="447" r="12" fill="#fff"/><circle cx="{ix-12*k}" cy="480" r="5.5" fill="#fff"/>'
        f'<path d="M{ix-24} 484 Q{ix} 498 {ix+24} 484" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="5"/></g></g>')
    s+=f'<path d="{oval}" fill="none" stroke="{OL}" stroke-width="4"/>'
    s+=f'<path d="M{cx-52} 456 Q{cx-42} 404 {cx} 402 Q{cx+42} 404 {cx+52} 452" fill="none" stroke="{OL}" stroke-width="11" stroke-linecap="round"/>'
    ox=cx-50 if not flip else cx+50
    s+=f'<path d="M{ox} 446 L{ox-20*k} 432 M{ox+6*k} 432 L{ox-10*k} 416" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
    return s

def sofia_head(blink=False,mouth='closed',talk=0,look=0,happy=False,brow=0):
    s=''
    # back hair (bob)
    s+=f'<path d="M150 300 Q140 120 389 96 Q638 120 628 300 L640 600 Q600 640 548 620 L230 620 Q178 640 138 600 Z" fill="{S_HAIR}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    face='M164 320 C160 470 176 552 236 606 Q300 660 389 660 Q478 660 542 606 C602 552 618 470 614 320 Z'
    s+=f'<path d="{face}" fill="{S_SKIN}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<ellipse cx="250" cy="540" rx="40" ry="18" fill="#f19aa0" opacity=".45"/><ellipse cx="528" cy="540" rx="40" ry="18" fill="#f19aa0" opacity=".45"/>'
    # front hair: side-swept bangs + sides framing face
    s+=(f'<path d="M150 330 Q150 130 389 112 Q628 130 628 330 L612 520 Q596 430 590 360 Q520 330 470 250 Q420 320 250 330 Q200 340 176 360 Q168 440 160 520 Z" '
        f'fill="{S_HAIR}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>')
    s+=f'<path d="M250 180 Q330 140 420 150 M470 170 Q540 190 570 250" fill="none" stroke="{S_HL}" stroke-width="12" stroke-linecap="round"/>'
    # earrings
    s+=f'<circle cx="168" cy="560" r="11" fill="#e7b94a" stroke="{OL}" stroke-width="5"/><circle cx="610" cy="560" r="11" fill="#e7b94a" stroke="{OL}" stroke-width="5"/>'
    # brows (thin, arched)
    s+=f'<g transform="translate(0 {-brow})"><path d="M244 392 Q290 366 338 380" fill="none" stroke="{S_HAIR}" stroke-width="11" stroke-linecap="round"/><path d="M534 392 Q488 366 440 380" fill="none" stroke="{S_HAIR}" stroke-width="11" stroke-linecap="round"/></g>'
    s+=s_eye(292,False,look,blink,happy)+s_eye(486,True,look,blink,happy)
    s+=f'<path d="M388 500 L382 530 Q390 534 398 530" fill="none" stroke="#c98468" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    s+=s_mouth(mouth,talk)
    return s

def sofia(t=0, blink=False, mouth='closed', talk=0, look=0, armL='down', armR='down', itemL=None, itemR=None, walk=None, happy=False, tilt=2, brow=0):
    breath=math.sin(2*math.pi*t/2.8+1)
    by=-3*breath + (-10*abs(math.sin(walk)) if walk is not None else 0)
    sw=0 if walk is None else 10*math.sin(walk)
    aL,fL=arm('L',armL,BLZ,S_SKIN,t,itemL)
    aR,fR=arm('R',armR,BLZ,S_SKIN,t,itemR)
    # cuffs
    if walk is not None:
        aL=f'<g transform="rotate({-sw:.2f} 166 1035)">{aL}</g>'; aR=f'<g transform="rotate({sw:.2f} 612 1035)">{aR}</g>'
    s=legs(walk,TROU,x=((276,370),(408,502)),spread=2,shoe_fn=s_shoe)
    s+=f'<g transform="translate(0 {by:.2f})">'
    s+=(aL if not fL else '')+(aR if not fR else '')
    jacket=('M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L236 1300 '
            'L542 1300 L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z')
    s+=f'<path d="{jacket}" fill="{BLZ}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    # neck + white top V
    s+=f'<path d="M340 600 L340 690 L389 800 L438 690 L438 600 Z" fill="{S_SKIN}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<path d="M330 680 L389 800 L448 680 L470 690 L420 1000 L358 1000 L308 690 Z" fill="#ffffff" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    s+=f'<path d="M340 600 L340 690 L389 800 L438 690 L438 600 Z" fill="{S_SKIN}"/>'
    s+=f'<path d="M340 656 Q389 690 438 656 L438 690 L389 760 L340 690 Z" fill="{S_SH}"/>'
    s+=f'<path d="M378 790 L400 790" stroke="#e7b94a" stroke-width="8" stroke-linecap="round"/>'  # necklace pendant
    # lapels
    s+=f'<path d="M322 666 L290 700 L340 760 L300 800 L376 1004 L404 1004 L330 680 Z" fill="{BLZ_SH}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    s+=f'<path d="M456 666 L488 700 L438 760 L478 800 L402 1004 L374 1004 L448 680 Z" fill="{BLZ_SH}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
    s+=f'<circle cx="389" cy="1080" r="12" fill="#2a2630"/><path d="M389 1004 L389 1300" stroke="{OL}" stroke-width="6"/>'
    s+=f'<path d="M250 1120 L320 1120 M458 1120 L528 1120" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    s+=(aL if fL else '')+(aR if fR else '')
    s+='</g>'
    s+=f'<g transform="translate(0 {by:.2f}) rotate({tilt:.2f} 389 640)">{sofia_head(blink,mouth,talk,look,happy,brow)}</g>'
    return s

def place(svg_inner, x, y, sc, flip=False):
    """x,y = position of feet centre in scene px; sc = scale"""
    fx=-1 if flip else 1
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({sc*fx:.4f} {sc:.4f}) translate(-389 -1960)">{svg_inner}</g>'

# ---- extra props / poses (ep2) ----
def blanket_prop(x,y,sc=1):
    s=f'<g transform="translate({x:.1f} {y:.1f}) scale({sc})"><rect x="-130" y="-80" width="260" height="160" rx="30" fill="#f4a6c1" stroke="{OL}" stroke-width="9"/>'
    for i in range(-2,3): s+=f'<path d="M{i*48} -78 L{i*48} 78" stroke="#e57fa3" stroke-width="10"/>'
    for j in (-30,30): s+=f'<path d="M-128 {j} L128 {j}" stroke="#e57fa3" stroke-width="10"/>'
    return s+f'<rect x="-130" y="-80" width="260" height="160" rx="30" fill="none" stroke="{OL}" stroke-width="9"/></g>'

def sitting(inner, pants, shoe='#ffffff'):
    """inner = standing figure drawn with legs suppressed; returns seated figure (bottom at 1960)"""
    s=f'<g transform="translate(0 520)">{inner}</g>'
    blob=(f'<path d="M210 1800 Q389 1770 568 1800 Q690 1830 672 1900 Q652 1962 520 1950 L389 1934 L258 1950 Q126 1962 106 1900 Q88 1830 210 1800 Z" '
          f'fill="{pants}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
          f'<path d="M389 1830 L389 1934" stroke="{OL}" stroke-width="7"/>'
          f'<ellipse cx="128" cy="1920" rx="46" ry="34" fill="{shoe}" stroke="{OL}" stroke-width="{SW}"/><ellipse cx="650" cy="1920" rx="46" ry="34" fill="{shoe}" stroke="{OL}" stroke-width="{SW}"/>')
    return s+blob

def jacket_over(x0=0):
    return (f'<path d="M300 668 L220 700 Q160 730 140 820 L104 1060 L214 1066 L228 980 L226 1320 L330 1320 L360 800 L389 760 L418 800 L448 1320 L552 1320 L550 980 L564 1066 L674 1060 L638 820 Q618 730 558 700 L478 668 Z" '
            f'fill="#3c5a8f" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/><path d="M300 668 L340 760 L360 800 M478 668 L438 760 L418 800" fill="none" stroke="{OL}" stroke-width="8"/>'
            f'<rect x="250" y="900" width="60" height="50" fill="none" stroke="#2c4470" stroke-width="7"/>')
