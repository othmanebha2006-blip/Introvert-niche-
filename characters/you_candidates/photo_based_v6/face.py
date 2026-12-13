import math
OL='#262433'
SK='#DFA67C'; SKD='#C68A62'; SKL='#ECBE98'
HA='#F2E8CC'; HAD='#D6C397'; HAL='#FFFFFF'
def P(d,fill,sw=3,op=1): return f'<path d="{d}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" opacity="{op}"/>'
def L(d,col=OL,w=3,op=1): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
def C(cx,cy,r,fill,sw=0,op=1): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{OL}" stroke-width="{sw}" opacity="{op}"/>'
def E(cx,cy,rx,ry,fill,op=1): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" opacity="{op}"/>'
HEAD='M46 110 Q46 56 100 54 Q154 56 154 110 Q155 142 144 164 Q130 186 110 192 Q100 195 90 192 Q70 186 56 164 Q45 142 46 110 Z'
EARS=P('M48 122 Q37 118 37 134 Q39 148 51 146 Z',SK,2.6)+P('M152 122 Q163 118 163 134 Q161 148 149 146 Z',SK,2.6)+L('M43 128 Q41 136 46 140',SKD,1.6)+L('M157 128 Q159 136 154 140',SKD,1.6)

def eye(cx,side,look=0,mood='normal'):
    # side: -1 left(viewer), +1 right; outer corner direction = side
    o=cx+side*15; i=cx-side*14
    if mood=='happy':
        return L(f'M{i} 136 Q{cx} 126 {o} 133',OL,4.2)+L(f'M{o} 133 L{o+side*3} 130',OL,3)
    s=''
    sclera=f'M{i} 137 Q{cx-side*4} 126 {o} 130.5 Q{cx+side*5} 147 {i} 137 Z'
    s+=P(sclera,'#FFFFFF',0)
    s+=f'<clipPath id="e{cx}"><path d="{sclera}"/></clipPath><g clip-path="url(#e{cx})">'
    s+=C(cx+look,136.5,8,'#4E2F20')+E(cx+look,140,5.6,3,'#8C5C3E',.6)+C(cx+look,136.5,3.8,'#140E0C')+C(cx+look+2.8,133.4,2.5,'#FFFFFF')+C(cx+look-2.8,139.8,1.2,'#FFFFFF')
    s+=P(f'M{i-4} 120 L{o+6} 120 L{o+6} 132 Q{cx} 127 {i-4} 136 Z',SKD,0,.22)  # upper lid shadow
    s+='</g>'
    # thick upper lash line with lifted wing
    s+=P(f'M{i} 137.5 Q{cx-side*4} 126.5 {o} 130.5 L{o+side*4} 127.5 Q{cx-side*2} 125.5 {i-side*1} 135 Z',OL,1.6)
    # lower lid (outer half)
    s+=L(f'M{cx+side*3} 143 Q{cx+side*10} 140 {o} 132',OL,1.5,.6)
    # double-lid crease
    s+=L(f'M{i+side*2} 129 Q{cx} 120.5 {o+side*1} 125',SKD,1.6,.9)
    return s

def brows():
    l='M60 117 Q70 111 88 113 Q92 114 92 117 Q90 119 87 118 Q72 116 62 120 Q58 120 60 117 Z'
    r='M140 117 Q130 111 112 113 Q108 114 108 117 Q110 119 113 118 Q128 116 138 120 Q142 120 140 117 Z'
    return P(l,'#3A2A20',1.4)+P(r,'#3A2A20',1.4)

def nose():
    return L('M95 140 Q94 147 92 151',SKD,1.8,.5)+L('M91 154 Q95 158 100 157 Q105 158 109 154',OL,2,.8)+E(103,148,3,6,SKL,.6)

def lips(mood='smirk'):
    if mood=='happy':
        return P('M86 167 Q100 172 114 167 Q110 181 100 181 Q90 181 86 167 Z','#FFFFFF',2.2)+L('M88 168 Q100 173 112 168',OL,1.4)
    up='M86 169 Q92 164 97 165.5 Q100 166.5 103 165.5 Q109 164 115 167'
    tilt={'smirk':(-1.5,2.5),'calm':(0,0),'smile':(1.5,1.5)}[mood]
    a,b=tilt
    upper=f'M89 {169+a} Q94 165.5 98 166.5 Q100 167.4 102 166.5 Q107 165 113 {166.5-b} Q101 {170} 89 {169+a} Z'
    lower=f'M90 {169.5+a} Q101 {170.5} 112 {167-b} Q109 176 100 176.5 Q92 176 90 {169.5+a} Z'
    s=P(upper,'#A8655B',0)+P(lower,'#BE7D70',0)+L(f'M89 {169+a} Q101 {170.5} 113 {166.5-b}',OL,2.1)+L('M93 176 Q100 178 107 176',SKD,1.4,.6)
    if mood=='smile': s+=L('M83 166 Q85 168 86 170',OL,1.4,.6)+L('M119 163 Q117 166 116 167',OL,1.4,.6)
    return s

def shading():
    return (P('M52 146 Q60 172 86 188 Q66 172 62 150 Z',SKD,0,.4)+P('M148 146 Q140 172 114 188 Q134 172 138 150 Z',SKD,0,.4)
           +E(70,152,9,4,'#E59A86',.25)+E(130,152,9,4,'#E59A86',.25)+P('M88 193 Q100 197 112 193 Q100 202 88 193 Z',SKD,0,.5))

def hair():
    pts=[]
    for k in range(0,45):
        t=math.radians(196-k*(212/44)); r=1+(0.018 if k%3==1 else 0)
        pts.append((100+57*r*math.cos(t),104-56*r*math.sin(t)))
    top=' '.join(f'L{x:.1f} {y:.1f}' for x,y in pts[1:])
    front='Q151 92 144 89 Q140 93 134 88 Q128 92 120 86 Q113 90 106 85 Q99 89 92 85 Q85 90 78 86 Q71 92 64 88 Q56 92 52 98 Q47 102 46 110 Z'
    s=P(f'M{pts[0][0]:.1f} {pts[0][1]:.1f} {top} {front}',HA,2.8)
    s+=P('M46 110 Q48 98 54 96 L55 122 Q48 120 46 110 Z',HAD,0)+P('M154 110 Q152 98 146 96 L145 122 Q152 120 154 110 Z',HAD,0)
    s+=''.join(L(d,HAD,1.6,.7) for d in ['M76 58 L79 68','M96 52 L97 62','M116 54 L114 64','M132 62 L128 72','M84 74 L86 82','M116 74 L114 82'])
    s+=L('M68 64 Q84 54 104 54',HAL,2.4,.9)
    return s

def head(mood='smirk',look=0):
    eyes = eye(80,-1,look,'happy' if mood=='happy' else 'n')+eye(120,1,look,'happy' if mood=='happy' else 'n')
    return EARS+P(HEAD,SK,3)+shading()+eyes+brows()+nose()+lips(mood)+hair()

if __name__=='__main__':
    svgs=''.join(f'<svg viewBox="30 40 140 165" width="300" height="354">{head(m)}</svg>' for m in ('smirk','calm','smile','happy'))
    open('test.html','w').write(f'<html><body style="margin:0;background:#fff;display:flex;align-items:center"><img src="/root/.claude/uploads/1132c170-f237-581c-b354-4f77c88734e9/ec7c73f2-image.webp" style="height:354px;object-fit:cover;object-position:top;width:260px">{svgs}</body></html>')
