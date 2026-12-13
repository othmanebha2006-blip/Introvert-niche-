import math
OL='#262433'; SK='#FDF7F2'; SKS='#F1E2D8'; SW=3
def P(d,fill,sw=SW,extra=''): return f'<path d="{d}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def L(d,col=OL,w=SW,op=1): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
def R(x,y,w,h,rx,fill,sw=SW): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def C(cx,cy,r,fill,sw=SW): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def E(cx,cy,rx,ry,fill,sw=0,op=1): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" opacity="{op}"/>'
HEAD='M40 122 Q40 62 100 60 Q160 62 160 122 Q160 166 140 180 Q122 190 100 190 Q78 190 60 180 Q40 166 40 122 Z'

def eyes(kind='almond',iris='#6E7F96',blush=True,brow='normal'):
    s=''
    if kind=='happy':
        s+=L('M66 136 Q78 126 90 136',OL,4)+L('M110 136 Q122 126 134 136',OL,4)
    else:
        for cx in (78,122):
            s+=E(cx,136,12.5,9.5,'#FFFFFF',0)
            s+=C(cx,137,8.2,iris,0)+C(cx,137,4,'#1E1C28',0)+C(cx+3,133.5,2.6,'#fff',0)+C(cx-2.4,140,1.1,'#fff',0)
            d=f'M{cx-14} 135 Q{cx} 123 {cx+14} 134'
            s+=L(d,OL,4)
            s+=L(f'M{cx-9} 143 Q{cx} 146 {cx+9} 143',OL,1.6,.55)
    if brow=='normal': s+=L('M66 115 Q78 110 89 114',OL,2.6)+L('M111 114 Q122 110 134 115',OL,2.6)
    elif brow=='worried': s+=L('M67 113 Q78 112 89 117',OL,2.6)+L('M111 117 Q122 112 133 113',OL,2.6)
    if blush: s+=E(66,152,9,5,'#F6B3BE',0,.6)+E(134,152,9,5,'#F6B3BE',0,.6)
    return s
def nose(): return L('M101 147 Q97 151 101 154',OL,1.8,.8)
def mouth(k='smile'):
    return {'smile':L('M93 163 Q100 168 107 163',OL,2.4),'shy':L('M96 164 Q100 166 104 164',OL,2.4),
            'open':P('M93 158 Q100 170 107 158 Z','#E8737E',2.2),'flat':L('M95 161 L105 161',OL,2.4),
            'smirk':L('M93 165 Q101 167 108 160',OL,2.4)}[k]

def body(top,topD,pants,shoe,neck_extra='',top_extra='',sleeves='long',legs='pants',sock=None):
    s=E(100,452,46,7,'#000',op=.12)
    # legs (thin)
    if legs=='shorts':
        s+=R(80,322,16,112,7,SK)+R(104,322,16,112,7,SK)
        if sock: s+=R(80,396,16,38,5,sock)+R(104,396,16,38,5,sock)
        s+=P('M66 306 L134 306 L136 350 L103 350 L100 338 L97 350 L64 350 Z',pants)
    else:
        s+=R(79,300,18,136,7,pants)+R(103,300,18,136,7,pants)
    s+=P('M74 436 Q74 426 88 426 Q100 428 100 440 L74 440 Z',shoe)+P('M100 440 Q100 428 112 426 Q126 426 126 436 L126 440 Z',shoe)
    # arms
    if sleeves=='long':
        s+=R(38,204,17,116,8,top)+P('M40 250 L53 250 L53 316 Q46 320 40 316 Z',topD,0)
    else:
        s+=R(40,250,14,70,7,SK)+R(37,204,19,54,8,top)+R(37,248,19,12,5,topD)
    if sleeves=='long':
        s+=R(145,204,17,116,8,top)+P('M147 250 L160 250 L160 316 Q153 320 147 316 Z',topD,0)
    else:
        s+=R(146,250,14,70,7,SK)+R(144,204,19,54,8,top)+R(144,248,19,12,5,topD)
    s+=C(46,326,8.5,SK)+C(154,326,8.5,SK)
    # torso
    s+=P('M50 226 Q48 200 76 194 L124 194 Q152 200 150 226 L150 316 Q100 322 50 316 Z',top)
    s+=P('M54 222 L62 222 L62 314 L52 314 Z',topD,0)+P('M138 222 L146 222 L148 314 L138 314 Z',topD,0)
    s+=R(90,182,20,16,5,SKS,2.4)
    return s+top_extra+neck_extra

def hair_hl(paths,col): return ''.join(L(d,col,2.4,.9) for d in paths)
def char(body_s,back,front,face,acc=''):
    return body_s+back+P(HEAD,SK)+face+front+acc

H='#2A2833'; HH='#5E5C6E'
C10=[]
# 1 Quiet Introvert
hood=P('M58 200 Q100 236 142 200 Q134 186 100 186 Q66 186 58 200 Z','#7A7D88')
strings=L('M90 210 L89 236',"#F4F4F4",2.4)+L('M110 210 L111 236',"#F4F4F4",2.4)+C(89,239,2.6,'#fff',1.6)+C(111,239,2.6,'#fff',1.6)
pocket=P('M72 268 L128 268 L124 300 L76 300 Z','#62656F',2.4)
buds=L('M62 196 Q56 226 84 244',"#FFFFFF",2.2)+C(84,245,4,'#fff',2)
front1=P('M36 132 Q30 62 100 56 Q170 62 164 132 Q160 116 152 108 L150 126 Q140 108 130 104 L124 122 Q112 100 100 102 L96 122 Q84 102 72 106 L70 124 Q58 108 48 112 Q40 118 36 132 Z',H)
C10.append(('1','Quiet Introvert','grey hoodie · earbuds',char(body('#7A7D88','#62656F','#2E3142','#FFFFFF',top_extra=pocket+hood+strings+buds),'',front1+hair_hl(['M64 78 Q80 66 98 66','M110 68 Q128 70 140 82'],HH),eyes(iris='#5B6478')+nose()+mouth('shy'))))
# 2 Clean Classic
collar=P('M80 194 L100 214 L120 194 L128 204 L100 222 L72 204 Z','#FFFFFF',2.4)
btns=''.join(C(100,y,2.2,'#C7CAD3',1.4) for y in (236,258,280,302))
watch=R(143,292,22,9,3,'#2B2A33',2)+C(154,296,3,'#E8C25A',1.2)
front2=P('M38 124 Q34 62 96 56 Q168 56 164 124 Q156 92 128 88 Q104 92 90 86 Q80 100 60 100 Q44 106 38 124 Z',H)+P('M150 88 Q166 84 170 96 Q160 94 156 102 Z',H,2.4)
C10.append(('2','Clean Classic','white shirt · navy chinos · watch',char(body('#FFFFFF','#E3E6EE','#2E3B5E','#6B4433',top_extra=collar+btns,sleeves='long')+watch,'',front2+hair_hl(['M60 80 Q80 66 104 64','M118 66 Q140 70 152 86'],HH),eyes(iris='#4E5D73')+nose()+mouth('smile'))))
# 3 Cozy Glasses
B='#5B3A28'; BH='#8C6248'
rib=''.join(L(f'M{x} 306 L{x} 316','#B9A98E',2) for x in range(58,146,7))
front3=P('M36 128 Q30 60 100 56 Q170 60 164 128 L156 110 L148 120 L142 100 L130 112 L122 94 L110 108 L100 92 L90 108 L78 94 L70 112 L58 100 L52 120 L44 110 Z',B)
glasses=f'<circle cx="78" cy="137" r="15" fill="#fff" fill-opacity=".18" stroke="{OL}" stroke-width="3"/><circle cx="122" cy="137" r="15" fill="#fff" fill-opacity=".18" stroke="{OL}" stroke-width="3"/>'+L('M93 136 Q100 132 107 136')
C10.append(('3','Cozy Glasses Guy','cream sweater · round glasses',char(body('#F2E6D0','#DDCBAE','#7A5A45','#4A3326',top_extra=rib+L('M80 196 Q100 208 120 196','#B9A98E',2.4)),'',front3+hair_hl(['M62 82 Q78 70 96 68','M112 70 Q130 72 142 86'],BH),eyes(iris='#7A5236')+nose()+mouth('smile')+glasses)))
# 4 Streetwear
inner=P('M86 196 L114 196 L114 318 L86 318 Z','#FFFFFF',2.4)
cuffs=R(38,306,17,12,4,'#2B2A33',2.2)+R(145,306,17,12,4,'#2B2A33',2.2)
cap=P('M38 112 Q38 58 100 56 Q162 58 162 112 Z','#23252E')+P('M60 108 Q34 102 22 114 Q38 122 62 118 Z','#23252E',SW)+C(100,58,4,'#E04444',2)+L('M44 110 L156 110','#3A3D48',3)+P('M92 96 L108 96 L108 108 L92 108 Z','#E04444',2)
C10.append(('4','Streetwear Kid','red bomber · backwards cap',char(body('#D63B40','#B22E33','#24262C','#FFFFFF',top_extra=inner+cuffs+R(52,304,96,14,5,'#2B2A33',2.2)),'',cap+P('M40 112 L40 126 Q44 120 50 118 Z',H,0)+P('M160 112 L160 126 Q156 120 150 118 Z',H,0),eyes(iris='#4B3A2E')+nose()+mouth('smirk'))))
# 5 Sporty
zipl=L('M100 196 L100 316')+R(96,214,8,11,2,'#E6E6E6',1.8)
stripes=L('M44 210 L44 316','#FFFFFF',2.6)+L('M156 210 L156 316','#FFFFFF',2.6)
band=R(144,296,20,10,3,'#F2D350',2)
front5=P('M36 124 Q34 76 52 70 L50 46 L68 62 L76 36 L90 58 L102 30 L112 56 L128 36 L132 62 L150 48 L148 72 Q166 80 164 124 Q156 100 140 98 Q120 104 100 98 Q80 104 60 98 Q44 102 36 124 Z',H)
C10.append(('5','Sporty Guy','green track jacket · sweatband',char(body('#2E9B5A','#257E49','#8E93A0','#FFFFFF',top_extra=zipl+stripes+band+P('M80 194 L100 208 L120 194','none',2.4)),'',front5+hair_hl(['M64 80 Q76 70 90 70','M116 70 Q130 74 138 84'],HH),eyes('happy')+mouth('open'))))
# 6 Artsy
cardi=P('M86 196 L114 196 L114 318 L86 318 Z','#FFFFFF',2.4)+''.join(C(118,y,2.3,'#7A5B2A',1.4) for y in (230,256,282))
book=R(150,280,28,38,4,'#E86A8E',2.4)+L('M155 290 L173 290','#fff',2)
back6=P('M34 170 Q24 70 100 58 Q176 70 166 170 Q160 180 152 168 L150 140 L50 140 L48 168 Q40 180 34 170 Z',H)
front6=P('M36 140 Q28 62 100 56 Q172 62 164 140 Q156 108 140 100 Q134 116 118 104 Q104 100 92 110 Q78 98 62 104 Q48 112 36 140 Z',H)
C10.append(('6','Artsy Dreamer','mustard cardigan · sketchbook',char(body('#E6B13C','#C9962A','#9CBDE0','#F2F2F2',top_extra=cardi),back6,front6+hair_hl(['M62 80 Q78 68 96 66','M110 66 Q132 70 144 90'],HH),eyes(iris='#4E4A62')+nose()+mouth('smile'),book)))
# 7 Office
collar7=P('M82 194 L100 212 L118 194 L124 204 L100 220 L76 204 Z','#FFFFFF',2.4)
tie=P('M96 212 L104 212 L109 268 L100 280 L91 268 Z','#2C3A5E',2.4)
lan=L('M78 200 L92 266','#E04444',2.6)+L('M122 200 L108 266','#E04444',2.6)+R(88,264,24,30,3,'#FFFFFF',2.4)+R(93,270,14,8,2,'#9CBDE0',1.6)
front7=P('M38 122 Q36 70 70 60 Q84 40 116 44 Q140 48 134 62 Q164 72 162 122 Q156 96 136 90 Q116 96 98 88 Q82 98 62 96 Q44 102 38 122 Z',H)
C10.append(('7','Office Guy','light-blue shirt · loose tie · ID badge',char(body('#AFCBEA','#93B2D6','#6E7280','#3A2A22',top_extra=collar7+tie+lan,sleeves='short'),'',front7+hair_hl(['M80 56 Q98 46 118 50','M64 80 Q76 70 92 70'],HH),eyes(iris='#4E5D73',brow='worried')+nose()+mouth('smile'))))
# 8 Skater
BL='#D6A651'; BLH='#F0CB7E'
bandaid=R(126,150,16,7,3,'#F2C79B',1.6)
front8=P('M36 130 Q30 60 100 56 Q170 60 164 130 Q160 108 150 100 Q148 116 136 102 Q128 118 116 98 Q106 116 96 98 Q86 116 76 100 Q68 116 60 102 Q48 108 44 122 Z',BL)+P('M122 60 Q130 40 146 42 Q134 50 134 62 Z',BL,2.4)
C10.append(('8','Skater Chill','purple tee · shorts · band-aid',char(body('#8A6BC8','#7155AC','#2B2A33','#FFFFFF',top_extra=L('M80 196 Q100 208 120 196',OL,2.4),sleeves='short',legs='shorts',sock='#FFFFFF'),'',front8+hair_hl(['M62 82 Q78 70 94 68','M112 68 Q130 72 142 84'],BLH),eyes('happy')+mouth('open')+bandaid)))
# 9 Gamer
plaid=''.join(L(f'M{x} 302 L{x} 434','#C04848',2.2,.8) for x in (85,91,109,115))+''.join(L(f'M80 {y} L96 {y} M104 {y} L120 {y}','#C04848',2.2,.8) for y in (320,350,380,410))
pad=R(84,250,32,20,8,'#FFFFFF',2)+C(93,260,2.6,OL,0)+C(107,258,1.8,OL,0)+C(111,263,1.8,OL,0)
phones=L('M58 204 Q100 236 142 204',OL,7)+L('M58 204 Q100 236 142 204','#3E4152',3.6)+R(48,192,20,26,8,'#E04444',2.4)+R(132,192,20,26,8,'#E04444',2.4)
front9=P('M36 130 Q30 60 100 56 Q170 60 164 130 Q158 104 148 98 L150 116 Q136 100 126 98 L124 114 Q110 96 100 98 L96 116 Q84 98 72 102 L70 118 Q58 104 48 110 Q40 118 36 130 Z',H)+P('M96 60 Q90 34 106 28 Q102 44 110 56 Z',H,2.4)+P('M124 64 Q140 44 154 50 Q140 56 134 70 Z',H,2.4)+P('M62 70 Q46 56 38 62 Q50 66 54 78 Z',H,2.4)
C10.append(('9','Gamer Night Owl','navy hoodie · headphones · pajama pants',char(body('#33406B','#28335A','#3B3F4E','#FFFFFF',top_extra=pad+plaid+phones),'',front9+hair_hl(['M64 80 Q80 68 96 68'],HH),eyes(iris='#3E4A66')+nose()+mouth('smirk'))))
# 10 Soft Boy
LB='#B68761'; LBH='#D9AE88'
earring=C(42,150,3.6,'#D9DDE6',1.6)
rib10=''.join(L(f'M{x} 306 L{x} 316','#8FB1D9',2) for x in range(58,146,7))
front10=P('M36 136 Q28 60 100 56 Q172 60 164 136 Q160 104 140 96 Q120 92 104 106 Q100 96 96 106 Q80 92 60 96 Q40 104 36 136 Z',LB)
C10.append(('10','Soft Boy','pastel-blue sweater · earring',char(body('#AACBEF','#8FB1D9','#F3F0E8','#FFFFFF',top_extra=rib10+L('M80 196 Q100 208 120 196','#7E9FC6',2.4)),'',front10+hair_hl(['M60 84 Q76 68 94 68','M110 68 Q128 70 142 86'],LBH),eyes(iris='#8A6A52',brow='worried')+nose()+mouth('shy')+earring)))

cards=''
for n,name,sub,svg in C10:
    cards+=f'<div class="card"><div class="num">{n}</div><svg viewBox="10 20 180 445" width="230" height="569">{svg}</svg><div class="name">{name}</div><div class="sub">{sub}</div></div>'
html=f'''<!DOCTYPE html><html><head><style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700;800&display=swap');
body{{margin:0;background:#FFE1EA;font-family:Montserrat,Arial,sans-serif;}}
h1{{text-align:center;color:#262433;font-weight:800;margin:26px 0 4px;font-size:40px}}
p.t{{text-align:center;color:#6b5a66;margin:0 0 16px;font-size:18px;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(5,270px);gap:20px;justify-content:center;padding:10px 30px 36px}}
.card{{border:4px solid #262433;border-radius:22px;box-shadow:6px 6px 0 #262433;padding:14px 10px 16px;text-align:center;position:relative;
background:repeating-linear-gradient(135deg,#FFF3E2 0 26px,#FDE8D0 26px 52px)}}
.num{{position:absolute;top:12px;left:12px;background:#F2D350;border:3px solid #262433;border-radius:10px;font-weight:800;font-size:22px;padding:2px 12px}}
.name{{display:inline-block;margin-top:2px;background:#3E4A63;color:#fff;font-weight:800;font-size:18px;padding:6px 14px;border-radius:9px;border:3px solid #262433}}
.sub{{margin-top:9px;font-weight:700;color:#4a4450;font-size:13.5px}}
</style></head><body><h1>Pick your "YOU" character</h1><p class="t">Same style as the reference videos · one fixed guy for every video</p><div class="grid">{cards}</div></body></html>'''
open('sheet.html','w').write(html)
# comparison: my #2 and #5 next to the reference
open('cmp.html','w').write(f'<html><body style="margin:0;background:#fff;display:flex;gap:10px;align-items:flex-end"><img src="../ref_couple.jpg" height="650"><svg viewBox="10 20 180 445" width="260" height="643">{C10[1][3]}</svg><svg viewBox="10 20 180 445" width="260" height="643">{C10[4][3]}</svg></body></html>')
