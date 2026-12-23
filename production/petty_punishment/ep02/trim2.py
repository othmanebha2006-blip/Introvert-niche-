# collapse every pause; cut in the quietest part with short crossfades
import soundfile as sf,numpy as np,json
a,sr=sf.read('ep2/raw.wav');W=json.load(open('ep2/raw.json'))
h=int(.005*sr);n=len(a)//h;e=np.array([np.sqrt((a[i*h:(i+1)*h]**2).mean()) for i in range(n)]);db=20*np.log10(e+1e-6);db-=np.percentile(db,95)
q=db<-29;sil=[];i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        if (j-i)*.005>=.065:sil.append([i*.005,j*.005])
        i=j
    else:i+=1
PARA=[9.44,15.76,29.6,35.84,47.2,54.88,66.16,74.4,79.6]
out=[];cur=0;mp=[];X=int(.006*sr);tot=0
def app(seg):
    global out
    if len(out)>=X and len(seg)>X:
        r=np.linspace(0,1,X);out[-X:]=list(np.array(out[-X:])*(1-r)+seg[:X]*r);out+=list(seg[X:]);return X/sr
    out+=list(seg);return 0
pos=0.
for s,t in sil:
    keep=.14 if any(abs(t-p)<.35 for p in PARA) else .05
    if t>=len(a)/sr-.03:keep=.1
    if t-s<=keep+.02:continue
    c0=s+keep*.55;c1=t-keep*.45
    if s<.02:c0=0;c1=t-.03
    d=app(a[int(cur*sr):int(c0*sr)]);mp.append((cur,c0,len(out)/sr-(c0-cur)));cur=c1
app(a[int(cur*sr):]);mp.append((cur,len(a)/sr,len(out)/sr-(len(a)/sr-cur)))
def m(t):
    for s,e,o in mp:
        if t<s:return o
        if t<=e:return o+t-s
    return len(out)/sr
o=np.array(out);sf.write('ep2/voice.wav',o,sr)
print(len(a)/sr,'->',len(o)/sr,'cuts',len(mp)-1)
import scipy.signal as sg;sf.write('ep2/voice16.wav',sg.resample_poly(o,1,3),16000)
import pickle;pickle.dump(mp,open('ep2/mp.pkl','wb'))
r=len(sil);print('silences',r,'total',sum(t-s for s,t in sil))
