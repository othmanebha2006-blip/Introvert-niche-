OL='#262433'; SK='#FDF7F2'; SKS='#EEDDD2'; SW=3
def P(d,fill,sw=SW): return f'<path d="{d}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
def L(d,col=OL,w=SW,op=1): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
def R(x,y,w,h,rx,fill,sw=SW): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def C(cx,cy,r,fill,sw=SW): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def E(cx,cy,rx,ry,fill,sw=0,op=1): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" opacity="{op}"/>'
HEAD='M40 122 Q40 62 100 60 Q160 62 160 122 Q160 166 140 180 Q122 190 100 190 Q78 190 60 180 Q40 166 40 122 Z'

def face(iris='#5C6B85',mood='smile',brow='calm'):
    s=''
    if mood=='happy':
        s+=L('M65 138 Q78 127 91 138',OL,4)+L('M109 138 Q122 127 135 138',OL,4)
    else:
        for side,cx in ((-1,78),(1,122)):
            s+=P(f'M{cx-13} 137 Q{cx} 126 {cx+13} 136 Q{cx} 147 {cx-13} 137 Z','#FFFFFF',0)
            s+=E(cx,137.5,7.6,8.6,iris)+E(cx,138,3.6,4.4,'#1C1A26')+C(cx+3,133.6,2.6,'#fff',0)+C(cx-2.6,141.2,1.2,'#fff',0)
            s+=E(cx,141.5,6,2.6,'#FFFFFF',0,.18)
            # upper lid with outer flick
            o=cx+side*15
            s+=L(f'M{cx-side*13} 137 Q{cx} 124.5 {cx+side*13} 135 L{o} 131.5',OL,3.6)
            s+=L(f'M{cx-8} 145.5 Q{cx} 148 {cx+8} 145.5',OL,1.4,.45)
    if brow=='calm': s+=P('M64 118 Q77 111 90 115 L90 118 Q77 115 64 121 Z',OL,1.2)+P('M136 118 Q123 111 110 115 L110 118 Q123 115 136 121 Z',OL,1.2)
    if brow=='soft': s+=P('M65 116 Q77 112 89 116 L89 119 Q77 116 65 119 Z',OL,1.2)+P('M135 116 Q123 112 111 116 L111 119 Q123 116 135 119 Z',OL,1.2)
    s+=E(64,155,9,4.5,'#F5AEBB',0,.5)+E(136,155,9,4.5,'#F5AEBB',0,.5)
    s+=L('M102 148 Q98 152 101.5 155',OL,1.7,.75)
    s+={'smile':L('M92 165 Q100 170 108 165',OL,2.4),'smirk':L('M93 166 Q102 168 109 161',OL,2.4),
        'open':P('M91 162 Q100 174 109 162 Z','#E26F7C',2.2),'calm':L('M95 166 Q100 167.5 105 166',OL,2.4)}[mood if mood!='happy' else 'open']
    return s

def hair(col,hl,crown,fringe,back='',strands=(),tufts=''):
    return dict(back=P(back,col) if back else '', front=P(crown+fringe,col)+''.join(L(d,hl,2.2,.95) for d in strands)+tufts)

def body(top,topD,pants,shoe,extra='',sleeves='long',pantsD=None):
    s=E(100,454,48,7,'#000',op=.12)
    s+=R(79,300,18,138,7,pants)+R(103,300,18,138,7,pants)
    if pantsD: s+=R(81,302,5,134,2,pantsD,0)+R(105,302,5,134,2,pantsD,0)
    s+=P('M73 438 Q73 427 88 427 Q100 429 100 441 L73 441 Z',shoe)+P('M100 441 Q100 429 112 427 Q127 427 127 438 L127 441 Z',shoe)
    for x in (38,145):
        if sleeves=='long':
            s+=R(x,204,17,118,8,top)+R(x+2,250,13,66,4,topD,0)
        else:
            s+=R(x+2,250,14,72,7,SK)+R(x-1,204,19,54,8,top)+R(x-1,248,19,12,5,topD)
    s+=C(46.5,328,8.5,SK)+C(153.5,328,8.5,SK)
    s+=P('M50 226 Q48 200 76 194 L124 194 Q152 200 150 226 L151 318 Q100 324 49 318 Z',top)
    s+=P('M53 226 L61 226 L61 316 L52 316 Z',topD,0)+P('M139 226 L147 226 L148 316 L139 316 Z',topD,0)
    s+=P('M90 180 L110 180 L110 198 Q100 204 90 198 Z',SKS,2.2)
    return s+extra

def openjacket(inner,innerD=None,neck='crew',lapel=None,col=None):
    s=P('M80 194 L120 194 L118 318 L82 318 Z',inner,2.4)
    if neck=='crew': s+=L('M84 196 Q100 208 116 196',OL,2.2)
    if neck=='v': s+=L('M84 196 L100 214 L116 196',OL,2.2)
    if neck=='turtle': s+=R(86,186,28,16,7,inner,2.4)
    if lapel: s+=P('M80 194 L94 230 L86 236 L74 204 Z',lapel,2.2)+P('M120 194 L106 230 L114 236 L126 204 Z',lapel,2.2)
    return s

def char(b,h,f,acc=''): return b+h['back']+P(HEAD,SK)+f+h['front']+acc

out=[]
# 1 Curtain bangs (middle part), black, open denim shirt over white tee
h1=hair('#24222D','#5C596C','M34 140 Q26 54 100 50 Q174 54 166 140 ',
 'Q160 112 146 100 Q138 118 130 128 Q128 108 120 96 Q112 102 104 90 L100 74 L96 90 Q88 102 80 96 Q72 108 70 128 Q62 118 54 100 Q40 112 34 140 Z',
 strands=['M100 76 Q80 82 64 104','M100 76 Q120 82 136 104','M70 66 Q84 58 98 58'])
out.append(('1','Curtain Bangs','open denim shirt · white tee',char(body('#5B84B8','#4A6FA0','#2A2C38','#FFFFFF',openjacket('#FFFFFF',lapel='#5B84B8')),h1,face('#3F4A60','smile'),C(42,150,3.4,'#E2E5EC',1.6))))
# 2 Two-block comma hair, dark brown, black turtleneck + camel coat
h2=hair('#3A2A24','#7A5A4A','M36 132 Q30 50 104 50 Q172 56 164 132 ',
 'Q160 104 144 94 Q132 104 120 100 Q112 112 98 108 Q86 120 78 132 Q84 112 80 100 Q66 104 56 116 Q44 120 36 132 Z',
 strands=['M120 60 Q138 66 150 88','M84 64 Q100 56 118 58'],
 tufts=P('M84 102 Q70 106 72 118 Q78 110 92 108 Z','#3A2A24',2.2))
out.append(('2','Comma Hair','camel coat · black turtleneck',char(body('#C99A6A','#B0845A','#2B2B33','#2B2B33',openjacket('#2B2B33',neck='turtle',lapel='#B98A5C')),h2,face('#6A4C3A','calm'))))
# 3 Messy textured fringe, ash brown, varsity jacket
h3=hair('#6E6158','#A39588','M34 134 Q28 50 100 48 Q172 50 166 134 ',
 'L158 112 L152 124 L146 100 L136 118 L128 96 L118 114 L110 92 L100 112 L92 92 L82 114 L74 96 L66 118 L58 102 L50 122 L42 110 Z',
 strands=['M70 70 Q86 58 104 58','M118 60 Q136 64 148 80'],
 tufts=P('M96 52 Q94 34 110 30 Q104 42 108 52 Z','#6E6158',2.2))
varsity=R(38,250,17,72,6,'#F4F1EA',0)+R(145,250,17,72,6,'#F4F1EA',0)+L('M38 250 L55 250 M145 250 L162 250',OL,2)+R(49,306,102,12,4,'#F4F1EA',2.2)+P('M60 236 L74 236 L74 256 L60 256 Z','#F4F1EA',2)
out.append(('3','Varsity Guy','green varsity jacket · white tee',char(body('#2F6B4F','#255840','#3B4A6B','#FFFFFF',openjacket('#FFFFFF')+varsity),h3,face('#5E5446','smirk'))))
# 4 Swept-up quiff, black, white shirt + black blazer
h4=hair('#1F1D27','#55536A','M38 128 Q34 64 70 54 Q80 30 122 36 Q154 44 150 58 Q168 76 162 128 ',
 'Q156 98 140 90 Q120 94 104 84 Q92 96 72 94 Q50 100 38 128 Z',
 strands=['M78 52 Q100 40 128 44','M84 64 Q106 56 132 62','M60 82 Q74 70 92 70'])
out.append(('4','Sharp Quiff','black blazer · white shirt',char(body('#2A2A33','#1E1E26','#2A2A33','#2B2B33',openjacket('#FFFFFF',neck='v',lapel='#34343F')),h4,face('#3C4458','smirk'))))
# 5 Wavy medium hair, chestnut, cream knit cardigan
h5=hair('#7A4A30','#B27A58','M34 150 Q24 52 100 48 Q176 52 166 150 ',
 'Q162 158 156 150 Q160 122 148 104 Q142 120 132 112 Q124 98 110 102 Q100 114 88 102 Q74 98 66 114 Q58 122 50 106 Q40 124 44 150 Q38 160 34 150 Z',
 strands=['M66 70 Q84 58 104 58','M116 60 Q138 66 150 92','M50 110 Q46 126 50 140','M150 110 Q154 126 150 140'])
knit=''.join(C(118,y,2.3,'#9C845E',1.4) for y in (232,258,284))+''.join(L(f'M{x} 308 L{x} 318','#BFAE8E',2) for x in range(56,148,7))
out.append(('5','Wavy Soft','cream cardigan · white tee',char(body('#EFE3CB','#D9C9A9','#9DBBDA','#FFFFFF',openjacket('#FFFFFF')+knit),h5,face('#7A5438','smile'))))
# 6 Side-swept fringe, black, leather jacket
h6=hair('#22202A','#5A586C','M36 134 Q30 52 104 50 Q172 54 164 134 ',
 'Q158 104 140 92 Q118 110 92 124 Q78 130 64 128 Q78 118 84 104 Q66 108 52 120 Q42 124 36 134 Z',
 strands=['M140 66 Q112 74 92 104','M120 58 Q96 64 74 90','M150 86 Q134 92 120 104'])
zip6=L('M85 200 L85 316','#C9CCD6',1.8)+L('M115 200 L115 316','#C9CCD6',1.8)
chain=L('M86 200 Q100 224 114 200','#D9C27A',2)
out.append(('6','Leather Jacket','black leather jacket · white tee',char(body('#2B2A30','#1D1C22','#3A4D73','#FFFFFF',openjacket('#FFFFFF',lapel='#33323A')+zip6+chain,pantsD='#33456A'),h6,face('#3E4458','calm'))))
# 7 Short textured crop, dark brown, navy windbreaker
h7=hair('#3A2C26','#75594A','M40 124 Q36 56 100 54 Q164 56 160 124 ',
 'Q154 100 146 96 L140 104 L132 92 L124 102 L114 90 L106 100 L96 88 L88 100 L78 90 L70 102 L62 94 Q46 100 40 124 Z',
 strands=['M66 72 Q84 62 104 62','M114 64 Q134 66 146 82'])
wb=L('M100 196 L100 318')+R(96,214,8,11,2,'#E6E6E6',1.8)+P('M52 250 L148 250 L148 258 L52 258 Z','#E8EDF5',0)+L('M80 194 L100 206 L120 194',OL,2.2)
out.append(('7','Clean Crop','navy windbreaker',char(body('#2F3D63','#26324F','#8A8F9C','#FFFFFF',wb),h7,face('#5A4637','happy'))))
# 8 Fluffy perm, light brown, mint oversized sweater
h8=hair('#9A6B4C','#C9987A','M32 140 Q20 50 100 44 Q180 50 168 140 ',
 'Q162 116 154 108 Q156 124 144 118 Q140 104 128 104 Q126 118 114 110 Q108 98 100 100 Q92 98 86 110 Q74 118 72 104 Q60 104 56 118 Q44 124 46 108 Q38 116 32 140 Z',
 strands=['M60 70 Q78 56 100 56','M112 56 Q134 60 148 78'],
 tufts=P('M40 92 Q30 92 30 104 Q36 98 42 104 Z','#9A6B4C',2.2)+P('M160 92 Q170 92 170 104 Q164 98 158 104 Z','#9A6B4C',2.2))
rib8=''.join(L(f'M{x} 308 L{x} 318','#7FB8A3',2) for x in range(56,148,7))+L('M82 196 Q100 210 118 196','#7FB8A3',2.4)
out.append(('8','Fluffy Perm','mint oversized sweater',char(body('#9ED6C0','#84C2AB','#F1EEE6','#FFFFFF',rib8),h8,face('#7A5A44','smile','soft'))))
# 9 Undercut with long swept top, black, denim jacket
h9=hair('#25232E','#5E5B70','M40 132 Q34 60 84 50 Q128 40 156 64 Q170 84 162 132 ',
 'Q160 106 150 96 Q130 102 110 96 Q90 92 74 100 Q66 90 70 76 Q54 86 48 104 Q42 116 40 132 Z',
 back='M40 124 Q40 98 50 96 L50 130 Z',
 strands=['M76 62 Q108 48 144 66','M84 76 Q112 66 140 80'])
den=L('M100 196 L100 318','#3E5F8C',2)+''.join(C(104,y,2,'#D9C27A',1.2) for y in (230,256,282))+P('M60 232 L80 232 L80 248 L60 248 Z','#4A6FA0',2)+P('M120 232 L140 232 L140 248 L120 248 Z','#4A6FA0',2)+L('M80 194 L100 210 L120 194',OL,2.2)
out.append(('9','Undercut','denim jacket · black jeans',char(body('#5B84B8','#4A6FA0','#2A2A33','#FFFFFF',den),h9,face('#3F4A60','smirk'),C(158,150,3.4,'#E2E5EC',1.6))))
# 10 Wolf cut, black, striped shirt + silver earrings
h10=hair('#22202B','#5A586C','M32 160 Q22 52 100 48 Q178 52 168 160 ',
 'L160 148 L158 120 Q150 110 146 104 L140 122 L130 100 L122 120 L112 96 L104 118 L96 96 L88 118 L78 100 L70 122 L62 104 Q50 110 42 120 L40 148 Z',
 strands=['M64 68 Q84 56 104 56','M116 58 Q136 62 150 80','M44 124 L46 150','M156 124 L154 150'])
stripes=''.join(L(f'M52 {y} L148 {y}','#FFFFFF',3.2) for y in range(214,316,14))+''.join(L(f'M39 {y} L54 {y} M146 {y} L161 {y}','#FFFFFF',3.2) for y in range(214,300,14))
out.append(('10','Wolf Cut','striped shirt · silver earrings',char(body('#2C3550','#232A40','#E8E3D8','#2B2B33',stripes+L('M82 196 Q100 208 118 196',OL,2.4)),h10,face('#3C4458','calm'),C(42,152,3.6,'#E2E5EC',1.6)+C(158,152,3.6,'#E2E5EC',1.6))))

cards=''.join(f'<div class="card"><div class="num">{n}</div><svg viewBox="10 14 180 451" width="230" height="576">{svg}</svg><div class="name">{name}</div><div class="sub">{sub}</div></div>' for n,name,sub,svg in out)
html=f'''<!DOCTYPE html><html><head><style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700;800&display=swap');
body{{margin:0;background:#FFE1EA;font-family:Montserrat,Arial,sans-serif;}}
h1{{text-align:center;color:#262433;font-weight:800;margin:26px 0 4px;font-size:40px}}
p.t{{text-align:center;color:#6b5a66;margin:0 0 16px;font-size:18px;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(5,270px);gap:20px;justify-content:center;padding:10px 30px 36px}}
.card{{border:4px solid #262433;border-radius:22px;box-shadow:6px 6px 0 #262433;padding:14px 10px 16px;text-align:center;position:relative;
background:repeating-linear-gradient(135deg,#E6F6EE 0 26px,#D7F0E3 26px 52px)}}
.card:nth-child(even){{background:repeating-linear-gradient(135deg,#FFF3E2 0 26px,#FDE8D0 26px 52px)}}
.num{{position:absolute;top:12px;left:12px;background:#F2D350;border:3px solid #262433;border-radius:10px;font-weight:800;font-size:22px;padding:2px 12px}}
.name{{display:inline-block;margin-top:2px;background:#3E4A63;color:#fff;font-weight:800;font-size:18px;padding:6px 14px;border-radius:9px;border:3px solid #262433}}
.sub{{margin-top:9px;font-weight:700;color:#4a4450;font-size:13.5px}}
</style></head><body><h1>10 attractive "YOU" characters</h1><p class="t">Reference-video style · young · one of them stars in every video</p><div class="grid">{cards}</div></body></html>'''
open('sheet.html','w').write(html)
