# collapse every pause; cut in the quietest part with short crossfades
import soundfile as sf,numpy as np,json
a,sr=sf.read('ep/raw.wav');W=json.load(open('ep/raw.json'))
h=int(.005*sr);n=len(a)//h;e=np.array([np.sqrt((a[i*h:(i+1)*h]**2).mean()) for i in range(n)]);db=20*np.log10(e+1e-6);db-=np.percentile(db,95)
q=db<-34;sil=[];i=0
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        if (j-i)*.005>=.085:sil.append([i*.005,j*.005])
        i=j
    else:i+=1
PARA=[7.28,13.52,24.16,29.6,43.36]  # new beats get a hair more air
out=[];cur=0;mp=[];X=int(.006*sr);tot=0
def app(seg):
    global out
    if len(out)>=X and len(seg)>X:
        r=np.linspace(0,1,X);out[-X:]=list(np.array(out[-X:])*(1-r)+seg[:X]*r);out+=list(seg[X:]);return X/sr
    out+=list(seg);return 0
pos=0.
for s,t in sil:
    keep=.15 if any(abs(t-p)<.35 for p in PARA) else .065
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
o=np.array(out);sf.write('ep/voice.wav',o,sr)
print(len(a)/sr,'->',len(o)/sr,'cuts',len(mp)-1)
import scipy.signal as sg;sf.write('ep/voice16.wav',sg.resample_poly(o,1,3),16000)
P=[ # tokens consumed, caption
(1,'You'),(2,'woke up'),(1,'at'),(1,'*THREE_percent'),(1,'because'),(2,'*THIS guy'),(2,'stole your'),(1,'*CHARGER'),(3,'So he gets'),(2,'the *WHEEL'),
(2,'Every step'),(1,'charges'),(2,'*YOUR phone'),(2,'Minute one'),(1,'"Stairs?'),(1,'*EASY."'),(3,'But these stairs'),(2,'never *END'),(3,'If he stops,'),(2,'he *FALLS'),
(2,'Minute ten'),(1,'*FOUR_percent'),(2,'"Only *FOUR?"'),(3,'One full battery'),(2,'is like'),(1,'climbing'),(2,'*25_FLOORS'),(2,"And that's"),(2,'with a'),(2,'*PERFECT wheel'),(3,'This one is'),(1,'two hundred'),(2,'years *OLD'),
(2,'Hour one'),(2,'His legs'),(1,'*SHAKE'),(2,'His socks'),(2,'are *SOUP'),(3,'The goat is'),(1,'eating'),(2,'his *SNACKS'),(2,'You know'),(2,'this machine'),(3,'You pay for'),(1,'it'),(2,'every *MONTH'),(2,'The *TREADMILL'),
(2,'Around 1818,'),(2,'an engineer'),(3,'built it for'),(2,'British *PRISONS'),(1,'Prisoners'),(2,'climbed for'),(3,'*HOURS a day'),(2,'Some wheels'),(2,'made *NOTHING'),(3,'They called it'),(3,'"grinding the *WIND"'),
(2,'Hour five'),(1,'*FIFTY_percent'),(3,'But the climbing'),(1,"isn't"),(2,'the *WORST'),(1,'part'),(2,"It's the"),(1,'*NOTIFICATIONS'),(2,'Every buzz'),(1,'eats'),(2,'his *BATTERY'),(1,'Forty-nine'),(1,'Forty-*EIGHT'),(2,'"Stop *TEXTING!"')]
i=0;C=[]
for n,c in P:C.append([round(m(W[i][0]),3),c]);i+=n
assert i==len(W),(i,len(W))
json.dump({'len':round(len(o)/sr,3),'cap':C},open('app/ep01.json','w'))
print(C)
