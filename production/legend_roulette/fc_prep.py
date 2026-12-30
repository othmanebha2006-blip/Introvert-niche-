# captions, mouth envelope and time map for the 50 Cent episode. usage: fc_prep.py workdir -> fc_data.json
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'fc_edl.json'));ws=json.load(open(W+'in.wav.json'))
def at(t):
    for a,b,c,d in E:
        if t<a:return c
        if t<=b:return c+(t-a)/(b-a)*(d-c)
    return E[-1][3]
q=[]
for a,b,s in ws:
    if q and s[0] in '&-.,':q[-1][1]=b;q[-1][2]+=s
    else:q.append([a,b,s])
# times and numbers written as one word are two spoken words
z=[]
for a,b,c in q:
    if c in('10am.','11am.','9pm,','20,000'):m=a+(b-a)*.45;z+=[[a,m,c],[m,b,c]]
    else:z.append([a,b,c])
q=z
C="""|FIFTY~CENT?!;|OH~NO;YOU TOLD HIM IT’S|YOUR BIRTHDAY;IT’S|NOT;HE CAN’T|FIND OUT;TEN|AM;THERE’S A|GIANT CAKE;AT YOUR|DOOR;|WAIT;WHO’S|INSIDE?;HE SAYS HAPPY|BIRTHDAY;WITH A|STRAIGHT FACE;ELEVEN|AM;HE’S|DRIVING;AND HE’S GOT|QUESTIONS;HE ASKS HOW OLD|YOU’RE TURNING;YOU SAY|TWENTY-FIVE;|EASY;THEN HE|ASKS;WHAT’S YOUR|SIGN?;YOU SAY|EXIT NINE;|BRO;YOU JUST READ|THE ROAD;HE SAYS|NEVER TRUST;AN|EXIT NINE;TWO|PM;HE TAKES YOU|SHOPPING;HE SAYS GET|WHATEVER YOU WANT;IT’S YOUR|BIRTHDAY;OKAY, BE|NORMAL;JUST GET|SOME SOCKS;YOU GOT A|HORSE?!;AND WHY IS HE KEEPING|THE RECEIPT?;FIVE|PM;HE THROWS YOU A|SURPRISE PARTY;AND THE|SURPRISE IS;YOUR|MOM?!;SHE|KNOWS;SHE WAS|THERE!;HE ASKS|HER;IS TODAY REALLY|HIS BIRTHDAY?;SHE LOOKS|AT YOU;SHE LOOKS AT|THE HORSE;SHE|SAYS;HAPPIEST DAY|OF MY LIFE;WHY DOES SHE HAVE|A HORSE NOW?!;NINE|PM;SOLD OUT IN|NEW YORK;HE TELLS THE CROWD THERE’S|A BIRTHDAY BOY;IN THE|BUILDING;DO NOT GO|UP THERE;YOU’RE ALREADY|UP THERE?!;TWENTY THOUSAND|PEOPLE;ARE SINGING|TO YOU;ARE YOU|CRYING?!;IT’S NOT EVEN|YOUR BIRTHDAY!;HE ASKS HOW OLD|YOU ARE;ONE MORE|TIME;|BRO;DON’T SHOW HIM|YOUR ID!;THAT’S GOT YOUR|BIRTHDAY ON IT!;HE|READS IT;HE READS IT|AGAIN;IT’S SIX MONTHS|FROM NOW;HE JUST|SAYS;|EXIT~NINE;HERE COMES|THE RECEIPT;HE WANTS HIS MONEY|BY MONDAY;TODAY IS|SUNDAY!;DAY|FOUR;|FAILED;HOLD|ON;I KNOW|THAT HAT!;FOLLOW TO FIND OUT|WHO’S NEXT""".split(';')
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').replace('~',' ').split());a,b=c.split('|');o.append([at(q[i][0]),at(q[i+n-1][1]),a,b.replace('~',' '),' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[-.05+a/24,-.05+b/24,p,r,''] for a,b,p,r in[(1,19,'YOU JUST','WON'),(19,31,'A','DAY'),(31,48,'WITH A','RAPPER!'),(48,64,'AND','IT’S...'),(65,80,'','IT’S...'),(80,102,'','IT’S...')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'edl':[[round(v,3) for v in r] for r in E],'end':round(end,3)},open('fc_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}  <{z[4]}>",end='; ')
