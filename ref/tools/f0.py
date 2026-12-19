import sys,subprocess,numpy as np
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
def f0(a,sr=16000,t0=0,t1=None):
    a=a[int(t0*sr):int(t1*sr) if t1 else None];w=640;out=[]
    for i in range(0,len(a)-w,320):
        s=a[i:i+w]
        if np.sqrt((s**2).mean())<0.03: continue
        s=s-s.mean();c=np.correlate(s,s,'full')[w-1:]
        lo,hi=int(sr/300),int(sr/60);k=lo+np.argmax(c[lo:hi])
        if c[k]>0.4*c[0]: out.append(sr/k)
    return np.median(out) if out else 0
for p in sys.argv[1:]:
    t=(9,57) if 'R' in p.split('/')[-1][:2] else (0,None)
    print(p.split('/')[-1],round(f0(load(p),16000,*t),1))
