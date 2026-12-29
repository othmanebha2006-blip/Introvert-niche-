import numpy as np,scipy.io.wavfile as w,subprocess,json
SR=44100
def L(f): sr,x=w.read(f);return x/32768.
def ff(i,o,af): subprocess.run(['ffmpeg','-v','error','-y','-i',i,'-af',af,'-ac','1','-ar',str(SR),o],check=True)
def lufs(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return float([l for l in r.splitlines() if ' I:' in l][-1].split()[1])
# tone: bring both voices to the same colour
ff('in.wav','v1.wav','highpass=f=75,equalizer=f=130:t=q:w=1:g=-2.5,equalizer=f=3200:t=q:w=1:g=2,equalizer=f=9500:t=q:w=1:g=1.5,deesser=i=0.25')
ff('hkc.wav','h1.wav','highpass=f=75,afftdn=nr=8:nf=-48,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=6500:t=q:w=1.2:g=-1.5')
raw=L('in.wav');v=L('v1.wav');h=L('h1.wav')
v*=10**((-16-lufs('v1.wav'))/20);h*=10**((-16-lufs('h1.wav'))/20)
H=441;n=len(raw)//H;e=20*np.log10(np.sqrt((raw[:n*H].reshape(n,H)**2).mean(1))+1e-6);on=e>-46
seg=[];i=0
while i<n:
    if on[i]:
        j=i
        while j<n and (on[j:j+8]).any(): j+=1
        if j-i>=4: seg.append([i*H,j*H])
        i=j
    else: i+=1
out=[];T=0;edl=[]
def put(x,gap):
    global T
    x=x.copy();f=int(.006*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);out.append(x);T+=len(x);g=int(gap*SR);out.append(np.zeros(g));T+=g
put(h[int(.05*SR):int(4.37*SR)],.10)
pre,post=int(.018*SR),int(.035*SR)
for k,(a,b) in enumerate(seg):
    nx=seg[k+1][0]-b if k+1<len(seg) else 0;g=nx/SR
    keep=min(g,.05) if g<.27 else .085            # inside a line : between lines
    if k==len(seg)-3 or k==len(seg)-2: pass
    if k==len(seg)-2: keep=.26                     # one beat before "What car?"
    a0,b0=max(0,a-pre),min(len(v),b+post);edl.append((a0/SR,b0/SR,T/SR));put(v[a0:b0],keep if nx else .05)
x=np.concatenate(out);w.write('j.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16));json.dump(edl,open('edl.json','w'))
af='acompressor=threshold=-20dB:ratio=2.2:attack=8:release=120:makeup=1.5,'
def ln(m=''): return af+'loudnorm=I=-14:TP=-1.5:LRA=7'+m
r=subprocess.run(['ffmpeg','-hide_banner','-i','j.wav','-af',ln(':print_format=json'),'-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(r[r.rindex('{'):])
ff('j.wav','voice.wav',ln(f":measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true"))
print(len(seg),'pieces, length',round(len(x)/SR,2));print(seg[-3:][0][0]/SR,seg[-1][0]/SR)
y=L('voice.wav');q=(np.sqrt((y[:len(y)//H*H].reshape(-1,H)**2).mean(1))<.006);best=0;c=0;L2=[]
for i,z in enumerate(q):
    c=c+1 if z else 0
    if c==20: L2.append(round(i/100,2))
print('pauses over 0.2 s at',L2)
