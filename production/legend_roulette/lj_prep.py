# captions, mouth envelope and time map for the Lil Jon episode. usage: lj_prep.py workdir -> lj_data.json
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'lj_edl.json'));ws=json.load(open(W+'in.wav.json'))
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
C="""|LIL JON?!;|OH~NO;YOU’RE|BABYSITTING TODAY;THE BABY JUST|FELL ASLEEP;IT TOOK|NINE HOURS;AND THAT IS THE|LOUDEST MAN ALIVE;SEVEN|AM;HE SAYS,|GOOD MORNING!;YOUR WINDOWS|BREAK;YOU THROW A BLANKET|OVER THE BABY;PLEASE DON’T|WAKE UP;PLEASE DON’T|WAKE UP;TEN|AM;HE ORDERS|BREAKFAST;FROM|THE CAR;THE CAR IS STILL|IN YOUR GARAGE;THEY|HEARD HIM;HE|ASKS;WHAT’S UNDER|THE BLANKET?;YOU|SAY;A|SPEAKER;HE|ASKS;WHY IS IT|DROOLING?;YOU|SAY;IT’S|WATERPROOF;BRO,|WHAT?!;HE’S|THIRSTY;HE FINDS|THE BABY’S MILK;HE POURS IT|IN HIS GOLDEN CUP;HE|ASKS;WHAT|IS THIS?;YOU|SAY;|PROTEIN;HE DRINKS|ALL OF IT;TWO|PM;HE TAKES YOU|TO MEDITATE;NO,|REALLY;HE MADE A WHOLE|MEDITATION ALBUM;EVERYBODY|BREATHES IN;IT’S|SO QUIET;IT’S|PERFECT;|WAIT...;WHY IS THE BLANKET|MOVING?!;YOU|PANIC;YOU FALL|ON THE GONG;THE BLANKET|STOPS;HE OPENS|ONE EYE;HE|ASKS;WAS THAT|THE SPEAKER?;YOU|SAY;LOW|BATTERY;NINE|PM;SOLD OUT|IN ATLANTA;HE’S BEEN SCREAMING|FOR AN HOUR;AND THE BABY|IS SNORING;HOLD|ON;IT LIKES|THE NOISE!;SO WHATEVER|YOU DO;DON’T LET IT|GET QUIET;HE GRABS|THE MIC;HE|SAYS;ONE MINUTE|OF SILENCE;ONE MINUTE|OF WHAT?!;THE BLANKET|MOVES;A TINY HAND|COMES OUT;AND THE BABY|SCREAMS!;THE LIGHTS|EXPLODE;HIS GLASSES|CRACK;HE’S NOW THE|SECOND LOUDEST;MAN|ALIVE;HE WALKS|OVER;HE LIFTS|THE BLANKET;HE|ASKS;WHAT|IS THAT?;YOU|SAY;A|SPEAKER;HE|ASKS;SO WHERE’S|THE OFF BUTTON?;YOUR PHONE|RINGS;IT’S|YOUR SISTER;SHE|ASKS;IS THE BABY|STILL ASLEEP?;AND BOTH|OF THEM YELL;|WHAT?!;DAY|SIX;|FAILED;HOLD|ON;I KNOW|THOSE PANTS!;FOLLOW TO FIND OUT|WHO’S NEXT""".split(';')
assert q[0][2]=='Lil'
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').replace('~',' ').split());a,b=c.split('|');o.append([at(q[i][0]),at(q[i+n-1][1]),a,b.replace('~',' '),' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[-.05+a/24,-.05+b/24,p,r,''] for a,b,p,r in[(1,19,'YOU JUST','WON'),(19,31,'A','DAY'),(31,48,'WITH A','RAPPER!'),(48,64,'AND','IT’S...'),(65,80,'','IT’S...'),(80,102,'','IT’S...')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'edl':[[round(v,3) for v in r] for r in E],'end':round(end,3)},open('lj_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}  <{z[4]}>",end='; ')
