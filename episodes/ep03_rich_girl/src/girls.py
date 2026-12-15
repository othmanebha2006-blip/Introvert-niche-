import math
import chars as C
from chars import OL, SW, arm, legs, s_eye, place, shade_clip, hair_gloss
LIPD='#c9566a'

CFG={
 'sofia':dict(skin='#f6d0b4',sh='#e7b08f',hair='#2b1d20',hl='#4d3438',style='bob',top='blazer',topc='#efe2c9',top2='#d9c6a3',inner='#ffffff',
              bottom='trousers',botc='#2a2630',shoe='heel',shoec='#1c1a22',lip='#c62a3d',earring=True,iris='#6a3b26'),
 'mia':dict(skin='#f4cdb0',sh='#e2a988',hair='#1f1a24',hl='#3d3448',style='long',top='hoodie',topc='#b9a3e3',top2='#9a83cf',inner=None,
            bottom='trousers',botc='#2b2d3d',shoe='sneaker',shoec='#ffffff',lip='#d9707e',earring=False,headphones=True,iris='#4a3a5a'),
 'valentina':dict(skin='#f1c7a3',sh='#dca17a',hair='#6b3f26',hl='#93603d',style='wavy',top='trench',topc='#d8b98a',top2='#b9965f',inner='#ffffff',
            bottom='trousers',botc='#efe6d6',shoe='heel',shoec='#b9965f',lip='#b8325a',earring=True,iris='#5a3a22'),
 'lily':dict(skin='#f8d6bd',sh='#ebb497',hair='#d4622a',hl='#f08a4a',style='bun',top='hoodie',topc='#9aa0ad',top2='#7d8391',inner=None,
            bottom='shorts',botc='#5c86c8',shoe='sneaker',shoec='#ffffff',lip='#e07a7a',earring=False,freckles=True,iris='#3f6b3a'),
 'nora':dict(skin='#a86b48',sh='#8b5536',hair='#1a1416',hl='#3a2c2e',style='braids',top='sport',topc='#ffffff',top2='#e8504f',inner=None,
            bottom='trousers',botc='#22232b',shoe='sneaker',shoec='#ffffff',lip='#8a3a3a',earring=True,iris='#3a2216'),
}

def shoe_fn(c):
    col=c['shoec']
    def f(left):
        if c['shoe']=='heel':
            if left: return f'<path d="M368 1862 L370 1940 Q370 1956 352 1956 L236 1956 Q214 1956 222 1930 Q236 1896 290 1880 L290 1862 Z" fill="{col}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
            return f'<path d="M410 1862 L408 1940 Q408 1956 426 1956 L542 1956 Q564 1956 556 1930 Q542 1896 488 1880 L488 1862 Z" fill="{col}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        if left: return f'<path d="M374 1862 L374 1950 Q374 1960 362 1960 L222 1960 Q200 1960 204 1938 Q212 1890 272 1862 Z" fill="{col}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/><path d="M240 1924 L322 1924" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
        return f'<path d="M404 1862 L404 1950 Q404 1960 416 1960 L556 1960 Q578 1960 574 1938 Q566 1890 506 1862 Z" fill="{col}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/><path d="M456 1924 L538 1924" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
    return f

def mouth(c,m,amt=0):
    L=c['lip']
    if m=='smile': return f'<path d="M352 572 Q389 608 426 570" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
    if m=='grin': return f'<path d="M350 568 Q389 574 428 566 Q420 612 389 614 Q358 612 350 568 Z" fill="#fff" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    if m=='talk':
        h=6+26*amt
        return f'<path d="M362 576 Q389 570 416 576 Q410 {578+h:.1f} 389 {580+h:.1f} Q368 {578+h:.1f} 362 576 Z" fill="#7a1f2c" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    if m=='o': return f'<ellipse cx="389" cy="588" rx="14" ry="17" fill="#7a1f2c" stroke="{OL}" stroke-width="7"/>'
    if m=='flat': return f'<path d="M368 584 L410 584" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
    if m=='sad': return f'<path d="M362 592 Q389 574 416 592" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
    if m=='tired': return f'<path d="M370 588 Q389 582 408 588" fill="none" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    return f'<path d="M364 576 Q389 568 414 576 Q404 594 389 594 Q374 594 364 576 Z" fill="{L}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/><path d="M378 584 Q386 588 394 586" stroke="#fff" stroke-opacity=".7" stroke-width="4" stroke-linecap="round" fill="none"/>'

def eye(c,cx,flip,look,closed,happy,tired):
    s=s_eye(cx,flip,look,closed,happy).replace('#6a3b26',c['iris'])
    if tired and not (closed or happy):
        # heavy lid: skin over top of eye
        s+=f'<path d="M{cx-58} 452 Q{cx} 430 {cx+58} 452 L{cx+58} 420 L{cx-58} 420 Z" fill="{c["skin"]}"/><path d="M{cx-54} 456 Q{cx} 440 {cx+54} 456" fill="none" stroke="{OL}" stroke-width="11" stroke-linecap="round"/>'
    return s

def back_hair(c):
    H=c['hair']; st=c['style']
    if st=='bob': return f'<path d="M150 300 Q140 120 389 96 Q638 120 628 300 L640 600 Q600 640 548 620 L230 620 Q178 640 138 600 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    if st=='long': return f'<path d="M150 300 Q140 110 389 96 Q638 110 628 300 L660 1000 Q600 1030 560 1000 L218 1000 Q178 1030 118 1000 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    if st=='wavy':
        return (f'<path d="M150 300 Q140 110 389 96 Q638 110 628 300 Q680 420 640 520 Q690 640 640 760 Q690 880 620 980 L560 990 L218 990 L158 980 Q88 880 138 760 Q88 640 138 520 Q98 420 150 300 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>')
    if st=='braids':
        s=f'<path d="M150 300 Q140 110 389 96 Q638 110 628 300 L640 520 L138 520 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        for x0 in (150,190,588,628):
            s+=f'<rect x="{x0-22}" y="420" width="44" height="640" rx="22" fill="{H}" stroke="{OL}" stroke-width="8"/>'
            for k in range(10): s+=f'<path d="M{x0-18} {450+k*60} Q{x0} {470+k*60} {x0+18} {450+k*60}" fill="none" stroke="{c["hl"]}" stroke-width="5"/>'
        return s
    if st=='bun':
        return (f'<circle cx="389" cy="80" r="86" fill="{H}" stroke="{OL}" stroke-width="{SW}"/><path d="M330 60 Q389 20 450 70" fill="none" stroke="{c["hl"]}" stroke-width="10" stroke-linecap="round"/>'
                f'<path d="M150 320 Q140 130 389 120 Q638 130 628 320 L620 440 L158 440 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>')
    return ''

def back_gloss(c):
    if c['style'] in ('long','wavy'):
        return hair_gloss(['M172 560 Q160 700 176 860','M606 560 Q618 700 602 860'],0.32,12)
    return ''

def front_hair(c):
    H=c['hair']; HL=c['hl']; st=c['style']
    if st=='bob':
        s=(f'<path d="M150 330 Q150 130 389 112 Q628 130 628 330 L612 520 Q596 430 590 360 Q520 330 470 250 Q420 320 250 330 Q200 340 176 360 Q168 440 160 520 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>')
    elif st in ('long','wavy'):
        # middle part with straight/soft bangs framing
        s=(f'<path d="M150 360 Q146 130 389 112 Q632 130 628 360 L618 600 Q600 460 576 380 Q470 330 400 220 Q330 330 214 370 Q182 460 164 600 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>')
    elif st=='braids':
        s=(f'<path d="M154 340 Q150 128 389 110 Q628 128 624 340 Q600 290 540 268 Q470 240 389 244 Q308 240 238 268 Q178 290 154 340 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>')
    elif st=='bun':
        s=(f'<path d="M154 340 Q150 140 389 124 Q628 140 624 340 Q590 300 540 300 Q470 240 389 250 Q300 240 240 300 Q190 300 154 340 Z" fill="{H}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
           f'<path d="M168 330 Q150 420 176 470 M610 330 Q628 420 602 470" fill="none" stroke="{H}" stroke-width="16" stroke-linecap="round"/>')
    else: s=''
    s+=f'<path d="M250 180 Q330 140 420 150 M470 170 Q540 190 570 250" fill="none" stroke="{HL}" stroke-width="14" stroke-linecap="round"/>'
    s+=hair_gloss(['M236 206 Q318 146 414 140','M462 150 Q526 166 562 214','M206 262 Q214 240 228 226'],0.6,15)
    return s

def head(c,blink=False,m='closed',amt=0,look=0,happy=False,tired=False,hood=False,brow=0):
    s=back_hair(c) if c['style'] in ('bob','bun') else ''
    face='M164 320 C160 470 176 552 236 606 Q300 660 389 660 Q478 660 542 606 C602 552 618 470 614 320 Z'
    s+=f'<path d="{face}" fill="{c["skin"]}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
    s+=f'<ellipse cx="250" cy="540" rx="40" ry="18" fill="#f19aa0" opacity=".45"/><ellipse cx="528" cy="540" rx="40" ry="18" fill="#f19aa0" opacity=".45"/>'
    for bx in (250,528):
        s+=f'<path d="M{bx-18} 548 L{bx-10} 532 M{bx-2} 548 L{bx+6} 532 M{bx+14} 548 L{bx+22} 532" stroke="#e0707e" stroke-width="3.5" stroke-linecap="round" opacity=".7"/>'
    if c.get('freckles'):
        for (x,y) in ((236,520),(256,532),(270,516),(508,516),(522,532),(542,520)): s+=f'<circle cx="{x}" cy="{y}" r="4" fill="#c97a4a"/>'
    s+=front_hair(c)
    if c.get('earring'):
        s+=f'<circle cx="168" cy="560" r="11" fill="#e7b94a" stroke="{OL}" stroke-width="5"/><circle cx="610" cy="560" r="11" fill="#e7b94a" stroke="{OL}" stroke-width="5"/>'
    s+=f'<g transform="translate(0 {-brow})"><path d="M244 392 Q290 366 338 380" fill="none" stroke="{c["hair"]}" stroke-width="11" stroke-linecap="round"/><path d="M534 392 Q488 366 440 380" fill="none" stroke="{c["hair"]}" stroke-width="11" stroke-linecap="round"/></g>'
    s+=eye(c,292,False,look,blink,happy,tired)+eye(c,486,True,look,blink,happy,tired)
    s+=f'<path d="M388 500 L382 530 Q390 534 398 530" fill="none" stroke="{c["sh"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    s+=mouth(c,m,amt)
    if hood:
        s+=(f'<path d="M120 640 Q90 300 180 170 Q389 0 598 170 Q688 300 658 640 L600 650 Q624 330 540 240 Q389 140 238 240 Q154 330 178 650 Z" fill="{c["topc"]}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
            f'<path d="M190 600 Q170 330 250 260 Q389 170 528 260 Q608 330 588 600" fill="none" stroke="{c["top2"]}" stroke-width="10"/>')
    return s

def torso(c):
    T,T2=c['topc'],c['top2']; sk=c['skin']
    s=''
    if c['top'] in ('blazer','trench'):
        long_=c['top']=='trench'
        bot=1300 if not long_ else 1440
        jacket=(f'M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L{236 if not long_ else 214} {bot} '
                f'L{542 if not long_ else 564} {bot} L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z')
        s+=f'<path d="{jacket}" fill="{T}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        s+=f'<path d="M340 600 L340 690 L389 800 L438 690 L438 600 Z" fill="{sk}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        s+=f'<path d="M330 680 L389 800 L448 680 L470 690 L420 1000 L358 1000 L308 690 Z" fill="{c["inner"]}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
        s+=f'<path d="M340 600 L340 690 L389 800 L438 690 L438 600 Z" fill="{sk}"/><path d="M340 656 Q389 690 438 656 L438 690 L389 760 L340 690 Z" fill="{c["sh"]}"/>'
        s+=f'<path d="M378 790 L400 790" stroke="#e7b94a" stroke-width="8" stroke-linecap="round"/>'
        s+=f'<path d="M322 666 L290 700 L340 760 L300 800 L376 1004 L404 1004 L330 680 Z" fill="{T2}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
        s+=f'<path d="M456 666 L488 700 L438 760 L478 800 L402 1004 L374 1004 L448 680 Z" fill="{T2}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
        s+=f'<path d="M389 1004 L389 {bot}" stroke="{OL}" stroke-width="6"/>'
        if long_: s+=f'<path d="M230 1130 L548 1130" stroke="{T2}" stroke-width="26"/><rect x="370" y="1114" width="38" height="32" rx="4" fill="none" stroke="#7a5a2a" stroke-width="5"/>'
        else: s+=f'<circle cx="389" cy="1080" r="12" fill="#2a2630"/>'
    elif c['top']=='hoodie':
        body=('M318 664 L240 690 Q170 712 150 800 L104 1050 L214 1056 L230 980 L222 1330 Q389 1352 556 1330 L548 980 L564 1056 L674 1050 L628 800 Q608 712 538 690 L460 664 Z')
        s+=f'<path d="M340 600 L340 690 L438 690 L438 600 Z" fill="{sk}" stroke="{OL}" stroke-width="{SW}"/>'
        s+=f'<path d="{body}" fill="{T}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        s+=f'<path d="M300 672 Q389 760 478 672" fill="{T2}" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
        s+=f'<path d="M352 724 L346 840 M426 724 L432 840" stroke="#fff" stroke-width="7" stroke-linecap="round"/><circle cx="346" cy="846" r="8" fill="#fff" stroke="{OL}" stroke-width="3"/><circle cx="432" cy="846" r="8" fill="#fff" stroke="{OL}" stroke-width="3"/>'
        s+=f'<path d="M290 1110 L488 1110 L520 1250 L258 1250 Z" fill="{T2}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
        s+=f'<path d="M222 1300 Q389 1322 556 1300" fill="none" stroke="{T2}" stroke-width="16"/>'
    elif c['top']=='sport':
        body=('M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L232 1300 L546 1300 L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z')
        s+=f'<path d="M340 600 L340 690 L438 690 L438 600 Z" fill="{sk}" stroke="{OL}" stroke-width="{SW}"/>'
        s+=f'<path d="{body}" fill="{T}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        s+=f'<path d="M150 820 L118 1030 M628 820 L660 1030" stroke="{T2}" stroke-width="18"/>'
        s+=f'<path d="M330 670 L389 720 L448 670" fill="none" stroke="{OL}" stroke-width="8"/><path d="M389 720 L389 1300" stroke="{OL}" stroke-width="6"/>'
    return s

TORSO_D={
 'blazer':'M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L236 1300 L542 1300 L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z',
 'trench':'M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L214 1440 L564 1440 L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z',
 'hoodie':'M318 664 L240 690 Q170 712 150 800 L104 1050 L214 1056 L230 980 L222 1330 Q389 1352 556 1330 L548 980 L564 1056 L674 1050 L628 800 Q608 712 538 690 L460 664 Z',
 'sport':'M318 664 L250 686 Q180 706 156 790 L112 1040 L212 1046 L230 960 L232 1300 L546 1300 L548 960 L566 1046 L664 1040 L622 790 Q598 706 528 686 L460 664 Z'}
def torso_shaded(c,name):
    return torso(c)+shade_clip('sh'+name,TORSO_D[c['top']],0.13,0.32)

def bottoms(c,walk,sit=False):
    if c['bottom']=='shorts':
        s=legs(walk,c['skin'],x=((282,366),(412,496)),spread=2,shoe_fn=shoe_fn(c))
        # socks
        s=s.replace('</g>','',0)
        return s
    return legs(walk,c['botc'],x=((276,370),(408,502)),spread=2,shoe_fn=shoe_fn(c))

def girl(name,t=0,blink=False,mouth_='closed',talk=0,look=0,armL='down',armR='down',itemL=None,itemR=None,walk=None,happy=False,tilt=2,tired=False,hood=False,brow=0,extra_front='',sit=False,lean=0,over=''):
    c=CFG[name]
    breath=math.sin(2*math.pi*t/2.8+len(name))
    by=-3*breath+(-10*abs(math.sin(walk)) if walk is not None else 0)
    sw=0 if walk is None else 10*math.sin(walk)
    sleeve=c['topc']; hand=c['skin']
    aL,fL=arm('L',armL,sleeve,hand,t,itemL); aR,fR=arm('R',armR,sleeve,hand,t,itemR)
    if walk is not None:
        aL=f'<g transform="rotate({-sw:.2f} 166 1035)">{aL}</g>'; aR=f'<g transform="rotate({sw:.2f} 612 1035)">{aR}</g>'
    s='' if sit else bottoms(c,walk)
    if c['bottom']=='shorts' and not sit:
        s+=f'<path d="M232 1290 L546 1290 L540 1450 L398 1450 L389 1380 L380 1450 L238 1450 Z" fill="{c["botc"]}" stroke="{OL}" stroke-width="{SW}" stroke-linejoin="round"/>'
        for x0,x1 in ((282,366),(412,496)):
            s+=f'<rect x="{x0}" y="1790" width="{x1-x0}" height="70" fill="#fff" stroke="{OL}" stroke-width="7"/>'
    if c['style'] not in ('bob','bun'):
        s+=f'<g transform="translate(0 {by:.2f}) rotate({tilt:.2f} 389 640)">{back_hair(c)}{back_gloss(c)}</g>'
    s+=f'<g transform="translate(0 {by:.2f})">'
    s+=(aL if not fL else '')+(aR if not fR else '')
    s+=torso_shaded(c,name)
    if c.get('headphones') and not hood:
        s+=f'<path d="M290 690 Q389 610 488 690" fill="none" stroke="#2b2d3d" stroke-width="18"/><rect x="262" y="672" width="44" height="64" rx="16" fill="#e8504f" stroke="{OL}" stroke-width="7"/><rect x="472" y="672" width="44" height="64" rx="16" fill="#e8504f" stroke="{OL}" stroke-width="7"/>'
    s+=extra_front
    s+=(aL if fL else '')+(aR if fR else '')
    s+='</g>'
    s+=f'<g transform="translate(0 {by:.2f}) rotate({tilt:.2f} 389 640)">{head(c,blink,mouth_,talk,look,happy,tired,hood,brow)}</g>'
    s+=over
    if sit:
        s=C.sitting(f'<g transform="rotate({lean:.2f} 389 1300)">{s}</g>',c['botc'] if c['bottom']!='shorts' else c['skin'],c['shoec'])
    return s
