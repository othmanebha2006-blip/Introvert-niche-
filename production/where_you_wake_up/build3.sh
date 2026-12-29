cd "$(dirname "$0")"
python3 - <<'P'
import re
s=open('style3.src.html').read()
s=s.replace('//@@SCENES@@',''.join(open(f).read() for f in ['scenesA.js','scenesB.js']))
open('style3.html','w').write(s)
P
