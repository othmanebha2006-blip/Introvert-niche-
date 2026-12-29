# captions + mouth envelope for the Snoop episode. usage: snoop_prep.py voice.wav words.json -> snoop_data.json
import sys,json,re
import numpy as np,scipy.io.wavfile as w
C="""SNOOP PULLS|UP;TO GET|YOU.;YOU CAN’T SEE|ANYTHING.;GOOD MORNING,|NEPHEW.;OH, HE’S IN THE|BACK;WITH|YOU.;SO WHO’S|DRIVING?;RELAX,|NEPHEW.;BACK AT|SNOOP’S;|PLACE,;THERE’S A PLATE OF|BROWNIES.;YOU EAT|THREE.;|NEPHEW,;HOW MANY DID YOU|EAT?;|UH...;|THREE?;HE TOOK HIS|GLASSES;|OFF.;HE NEVER TAKES|HIS;GLASSES|OFF.;RELAX,|NEPHEW.;DON’T FIGHT|IT.;DON’T FIGHT|WHAT?!;TWO|P.M.;SNOOP TAKES|YOU;TO THE|STUDIO.;YOU FEEL|FINE.;YOU’RE REALLY|FEELING;THIS|BEAT.;|NEPHEW,;WE AIN’T STARTED|YET.;OKAY, JUST SIT|DOWN.;SORRY, IS|SOMEBODY;SITTING|HERE?;YOU JUST ASKED|THE;|CHAIR.;HAVE I ALWAYS|HAD;|THUMBS?;YOU TURN|AROUND;AND THERE ARE FORTY|SNOOPS.;I’M SEEING|FORTY;OF|YOU!;NAH,|NEPHEW,;THEM MY|COUSINS.;RELAX,|NEPHEW.;TEN|P.M.;FRONT ROW AT HIS|SHOW.;YOUR HOODIE|IS;ON|BACKWARDS.;YOU’RE HUGGING|SECURITY.;SHOUT OUT|TO;MY|NEPHEW.;THIS|MORNING,;HE ATE|THREE;OF MY|GRANDMA’S;|BROWNIES.;AIN’T NOTHING IN|’EM.;SHE JUST MAKES|GOOD;|BROWNIES.;YOU’VE BEEN|SOBER;ALL|DAY?!;|WAIT.;SO WHO WAS|DRIVING;THIS|MORNING?;WHAT|CAR?"""
sr,x=w.read(sys.argv[1]);x=x/32768.;ws=json.load(open(sys.argv[2]))
i=[k for k,q in enumerate(ws) if q[2]=='Snoop'][0]
G=[('NINE|A.M.',3)]+[(c,len(c.replace('|',' ').split())+sum(c.count(k) for k in('A.M.','P.M.'))) for c in C.split(';')]
q=[(' |SNOOP DOGG?!',2)]+G;o=[]
for c,n in q:
    a,b=c.split('|');o.append([ws[i][0],ws[i+n-1][1],a.strip(),b]);i+=n
assert i==len(ws),(i,len(ws))
caps=[[-.05+a/24,-.05+b/24,p,r] for a,b,p,r in[(1,19,'YOU JUST','WON'),(19,31,'A','DAY'),(31,48,'WITH A','RAPPER!'),(48,64,'AND','IT’S...'),(65,80,'','IT’S...'),(80,102,'','IT’S...')]]+o
out=[]
for k,(a,b,p,r) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else 62.72
    out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e]},open('snoop_data.json','w'),ensure_ascii=False)
for c in out: print(round(c[0]/24,2),round(c[1]/24,2),c[2],'|',c[3])
