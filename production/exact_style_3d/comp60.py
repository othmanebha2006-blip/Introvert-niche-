# python3 comp60.py part a b  -> lossless-ish segment ;  python3 comp60.py join out.mp4
import sys,subprocess,os,cv2,numpy as np
sys.argv_=sys.argv;from comp import C,W,H,S
cv2.setNumThreads(1);D=S+'b/r60/%04d.png';cache={}
def rd(h):
    if h not in cache:
        a=cv2.imread(D%h);cache[h]=(a.astype(np.float32),cv2.cvtColor(cv2.resize(a,(W//2,H//2),interpolation=3),6))
        for k in [k for k in cache if abs(k-h)>5]:del cache[k]
    return cache[h]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST);gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def clean(h):
    a,g=rd(h);acc=a.copy();ws=np.ones((H,W),np.float32)
    for d in(-2,-1,1,2):
        if not 0<=h+d<900:continue
        b,gb=rd(h+d);f=cv2.resize(dis.calc(g,gb,None),(W,H),interpolation=1)*2;w=cv2.remap(b,gx+f[...,0],gy+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        e=cv2.GaussianBlur(np.abs(w-a).max(2),(0,0),1.5);k=np.exp(-(e/7.)**2)*(.9 if abs(d)==1 else .6);acc+=w*k[...,None];ws+=k
    return acc/ws[...,None]
def frame(h):
    a=clean(h);a=a+.45*(a-cv2.GaussianBlur(a,(0,0),1.1));a=a[...,::-1];c=[x for f,x in C if f<=h/2][-1]
    a=a+(np.random.default_rng(h).random((H,W,1),dtype=np.float32)-.5)  # sub-visible dither against banding
    if c:a=a*(1-c[1])+c[0]*c[1]
    return np.clip(a+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='part':
        a,b=map(int,sys.argv[2:4]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-qp','6','-preset','ultrafast','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p',S+f'seg_{a:04d}.mkv'],stdin=subprocess.PIPE)
        for h in range(a,b):p.stdin.write(frame(h).tobytes())
        p.stdin.close();print(a,p.wait())
    else:
        import glob;open(S+'segs.txt','w').write(''.join(f"file '{x}'\n" for x in sorted(glob.glob(S+'seg_*.mkv'))))
        print(subprocess.call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',S+'segs.txt','-i',S+'mix15.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:v','libx264','-crf','15','-preset','medium','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-t','15','-movflags','+faststart',sys.argv[2]]))
