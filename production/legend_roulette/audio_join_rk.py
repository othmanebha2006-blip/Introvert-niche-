# joins hook + name + story voice, shortens the pauses, keeps a short beat before the punchlines
# usage: audio_join_rk.py workdir (needs in.wav, in.wav.json, hkc.wav) -> voice.wav, rk_edl.json
import sys,json,subprocess,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';SR=44100
def L(f): s,x=w.read(W+f);return x/32768.
def ff(i,o,af): subprocess.run(['ffmpeg','-v','error','-y','-i',W+i,'-af',af,'-ac','1','-ar',str(SR),W+o],check=True)
def lufs(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',W+f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return float([l for l in r.splitlines() if ' I:' in l][-1].split()[1])
ff('in.wav','v1.wav','highpass=f=75,afftdn=nr=8:nf=-55,equalizer=f=130:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=2.2,equalizer=f=9500:t=q:w=1:g=1.5,deesser=i=0.25')
ff('hkc.wav','h1.wav','anull')
raw=L('in.wav');v=L('v1.wav')*10**((-16-lufs('v1.wav'))/20);h=L('h1.wav')*10**((-16-lufs('h1.wav'))/20)
H=441;n=len(raw)//H;e=20*np.log10(np.sqrt((raw[:n*H].reshape(n,H)**2).mean(1))+1e-6);on=e>-45;seg=[];i=0
while i<n:
    if on[i]:
        j=i
        while j<n and on[j:j+8].any(): j+=1
        if j-i>=4: seg.append((i/100,j/100))
        i=j
    else: i+=1
# end of a phrase in in.wav -> pause after it, only where a joke needs it; everywhere else .085 s
BEAT={0.8:0.1,1.91:0.16,4.46:0.14,6.12:0.17,8.15:0.12,9.44:0.14,12.54:0.18,14.87:0.2,19.73:0.14,21.57:0.17,25.8:0.18,28.46:0.24,33.96:0.18,36.04:0.2,37.98:0.25,41.94:0.12,44.48:0.12,46.46:0.14,48.91:0.12,50.64:0.15,53.23:0.16,55.01:0.16,56.72:0.2,59.29:0.25,62.21:0.13,64.07:0.13,65.85:0.15,67.55:0.17,69.6:0.25,77.23:0.2,79.24:0.22,81.64:0.22,82.6:0.12,83.67:0.14,84.9:0.25,86.38:0.17,89.99:0.17,91.69:0.25,93.25:0.12,96.62:0.2,98.1:0.25,101.72:0.12,103.39:0.25,105.29:0.22,107.47:0.12}
out=[];T=0;edl=[]
def put(x,g):
    global T
    x=x.copy();f=int(.006*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);z=np.zeros(int(g*SR));out.extend([x,z]);T+=len(x)+len(z)
put(h[:int(4.44*SR)],.08);used=set()
for k,(a,b) in enumerate(seg):
    keep=.085
    for c,p in BEAT.items():
        if abs(b-c)<.03: keep=p;used.add(c)
    a0,b0=max(0,a-.018),b+.035;x=v[int(a0*SR):int(b0*SR)];edl.append((a0,b0,T/SR,T/SR+len(x)/SR));put(x,keep-.053 if keep>.06 else .01) if k+1<len(seg) else put(x,.35)
assert used==set(BEAT),set(BEAT)-used
x=np.concatenate(out);w.write(W+'j.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16));json.dump(edl,open(W+'rk_edl.json','w'))
af='acompressor=threshold=-20dB:ratio=2.4:attack=6:release=110:makeup=1.6,';ln=lambda m='':af+'loudnorm=I=-14:TP=-1.5:LRA=7'+m
r=subprocess.run(['ffmpeg','-hide_banner','-i',W+'j.wav','-af',ln(':print_format=json'),'-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(r[r.rindex('{'):])
ff('j.wav','voice.wav',ln(f":measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true"))
print(len(seg),'pieces',round(len(raw)/SR,2),'->',round(T/SR,2),'s')
