# joins hook + name + story voice, shortens the pauses, keeps a short beat before the punchlines
# usage: audio_join_fu.py workdir (needs in.wav, in.wav.json, hkc.wav) -> voice.wav, fu_edl.json
import sys,json,subprocess,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';SR=44100
def L(f): s,x=w.read(W+f);return x/32768.
def ff(i,o,af): subprocess.run(['ffmpeg','-v','error','-y','-i',W+i,'-af',af,'-ac','1','-ar',str(SR),W+o],check=True)
def lufs(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',W+f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return float([l for l in r.splitlines() if ' I:' in l][-1].split()[1])
ff('in.wav','v1.wav','highpass=f=75,afftdn=nr=8:nf=-55,equalizer=f=130:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=2.2,equalizer=f=9500:t=q:w=1:g=1.5,deesser=i=0.25')
ff('hkc.wav','h1.wav','highpass=f=75,afftdn=nr=8:nf=-48,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=6500:t=q:w=1.2:g=-1.5')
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
BEAT={0.71:0.1,1.86:0.16,4.23:0.12,8.42:0.22,13.97:0.15,16.55:0.22,17.77:0.18,19.97:0.18,21.16:0.22,29.99:0.15,31.74:0.15,33.59:0.2,36.67:0.14,40.93:0.22,45.57:0.18,48.24:0.18,49.87:0.16,51.43:0.18,52.53:0.2,55.79:0.16,57.3:0.15,58.86:0.15,60.68:0.2,62.07:0.18,62.81:0.12,63.43:0.22,69.69:0.22,71.45:0.2,73.14:0.15,75.68:0.15,78.35:0.22,86.42:0.15,90.28:0.15,92.06:0.18,93.4:0.2,94.53:0.2,97.45:0.15,98.89:0.22,101.29:0.22,106.45:0.18,107.28:0.18,108.3:0.22,110.07:0.22,114.37:0.18,116.11:0.15,118.48:0.22,120.47:0.2}
out=[];T=0;edl=[]
def put(x,g):
    global T
    x=x.copy();f=int(.006*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);z=np.zeros(int(g*SR));out.extend([x,z]);T+=len(x)+len(z)
put(h[int(.05*SR):int(4.37*SR)],.10);used=set()
for k,(a,b) in enumerate(seg):
    keep=.085
    for c,p in BEAT.items():
        if abs(b-c)<.03: keep=p;used.add(c)
    a0,b0=max(0,a-.018),b+.035;x=v[int(a0*SR):int(b0*SR)];edl.append((a0,b0,T/SR,T/SR+len(x)/SR));put(x,keep-.053 if keep>.06 else .01) if k+1<len(seg) else put(x,.35)
assert used==set(BEAT),set(BEAT)-used
x=np.concatenate(out);w.write(W+'j.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16));json.dump(edl,open(W+'fu_edl.json','w'))
af='acompressor=threshold=-20dB:ratio=2.4:attack=6:release=110:makeup=1.6,';ln=lambda m='':af+'loudnorm=I=-14:TP=-1.5:LRA=7'+m
r=subprocess.run(['ffmpeg','-hide_banner','-i',W+'j.wav','-af',ln(':print_format=json'),'-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(r[r.rindex('{'):])
ff('j.wav','voice.wav',ln(f":measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true"))
print(len(seg),'pieces',round(len(raw)/SR,2),'->',round(T/SR,2),'s')
