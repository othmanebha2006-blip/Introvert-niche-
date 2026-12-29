# knife lands 0.80 s after the wheel stops: take 8 frames out of the riser, at the smoothest splice
import soundfile as sf,numpy as np
s=48000; G=int(8/30*s); W=int(.05*s)
h,_=sf.read("hook48.wav"); m,_=sf.read("mix.wav")
db=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9)
best=max(range(int(3.40*s),int(3.86*s),24),key=lambda a:np.corrcoef(h[a:a+W,0],h[a+G:a+G+W,0])[0,1]-.05*abs(db(h[a:a+W])-db(h[a+G:a+G+W])))
print("splice at",best/s,"levels",db(h[best:best+W]),db(h[best+G:best+G+W]))
def cut(x):
    f=np.linspace(0,1,W)[:,None]; return np.r_[x[:best],x[best:best+W]*np.cos(f*np.pi/2)**2+x[best+G:best+G+W]*np.sin(f*np.pi/2)**2,x[best+G+W:]]
sf.write("hook48_v2.wav",cut(h),s); y=cut(m); sf.write("mix_v2.wav",y,s)
hit=int(3.9*s)+np.argmax(np.abs(y[int(3.9*s):int(4.3*s),0])>.3); print("hit at",hit/s,"dur",len(y)/s)
for a in np.arange(2.8,4.2,.1): print(round(a,1),round(db(y[int(a*s):int((a+.1)*s)]),1),end=" | ")
