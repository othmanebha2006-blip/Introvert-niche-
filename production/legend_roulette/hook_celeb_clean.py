# hook_celeb_clean.py WORKDIR : the chosen spoken hook of the celebrity series (first mixed version), rebuilt from the original recordings, clean and clear
# needs mono 48 kHz h.wav (rapper hook) and b.wav (the user's sentence). "You just won a" + "and it's, it's, it's" = h, "day with a celebrity" = b. Words, timing and the soft echo on "it's" stay as chosen.
import sys,json,subprocess,numpy as np,scipy.io.wavfile as w
from scipy.signal import butter,sosfilt,sosfiltfilt,firwin2,fftconvolve
from hook_celeb_tools import match
W=sys.argv[1]+'/';SR=48000;L=lambda f:w.read(W+f)[1]/32768.
hp=lambda x:sosfiltfilt(butter(2,70,'high',fs=SR,output='sos'),x)
h,b=hp(L('h.wav')),L('b.wav');B=hp(match(b,h));sm=lambda x,ms:np.convolve(np.pad(x,int(ms*SR/2000),'edge'),np.hanning(int(ms*SR/2000)*2+1)/np.hanning(int(ms*SR/2000)*2+1).sum(),'valid')[:len(x)]
lev=lambda x:(lambda e:np.sqrt((x[e>.4*e.max()]**2).mean()))(np.sqrt(sm(x**2,30)))
def quiet(x,lo=-38,cut=16): # push down what lies between the words; the words are not touched
    e=10*np.log10(sm(x**2,12)+1e-12);e-=20*np.log10(lev(x));g=-cut*np.clip((lo-e)/12,0,1);return x*10**(sm(g,16)/20)
def piece(x,s,e,i,o):
    y=x[int(s*SR):int(e*SR)].copy();n=int(i*SR);m=int(o*SR);y[:n]*=np.sin(np.linspace(0,np.pi/2,n))**2;y[len(y)-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2;return y
p1=piece(quiet(h[:int(1.9*SR)]),.03,.868,.008,.012);p2=piece(quiet(B),.752,2.12,.008,.14);p3=piece(h,2.0,4.44,.012,.10) # "celebrity" now rings out under "and" instead of being cut
p2*=lev(p1)/lev(p2);p3*=lev(p1)/lev(p3);t2=.868-.03-.010;t3=t2+(1.94-.752)+.012
x=np.zeros(int((t3+2.44)*SR)+10)
for y,t in((p1,0),(p2,t2),(p3,t3)):i=int(t*SR);x[i:i+len(y)]+=y
# tone: less box, more presence
F=[0,60,120,250,380,600,1200,2200,3500,5000,8000,11000,24000];D=[-6,-1,0,-1.5,-3,-1,0,2,4,3.5,2,2.5,1.5];x=fftconvolve(x,firwin2(2049,np.array(F)/24000,10**(np.array(D)/20)),'same')
# calmer s sounds, as loud as the voice needs and not more
S=sosfiltfilt(butter(3,[4800,13500],'band',fs=SR,output='sos'),x);es=np.sqrt(sm(S**2,8));r=.30*lev(x);g=np.minimum(1,(r/np.maximum(es,1e-6))**.75);x=x+(sm(g,6)-1)*S
# same loudness for every word
e=np.sqrt(sm(x**2,140));r=np.median(e[e>.3*e.max()]);g=np.clip((r/np.maximum(e,1e-4))**.6,.65,1.4);g=np.where(e>.25*r,g,1);x*=sm(g,100)
w.write(W+'clean0.wav',SR,(x/abs(x).max()*.8*32767).astype(np.int16));af='acompressor=threshold=-18dB:ratio=1.8:attack=12:release=140,'
q=subprocess.run(['ffmpeg','-hide_banner','-i',W+'clean0.wav','-af',af+'loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;d=json.loads(q[q.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i',W+'clean0.wav','-af',af+f"volume={-14-float(d['input_i']):.2f}dB,alimiter=limit=.84:level=false:attack=3:release=40",'-ar','48000',W+'clean.wav'],check=True);print(round(len(x)/SR,2),'s, parts at',round(t2,3),round(t3,3))
