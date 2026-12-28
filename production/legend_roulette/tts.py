import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=sys.argv[1];k=Kokoro(S+'/models/kokoro.onnx',S+'/models/voices.bin')
L=[('n1','You just won a day with a legend! And it\'s...','am_puck',1.18),('n2','it\'s...','am_puck',.95),('n3','Napoleon?!','am_puck',.95),
('n4','Nine A.M. He takes you rabbit hunting.','am_puck',1.15),('n5','Wait. Why are they running at us?!','am_puck',1.12),
('r1','Retreat!','im_nicola',.9),('r2','Retreat!','bm_fable',.9),('r3','Retreat! Retreat!','am_fenrir',1.0)]
for n,t,v,s in L:
    a,sr=k.create(t,voice=v,speed=s,lang='en-us')
    i=np.where(abs(a)>.01)[0];a=a[max(0,i[0]-400):i[-1]+1500];sf.write(f'v/{n}.wav',a,sr);print(n,v,round(len(a)/sr,2))
