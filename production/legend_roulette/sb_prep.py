# captions, mouth envelope and time map for the Soulja Boy episode. usage: sb_prep.py workdir -> sb_data.json
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'sb_edl.json'));ws=json.load(open(W+'in.wav.json'))
def at(t):
    for a,b,c,d in E:
        if t<a:return c
        if t<=b:return c+(t-a)/(b-a)*(d-c)
    return E[-1][3]
q=[]
for a,b,s in ws:
    if q and s[0] in '&-.,':q[-1][1]=b;q[-1][2]+=s
    else:q.append([a,b,s])
C="""|SOULJA~BOY?!;YOU OPEN|YOUR EYES;HE’S|STANDING;OVER|YOUR BED;I WOKE UP|FIRST;HOW DID YOU|GET IN;MY|HOUSE?!;I LIVED HERE|FIRST;|OKAY;YOU NEED TO|BEAT;THIS GUY AT|SOMETHING;|ANYTHING;SO YOU RUN TO|SCHOOL;HE’S ALREADY|IN YOUR SEAT;THE TEACHER|OPENS;THE|HISTORY BOOK;PAGE|ONE;A CAVE|PAINTING;40,000 YEARS|OLD;IT’S A|LITTLE MAN;IN BIG|SUNGLASSES;AND HE’S|DANCING?!;THE TEACHER|STARTS CRYING;|SIR;IT’S AN|HONOR;|FINE;YOU RACE HIM|IN GO-KARTS;YOU WIN BY|THREE;WHOLE|LAPS;|FINALLY;YOU’RE|FIRST!;|YEAH;BUT I LOST|FIRST;AND THEY GIVE|HIM;THE|TROPHY?!;|THAT’S~IT;YOU STEAL A|ROCKET;YOU FLY TO|THE MOON;YOU PLANT|YOUR FLAG;NOBODY HAS|EVER;STOOD|HERE;|YOU~DID~IT;YOU’RE|FIRST!;THEN YOU HEAR|A LAWN CHAIR;TOOK YOU|LONG ENOUGH;YOU SCREAM|SO LOUD;YOU|WAKE UP;YOU’RE IN|YOUR BED;IT’S|QUIET;HE’S|NOT HERE;|OH;IT WAS ALL|JUST A DREAM;I DREAMED IT|FIRST""".split(';')
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').replace('~',' ').split());a,b=c.split('|');o.append([at(q[i][0]),at(q[i+n-1][1]),a,b.replace('~',' '),' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[-.05+a/24,-.05+b/24,p,r,''] for a,b,p,r in[(1,19,'YOU JUST','WON'),(19,31,'A','DAY'),(31,48,'WITH A','RAPPER!'),(48,64,'AND','IT’S...'),(65,80,'','IT’S...'),(80,102,'','IT’S...')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'edl':[[round(v,3) for v in r] for r in E],'end':round(end,3)},open('sb_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}  <{z[4]}>",end='; ')
