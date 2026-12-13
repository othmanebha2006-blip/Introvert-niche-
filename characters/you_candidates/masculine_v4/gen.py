OL='#262433'; SK='#FCF4EE'; SKS='#EAD6C9'; SW=3
def P(d,fill,sw=SW): return f'<path d="{d}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
def L(d,col=OL,w=SW,op=1): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
def R(x,y,w,h,rx,fill,sw=SW): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def C(cx,cy,r,fill,sw=SW): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def E(cx,cy,rx,ry,fill,sw=0,op=1): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" opacity="{op}"/>'
# squarer jaw, flatter chin
HEAD='M42 118 Q42 60 100 58 Q158 60 158 118 Q158 150 150 166 Q140 184 116 190 Q100 193 84 190 Q60 184 50 166 Q42 150 42 118 Z'
EARS=P('M44 128 Q34 126 35 140 Q37 152 47 150 Z',SK,2.6)+P('M156 128 Q166 126 165 140 Q163 152 153 150 Z',SK,2.6)

def face(iris='#4E5A70',mood='smile'):
    s=''
    if mood=='happy':
        s+=L('M66 140 Q79 132 91 140',OL,4)+L('M109 140 Q121 132 134 140',OL,4)
    else:
        for cx in (79,121):
            s+=P(f'M{cx-12} 140 Q{cx} 131 {cx+12} 139 Q{cx} 147 {cx-12} 140 Z','#FFFFFF',0)
            s+=E(cx,140,6.2,6.6,iris)+E(cx,140.4,3,3.4,'#1C1A26')+C(cx+2.4,137.4,2,'#fff',0)
            s+=L(f'M{cx-13} 140 Q{cx} 129 {cx+13} 138',OL,3.6)
    # thick straight brows, slightly angled to center
    s+=P('M63 119 Q76 116 90 121 Q92 124 90 126 Q76 122 64 125 Q61 122 63 119 Z',OL,1.2)+P('M137 119 Q124 116 110 121 Q108 124 110 126 Q124 122 136 125 Q139 122 137 119 Z',OL,1.2)
    s+=L('M102 146 L98 155 L103 156',OL,1.9,.8)
    s+={'smile':L('M92 167 Q100 171 109 166',OL,2.5),'smirk':L('M92 168 Q102 170 110 163',OL,2.5),
        'calm':L('M94 167 L106 167',OL,2.5),'open':P('M90 164 Q100 175 110 164 Z','#FFFFFF',2.3)}[mood if mood!='happy' else 'open']
    s+=L('M84 184 Q100 189 116 184',OL,1.4,.25)  # jaw hint
    return s

def body(top,topD,pants,shoe,extra='',sleeves='long',pantsD=None):
    s=E(100,456,54,7,'#000',op=.12)
    s+=R(76,300,21,140,7,pants)+R(103,300,21,140,7,pants)
    if pantsD: s+=R(78,302,6,136,2,pantsD,0)+R(105,302,6,136,2,pantsD,0)
    s+=P('M70 440 Q70 428 86 428 Q100 430 100 443 L70 443 Z',shoe)+P('M100 443 Q100 430 114 428 Q130 428 130 440 L130 443 Z',shoe)
    for x in (30,151):
        if sleeves=='long':
            s+=R(x,204,19,120,8,top)+R(x+2,252,15,66,4,topD,0)
        else:
            s+=R(x+2,252,16,72,7,SK)+R(x-1,202,21,56,8,top)+R(x-1,250,21,12,5,topD)
    s+=C(39.5,330,9.5,SK)+C(160.5,330,9.5,SK)
    s+=P('M44 228 Q42 198 74 194 L126 194 Q158 198 156 228 L154 318 Q100 324 46 318 Z',top)
    s+=P('M47 228 L56 228 L56 316 L48 316 Z',topD,0)+P('M144 228 L153 228 L152 316 L144 316 Z',topD,0)
    s+=P('M86 178 L114 178 L114 198 Q100 205 86 198 Z',SKS,2.3)
    return s+extra

def inner(col,neck='crew',lapel=None):
    s=P('M80 194 L120 194 L118 318 L82 318 Z',col,2.4)
    s+={'crew':L('M84 196 Q100 207 116 196',OL,2.2),'v':L('M84 196 L100 214 L116 196',OL,2.2),'turtle':R(85,184,30,16,6,col,2.4),'none':''}[neck]
    if lapel: s+=P('M80 194 L94 232 L86 238 L72 204 Z',lapel,2.2)+P('M120 194 L106 232 L114 238 L128 204 Z',lapel,2.2)
    return s

def H(col,hl,d,strands=(),extra=''): return P(d,col)+''.join(L(x,hl,2.3,.95) for x in strands)+extra
def char(b,hair,f,acc=''): return b+EARS+P(HEAD,SK)+f+hair+acc

D='#23212C'; DH='#5B596C'; BR='#3E2C24'; BRH='#7A5948'
out=[]
# 1 Textured quiff (short sides)
out.append(('1','Textured Quiff','white tee · open denim shirt',char(body('#5880B4','#486C9C','#2A2C38','#FFFFFF',inner('#FFFFFF',lapel='#5880B4')),
 H(D,DH,'M44 118 Q42 72 62 60 Q70 40 92 44 L98 30 L108 44 Q122 34 132 46 L142 40 L140 56 Q158 68 156 118 Q152 98 140 92 Q118 96 100 90 Q78 96 62 94 Q48 100 44 118 Z',['M70 56 Q92 44 118 48','M76 70 Q100 62 128 66']),face('#3E485C','smile'))))
# 2 Classic side part
out.append(('2','Side Part','white shirt · navy suit',char(body('#2E3A5C','#243052','#2E3A5C','#2B2B33',inner('#FFFFFF','v','#36446A')+P('M96 212 L104 212 L108 262 L100 270 L92 262 Z','#7A2E3A',2.2)),
 H(D,DH,'M44 120 Q40 64 96 54 Q150 52 158 98 Q160 108 156 120 Q150 96 132 88 Q112 92 82 88 Q60 94 48 108 Q46 112 44 120 Z',['M82 64 Q110 56 140 70','M66 78 Q80 70 96 70'],L('M80 60 Q76 72 82 88',DH,2.2)),face('#3B4352','smirk'))))
# 3 Short spiky
out.append(('3','Short Spiky','black hoodie',char(body('#2D2C33','#222128','#3A4A6C','#FFFFFF',P('M62 202 Q100 232 138 202 Q132 188 100 188 Q68 188 62 202 Z','#38373F')+L('M90 212 L89 236','#E8E8E8',2.2)+L('M110 212 L111 236','#E8E8E8',2.2)+P('M70 270 L130 270 L126 302 L74 302 Z','#25242B',2.2)),
 H(D,DH,'M44 120 Q42 80 54 70 L50 50 L66 60 L72 38 L86 54 L98 30 L108 52 L122 34 L128 56 L146 46 L144 70 Q158 82 156 120 Q150 100 138 96 L130 104 L120 94 L110 104 L100 92 L90 104 L80 94 L70 104 L62 96 Q48 100 44 120 Z',['M70 70 Q84 62 100 62']),face('#4A3C30','smirk'))))
# 4 Slicked back
out.append(('4','Slicked Back','black turtleneck · camel coat',char(body('#C49668','#AA7F55','#2B2B33','#2B2B33',inner('#2B2B33','turtle','#B48658')),
 H(BR,BRH,'M44 118 Q42 62 100 52 Q158 62 156 118 Q152 92 140 84 Q120 80 100 82 Q80 80 60 84 Q48 92 44 118 Z',['M64 80 Q84 60 110 58','M88 84 Q108 62 136 66','M110 84 Q128 70 146 84']),face('#5C4433','calm'))))
# 5 Buzz fade
out.append(('5','Buzz Fade','white tee · gold chain',char(body('#FFFFFF','#E6E8EE','#5E6B54','#FFFFFF',L('M80 196 Q100 208 120 196',OL,2.4)+L('M80 198 Q100 228 120 198','#D7B65A',2.2),sleeves='short',pantsD='#53604A'),
 H(D,DH,'M46 112 Q46 62 100 60 Q154 62 154 112 Q150 98 140 94 Q100 88 60 94 Q50 98 46 112 Z',[],P('M46 112 Q48 98 60 94 L58 120 Q50 120 46 112 Z','#6E6C78',0)+P('M154 112 Q152 98 140 94 L142 120 Q150 120 154 112 Z','#6E6C78',0)),face('#4A3C30','smile'))))
# 6 Messy short (brown)
out.append(('6','Messy Short','green bomber jacket',char(body('#4E6B4A','#3F583C','#2A2A33','#FFFFFF',inner('#F2F0EA')+R(30,310,19,12,4,'#2B2A33',2)+R(151,310,19,12,4,'#2B2A33',2)+R(46,306,108,13,5,'#2B2A33',2.2)),
 H(BR,BRH,'M44 120 Q38 62 100 54 Q162 62 156 120 Q150 100 142 96 Q138 108 128 98 Q122 110 112 96 Q104 108 96 96 Q86 108 80 96 Q70 108 62 98 Q50 104 44 120 Z',['M64 72 Q82 60 102 60','M114 60 Q134 64 146 80'],P('M112 56 Q120 40 134 42 Q124 48 124 58 Z',BR,2.2)),face('#5A4638','smile'))))
# 7 Pompadour
out.append(('7','Pompadour','leather jacket · white tee',char(body('#2A292F','#1C1B21','#34456A','#2B2B33',inner('#FFFFFF',lapel='#33323A')+L('M85 200 L85 316','#C9CCD6',1.6)+L('M115 200 L115 316','#C9CCD6',1.6),pantsD='#2E3E60'),
 H(D,DH,'M44 120 Q42 82 58 70 Q58 40 96 34 Q138 30 150 56 Q160 72 156 120 Q152 98 140 92 Q120 88 100 90 Q78 88 60 94 Q48 100 44 120 Z',['M66 56 Q92 38 126 42','M70 70 Q98 56 140 62']),face('#3E485C','smirk'))))
# 8 Short curly
curls=''.join(C(x,y,7,BR,2.2) for x,y in [(58,76),(72,64),(88,56),(104,54),(120,58),(136,66),(148,80),(64,90),(84,78),(104,74),(124,80),(142,94)])
out.append(('8','Short Curly','navy knit sweater',char(body('#2F3D63','#26324F','#C9B79A','#FFFFFF',''.join(L(f'M{x} 308 L{x} 318','#495A85',2) for x in range(52,150,7))+L('M82 196 Q100 208 118 196','#495A85',2.4)),
 H(BR,BRH,'M44 120 Q40 66 100 56 Q160 66 156 120 Q150 100 140 96 Q120 92 100 94 Q80 92 60 96 Q50 100 44 120 Z',[],curls),face('#5A4638','happy'))))
# 9 Undercut, long top swept
out.append(('9','Undercut','denim jacket · black jeans',char(body('#5880B4','#486C9C','#25252D','#FFFFFF',L('M100 196 L100 318','#3E5F8C',2)+''.join(C(104,y,2,'#D9C27A',1.2) for y in (232,258,284))+P('M58 234 L80 234 L80 250 L58 250 Z','#486C9C',2)+P('M120 234 L142 234 L142 250 L120 250 Z','#486C9C',2)+L('M80 194 L100 210 L120 194',OL,2.2)),
 H(D,DH,'M48 104 Q52 62 92 52 Q138 44 156 70 Q162 84 156 112 Q150 96 140 94 Q120 98 100 92 Q84 90 72 96 Q66 86 70 74 Q58 84 52 100 Z',['M74 62 Q108 50 144 70','M82 76 Q112 66 140 82'],P('M44 120 Q44 104 50 100 L54 124 Z','#6E6C78',0)),face('#3E485C','calm'))))
# 10 Crew cut + light stubble
stub=''.join(C(x,y,.9,'#8A7F86',0) for x,y in [(84,176),(90,180),(96,182),(104,182),(110,180),(116,176),(88,172),(112,172),(100,178),(78,170),(122,170)])
out.append(('10','Crew Cut','grey sweatshirt · white collar',char(body('#9AA0AC','#868C99','#2E3446','#FFFFFF',P('M80 194 L100 208 L120 194 L124 202 L100 216 L76 202 Z','#FFFFFF',2.2)+''.join(L(f'M{x} 308 L{x} 318','#7C828E',2) for x in range(52,150,7))),
 H(BR,BRH,'M46 116 Q44 64 100 58 Q156 64 154 116 Q150 96 138 90 L128 96 L118 88 L108 94 L98 86 L88 94 L78 88 L68 96 Q50 100 46 116 Z',['M70 72 Q88 64 108 64']),face('#5A4638','smile'),stub)))

cards=''.join(f'<div class="card"><div class="num">{n}</div><svg viewBox="14 18 172 448" width="230" height="599">{svg}</svg><div class="name">{name}</div><div class="sub">{sub}</div></div>' for n,name,sub,svg in out)
html=f'''<!DOCTYPE html><html><head><style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700;800&display=swap');
body{{margin:0;background:#E3ECF7;font-family:Montserrat,Arial,sans-serif;}}
h1{{text-align:center;color:#262433;font-weight:800;margin:26px 0 4px;font-size:40px}}
p.t{{text-align:center;color:#55607a;margin:0 0 16px;font-size:18px;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(5,270px);gap:20px;justify-content:center;padding:10px 30px 36px}}
.card{{border:4px solid #262433;border-radius:22px;box-shadow:6px 6px 0 #262433;padding:14px 10px 16px;text-align:center;position:relative;
background:repeating-linear-gradient(135deg,#E6F6EE 0 26px,#D7F0E3 26px 52px)}}
.card:nth-child(even){{background:repeating-linear-gradient(135deg,#FFF3E2 0 26px,#FDE8D0 26px 52px)}}
.num{{position:absolute;top:12px;left:12px;background:#F2D350;border:3px solid #262433;border-radius:10px;font-weight:800;font-size:22px;padding:2px 12px}}
.name{{display:inline-block;margin-top:2px;background:#3E4A63;color:#fff;font-weight:800;font-size:18px;padding:6px 14px;border-radius:9px;border:3px solid #262433}}
.sub{{margin-top:9px;font-weight:700;color:#4a4450;font-size:13.5px}}
</style></head><body><h1>10 attractive young men</h1><p class="t">Reference-video style · masculine · pick your "YOU" character</p><div class="grid">{cards}</div></body></html>'''
open('sheet.html','w').write(html)
