# voice clock -> video clock, captions, shot times
import json,re,subprocess
w=json.load(open("words_in.json"))[7:]
e=subprocess.run("ffmpeg -hide_banner -i voice_in.wav -af silencedetect=n=-38dB:d=0.12 -f null -",shell=True,capture_output=True,text=True).stderr
SI=[(float(a),float(b)) for a,b in zip(re.findall(r"silence_start: ([\d.]+)",e),re.findall(r"silence_end: ([\d.]+)",e))]
OFF=2.22; EX=[(15.36,.25),(46.96,.35),(58.27,.75)]   # extra beats
M=lambda s:s+OFF+sum(d for a,d in EX if s>a)
def st(t):
    for a,b in SI:
        if a-.2<t<b: return b
    return t
def en(t):
    for a,b in SI:
        if a-.08<t<b+.1: return a
    return t
C="""*France|*Strasbourg|You're seven|and your mom|can't stop|dancing|It's been|three days|There is|no music|You beg her|to come home|She says|“I can't”|Her shoes|are red|They weren't|red before|Then your neighbor|starts|Then the baker|Then half|the street|Nobody|is smiling|Your dad runs|to the doctors|They say|her blood|is too hot|They say there's|only one cure|More dancing|So the city|builds a stage|It hires|a band|Now there is|music|By August|hundreds|are dancing|Some of them|fall|Some of them|don't get up|So the city|bans the music|Your mom|doesn't notice|They put her|on a wagon|and take her|to a saint|in the mountains|A priest|gives her|new shoes|They're red|too|And she|stops|You're 15|and your mom|never wears|shoes again|You're 25 now|It's your|daughter's birthday|Someone plays|the fiddle|Everyone|claps|You look|down|Your foot|is moving|And the worst part?|This is real|In 1518|up to 400|people in Strasbourg|danced for days|500 years later|nobody knows|exactly why""".split("|")
i=0;out=[]
N=lambda s:re.sub(r"\W","",s).lower()
for c in C:
    n=len(c.strip("*").split()); 
    ws=w[i:i+n]; i+=n
    assert [N(x[2]) for x in ws]==[N(x) for x in c.strip("*").split()],(c,ws)
    out.append([round(M(st(ws[0][0]))-.04,2),round(M(en(ws[-1][1]))+.18,2),c])
assert i==len(w)
for k in range(len(out)-1):
    if out[k+1][0]-out[k][1]<.25: out[k][1]=out[k+1][0]
D=round(M(en(w[-1][1]))+1.3,1); out=[o for o in out if o[2][0]!="*"]
json.dump(dict(caps=out,D=D,OFF=OFF,EX=EX),open("map.json","w"),ensure_ascii=False)
print("D",D," | ".join(f"{a}-{b} {c}" for a,b,c in out))
