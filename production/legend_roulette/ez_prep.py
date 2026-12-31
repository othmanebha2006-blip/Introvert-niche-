# captions, mouth envelope and time map for the Eazy-E episode. usage: ez_prep.py workdir -> ez_data.json
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'ez_edl.json'));ws=json.load(open(W+'in.wav.json'))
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
    if c in('9am.','10am.','200'):m=a+(b-a)*.45;z+=[[a,m,c],[m,b,c]]
    else:z.append([a,b,c])
q=z
C="""|EAZY-E?!;|OH~NO;YOU SAT ON|HIS HAT;IT’S|FLAT!;HE CAN’T|FIND OUT;NINE|AM;HE’S LOOKING|FOR IT;IN THE|FRIDGE;HE OWNS|TWO~HUNDRED HATS;ALL|BLACK;ALL THE|SAME;HE WANTS|THAT ONE;AND WHY IS HIS|BODYGUARD CRYING?;TEN|AM;|BREAKFAST;YOU HIDE|THE HAT;UNDER YOUR|PANCAKES;HE POURS|SYRUP ON IT;HE TAKES|A BITE;HE|SAYS;|CHEWY;|NOON;YOU’RE CRUISING IN HIS|SIXTY-FOUR;THE CAR STARTS|BOUNCING;AND THE HAT IS COMING|OUT OF YOUR SHIRT;HE ASKS,|WHAT’S THAT?;YOU SAY,|MY BELLY;HE|ASKS;WHY DOES YOUR BELLY|SAY COMPTON?;YOU SAY,|I ATE THERE;BRO,|WHAT?!;HE ASKS, WHAT|DID YOU EAT?;YOU SAY,|A HAT;WHY WOULD YOU|SAY THAT?!;THREE|PM;THE|STUDIO;HE RAPS|ONE LINE;THEN HE TAKES A|LUNCH BREAK;ONE|LINE;|LUNCH;ONE|LINE;|LUNCH;FOUR|HOURS;FOUR|LINES;AND YOU ARE|SO FULL;HE SAYS HE CAN’T|FINISH IT;WITHOUT|HIS HAT;HE SAYS,|YOU TRY;WAIT, WHY ARE|YOU GOOD?!;NINE|PM;SOLD OUT|IN LA;HE WON’T GO ON|WITHOUT THE HAT;THE WHOLE ARENA IS|SCREAMING HIS NAME;DO NOT|PUT ON THE HAT;YOU PUT ON|THE HAT?!;SAME HAT,|SAME HEIGHT;THEY THINK|YOU’RE HIM!;YOU DO ALL|FOUR LINES;THEY|LOVE YOU;BRO, HE’S RIGHT|BEHIND YOU;HE LOOKS|AT THE HAT;HE LOOKS|AT YOU;HE ASKS,|ONE MORE TIME;WHAT’S|THAT?;YOU SAY,|MY BELLY;HE LIFTS UP|HIS HAIR;HIS HAT WAS|UNDER THERE;THE WHOLE|TIME!;SO WHOSE HAT|DID YOU SIT ON?;THE BODYGUARD|STOPPED CRYING;HE’S|VERY BIG;AND HE’S|VERY CLOSE;HE|SAYS;THAT WAS MY|GRANDMA’S;DAY|FIVE;|FAILED;HOLD|ON;I KNOW|THOSE GLASSES!;FOLLOW TO FIND OUT|WHO’S NEXT""".split(';')
assert q[0][2]=='Easy';q[0:2]=[[q[0][0],q[1][1],'Eazy-E?']]
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').replace('~',' ').split());a,b=c.split('|');o.append([at(q[i][0]),at(q[i+n-1][1]),a,b.replace('~',' '),' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[-.05+a/24,-.05+b/24,p,r,''] for a,b,p,r in[(1,19,'YOU JUST','WON'),(19,31,'A','DAY'),(31,48,'WITH A','RAPPER!'),(48,64,'AND','IT’S...'),(65,80,'','IT’S...'),(80,102,'','IT’S...')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'edl':[[round(v,3) for v in r] for r in E],'end':round(end,3)},open('ez_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}  <{z[4]}>",end='; ')
