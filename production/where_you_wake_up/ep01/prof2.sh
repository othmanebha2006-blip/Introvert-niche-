python3 prof2_patch.py; rm -rf pf2; node render.js prof2.html pf2/ 1,2,3,4,5
python3 - <<'P'
from PIL import Image,ImageDraw
o=Image.new("RGB",(5*400,560),"white")
for k in range(5):
    im=Image.open(f"pf2/{k+1}.000.jpg").crop((0,420,1080,1500)); im.save(f"pf2/profile_{k+1}.png")
    m=Image.new("L",(1080,1080),0); ImageDraw.Draw(m).ellipse((0,0,1079,1079),fill=255)
    for sz,x,y in((390,5,5),(90,150,440)): o.paste(im.resize((sz,sz),Image.LANCZOS),(k*400+x,y),m.resize((sz,sz),Image.LANCZOS))
o.save("pf2/sheet.jpg",quality=90)
P
