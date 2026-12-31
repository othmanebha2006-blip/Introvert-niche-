# cut every place where the voice stops: keep 50 ms after the word and 40 ms before the next one, words untouched
import numpy as np,soundfile as sf,json,subprocess,re
v,sr=sf.read("voice_clean.wav"); n=int(.01*sr); e=np.sqrt((v[:len(v)//n*n].reshape(-1,n)**2).mean(1)); db=20*np.log10(e+1e-7); sp=np.median(db[db>-35]); q=db<sp-24
A,B=.05,.04; cuts=[];i=int(2.0/.01)
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        a,b=i*.01+A,j*.01-B
        if j<len(q) and b-a>.03 and i*.01>2.3: cuts.append((round(a,3),round(b,3)))
        i=j
    else: i+=1
s0=2.05; k=int(.008*sr); w=np.linspace(0,1,k); ed=[s0]+[x for c in cuts for x in c]+[len(v)/sr]; out=None
for a,b in zip(ed[0::2],ed[1::2]):
    p=v[int(a*sr):int(b*sr)].copy()
    if out is None: out=p
    else: p[:k]=p[:k]*w+out[-k:]*(1-w); out=np.concatenate([out[:-k],p])   # 8 ms crossfade
sf.write("voice_cut.wav",out,sr); json.dump(dict(cuts=cuts,s0=s0,xf=.008),open("cuts.json","w"))
L=[b-a for a,b in cuts]; print("speech level",round(sp,1),"pauses cut",len(cuts),"removed",round(sum(L),2),"s, longest pause was",round(max(L)+A+B,2),"voice",round(len(v)/sr-s0,2),"->",round(len(out)/sr,2))
print("loudest point where a cut starts/ends, dB below speech:",round(sp-max(20*np.log10(np.sqrt((v[int(x*sr)-240:int(x*sr)+240]**2).mean())+1e-7) for c in cuts for x in c),1))
