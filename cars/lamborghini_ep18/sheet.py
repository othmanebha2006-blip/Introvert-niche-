import sys, subprocess
from PIL import Image
ts = sys.argv[2:]; out = sys.argv[1]
subprocess.run(["python3", "render.py", "test"] + ts, check=True)
ims = [Image.open(f"work/test_{t}.png").crop((0, 0, 1080, 1150)).resize((360, 383)) for t in ts]
cols = 6; rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (360 * cols, 383 * rows), (200, 200, 200))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * 360, (i // cols) * 383))
S.save(out)
