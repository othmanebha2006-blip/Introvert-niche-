import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=sys.argv[1];k=Kokoro(S+'/tts/k.onnx',S+'/tts/v.bin')
L={'a':["You just woke up as a celebrity, and it's...","it's...","it's...","The Rock?!","You look in the mirror.","Your eyebrow goes up,","and it won't come down!"],
'b':["You're a celebrity's new assistant, and it's...","it's...","it's...","Mister Beast?!","He asks for a coffee.","You bring him one.","He says, now bring a million!"],
'c':["A celebrity just moved in next door, and it's...","it's...","it's...","Taylor Swift?!","You wave at her once.","By morning,","there's a song about you!"]}
for c in L:
    out=[];T=0;m=[]
    for i,t in enumerate(L[c]):
        a,sr=k.create(t,voice='am_puck',speed=[1.2,1.05,1.05,1.0,1.15,1.15,1.15][i],lang='en-us');j=np.where(abs(a)>.012)[0];a=a[max(0,j[0]-200):j[-1]+900]
        g=[.12,.2,.28,.75,.18,.16,1.5][i];m.append([round(T,3),round(T+len(a)/sr,3),t]);out+=[a,np.zeros(int(g*sr))];T+=len(a)/sr+g
    sf.write(f'v/{c}.wav',np.concatenate(out),sr);import json;json.dump(m,open(f'v/{c}.json','w'));print(c,round(T,2),m)
