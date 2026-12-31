import soundfile as sf,numpy as np,json,scipy.signal as ss,whisper
from kokoro_onnx import Kokoro
k=Kokoro("../dl/kokoro-v1.0.onnx","../dl/voices-v1.0.bin"); SR=48000; P=1.09; HV=.12; TI=2.2
L={"A":["Where will you be born this time?",["France. Strasbourg, fifteen eighteen.",1.12],["You're seven, and your mom can't stop dancing.",1.12],["It's been three days.",1.08],["There is no music.",1.02]],
"B":["Where will you open your eyes?",["America. New Jersey.",1.1],["You're seventeen, and your new job makes your teeth glow.",1.16],["Your boss says,",1.12],["just lick the brush.",1.05]],
"C":["Which life do you get this time?",["Iceland. The Westman Islands.",1.1],["You're seven, and your mom asks you to throw a baby bird off a cliff.",1.16],["Because that's how you save it.",1.06]]}
def say(x,v,s,p):
    a,sr=k.create(x,voice=v,speed=s*p,lang="en-us"); i=np.where(np.abs(a)>.012)[0]; a=a[max(0,i[0]-200):i[-1]+1300]
    return ss.resample_poly(a,int(200*p),100)
W=whisper.load_model("small.en"); T={}
for q,ls in L.items():
    h=np.zeros(10*SR);o=np.zeros(10*SR);a=say(ls[0],"am_fenrir",1.2,1.0)
    i=int(HV*SR);h[i:i+len(a)]=a; end=HV+len(a)/SR; t=TI; st=[]
    for n,(x,s) in enumerate(ls[1:]):
        a=say(x,"am_michael",s,P); i=int(t*SR); a=a[:len(o)-i]; o[i:i+len(a)]+=a; st.append([round(t,2),round(t+len(a)/SR,2),x]); t+=len(a)/SR+(.30 if n==0 else .2)
    sf.write(f"v/{q}_hook.wav",h,SR); sf.write(f"v/{q}_story.wav",o,SR)
    r=W.transcribe(f"v/{q}_story.wav",word_timestamps=True,fp16=False)
    print(q,"hook end",round(end,2),st); print("  "," ".join(f"{w['word'].strip()}@{w['start']:.2f}" for g in r["segments"] for w in g["words"]))
