OL='#2B2A33'; SK='#FFEFE4'; SKS='#F6D9C8'
def P(d,fill,sw=4,extra=''): return f'<path d="{d}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def R(x,y,w,h,rx,fill,sw=4): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def C(cx,cy,r,fill,sw=4): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{OL}" stroke-width="{sw}"/>'
def E(cx,cy,rx,ry,fill,sw=0,op=1): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" opacity="{op}"/>'

def face(kind='smile',brows=True,glasses=False):
    s=''
    for x in (80,120):
        s+=E(x,142,7.5,9.5,'#2B2A33')+E(x+2.5,138.5,2.8,3.2,'#fff')+E(x-2,146,1.3,1.5,'#fff')
    if brows: s+=f'<path d="M71 124 Q80 120 88 123 M112 123 Q120 120 129 124" stroke="{OL}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
    s+=E(68,157,8,5,'#F7A8B8',op=.75)+E(132,157,8,5,'#F7A8B8',op=.75)
    m={'smile':'M92 161 Q100 168 108 161','shy':'M95 162 Q100 165 105 162','grin':'M90 159 Q100 171 110 159 Z','smirk':'M92 163 Q102 166 109 159'}[kind]
    s+=f'<path d="{m}" stroke="{OL}" stroke-width="3" fill="{"#fff" if kind=="grin" else "none"}" stroke-linecap="round" stroke-linejoin="round"/>'
    if glasses:
        s+=f'<circle cx="80" cy="142" r="15" fill="#ffffff" fill-opacity=".15" stroke="{OL}" stroke-width="3.5"/><circle cx="120" cy="142" r="15" fill="#ffffff" fill-opacity=".15" stroke="{OL}" stroke-width="3.5"/><path d="M95 141 L105 141" stroke="{OL}" stroke-width="3.5"/>'
    return s

def body(top,pants,shoe='#FFFFFF',style='tee',extra=''):
    s=E(100,372,62,9,'#000',op=.12)
    # legs
    if style=='shorts':
        s+=R(70,300,26,48,8,SK)+R(104,300,26,48,8,SK)+R(68,322,30,26,6,'#FFFFFF')+R(102,322,30,26,6,'#FFFFFF')
        s+=R(62,280,76,40,10,pants)
    else:
        s+=R(66,282,32,72,10,pants)+R(102,282,32,72,10,pants)
    s+=E(80,360,20,10,shoe,4)+E(120,360,20,10,shoe,4)
    # arms
    s+=R(36,200,22,78,11,top)+R(142,200,22,78,11,top)
    s+=C(47,285,11,SK)+C(153,285,11,SK)
    # torso
    s+=P('M58 204 Q60 192 78 188 L122 188 Q140 192 142 204 L144 292 Q100 300 56 292 Z',top)
    s+=R(90,176,20,16,6,SK,3)
    return s+extra

def char(hair_back,hair_front,face_s,body_s,acc_front=''):
    head=C(100,140,56,SK)
    return body_s+hair_back+head+face_s+hair_front+acc_front

H='#2E2A35'
chars=[]
# 1 Quiet Introvert
hood=P('M66 196 Q100 232 134 196 Q128 178 100 176 Q72 178 66 196 Z','#6B6E78')
strings=f'<path d="M90 206 L88 236 M110 206 L112 236" stroke="#F2F2F2" stroke-width="3"/>'+C(88,238,3,'#F2F2F2',2)+C(112,238,3,'#F2F2F2',2)
pocket=P('M74 250 L126 250 L120 280 L80 280 Z','#5F626C',3)
earbuds=f'<path d="M70 192 Q62 215 82 230 M130 192 Q140 215 118 232" stroke="#FFFFFF" stroke-width="3" fill="none"/>'+C(82,231,4,'#fff',2)+C(118,233,4,'#fff',2)
chars.append(('1','Quiet Introvert','charcoal hoodie · earbuds',
 char(P('M44 150 Q40 80 100 76 Q160 80 156 150 L150 120 L50 120 Z',H),
      P('M46 138 Q44 78 100 76 Q156 78 154 138 L140 120 L128 134 L118 118 L104 136 L92 118 L80 134 L70 120 L58 136 Z',H),
      face('shy'),body('#6B6E78','#2F3140','#FFFFFF',extra=hood+pocket+strings+earbuds))))
# 2 Clean Classic
collar=P('M84 188 L100 206 L116 188 L124 196 L100 214 L76 196 Z','#FFFFFF',3)
btn=''.join(C(100,y,2.5,'#C9CCD6',1.5) for y in (226,246,266))
watch=R(140,268,26,10,3,'#B9BCC6',3)
chars.append(('2','Clean Classic','white shirt · navy chinos · watch',
 char('',P('M46 132 Q44 80 100 78 Q158 80 154 132 Q148 104 112 100 Q118 110 108 116 Q90 104 60 112 Q50 120 46 132 Z',H),
      face('smile'),body('#FFFFFF','#2C3A5E','#7A4E35',extra=collar+btn+watch))))
# 3 Cozy Glasses
rib=''.join(f'<path d="M{x} 282 L{x} 293" stroke="{OL}" stroke-width="2"/>' for x in range(66,140,8))
chars.append(('3','Cozy Glasses Guy','cream sweater · round glasses',
 char('',P('M44 138 Q38 76 100 74 Q162 76 156 138 L148 112 L136 126 L128 106 L114 122 L104 102 L92 122 L80 104 L70 124 L60 108 L52 130 Z','#5A3B2A'),
      face('smile',glasses=True),body('#F3E6CF','#7B5A44','#5A3B2A',extra=rib+P('M80 188 Q100 200 120 188','none',3)))))
# 4 Streetwear
inner=P('M86 192 L114 192 L114 292 L86 292 Z','#FFFFFF',3)
cuffs=R(36,268,22,10,4,'#2B2A33',3)+R(142,268,22,10,4,'#2B2A33',3)
cap=P('M48 116 Q52 76 100 74 Q148 76 152 116 Z','#22252E')+P('M60 112 Q40 108 30 118 Q44 124 62 120 Z','#22252E',4)+C(100,76,4,'#E04444',2)
chars.append(('4','Streetwear Kid','red bomber · backwards cap',
 char('', cap+P('M50 120 L150 120','none',3), face('smirk'),
      body('#D9393E','#23252B','#FFFFFF',extra=inner+cuffs+R(64,284,32,12,4,'#2B2A33',3)+R(104,284,32,12,4,'#2B2A33',3)))))
# 5 Sporty
zip_=f'<path d="M100 190 L100 292" stroke="{OL}" stroke-width="3"/>'+R(96,206,8,10,2,'#ddd',2)
stripes=f'<path d="M42 204 L42 270 M52 204 L52 270 M148 204 L148 270 M158 204 L158 270" stroke="#FFFFFF" stroke-width="3"/>'
band=R(141,260,24,12,4,'#FFD23F',3)
chars.append(('5','Sporty Guy','green track jacket · sweatband',
 char('',P('M46 128 Q48 84 64 92 L68 70 L82 86 L92 62 L102 84 L116 62 L122 86 L138 70 L138 92 Q154 84 154 128 Q130 108 100 108 Q70 108 46 128 Z',H),
      face('grin'),body('#2E9E5B','#8D929E','#FFFFFF',extra=zip_+stripes+band+P('M82 188 L100 200 L118 188','none',3)))))
# 6 Artsy
cardi=P('M86 190 L114 190 L114 292 L86 292 Z','#FFFFFF',3)+''.join(C(117,y,2.5,'#7A5B2A',1.5) for y in (220,244,268))
book=R(146,238,30,40,4,'#E86A8E',3)+P('M150 246 L172 246','none',2)
chars.append(('6','Artsy Dreamer','mustard cardigan · sketchbook',
 char(P('M42 170 Q34 84 100 76 Q166 84 158 170 Q150 178 146 160 L54 160 Q50 178 42 170 Z',H),
      P('M44 150 Q36 78 100 76 Q164 78 156 150 Q150 120 138 116 Q132 128 120 118 Q108 112 94 120 Q80 110 66 118 Q56 124 44 150 Z',H),
      face('smile'),body('#E8B33A','#9DBFE3','#F2F2F2',extra=cardi,),book)))
# 7 Office
collar2=P('M84 188 L100 204 L116 188 L122 196 L100 212 L78 196 Z','#FFFFFF',3)
tie=P('M96 204 L104 204 L108 252 L100 262 L92 252 Z','#2C3A5E',3)
lan=f'<path d="M80 194 L92 250 M120 194 L108 250" stroke="#E04444" stroke-width="3"/>'+R(88,248,24,30,3,'#FFFFFF',3)+R(93,254,14,9,2,'#9DBFE3',2)
chars.append(('7','Office Guy','light-blue shirt · loose tie · ID badge',
 char('',P('M46 130 Q44 80 92 74 Q96 62 116 66 Q160 78 154 130 Q150 104 120 98 Q96 104 74 102 Q52 108 46 130 Z',H),
      face('smile'),body('#AFCDEB','#6E7280','#3A2A22',extra=collar2+tie+lan))))
# 8 Skater
bandaid=R(120,150,16,8,3,'#F2C79B',2)
chars.append(('8','Skater Chill','purple tee · shorts · band-aid',
 char('',P('M44 134 Q40 78 100 74 Q160 78 156 134 L150 108 Q140 120 134 104 Q124 120 112 100 Q104 118 92 100 Q80 120 70 102 Q62 118 52 106 Z','#C9A055'),
      face('grin')+bandaid,body('#8B6CC9','#2B2A33','#FFFFFF',style='shorts',extra=P('M82 188 Q100 200 118 188','none',3)))))
# 9 Gamer
plaid=''.join(f'<path d="M{x} 284 L{x} 352" stroke="#C94C4C" stroke-width="3" opacity=".8"/>' for x in (74,88,110,124))+''.join(f'<path d="M66 {y} L134 {y}" stroke="#C94C4C" stroke-width="3" opacity=".8"/>' for y in (300,320,340))
pad=R(84,232,32,20,8,'#FFFFFF',2.5)+C(93,242,3,OL,0)+C(108,240,2,OL,0)+C(112,245,2,OL,0)
phones=P('M60 198 Q100 232 140 198','none',7)+R(50,186,20,24,8,'#E04444',3)+R(130,186,20,24,8,'#E04444',3)
chars.append(('9','Gamer Night Owl','navy hoodie · headphones · pajama pants',
 char('',P('M44 136 Q40 78 100 74 Q160 78 156 136 L150 110 Q142 122 136 104 Q126 120 114 100 Q104 118 92 100 Q82 120 70 102 Q62 120 52 108 Z',H)+P('M96 76 Q92 56 104 50 Q102 62 108 72 Z',H,3)+P('M120 80 Q134 62 146 66 Q134 72 128 84 Z',H,3)+P('M70 84 Q58 70 50 74 Q60 80 64 90 Z',H,3),
      face('smirk'),body('#33406B','#3B3F4E','#FFFFFF',extra=pad+plaid+phones))))
# 10 Soft Boy
earring=C(46,160,4,'#D9DDE6',2)
chars.append(('10','Soft Boy','pastel-blue sweater · earring',
 char('',P('M44 142 Q36 76 100 74 Q164 76 156 142 Q150 110 128 104 Q114 104 102 116 Q96 102 76 104 Q52 110 44 142 Z','#B98A62'),
      face('shy')+earring,body('#A9CCF0','#F4F1EA','#FFFFFF',extra=P('M80 188 Q100 200 120 188','none',3)+''.join(f'<path d="M{x} 282 L{x} 293" stroke="{OL}" stroke-width="2"/>' for x in range(66,140,8))))))

cards=''
for n,name,sub,svg in chars:
    cards+=f'''<div class="card"><div class="num">{n}</div><svg viewBox="20 50 160 335" width="240" height="502">{svg}</svg><div class="name">{name}</div><div class="sub">{sub}</div></div>'''
html=f'''<!DOCTYPE html><html><head><style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700;800&display=swap');
body{{margin:0;background:#FFE3EC;font-family:Montserrat,Arial,sans-serif;}}
h1{{text-align:center;color:#2B2A33;font-weight:800;margin:28px 0 6px;font-size:40px}}
p.t{{text-align:center;color:#6b5a66;margin:0 0 18px;font-size:18px;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(5,280px);gap:22px;justify-content:center;padding:10px 30px 40px}}
.card{{background:#fff;border:4px solid #2B2A33;border-radius:22px;box-shadow:6px 6px 0 #2B2A33;padding:16px 10px 18px;text-align:center;position:relative;
background-image:radial-gradient(#FFD6E3 2px,transparent 2px);background-size:22px 22px}}
.num{{position:absolute;top:12px;left:12px;background:#F2D350;border:3px solid #2B2A33;border-radius:10px;font-weight:800;font-size:22px;padding:2px 12px}}
.name{{display:inline-block;margin-top:6px;background:#2B2A33;color:#fff;font-weight:800;font-size:19px;padding:6px 14px;border-radius:10px}}
.sub{{margin-top:10px;font-weight:700;color:#4a4450;font-size:14px}}
</style></head><body><h1>Pick your "YOU" character</h1><p class="t">One fixed main guy for every video · the woman changes each episode</p><div class="grid">{cards}</div></body></html>'''
open('/tmp/claude-0/s/957421710891/scratchpad/chars/sheet.html','w').write(html)
