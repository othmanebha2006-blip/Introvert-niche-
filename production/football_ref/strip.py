# usage: strip.py video a b [step] [cols] [scale] [crop y0 y1] out
import sys
from PIL import Image, ImageDraw
v,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); step=int(sys.argv[4]); cols=int(sys.argv[5]); sc=float(sys.argv[6]); y0,y1=int(sys.argv[7]),int(sys.argv[8]); out=sys.argv[9]
D='/tmp/claude-0/-home-user-Introvert-niche-/a8f70d42-1194-5833-830c-5af32c7d61b2/scratchpad/v/'+v
ns=list(range(a,b+1,step)); w=int(576*sc); h=int((y1-y0)*sc)
W=Image.new('RGB',(cols*w,((len(ns)+cols-1)//cols)*(h+14)),'#888')
dr=ImageDraw.Draw(W)
for k,n in enumerate(ns):
    im=Image.open(f'{D}/f/{n:05d}.jpg').crop((0,y0,576,y1)).resize((w,h))
    x,y=(k%cols)*w,(k//cols)*(h+14); W.paste(im,(x,y+14)); dr.text((x+2,y+1),f'{n} {(n-1)/30:.2f}s',fill='black')
W.save(out,quality=88)
