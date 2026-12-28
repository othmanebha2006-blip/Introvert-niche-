import json,cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/273458668098/scratchpad/';W,H=1080,1920
CAP=[(0,"WHAT DID THE"),(11,"ROMANS THINK"),(35,"OF NORTHERNERS?"),(68,""),(78,"THE ROMANS CALLED"),(102,"THE NORTH"),(118,"SEPTENTRIO,"),(151,"WHICH LITERALLY MEANS,"),(182,"SEVEN OXEN."),(224,"BUT THAT WASN’T"),(242,"THE INSULT."),(275,"THEY GENUINELY"),(285,"THOUGHT THE COLD"),(306,"HAD SLOWED"),(321,"THEIR BRAINS."),(351,"SO THE FURTHER YOU LIVED"),(378,"FROM THE SUN,"),(408,"THE SLOWER YOU GOT.")]
FN='/home/user/Introvert-niche-/production/ancient_opinions/fonts/';import glob
fp=[f for f in glob.glob(FN+'*') if 'ontserrat' in f][0]
def mk(t):
    z=73
    while True:
        f=ImageFont.truetype(fp,z)
        try:f.set_variation_by_axes([800])
        except Exception:pass
        w=f.getlength(t)
        if w<890 or z<48:break
        z-=1
    a=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('L',(W,H),0);p=(W/2,1455)
    d=ImageDraw.Draw(sh);d.text((p[0]+2,p[1]+5),t,255,f,anchor='mm',stroke_width=5);sh=sh.filter(ImageFilter.GaussianBlur(7))
    a.paste((0,0,0,255),(0,0),sh.point(lambda v:int(v*.75)));ImageDraw.Draw(a).text(p,t,(255,255,255,255),f,anchor='mm');b=np.array(a).astype(np.float32);return b[...,:3],b[...,3:]/255
C=[(f,mk(t) if t else None) for f,t in CAP]
def frame(i,src):
    a=cv2.imread(src)[...,::-1];a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);b=cv2.GaussianBlur(a,(0,0),2.0);a=a+.55*(a-b)
    g=np.random.default_rng(i).normal(0,1.5,(H//2,W//2)).astype(np.float32);a+=cv2.resize(g,(W,H))[...,None]
    c=[x for f,x in C if f<=i][-1]
    if c:a=a*(1-c[1])+c[0]*c[1]
    return np.clip(a,0,255).astype(np.uint8)
if __name__=='__main__':
    o=sys.argv[1];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',S+'mix15.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t','15','-movflags','+faststart',o],stdin=subprocess.PIPE)
    for i in range(450):p.stdin.write(frame(i,S+f'b/r/{i:04d}.png').tobytes())
    p.stdin.close();print(p.wait())
