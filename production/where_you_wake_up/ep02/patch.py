s=open("../ep1/ep1.html").read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
rep("TG=[88.4,22.2]","TG=[-93,74.7]"); rep("d.id=='356'","d.id=='124'"); rep("HIT=4.39","HIT=3.7233")
i=s.index("function shotB("); j=s.index("function village",i)
s=s[:i]+s[j:]
i=s.index("/* ============ EP01"); s=s[:i]+open("ep2.js").read().replace("@@MAP@@",__import__("json").dumps(__import__("json").load(open("map.json"))["A"])).replace("@@CAPS@@",open("caps.json").read())+"\n</script>"
# prop functions of EP01 that EP02 reuses
e=open("../ep1/ep1.html").read()
import re
for f in ("ripples","pointArm"):
    a=e.index("function "+f+"("); b=e.index("\nfunction ",a+5); s=s.replace("/*@PROPS*/","/*@PROPS*/\n"+e[a:b])
open("ep2.html","w").write(s)
