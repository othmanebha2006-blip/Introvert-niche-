python3 prof.py; rm -rf pf; node render.js prof.html pf/ 1,2,3,4,5
python3 - <<'P'
from PIL import Image,ImageDraw
o=Image.new("RGB",(5*400,560),"white")
for k in range(5):
    im=Image.open(f"pf/{k+1}.000.jpg").crop((0,420,1080,1500)); im.save(f"pf/profile_{k+1}.png")
    m=Image.new("L",(1080,1080),0); ImageDraw.Draw(m).ellipse((0,0,1079,1079),fill=255)
    for sz,x,y in((390,5,5),(90,150,440)): o.paste(im.resize((sz,sz),Image.LANCZOS),(k*400+x,y),m.resize((sz,sz),Image.LANCZOS))
o.save("pf/sheet.jpg",quality=90)
P
