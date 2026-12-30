# cut the pauses that do nothing out of a finished voice track, in whole video frames, so a finished 60 fps render can follow without rendering again.
# usage: tighten.py voice.wav out.wav cuts.json [keep "t:seconds,..."]   cuts.json: [[a,b,new_len],...] in old seconds (a,b,new_len are multiples of 1/60)
import sys,json,numpy as np,scipy.io.wavfile as w
FROM=4.9;GAP=.085;DB=-38.                       # the hook line stays as it is; normal gap after the cut
keep={float(a):float(b) for a,b in(x.split(':') for x in(sys.argv[4].split(',') if len(sys.argv)>4 else []))}   # pauses that carry a joke: near time -> length
r,v=w.read(sys.argv[1]);v=v/32768.;v=v if v.ndim==1 else v.mean(1);h=r//200
db=20*np.log10(np.array([np.sqrt((v[i:i+h]**2).mean()) for i in range(0,len(v)-h,h)])+1e-6);q=db<DB;C=[];i=0
while i<len(q):
    if not q[i]:i+=1;continue
    j=i
    while j<len(q) and q[j]:j+=1
    a,b=np.ceil(i*h/r*60)/60,np.floor(j*h/r*60)/60;i=j
    if a<FROM or b>=len(v)/r-.2:continue
    g=next((x for t,x in keep.items() if a-.1<=t<=b+.1),GAP);m=round(g*60)/60
    if b-a-m>=2.5/60:C.append([a,b,m])
out=[];p=0;F=int(.006*r)
for a,b,m in C:
    s=round((a+m*.45)*r);e=round((b-m*.55)*r);x=v[p:s].copy();x[-F:]*=np.linspace(1,0,F)
    if out:x[:F]*=np.linspace(0,1,F)
    out.append(x);p=e
# nothing but silence may go
L=max(20*np.log10(np.sqrt((v[int(t*r):int(t*r)+h]**2).mean())+1e-6) for a,b,m in C for t in np.arange(a+m*.45,b-m*.55-h/r,.004));print('loudest 5 ms removed:',round(L,1),'dB');assert L<DB+3
x=v[p:].copy();x[:F]*=np.linspace(0,1,F);out.append(x);o=np.concatenate(out)
w.write(sys.argv[2],r,(np.clip(o,-1,1)*32767).astype(np.int16));json.dump(C,open(sys.argv[3],'w'));print(len(C),'pauses cut,',round(len(v)/r,2),'->',round(len(o)/r,2),'s')
