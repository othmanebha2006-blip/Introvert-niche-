import numpy as np, sys, os, json
from PIL import Image
d=sys.argv[1]; fs=sorted(os.listdir(d+'/f')); out=[]
def bb(m):
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    return [0,0,0,0] if len(ys)==0 else [int(xs[0]),int(ys[0]),int(xs[-1]),int(ys[-1])]
for f in fs:
    a=np.asarray(Image.open(f'{d}/f/{f}').convert('RGB'),dtype=np.int16)
    g=a.mean(2); sat=a.max(2)-a.min(2)
    cap=(g[60:215]<90)            # dark headline text
    pill=(sat[205:300]>60)        # coloured pill
    cont=((g[300:900]<200)|(sat[300:900]>40)); cont[:, :70]=False; cont[:, 506:]=False  # ignore watermark edges roughly
    out.append([bb(cap),bb(pill),bb(cont), float(g[300:900].mean())])
json.dump(out,open(d+'/bbox.json','w'))
