# joins the hook with the Eminem voice, shortens pauses, raps the order faster, puts the speaker box behind a radio filter
# usage: audio_join_em.py workdir (needs in.wav, in.wav.json, hkc.wav) -> voice.wav, em_edl.json
import sys,json,subprocess,numpy as np,scipy.io.wavfile as w
from scipy.signal import butter,sosfilt
W=sys.argv[1]+'/';SR=44100
def L(f): s,x=w.read(W+f);return x/32768.
def ff(i,o,af): subprocess.run(['ffmpeg','-v','error','-y','-i',W+i,'-af',af,'-ac','1','-ar',str(SR),W+o],check=True)
def lufs(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',W+f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return float([l for l in r.splitlines() if ' I:' in l][-1].split()[1])
ff('in.wav','v1.wav','highpass=f=75,afftdn=nr=8:nf=-52,equalizer=f=130:t=q:w=1:g=-2.5,equalizer=f=3200:t=q:w=1:g=2.2,equalizer=f=9500:t=q:w=1:g=1.5,deesser=i=0.25')
ff('hkc.wav','h1.wav','highpass=f=75,afftdn=nr=8:nf=-48,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=6500:t=q:w=1.2:g=-1.5')
raw=L('in.wav');v=L('v1.wav')*10**((-16-lufs('v1.wav'))/20);h=L('h1.wav')*10**((-16-lufs('h1.wav'))/20)
H=441;n=len(raw)//H;e=20*np.log10(np.sqrt((raw[:n*H].reshape(n,H)**2).mean(1))+1e-6);on=e>-45
seg=[];i=0
while i<n:
    if on[i]:
        j=i
        while j<n and on[j:j+8].any(): j+=1
        if j-i>=4: seg.append((i/100,j/100))
        i=j
    else: i+=1
BOX=[(13.4,14.5),(26.4,27.9),(31.8,36.1)];RAP=(17.1,24.2);BEAT={6.3:.16,11.2:.12,24.4:.16,26.5:.30,38.4:.14,46.3:.14,56.6:.14,57.4:.24,58.3:.42,61.4:.16,66.1:.30,68.0:.45}
fast=lambda x,r:(w.write(W+'t.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16)),ff('t.wav','t2.wav',f'rubberband=tempo={r}' if RB else f'atempo={r}'),L('t2.wav'))[2]
RB='rubberband' in subprocess.run(['ffmpeg','-hide_banner','-filters'],capture_output=True,text=True).stdout
def radio(x):
    y=sosfilt(butter(3,[430/(SR/2),3100/(SR/2)],'band',output='sos'),x);y=np.tanh(4*y);y=sosfilt(butter(2,3400/(SR/2),'low',output='sos'),y);d=int(.021*SR);z=np.concatenate([np.zeros(d),y[:-d]]);y=y+.25*z;return y*np.sqrt((x**2).mean())/np.sqrt((y**2).mean())*1.05
out=[];T=0;edl=[]
def put(x,g):
    global T
    x=x.copy();f=int(.006*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);out.append(x);out.append(np.zeros(int(g*SR)));T+=len(x)+int(g*SR)
put(h[int(.05*SR):int(4.37*SR)],.10)
for k,(a,b) in enumerate(seg):
    g=seg[k+1][0]-b if k+1<len(seg) else 0;rap=RAP[0]<=a<RAP[1]
    keep=min(g,.05) if g<.27 else .085
    if rap:keep=min(g,.02)
    if g:
        for c,p in BEAT.items():
            if b<=c+.12 and seg[k+1][0]>=c-.12: keep=p
    a0,b0=max(0,a-.018),b+.035;x=v[int(a0*SR):int(b0*SR)]
    if rap:x=fast(x,1.3)
    if any(p<=a<q for p,q in BOX):x=radio(x)
    edl.append((a0,b0,T/SR,(T+len(x))/SR));put(x,keep if g else .05)
x=np.concatenate(out);w.write(W+'j.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16));json.dump(edl,open(W+'em_edl.json','w'))
af='acompressor=threshold=-20dB:ratio=2.4:attack=6:release=110:makeup=1.6,'
ln=lambda m='':af+'loudnorm=I=-14:TP=-1.5:LRA=7'+m
r=subprocess.run(['ffmpeg','-hide_banner','-i',W+'j.wav','-af',ln(':print_format=json'),'-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(r[r.rindex('{'):])
ff('j.wav','voice.wav',ln(f":measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true"))
print(len(seg),'pieces',round(T/SR,2),'s, rubberband',RB)
