import sys,soundfile as sf,numpy as np,json
from kokoro_onnx import Kokoro
k=Kokoro('m/k.onnx','m/v.bin')
L=["Somebody ate your last slice.","It was this guy.","So he gets the goat!","Minute one. It tickles.","Hour three. The goat is still hungry.","And he didn't eat it alone."]
v=sys.argv[1]; T=0
for i,l in enumerate(L):
    s,sr=k.create(l,voice=v,speed=1.1); n=np.where(abs(s)>.012)[0]; s=s[max(0,n[0]-200):n[-1]+900]
    sf.write(f'out/{v}_{i}.wav',s,sr); T+=len(s)/sr; print(v,i,round(len(s)/sr,2),flush=True)
print(v,'total',T)
