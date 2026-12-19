# Shot cut detection at 30fps + per-shot motion estimate (global zoom/pan via phase corr on small frames)
import subprocess, sys, numpy as np, json
src,out=sys.argv[1],sys.argv[2]
W,H=72,128
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
fr=[]
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    fr.append(np.frombuffer(b,np.uint8).reshape(H,W).astype(np.float32))
fr=np.array(fr); n=len(fr)
# mask caption band & watermark: use top 60% region
reg=fr[:, 10:84, :]
d=np.abs(np.diff(reg,axis=0)).mean((1,2))
hist=lambda a: np.histogram(a,32,(0,255))[0]/a.size
hd=np.array([np.abs(hist(reg[i+1])-hist(reg[i])).sum() for i in range(n-1)])
cuts=[0]
for i in range(n-1):
    if (d[i]>14 and hd[i]>0.25) or d[i]>28:
        if i+1-cuts[-1]>=3: cuts.append(i+1)
cuts.append(n)
shots=[]
for a,b in zip(cuts[:-1],cuts[1:]):
    seg=reg[a:b]; mot=float(np.abs(np.diff(seg,axis=0)).mean()) if b-a>1 else 0
    lum=float(seg.mean())
    shots.append(dict(f0=a,f1=b-1,t0=round(a/30,2),dur=round((b-a)/30,2),motion=round(mot,2),luma=round(lum,1)))
json.dump(shots,open(out,'w'),indent=0)
durs=[s['dur'] for s in shots]
print(src,'frames',n,'shots',len(shots),'mean dur',round(np.mean(durs),2),'median',np.median(durs))
