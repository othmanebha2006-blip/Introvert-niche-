# strip.sh name t1,t2,...  cols
rm -rf st_$1; node render.js ep2.html st_$1/ $2 2>&1 | head -8; python3 - $1 ${3:-6} <<'P'
import sys,glob
from PIL import Image
f=sorted(glob.glob(f"st_{sys.argv[1]}/*.jpg"),key=lambda p:float(p.split("/")[-1][:-4]));c=int(sys.argv[2]);w=360;h=640
o=Image.new("RGB",(w*c,h*-(-len(f)//c)))
for i,p in enumerate(f):o.paste(Image.open(p).resize((w,h)),(i%c*w,i//c*h))
o.save(f"q_{sys.argv[1]}.jpg",quality=88)
P
