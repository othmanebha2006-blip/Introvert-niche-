# second "twenty-four" was read as letters: put the clean take there, higher and louder
import subprocess,json,numpy as np,scipy.io.wavfile as w
import sys;d=sys.argv[1]+'/' # usage: fix_word_fu.py workdir, run before audio_join_fu.py
import os
if not os.path.exists(d+'in0.wav'): os.rename(d+'in.wav',d+'in0.wav'); os.rename(d+'in.wav.json',d+'in0.json')
r,x=w.read(d+'in0.wav');x=x.astype(float)
w.write(d+'tk.wav',r,x[int(50.68*r):int(51.47*r)].astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',d+'tk.wav','-af','rubberband=pitch=1.19:tempo=0.94:formant=preserved,equalizer=f=2800:t=q:w=1:g=3','-ar',str(r),d+'tk2.wav'],check=True)
_,y=w.read(d+'tk2.wav');y=y/32768;ref=np.sqrt((x[int(51.9*r):int(53.3*r)]**2).mean())/32768
y=y/np.sqrt((y**2).mean())*ref;y=np.tanh(y*1.1)/1.1;a=int(51.74*r);b=int(53.42*r);x[a:b]=0;n=len(y);x[a:a+n]=y*32767
w.write(d+'in.wav',r,np.clip(x,-32767,32767).astype(np.int16))
W=json.load(open(d+'in0.json'));W=[q if 'TWN' not in q[2] else [51.79,51.74+n/r-.03,'twenty-four?!'] for q in W];json.dump(W,open(d+'in.wav.json','w'))
H=441;e=20*np.log10(np.sqrt((x[a-44100//20:b][: (b-a)//H*H].reshape(-1,H)**2).mean(1))/32768+1e-6);print(n/r,(e>-45).astype(int).tolist())
