# joins hook + name + story voice, shortens the pauses, keeps a short beat before the punchlines
# usage: audio_join_fc.py workdir (needs in.wav, in.wav.json, hkc.wav) -> voice.wav, fc_edl.json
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
# end of a phrase in in.wav -> pause after it
BEAT={1.01:.12,2.09:.22,3.8:.10,4.65:.12,5.87:.32,8.65:.12,9.21:.10,10.13:.35,11.67:.08,12.94:.35,14.06:.10,16.31:.16,18.02:.14,20.0:.18,22.01:.48,23.72:.40,25.66:.24,28.26:.45,29.24:.10,33.22:.20,35.94:.40,37.28:.32,39.11:.30,40.25:.10,43.24:.30,44.29:.26,46.28:.20,48.98:.45,50.02:.24,51.24:.38,53.75:.28,55.53:.34,56.68:.10,58.14:.14,60.87:.18,62.49:.24,63.99:.26,66.4:.24,69.41:.22,72.19:.26,75.96:.45,76.99:.20,78.17:.35,79.96:.55,80.97:.12,82.13:.60,83.49:.22,85.29:.20,86.8:.45,87.95:.12,88.73:.55,89.55:.14,90.6:.24}
out=[];T=0;edl=[]
def put(x,g):
    global T
    x=x.copy();f=int(.006*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);z=np.zeros(int(g*SR));out.extend([x,z]);T+=len(x)+len(z)
put(h[int(.05*SR):int(4.37*SR)],.10);used=set()
for k,(a,b) in enumerate(seg):
    keep=.05
    for c,p in BEAT.items():
        if abs(b-c)<.03: keep=p;used.add(c)
    a0,b0=max(0,a-.018),b+.035;x=v[int(a0*SR):int(b0*SR)];edl.append((a0,b0,T/SR,T/SR+len(x)/SR));put(x,keep-.053 if keep>.06 else .01) if k+1<len(seg) else put(x,.35)
assert used==set(BEAT),set(BEAT)-used
x=np.concatenate(out);w.write(W+'j.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16));json.dump(edl,open(W+'fc_edl.json','w'))
af='acompressor=threshold=-20dB:ratio=2.4:attack=6:release=110:makeup=1.6,';ln=lambda m='':af+'loudnorm=I=-14:TP=-1.5:LRA=7'+m
r=subprocess.run(['ffmpeg','-hide_banner','-i',W+'j.wav','-af',ln(':print_format=json'),'-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(r[r.rindex('{'):])
ff('j.wav','voice.wav',ln(f":measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true"))
print(len(seg),'pieces',round(len(raw)/SR,2),'->',round(T/SR,2),'s')
