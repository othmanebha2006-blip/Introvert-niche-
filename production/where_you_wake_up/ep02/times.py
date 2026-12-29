import json,re,subprocess
w=json.load(open("words_tight.json")); OFF=2.2; CUT=53.75; EX=.9
e=subprocess.run("ffmpeg -hide_banner -i voice_tight.wav -af silencedetect=n=-38dB:d=0.12 -f null -",shell=True,capture_output=True,text=True).stderr
SI=[(float(a),float(b)) for a,b in zip(re.findall(r"silence_start: ([\d.]+)",e),re.findall(r"silence_end: ([\d.]+)",e))]
F=lambda s:s+OFF+(EX if s>CUT else 0)
def snap(t):
    for a,b in SI:
        if a-.3<t<b: return b
    return t
def endsnap(t):
    for a,b in SI:
        if a-.05<t<b+.1: return a
    return t
W=[(a,snap(s),endsnap(x)) for a,s,x in w]
C="""You’re seven|and your mom|asks you to|never lose|your number|It hangs|around your neck|You have|a name|The government|only uses|the number|One day|a policeman|comes to your door|He says|the hunting is|better up north|And if you|don’t like it?|“Two years.|Then you can|go home.”|So your family|gets on a ship|They leave|your grandmother|on another island|They leave you|on a beach|No houses|No people|Only|a flag|In October|the sun goes down|It comes back|in February|You’re 15|Your dad asks|to go home|Two years|he says|It’s been eight|The policeman|raises the flag|You’re 25 now|and a man|knocks on your door|He says you can|have a name now|He takes back|your number|You ask him|why they sent|you here|He looks at|the flag|There was never|better hunting|They needed|someone to live|under it|That night|your son asks|when you go home|“Two years.”|And the worst part?|This is real|In the 1950s|Canada moved|about 90 Inuit|to the High Arctic|The government paid|for the trip home|35 years later|*Search the High Arctic Exiles""".split("|")
i=11; out=[]
for c in C:
    n=len(c.strip("*").split()); ws=W[i:i+n]; i+=n
    assert re.sub(r"\W","",ws[0][0]).lower()[:3]==re.sub(r"\W","",c.split()[0]).lower()[:3],(c,ws)
    out.append([round(F(ws[0][1])-.04,2),round(F(ws[-1][2])+.2,2),c])
assert i==len(W),(i,len(W))
for k in range(len(out)-1): out[k][1]=min(out[k][1],out[k+1][0]) if out[k+1][0]-out[k][1]>.25 else out[k+1][0]
out=[o for o in out if o[2][0]!="*"]
OLD=json.load(open("caps_v1.json")); full=out
assert [o[2] for o in OLD]==[o[2] for o in full]
hi=[k for k,w in enumerate(W) if w[0].lower().startswith("high")][0]-1
two=[o for o in full if o[2]=="“Two years.”"][0]
endtwo=F(W[[k for k,w in enumerate(W) if w[0]=="And"][-1]-1][2])
last=F(W[-4-1][1]); D=round(F(W[-1][2])+1.15,1)
A=[(0,0),(3.7233,3.7233),(3.95,3.95),(4.74,F(W[hi][1])-.04)]+[(o[0],n[0]) for o,n in zip(OLD,full)]+[(63.4,endtwo+.35),(75.0,F(W[-5][1])-.05 if W[-5][0].lower()=="search" else last),(78.0,D)]
A=sorted(set((round(a,3),round(b,3)) for a,b in A)); assert all(y[1]>x[1] and y[0]>x[0] for x,y in zip(A,A[1:])),A
import numpy as np
SH=[float(x) for x in re.findall(r"\[([\d.]+),s\w+\]",open("ep2.js").read().split("const SH=")[1].split(";")[0])]
NS=[float(np.interp(x,[a for a,b in A],[b for a,b in A])) for x in SH]
for o in out:
    for q in NS:
        if o[0]+.12<q<o[1] and o[1]-q<.55: o[1]=round(q,3); break
r=[(y[1]-x[1])/(y[0]-x[0]) for x,y in zip(A,A[1:])]; print("rate",round(min(r),2),round(max(r),2),"D",D,"endtwo",round(endtwo,2),"words before Search:",W[-5:])
json.dump(dict(A=A,D=D,endtwo=endtwo,NS=NS,CUT=CUT,OFF=OFF,EX=EX),open("map.json","w"))
json.dump(out,open("caps.json","w"),ensure_ascii=False)
print(" | ".join(f"{a} {c}" for a,b,c in out))
