# shorten every pause by about a third (never below 0.2 s), words untouched
import json,re,subprocess,numpy as np,soundfile as sf
v,sr=sf.read("voice_clean.wav")
e=subprocess.run("ffmpeg -hide_banner -i voice_in.wav -af silencedetect=n=-38dB:d=0.12 -f null -",shell=True,capture_output=True,text=True).stderr
SI=[(float(a),float(b)) for a,b in zip(re.findall(r"silence_start: ([\d.]+)",e),re.findall(r"silence_end: ([\d.]+)",e))]
cuts=[]
for a,b in SI:
    p=b-a
    if p<.25 or a<1.0 or b>len(v)/sr-.3: continue
    if b<2: continue                      # the user's own hook line is dropped anyway
    k=max(.2,p*.68); d=p-k; m=a+(p-d)*.6  # keep more of the word tail than of the breath-in
    cuts.append((m,m+d))
n=int(.012*sr); w=np.linspace(0,1,n); out=v[:int(cuts[0][0]*sr)]
for i,(a,b) in enumerate(cuts):
    nx=v[int(b*sr)-n:int((cuts[i+1][0] if i+1<len(cuts) else len(v)/sr)*sr)].copy()
    nx[:n]=nx[:n]*w+out[-n:]*(1-w); out=np.concatenate([out[:-n],nx])
sf.write("voice_tight.wav",out,sr)
def M(t): return t-sum(min(max(t-a,0),b-a) for a,b in cuts)
W=json.load(open("words_in.json")); json.dump([[x,round(M(s),3),round(M(z),3)] for x,s,z in W],open("words_tight.json","w"))
P=[b-a for a,b in SI if b-a>=.25 and b>2 and b<len(v)/sr-.3]
print("pauses",len(cuts),"avg",round(np.mean(P),2),"->",round(np.mean([max(.2,p*.68) for p in P]),2),"length",round(len(v)/sr,2),"->",round(len(out)/sr,2), "level at joins dB",round(max(20*np.log10(np.abs(v[int(a*sr)-n:int(a*sr)]).max()+1e-9) for a,b in cuts),1))
