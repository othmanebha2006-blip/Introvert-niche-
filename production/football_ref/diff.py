import numpy as np, sys, os, json
from PIL import Image
d=sys.argv[1]; fs=sorted(os.listdir(d+'/f'))
prev=None; rows=[]
for i,f in enumerate(fs):
    a=np.asarray(Image.open(f'{d}/f/{f}').convert('L').resize((288,512)),dtype=np.int16)
    if prev is not None:
        x=np.abs(a-prev)
        rows.append([i, float(x[30:108].mean()), float(x[108:145].mean()), float(x[145:440].mean()), float((x[145:440]>25).mean()*100)])
    prev=a
json.dump(rows,open(d+'/diff.json','w'))
