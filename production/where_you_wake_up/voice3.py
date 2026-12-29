# same timing as voice.wav, pitched ~1.6 semitones deeper
import soundfile as sf,numpy as np,json,scipy.signal as ss
from kokoro_onnx import Kokoro
k=Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin"); P=1.10; SR=48000
old=json.load(open("timing.json"))["lines"]; out=np.zeros(int(10.0*SR))
for (t,e,x),sp in zip(old,(1.12,1.12,1.2,1.15)):
    s=sp*P; target=e-t
    for _ in range(4):
        a,sr=k.create(x,voice="am_michael",speed=s,lang="en-us")
        i=np.where(np.abs(a)>0.012)[0]; a=a[max(0,i[0]-300):i[-1]+1500]
        a=ss.resample_poly(a,220,100); d=len(a)/SR; print(x[:12],round(d,2),target)
        if abs(d-target)<.03: break
        s*=d/target
    q=int(t*SR); a=a[:len(out)-q]; out[q:q+len(a)]+=a
sf.write("voice_deep.wav",out,SR)
import whisper
r=whisper.load_model("small.en").transcribe("voice_deep.wav",word_timestamps=True)
print([(w["word"],round(float(w["start"]),2)) for g in r["segments"] for w in g["words"]])
