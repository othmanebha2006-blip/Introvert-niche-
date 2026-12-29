import json,re,subprocess
w=json.load(open("words_in.json")); OFF=2.05; CUT=61.1; EX=1.1
e=subprocess.run("ffmpeg -hide_banner -i voice_in.wav -af silencedetect=n=-38dB:d=0.12 -f null -",shell=True,capture_output=True,text=True).stderr
SI=[(float(a),float(b)) for a,b in zip(re.findall(r"silence_start: ([\d.]+)",e),re.findall(r"silence_end: ([\d.]+)",e))]
F=lambda s:s+OFF+(EX if s>CUT else 0)
def snap(t):
    for a,b in SI:
        if a-.2<t<b: return b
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
SH=[float(x) for x in re.findall(r"\[([\d.]+),s\w+\]",open("ep2.js").read().split("const SH=")[1].split(";")[0])]
for o in out:
    for s in SH:
        if o[0]+.12<s<o[1] and o[1]-s<.55: o[1]=s; break
        if s<o[0] and o[0]-s<0: pass
json.dump(out,open("caps.json","w"),ensure_ascii=False)
print(" | ".join(f"{a} {c}" for a,b,c in out))
