import numpy as np,soundfile as sf,subprocess,os
from kokoro_onnx import Kokoro
from concurrent.futures import ThreadPoolExecutor
K=Kokoro('k.onnx','v.bin');SR=24000
print([v for v in K.get_voices() if v[:2] in('am','af')])
def say(t,v,sp=1.0,semi=0):
    x,_=K.create(t,voice=v,speed=sp,lang='en-us')
    if semi:
        sf.write('_i.wav',x,SR);r=2**(semi/12);subprocess.run(['ffmpeg','-v','error','-y','-i','_i.wav','-af',f'rubberband=pitch={r}:formant=shifted','_o.wav'],check=True);x,_=sf.read('_o.wav')
    n=np.abs(x)>.012;i=np.where(n)[0];x=x[max(0,i[0]-400):i[-1]+1500];return x/np.sqrt((x**2).mean())*.09
gap=lambda s:np.zeros(int(s*SR))
def cat(p):return np.concatenate(p)
def out(n,x):
    sf.write('_t.wav',np.clip(x,-1,1),SR);subprocess.run(['ffmpeg','-v','error','-y','-i','_t.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','44100','-b:a','192k',n],check=True);print(n,round(len(x)/SR,1))
def f0(x):
    r=[]
    for i in range(0,len(x)-1200,600):
        w=x[i:i+1200]*np.hanning(1200)
        if (w**2).mean()<1e-3:continue
        a=np.correlate(w,w,'full')[1199:];k=np.argmax(a[60:340])+60
        if a[k]>.35*a[0]:r.append(SR/k)
    return round(float(np.median(r))) if r else 0
FIF=[('am_onyx',.92,0),('am_fenrir',.92,-1.5),('am_michael',.9,-2)]
YOU=[('am_puck',1.08,1),('am_adam',1.1,1.5),('am_echo',1.08,1)]
MOM=[('af_bella',.95,0),('af_kore',.95,-1)]
A="af_sarah"
F=["Happy birthday.","What's your sign?","Never trust an exit nine.","I want my money by Monday."]
Y=["Twenty-five!","Um, exit nine?","Twenty-five! Look!"];M=["Happiest day of my life."]
def aud(n,opts,L):
    p=[]
    for i,o in enumerate(opts):
        p+=[say(f"Option {i+1}.",A,1.1),gap(.35)];c=[]
        for l in L:x=say(l,*o);c.append(x);p+=[x,gap(.35)]
        print(n,i+1,o,'pitch',f0(cat(c)));p.append(gap(.5))
    out(n,cat(p))
aud('voices_50cent_options.mp3',FIF,F);aud('voices_you_options.mp3',YOU,Y);aud('voices_mom_options.mp3',MOM,M)
N=('am_liam',1.18,0);f,y,m=FIF[0],YOU[0],MOM[0]
D=[(N,"Eleven A M, he's driving, and he's got questions!",.12),(f,"How old are you turning?",.18),(y,"Twenty-five!",.3),(f,"What's your sign?",.7),(y,"Um, exit nine?",.35),(N,"Bro! You just read the road!",.6),(f,"Never trust an exit nine.",.6),
(N,"Five P M, he throws you a surprise party! And the surprise is, your MOM?! She knows! She was THERE!",.15),(f,"Ma'am. Is today his birthday?",.6),(N,"She looks at you, she looks at the horse.",.4),(m,"Happiest day of my life.",.3),(N,"Why does she have a horse now?!",.3)]
out('dialogue_test.mp3',cat([z for v,t,g in D for z in(say(t,*v),gap(g))]))
