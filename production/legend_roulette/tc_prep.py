# captions, mouth envelope and time map for the Tom Cruise episode. usage: tc_prep.py workdir -> tc_data.json
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'tc_edl.json'));q=json.load(open(W+'in.wav.json'))
def at(t):
    for a,b,c,d in E:
        if t<a:return c
        if t<=b:return c+(t-a)/(b-a)*(d-c)
    return E[-1][3]
C="""|TOM CRUISE?!;OH~NO;YOU’RE SCARED|OF HEIGHTS;SO YOU HID|A PARACHUTE;UNDER YOUR HOODIE;TOM|CAN’T FIND OUT;|EIGHT AM;HE’S AT YOUR WINDOW;HANGING OFF|A HELICOPTER;YOU SAY;WE HAVE|STAIRS;HE ASKS;WHAT ARE|STAIRS?;|TWELVE PM;LUNCH;HE GOT A|WINDOW SEAT;WHY ARE WE;|OUTSIDE;THE WINDOW?!;HE ASKS;ARE YOU SCARED|OF HEIGHTS?;YOU SAY;I LOVE|HEIGHTS;HE ASKS;WHAT’S THE|HIGHEST;YOU’VE BEEN?;YOU SAY;|BUNK BED;HE ASKS;|TOP BUNK?;YOU SAY;|NO HELMET;HE ASKS;YOU DO YOUR|OWN STUNTS?;YOU SAID;|ALWAYS?!;HE SAYS;GOOD;I KNOW|A PLACE;|EIGHT PM;A MOVIE|THEATER;FINALLY;A NORMAL|CHAIR;WHY DOES IT HAVE|A SEAT BELT?;THE MOVIE IS|SO GOOD;YOU|STAND ON IT;DO|NOT;LOOK DOWN;YOU LOOKED|DOWN?!;YOU PANIC;YOU OPEN|THE PARACHUTE;HE ASKS;ARE YOU SCARED|OF HEIGHTS?;YOU SAY;I DO|MY OWN STUNTS;HE SMILES;HE GIVES YOU|A COCONUT CAKE;THE CARD SAYS;|HAPPY LANDING;|LANDING?;WE’RE ON|A PLANE?!;AND YOU ALREADY|USED;YOUR|PARACHUTE;DAY TWO;|FAILED;HOLD ON;I KNOW|THAT BEARD;FOLLOW TO FIND OUT|WHO’S NEXT""".split(';')
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').replace('~',' ').split());a,b=c.split('|') if '|' in c else (c,'');o.append([at(q[i][0]),at(q[i+n-1][1]),a.replace('~',' '),b.replace('~',' '),' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[a,b,p,r,''] for a,b,p,r in[(.02,.66,'YOU JUST','WON'),(.67,1.02,'A DAY',''),(1.04,1.95,'WITH AN','ACTOR!'),(2.0,2.8,'AND IT’S...',''),(2.84,3.5,'IT’S...',''),(3.52,4.36,'IT’S...','')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'end':round(end+.25,3)},open('tc_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}  <{z[4]}>",end='; ')
