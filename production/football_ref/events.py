import json,sys
from PIL import Image, ImageDraw
V=sys.argv[1]; D=f'{sys.argv[2]}/v/{V}'
d=json.load(open(D+'/diff.json'))
ev=[]; last=-99
for n,c,p,s,sp in d:
    if n<85: continue
    kind=[]
    if c>6: kind.append('C')
    if p>6: kind.append('P')
    if s>4 or sp>3: kind.append('S')
    if kind and n-last>5: ev.append([n+1,''.join(kind)]); last=n
    elif kind: ev[-1][1]=''.join(sorted(set(ev[-1][1]+''.join(kind)))); last=n
json.dump(ev,open(D+'/events.json','w'))
print(V,len(ev),'events')
cols=10; w=144; h=256
W=Image.new('RGB',(cols*w,((len(ev)+cols-1)//cols)*(h+12)),'#777'); dr=ImageDraw.Draw(W)
N=len(d)+1
for k,(n,kd) in enumerate(ev):
    m=min(n+8,N)
    im=Image.open(f'{D}/f/{m:05d}.jpg').resize((w,h)); x,y=(k%cols)*w,(k//cols)*(h+12)
    W.paste(im,(x,y+12)); dr.text((x+2,y),f'#{k} f{n} {(n-1)/30:.2f}s {kd}',fill='black')
W.save(D+'/events.jpg',quality=90)
