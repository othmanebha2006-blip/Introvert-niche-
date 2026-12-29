import soundfile as sf,numpy as np,json,whisper
from kokoro_onnx import Kokoro
k=Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
V="am_michael"
L=[(0.05,1.12,"Where do you wake up this time?"),(2.5,1.12,"India. The Sundarbans."),(4.1,1.2,"You're seven, and your mom asks you to tie a face to the back of your dad's head."),(8.08,1.15,"Because the tiger attacks from behind.")]
SR=48000; out=np.zeros(int(10.0*SR))
import scipy.signal as ss
info=[]
for t,sp,x in L:
    a,sr=k.create(x,voice=V,speed=sp,lang="en-us")
    i=np.where(np.abs(a)>0.012)[0]; a=a[max(0,i[0]-300):i[-1]+1500]
    a=ss.resample_poly(a,2,1); s=int(t*SR); a=a[:len(out)-s]; out[s:s+len(a)]+=a; info.append([t,round(t+len(a)/SR,2),x]); print(info[-1])
sf.write("voice.wav",out,SR)
m=whisper.load_model("small.en"); r=m.transcribe("voice.wav",word_timestamps=True)
w=[[x["word"].strip(),round(float(x["start"]),2),round(float(x["end"]),2)] for s in r["segments"] for x in s["words"]]
json.dump(dict(lines=info,words=w),open("timing.json","w"),indent=0); print(w)
