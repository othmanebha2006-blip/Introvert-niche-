import sys; sys.path.insert(0,'../face'); import face as F
OL='#262433'; SW=3
SK='#DFA67C'; SKD='#C68A62'; SKL='#EDC3A2'
MR='#7A2230'; MRD='#5E1824'; WH='#FBF8F4'; WHD='#E4DED8'
HA='#F3EAD0'; HAD='#D9C79C'; HAL='#FFFFFF'
def P(d,fill,sw=SW,extra=''): return f'<path d="{d}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def L(d,col=OL,w=SW,op=1): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
def R(x,y,w,h,rx,fill,sw=SW,extra=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}" {extra}/>'
def C(cx,cy,r,fill,sw=SW): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def E(cx,cy,rx,ry,fill,sw=0,op=1): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" opacity="{op}"/>'
DEFS=f'''<defs>
<pattern id="sh" patternUnits="userSpaceOnUse" width="10" height="30" y="206"><rect width="10" height="15" fill="{MR}"/><rect y="15" width="10" height="15" fill="{WH}"/></pattern>
<pattern id="sv" patternUnits="userSpaceOnUse" width="30" height="10" x="6"><rect width="15" height="10" fill="{MR}"/><rect x="15" width="15" height="10" fill="{WH}"/></pattern>
</defs>'''
HEAD='M42 118 Q42 60 100 58 Q158 60 158 118 Q158 150 150 166 Q140 184 116 190 Q100 193 84 190 Q60 184 50 166 Q42 150 42 118 Z'
EARS=P('M44 128 Q34 126 35 140 Q37 152 47 150 Z',SK,2.6)+P('M156 128 Q166 126 165 140 Q163 152 153 150 Z',SK,2.6)
HAIR=(P('M44.0 127.5 L40.0 122.7 L42.2 116.7 L39.1 111.2 L42.3 105.7 L40.3 99.7 L44.4 95.0 L43.4 88.7 L48.3 84.8 L48.5 78.4 L54.0 75.5 L55.3 69.2 L61.2 67.4 L63.6 61.5 L69.7 60.8 L73.1 55.5 L79.2 56.0 L83.5 51.4 L89.4 53.0 L94.4 49.3 L100.0 52.0 L105.6 49.3 L110.6 53.0 L116.5 51.4 L120.8 56.0 L126.9 55.5 L130.3 60.8 L136.4 61.5 L138.8 67.4 L144.7 69.2 L146.0 75.5 L151.5 78.4 L151.7 84.8 L156.6 88.7 L155.6 95.0 L159.7 99.7 L157.7 105.7 L160.9 111.2 L157.8 116.7 L160.0 122.7 L156.0 127.5 Q150 100 142 98 L136 104 L130 97 L122 102 L114 95 L106 101 L98 94 L90 101 L82 95 L74 102 L66 97 L58 103 Q50 104 46 114 Z',HA)
      +P('M44 118 Q46 106 52 104 L54 128 Q46 126 44 118 Z',HAD,0)+P('M156 118 Q154 106 148 104 L146 128 Q154 126 156 118 Z',HAD,0)
      +''.join(L(d,HAD,2,.9) for d in ['M66 70 L70 80','M80 62 L83 74','M96 58 L97 70','M112 58 L111 70','M126 62 L123 74','M138 70 L134 80','M74 84 L78 92','M100 80 L100 88','M124 84 L120 92'])
      +L('M70 70 Q86 60 106 60',HAL,2.4,.9))

def face(mood='smirk'):
    s=''
    if mood=='happy':
        s+=L('M66 141 Q79 133 91 141',OL,4)+L('M109 141 Q121 133 134 141',OL,4)
    else:
        for cx in (79,121):
            s+=P(f'M{cx-12} 141 Q{cx} 133 {cx+12} 140 Q{cx} 147 {cx-12} 141 Z','#FFFFFF',0)
            s+=E(cx,141,6,6.2,'#4A3024')+E(cx,141.3,3,3.2,'#1A1412')+C(cx+2.3,138.6,1.9,'#fff',0)
            s+=L(f'M{cx-13} 141 Q{cx} 130 {cx+13} 139',OL,3.8)   # hooded lid
            s+=L(f'M{cx-10} 135 Q{cx} 129 {cx+10} 134',SKD,1.6,.8)  # crease
    s+=P('M63 120 Q76 116 91 121 Q93 124 91 127 Q76 123 64 126 Q60 123 63 120 Z','#3A2A22',1.2)+P('M137 120 Q124 116 109 121 Q107 124 109 127 Q124 123 136 126 Q140 123 137 120 Z','#3A2A22',1.2)
    s+=L('M101 146 Q97 154 96 157 Q100 160 105 157',OL,1.9,.85)
    lip='#B9776A'
    if mood=='smirk': s+=P('M90 168 Q100 165 112 163 Q108 173 100 174 Q92 173 90 168 Z',lip,1.8)+L('M90 168 Q101 167 112 163',OL,2.2)
    elif mood=='smile': s+=P('M89 167 Q100 171 111 167 Q107 176 100 176 Q93 176 89 167 Z',lip,1.8)+L('M89 167 Q100 171 111 167',OL,2.2)
    elif mood=='calm': s+=P('M91 168 Q100 166 109 168 Q106 175 100 175 Q94 175 91 168 Z',lip,1.8)+L('M91 168 Q100 167 109 168',OL,2.2)
    elif mood=='happy': s+=P('M88 164 Q100 168 112 164 Q108 178 100 178 Q92 178 88 164 Z','#FFFFFF',2.2)
    s+=L('M82 186 Q100 191 118 186',OL,1.4,.25)
    return s

def legs(pants,pantsD,shoe,sole='#FFFFFF',boot=False):
    s=E(100,458,56,7,'#000',op=.12)
    s+=R(76,300,21,140,7,pants)+R(103,300,21,140,7,pants)+R(78,302,6,136,2,pantsD,0)+R(105,302,6,136,2,pantsD,0)
    if boot: s+=R(74,412,25,30,6,shoe)+R(101,412,25,30,6,shoe)
    s+=P('M68 440 Q68 428 86 428 Q100 430 100 444 L68 444 Z',shoe)+P('M100 444 Q100 430 114 428 Q132 428 132 440 L132 444 Z',shoe)
    s+=R(66,440,35,6,3,sole,2.2)+R(99,440,35,6,3,sole,2.2)
    return s

TORSO='M44 228 Q42 198 74 194 L126 194 Q158 198 156 228 L154 320 Q100 326 46 320 Z'
def torso(backpack=True):
    s=P(TORSO,'url(#sh)')+P('M48 228 L56 228 L56 318 L48 318 Z','#000',0,'opacity=".12"')+P('M144 228 L152 228 L152 318 L144 318 Z','#000',0,'opacity=".12"')
    s+=P(TORSO,'none')
    s+=R(92,194,16,48,3,WH,2.2)+C(100,210,2,'#D8D2CC',1.2)+C(100,226,2,'#D8D2CC',1.2)
    s+=P('M86 178 L114 178 L114 196 Q100 202 86 196 Z',SKD,2.3)
    s+=P('M76 192 L100 200 L88 220 Z',WH,2.4)+P('M124 192 L100 200 L112 220 Z',WH,2.4)
    # crest (on his left chest = viewer's right)
    s+=P('M116 226 L134 226 L134 238 Q134 247 125 250 Q116 247 116 238 Z','#C8303A',2)+P('M125 226 L125 250 M116 237 L134 237','none',1.4)+P('M118 222 L120.5 217 L125 221 L129.5 217 L132 222 Z','#E2B84A',1.6)
    if backpack: s+=R(58,194,12,120,4,'#25242A',2.4)+R(130,194,12,120,4,'#25242A',2.4)
    return s

def arm_down(x): return R(x,204,19,122,8,'url(#sh)')+R(x,204,19,122,8,'none')+C(x+9.5,332,9.5,SK)
def arms(pose):
    s=''
    if pose in('down','pockets'):
        if pose=='down': s+=arm_down(30)+arm_down(151)
        else:
            s+=R(32,204,19,104,8,'url(#sh)')+R(32,204,19,104,8,'none')+R(149,204,19,104,8,'url(#sh)')+R(149,204,19,104,8,'none')
            s+=L('M52 300 Q60 296 68 304',OL,2.2)+L('M148 300 Q140 296 132 304',OL,2.2)
    elif pose=='crossed':
        s+=R(30,204,19,90,8,'url(#sh)')+R(30,204,19,90,8,'none')+R(151,204,19,90,8,'url(#sh)')+R(151,204,19,90,8,'none')
        s+=C(140,268,9,SK)+C(60,288,9,SK)
        s+=R(30,276,140,24,11,'url(#sv)')+R(30,276,140,24,11,'none')
        s+=R(36,258,134,24,11,'url(#sv)')+R(36,258,134,24,11,'none')
    elif pose=='wave':
        s+=arm_down(30)
        s+=f'<g transform="rotate(14 160 214)">'+R(151,124,19,96,8,'url(#sh)')+R(151,124,19,96,8,'none')+'</g>'
        s+=C(183,120,10.5,SK)+L('M176 108 L174 100 M183 106 L183 98 M190 108 L192 100',OL,2)
    elif pose=='strap':
        s+=arm_down(30)
        s+=R(151,204,19,66,8,'url(#sh)')+R(151,204,19,66,8,'none')
        s+=f'<g transform="rotate(62 160 262)">'+R(151,256,19,64,8,'url(#sv)')+R(151,256,19,64,8,'none')+'</g>'
        s+=C(136,234,9.5,SK)
    elif pose=='peace':
        s+=arm_down(30)
        s+=f'<g transform="rotate(14 160 214)">'+R(151,128,19,92,8,'url(#sh)')+R(151,128,19,92,8,'none')+'</g>'
        s+=R(174,94,7,24,3.5,SK,2.2)+R(184,92,7,26,3.5,SK,2.2)+C(183,124,10.5,SK)
    return s

def char(mood,pose,pants,pantsD,shoe,sole='#FFFFFF',backpack=True,boot=False):
    s=DEFS+legs(pants,pantsD,shoe,sole,boot)
    if pose=='crossed': s+=torso(backpack)+arms(pose)
    else: s+=arms(pose)+torso(backpack) if pose in('down','pockets') else torso(backpack)+arms(pose)
    if pose in ('down','pockets'):  # draw arms over torso for these
        s=DEFS+legs(pants,pantsD,shoe,sole,boot)+torso(backpack)+arms(pose)
    s+=F.head(mood)
    return s

V=[('1','Arms crossed · smirk','dark jeans · white sneakers',char('smirk','crossed','#2C3550','#25304A','#FFFFFF')),
   ('2','Arms crossed · smile','beige chinos · white sneakers',char('smile','crossed','#CDB894','#BCA680','#FFFFFF')),
   ('3','Relaxed · smirk','black jeans · white sneakers',char('smirk','down','#26262E','#1E1E25','#FFFFFF')),
   ('4','Waving · big smile','light jeans · white sneakers',char('happy','wave','#8FB0D4','#7C9DC2','#FFFFFF')),
   ('5','Hand on strap · cool','black pants · black sneakers',char('calm','strap','#2A2A31','#222228','#2B2B33','#FFFFFF')),
   ('6','Arms crossed · no backpack','navy chinos · white sneakers',char('smirk','crossed','#2F3D63','#283454','#FFFFFF',backpack=False)),
   ('7','Hands in pockets','grey joggers · white sneakers',char('smirk','pockets','#8E929C','#7E828C','#FFFFFF')),
   ('8','Happy · relaxed','light jeans · white sneakers',char('happy','down','#8FB0D4','#7C9DC2','#FFFFFF')),
   ('9','Arms crossed · serious','black jeans · black boots',char('calm','crossed','#26262E','#1E1E25','#3A2C26','#2A1F1B',boot=True)),
   ('10','Peace sign · smile','cream pants · white sneakers',char('smile','peace','#ECE4D4','#DDD3C0','#FFFFFF'))]
cards=''.join(f'<div class="card"><div class="num">{n}</div><svg viewBox="12 30 182 428" width="230" height="541">{svg}</svg><div class="name">{a}</div><div class="sub">{b}</div></div>' for n,a,b,svg in V)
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
.name{{display:inline-block;margin-top:2px;background:#3E4A63;color:#fff;font-weight:800;font-size:16px;padding:6px 12px;border-radius:9px;border:3px solid #262433}}
.sub{{margin-top:9px;font-weight:700;color:#4a4450;font-size:13.5px}}
</style></head><body><h1>Your character · 10 versions</h1><p class="t">Reference-video style · platinum crop · maroon rugby polo · full body</p><div class="grid">{cards}</div></body></html>'''
open('sheet6.html','w').write(html)
