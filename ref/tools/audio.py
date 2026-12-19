import subprocess,sys,numpy as np
src=sys.argv[1]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar','22050','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
sr=22050;hop=int(sr*0.1)
n=len(a)//hop
def db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
rows=[]
for i in range(n):
    s=a[i*hop:(i+1)*hop]
    S=np.abs(np.fft.rfft(s*np.hanning(len(s))));f=np.fft.rfftfreq(len(s),1/sr)
    lo=20*np.log10(S[(f<150)].mean()+1e-9);mid=20*np.log10(S[(f>300)&(f<3000)].mean()+1e-9);hi=20*np.log10(S[f>5000].mean()+1e-9)
    rows.append((i/10,db(s),lo,mid,hi))
r=np.array(rows)
print('integrated-ish rms dB',round(db(a),1),'peak',round(20*np.log10(np.abs(a).max()),1))
# print compact timeline every 0.1s for first 9s and quietest 0.1s windows
for t,d,lo,mid,hi in (r[:90] if len(sys.argv)<3 else []):
    print(f"{t:4.1f} {d:6.1f} lo{lo:6.1f} mid{mid:6.1f} hi{hi:6.1f}")
q=r[r[:,0]<r[-1,0]-4.5]
print('quietest windows (floor = music bed level):',np.round(np.percentile(q[:,1],[2,10,50,90]),1))
st=r[(r[:,0]>9)&(r[:,0]<r[-1,0]-8)]
print('story: median lo',round(np.median(st[:,2]),1),'mid',round(np.median(st[:,3]),1),'frac windows bass>15',round((st[:,2]>15).mean(),2),'frac silent-mid(<-40)',round((st[:,3]<-40).mean(),2))
