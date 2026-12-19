# Detect burned-in caption changes at 30fps and dump one crop per caption.
import subprocess, sys, numpy as np, json, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
W,H=576,1024; Y0,Y1=670,770
os.makedirs(out,exist_ok=True)
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
masks=[];crops=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    band=f[Y0:Y1].astype(int)
    white=(band.min(2)>215)
    red=(band[...,0]>170)&(band[...,1]<80)&(band[...,2]<90)
    masks.append(white|red); crops.append(f[Y0:Y1].copy())
n=len(masks); print('frames',n)
# caption present/identity: compare masks
segs=[];start=0
def sim(a,b):
    u=(a|b).sum(); return 1.0 if u==0 else (a&b).sum()/u
for i in range(1,n+1):
    if i==n or sim(masks[i],masks[i-1])<0.55 and (masks[i].sum()>150 or masks[i-1].sum()>150):
        segs.append((start,i-1)); start=i
res=[]
for k,(a,b) in enumerate(segs):
    m=(a+b)//2; ink=int(masks[m].sum())
    res.append(dict(i=k,f0=a,f1=b,t0=round(a/30,3),t1=round((b+1)/30,3),ink=ink))
json.dump(res,open(out+'/segs.json','w'),indent=0)
# contact sheets of crops w/ labels
rows=[r for r in res if r['ink']>150]
per=24
for s in range(0,len(rows),per):
    chunk=rows[s:s+per]
    sheet=Image.new('RGB',(W,(Y1-Y0+18)*len(chunk)),'black');d=ImageDraw.Draw(sheet)
    for j,r in enumerate(chunk):
        m=(r['f0']+r['f1'])//2
        sheet.paste(Image.fromarray(crops[m]),(0,j*(Y1-Y0+18)+18))
        d.text((4,j*(Y1-Y0+18)+2),f"#{r['i']} {r['t0']:.2f}-{r['t1']:.2f} ({r['f0']}-{r['f1']})",fill='yellow')
    sheet.save(f"{out}/cap_{s//per:02d}.png")
print(len(res),'segments',len(rows),'with text')
