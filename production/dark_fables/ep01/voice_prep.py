# voice_prep.py <voice.wav 48k mono> <ctc model dir> [--cut-pauses]
# The voice is kept exactly as recorded, pauses included (user's rule, 2026-12-25). --cut-pauses is how EP01 was made; the user disliked it.
# Writes voice.wav + words.json (lines of [word, start, red])
import sys,json,difflib,re,glob,numpy as np,soundfile as sf,sherpa_onnx as so
from scipy.signal import resample_poly
CUT='--cut-pauses' in sys.argv
a,R=sf.read(sys.argv[1]);assert R==48000
H=480;e=np.array([np.sqrt((a[i:i+H]**2).mean()) for i in range(0,len(a)-H,H)]);q=e<10**(-38/20)
runs=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]:j+=1
        if (j-i)>=12 or i==0 or j==len(q):runs.append((i*H,j*H))
        i=j
    else:i+=1
seg=[];p=0
for s,x in runs:
    if s>p:seg.append((p,s))
    p=x
if p<len(a)-H:seg.append((p,len(a)))
txt=[l for l in open('script.txt').read().split('\n') if l.strip()]
W=[];
for li,l in enumerate(txt):
    for w in l.split():W.append([li,re.sub(r'[^A-Za-z\']','',w),w.startswith('*')])
d=glob.glob(sys.argv[2])[0]
r=so.OfflineRecognizer.from_nemo_ctc(model=(glob.glob(d+'/model.onnx')+glob.glob(d+'/*.onnx'))[0],tokens=d+'/tokens.txt')
PAD=int(.045*R);out=np.zeros(0);heard=[];big=('psychologists','maybe','and the mice','but the smallest','so that night','then the owl')
f=int(.012*R)
for k,(s,x) in enumerate(seg):
    c=a[max(0,s-PAD):min(len(a),x+PAD)].copy();c[:f]*=np.linspace(0,1,f);c[-f:]*=np.linspace(1,0,f)
    st=r.create_stream();c16=resample_poly(np.concatenate([np.zeros(9600),c,np.zeros(9600)]),1,3).astype('float32');st.accept_waveform(16000,c16);r.decode_stream(st)
    ws=[]
    for tk,t in zip(st.result.tokens,st.result.timestamps):
        if tk[0] in ' ▁' or not ws:ws.append([tk.strip(' ▁'),t-.2])
        else:ws[-1][0]+=tk
    line=' '.join(w[0] for w in ws);gap=.28 if any(line.startswith(b) for b in big) else .035
    if CUT:
        if k:out=np.concatenate([out,np.zeros(int(gap*R))])
        b=len(out)/R;out=np.concatenate([out,c])
    else:b=max(0,s-PAD)/R
    heard+=[[w,b+max(0,t)] for w,t in ws]
if not CUT:out=a
sm=difflib.SequenceMatcher(None,[w[1].lower() for w in W],[h[0].lower() for h in heard],autojunk=False)
T=[None]*len(W)
for m in sm.get_matching_blocks():
    for n in range(m.size):T[m.a+n]=heard[m.b+n][1]
miss=[W[i][1] for i in range(len(W)) if T[i] is None]
for i in range(len(T)):
    if T[i] is None:
        j=i
        while j<len(T) and T[j] is None:j+=1
        p0=T[i-1] if i else 0;p1=T[j] if j<len(T) else len(out)/R
        T[i]=p0+(p1-p0)/(j-i+1)
L=[[] for _ in txt]
for (li,w,red),t in zip(W,T):L[li].append([w,round(t,2),int(red)])
sf.write('voice.wav',out,R);json.dump(dict(lines=L,dur=len(out)/R),open('words.json','w'))
print('before',round(len(a)/R,1),'after',round(len(out)/R,1),'segments',len(seg),'interpolated',miss)
for i,l in enumerate(L):print(i,l[0][1],' '.join(w[0] for w in l))
