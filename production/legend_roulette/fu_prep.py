# captions, mouth envelope and time map for the Future episode. usage: fu_prep.py workdir -> fu_data.json
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'fu_edl.json'));ws=json.load(open(W+'in.wav.json'))
def at(t):
    for a,b,c,d in E:
        if t<a:return c
        if t<=b:return c+(t-a)/(b-a)*(d-c)
    return E[-1][3]
q=[]
for a,b,s in ws:
    if q and s[0] in '&-.,':q[-1][1]=b;q[-1][2]+=s
    else:q.append([a,b,s])
# "7 a .m." comes as three words
z=[];k=0
while k<len(q):
    if k+1<len(q) and q[k+1][2] in('a.m.','p.m.') or k+2<len(q) and q[k+1][2] in('a','p') and q[k+2][2].strip('.')=='m':
        z.append(q[k]);n=1 if '.m' in q[k+1][2] else 2;z.append([q[k+1][0],q[k+n][1],'am']);k+=n+1
    else:z.append(q[k]);k+=1
q=z
print(' '.join(x[2] for x in q))
C="""|FUTURE?!;|OH~NO;YOU HAVE A|GIRLFRIEND;YOU|LOVE HER;SHE MADE YOU|A BRACELET;IT SAYS,|BABY;FUTURE|CAN’T FIND OUT;NINE|AM;YOU’RE WALKING|WITH FUTURE;AND A FAN|RUNS UP;HE|ASKS;ARE YOU|FUTURE?;FUTURE|SAYS;|NO;I’M|AI;BRO,|WHAT?!;AND THE FAN|SAYS;OH,|SORRY;THAT|WORKED?!;ELEVEN|AM;THE|STUDIO;HE HASN’T|MISSED A DAY;IN|FIVE YEARS;HE MAKES|A WHOLE SONG;IN|FOUR MINUTES;YOU DIDN’T|UNDERSTAND;|ONE WORD;HE|ASKS;WHAT|DO YOU THINK?;YOU|SAY;I|FELT THAT;THAT WAS|THE WARM-UP;NINETEEN MORE|BEFORE LUNCH;AND THE|ENGINEER;HASN’T BEEN|HOME;SINCE|2016;HE GETS HIS|MAIL HERE;TWO|PM;|LUNCH;YOUR PHONE|LIGHTS UP;HE|ASKS;WHO’S|BABY?;YOU|SAY;MY|BABY;LIKE,|A BABY;HE|ASKS;HOW|OLD?;YOU|SAY;|TWENTY-FOUR;|TWENTY-FOUR?!;HE|ASKS;WHAT DID YOU|TEXT HER;THIS|MORNING?;YOU|SAY;GOOD|MORNING;HE|ASKS;THAT’S|IT?;YOU|SAY;WITH|THREE HEARTS;HE PUTS DOWN|HIS FORK;HE|SAYS;|THREE?;FIVE|PM;HE NEEDS ONE|COLD LINE;FOR|THE SONG;GET IN|THE BOOTH;AND DO|NOT;SAY ANYTHING|SWEET;YOU|SAID;I|MISS YOU?!;HE TURNS ON|THE AUTO-TUNE;WAIT, WHY DOES IT|SOUND;SO|TOXIC;|NOW?;THE ENGINEER|IS CRYING;IT’S|A HIT?!;TEN|PM;SOLD OUT|IN ATLANTA;HE PLAYS|YOUR SONG;TWENTY|THOUSAND;PEOPLE TAKE OUT|THEIR PHONES;THEY’RE ALL|TEXTING;THEIR|EX;HE BRINGS YOU|ON STAGE;HE|SAYS;THIS MAN|LOVES NOBODY;AND GUESS|WHO’S IN;THE|FRONT ROW?;DO|NOT WAVE;YOU|WAVED?!;YOUR SLEEVE|COMES DOWN;FUTURE READS|THE BRACELET;HE|SAYS;|BABY?;SHE|ASKS;SO YOU|LOVE NOBODY?;HE’S LOOKING|AT YOU;SHE’S LOOKING|AT YOU;JUST SAY|YOU LOVE HER;IT’S|SO EASY;YOU|SAY;I’M|AI;OH, YOU’RE|SO SINGLE;FUTURE PUTS|HIS HAND;ON YOUR|SHOULDER;HE|SAYS;|NOW;YOU’RE READY|TO RECORD;HE LOCKS|THE STUDIO DOOR;THE ENGINEER|ASKS;WHAT|YEAR IS IT?;DAY|SEVEN;|FAILED;HOLD|ON;I KNOW|THOSE PANTS;FOLLOW TO FIND OUT|WHO’S NEXT""".split(';')
assert q[0][2][:6]=='Future'
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').replace('~',' ').split());a,b=c.split('|');o.append([at(q[i][0]),at(q[i+n-1][1]),a,b.replace('~',' '),' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[-.05+a/24,-.05+b/24,p,r,''] for a,b,p,r in[(1,19,'YOU JUST','WON'),(19,31,'A','DAY'),(31,48,'WITH A','RAPPER!'),(48,64,'AND','IT’S...'),(65,80,'','IT’S...'),(80,102,'','IT’S...')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'edl':[[round(v,3) for v in r] for r in E],'end':round(end,3)},open('fu_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}  <{z[4]}>",end='; ')
