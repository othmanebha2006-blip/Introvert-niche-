# finished 60 fps chunks + mix -> video that follows the shortened voice. usage: retime.py CHUNKDIR cuts.json mix.wav LEN_OLD out.mp4
import sys,json,glob,os,re,subprocess as sp
D,C,mix,L,out=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3],float(sys.argv[4]),sys.argv[5]
N=round(L*60);src=[];p=0
for a,b,m in C:
    a,b,m=round(a*60),round(b*60),round(m*60);src+=range(p,a);src+=[a+int((i+.5)*(b-a)/m) for i in range(m)];p=b      # the short gap runs through the whole old pause, faster
src+=range(p,N);assert src==sorted(src) and len(set(src))==len(src)
f=sorted(x for x in glob.glob(D+'/*.mp4') if re.fullmatch(r'\d{5}\.mp4',os.path.basename(x)));l=D+'/list.txt';open(l,'w').write(''.join(f"file '{x}'\n" for x in f))
W,H=1080,1920;S=W*H*3//2;n=len(src)
r=sp.Popen(['ffmpeg','-v','error','-f','concat','-safe','0','-i',l,'-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE)
w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{W}x{H}','-r','60','-i','-','-i',mix,'-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','19','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-colorspace','bt470bg','-color_range','tv','-c:a','aac','-b:a','256k','-t',f'{n/60:.4f}','-movflags','+faststart',out],stdin=sp.PIPE)
want=set(src);i=k=0
while True:
    b=r.stdout.read(S)
    if len(b)<S:break
    if i in want:w.stdin.write(b);k+=1
    i+=1
w.stdin.close();w.wait();print('old frames',i,'of',N,'| new frames',k,'of',n,'|',round(n/60,2),'s')
