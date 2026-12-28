import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=sys.argv[1];k=Kokoro(S+'/tts/k.onnx',S+'/tts/v.bin')
# (text, start, end) = the reference's own sentence slots
P=[("What did the Romans think of northerners?",0.0,2.0),("The Romans called the north, Septentrio,",2.6,4.9),("which literally means, seven oxen.",5.1,7.15),("But that wasn't the insult.",7.5,8.85),("They genuinely thought the cold had slowed their brains.",9.2,11.6),("So the further you lived from the sun, the slower you got.",11.75,14.5)]
out=np.zeros(int(15*24000));W=[]
for t,a,b in P:
    x,sr=k.create(t,voice='bm_george',speed=1.0,lang='en-gb');nz=np.where(abs(x)>.012)[0];d=(nz[-1]-nz[0])/sr
    sp=min(1.45,max(.9,d/(b-a)));x,sr=k.create(t,voice='bm_george',speed=sp,lang='en-gb');nz=np.where(abs(x)>.012)[0];x=x[max(0,nz[0]-200):nz[-1]+1200]
    i=int(a*sr);out[i:i+len(x)]+=x[:len(out)-i];print(t,round(sp,2),a,round(a+len(x)/sr,2),'slot',b)
sf.write(S+'/vo2.wav',out,24000)
import whisper
r=whisper.load_model('small.en').transcribe(S+'/vo2.wav',word_timestamps=True)
w=[[x['word'].strip(),round(float(x['start']),2),round(float(x['end']),2)] for s in r['segments'] for x in s['words']];json.dump(w,open(S+'/words2.json','w'));print(w)
