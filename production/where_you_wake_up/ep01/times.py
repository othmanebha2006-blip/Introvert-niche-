import json
w=json.load(open("words_in.json")); OFF=2.84; CUT=63.2; EX=1.1
W=[(a.strip(),round(s+OFF+(EX if s>CUT else 0),2),round(e+OFF+(EX if s>CUT else 0),2)) for a,s,e in w]
# merge "3 ,000"
M=[]
for x in W:
    if x[0].startswith(",") and M: M[-1]=(M[-1][0]+x[0],M[-1][1],x[2])
    else: M.append(x)
W=M
C="""You’re seven|and your mom|asks you to|tie a face|to the back of|your dad’s head|because the tiger|attacks|from behind|but never if|you’re looking at it|So the face|has big eyes|and it|never blinks|Your dad goes|into the forest|for honey|and your mom|takes off|her red sari|She puts on|white|Here|white is|for widows|But your dad|is still alive|She wears it|so he comes home|Days later|he does|and she wears|red again|You’re 15|Every spring|the face|the white|the red|Then one spring|the boat comes back|without him|They only give you|the face|It never|blinked|Your mom never|wears red again|and his own family|gives her|a new name|*husband eater|You’re 25 now|and there is|no money|There is|only honey|Your son ties|the face to the|back of your head|Your wife is|already in white|The forest is quiet|but you’re|not scared|The face is|watching behind you|Then you see|the tiger|It’s in front|of you|And the worst part?|This is real|About|3,000 women|here are called|tiger widows|Many were|blamed for it|*Search tiger widows of the Sundarbans""".split("|")
import subprocess,re
e=subprocess.run("ffmpeg -hide_banner -i voice_in.wav -af silencedetect=n=-40dB:d=0.12 -f null -",shell=True,capture_output=True,text=True).stderr
SI=[(float(a),float(b)) for a,b in zip(re.findall(r"silence_start: ([\d.]+)",e),re.findall(r"silence_end: ([\d.]+)",e))]
SI=[(a+OFF+(EX if a>CUT else 0),b+OFF+(EX if a>CUT-.3 else 0)) for a,b in SI]
def snap(t):
    for a,b in SI:
        if a-.2<t<b: return b
    return t
i=10; out=[]
for c in C:
    n=len(c.strip("*").split()); ws=W[i:i+n]; i+=n
    a=snap(ws[0][1])-.05
    out.append([round(a,2),round(ws[-1][2]+.22,2),c]); 
assert i==len(W),(i,len(W),W[i-3:])
for k in range(len(out)-1): out[k][1]=min(out[k][1],out[k+1][0]) if out[k+1][0]-out[k][1]>.25 else out[k+1][0]
out=[o for o in out if o[2][0]!="*"]
json.dump(out,open("caps.json","w"),ensure_ascii=False); print(out)
# captions never outlive their shot
SH=[float(x) for x in re.findall(r"\[([\d.]+),s\w+\]",open("ep1.js").read().split("const SH=")[1].split(";")[0])]
fr=[]
for o in out:
    for s in SH:
        if o[0]+.15<s<o[1] and o[1]-s<.6:
            fr.append(f"{int(s*30)-1}-{int(o[1]*30)+1}"); o[1]=s; break
json.dump(out,open("caps.json","w"),ensure_ascii=False); open("force.txt","w").write(" ".join(fr)); print("FORCE",fr)
